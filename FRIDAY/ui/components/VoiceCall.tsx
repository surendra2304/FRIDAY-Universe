"use client";

import { Mic, MicOff, PhoneCall, PhoneOff, Radio } from "lucide-react";
import { ConnectionState, Room, RoomEvent, Track } from "livekit-client";
import { resolveTranscriptSpeaker } from "@/lib/voice-speaker.mjs";
import { useCallback, useEffect, useRef, useState, type MutableRefObject } from "react";
import { apiBase, durationClock, fetchWorker, requestJson, type WorkerStatus } from "@/lib/wire";

/* ================================================================
   The voice line for the Halo console (TASK-WEB-002).

   One continuous LiveKit conversation with FRIDAY. Every call
   opens its own room — a room per call means no stale agent can
   linger from the last conversation — and the microphone stays
   open until the line closes. The line rests itself after three
   quiet minutes and caps a single call at thirty, because the
   free voice minutes are a budget, not an assumption.

   Before anything rings, the worker heartbeat is read: if the
   speech service cannot take a call, the controls say so plainly
   instead of opening a room nobody answers.

   The connection discipline here (fresh room, intentional-end
   guard, bounded reconnect, session diagnostics) is production
   behaviour carried over deliberately; every word the owner
   reads and every pixel of presentation is new.
   ================================================================ */

const IDLE_TIMEOUT_MS = 3 * 60 * 1000;
const HARD_CAP_MS = 30 * 60 * 1000;

export type VoicePhase = "resting" | "opening" | "listening" | "thinking" | "speaking" | "down";

export interface VoiceLinkControls {
  start: () => void;
  end: () => void;
  toggleMute: () => void;
}

/* TASK-P18-05: one live-transcript turn for the conversation panel.
   FRIDAY's side arrives as SDK transcription segments; the owner's
   side arrives on the worker's data-channel topic. Partials and
   their final share an id, so the panel settles a dimmed partial
   in place instead of stacking duplicates. */
export interface LiveTurn {
  id: string;
  role: "owner" | "friday" | "guest" | "speaker";
  speakerLabel: string;
  text: string;
  final: boolean;
}

const USER_TRANSCRIPT_TOPIC = "friday.user_transcript";

type LineStatus = "idle" | "connecting" | "connected" | "error";

export function VoiceCall({
  onPhase,
  linkRef,
  onLiveTurn,
}: {
  onPhase?: (phase: VoicePhase) => void;
  linkRef?: MutableRefObject<VoiceLinkControls | null>;
  onLiveTurn?: (turn: LiveTurn) => void;
}) {
  const [status, setStatus] = useState<LineStatus>("idle");
  const [message, setMessage] = useState("Quiet for now. Start the line and speak whenever you're ready.");
  const [peerSpeaking, setPeerSpeaking] = useState(false);
  const [micSpeaking, setMicSpeaking] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const [audioBlocked, setAudioBlocked] = useState(false);
  const [muted, setMuted] = useState(false);
  const mutedRef = useRef(false);
  const muteChangeRef = useRef(0);
  const mutePendingRoomRef = useRef<Room | null>(null);
  const [worker, setWorker] = useState<WorkerStatus | null>(null);
  const roomRef = useRef<Room | null>(null);
  const connectingRoomRef = useRef<Room | null>(null);
  const callGenerationRef = useRef(0);
  /* Both stamps are set the moment a call connects; nothing reads
     them before that. */
  const lastActivityRef = useRef<number>(0);
  const connectedAtRef = useRef<number>(0);
  const sessionIdRef = useRef<string>("");
  const sessionStartRef = useRef<number>(0);
  /* Intentional-end guard: a line the owner closed on purpose must
     never pull itself back through the drop-reconnect path. */
  const intentionalEndRef = useRef(false);
  const lastVoiceRef = useRef<number>(0);

  const mutePending = roomRef.current !== null && mutePendingRoomRef.current === roomRef.current;
  const confirmedMuted = mutePending ? !muted : muted;
  const phase: VoicePhase =
    status === "connected"
      ? peerSpeaking
        ? "speaking"
        : micSpeaking
          ? "listening"
          : Date.now() - lastVoiceRef.current < 6000
            ? "thinking"
            : "listening"
      : status === "connecting"
        ? "opening"
        : status === "error"
          ? "down"
          : "resting";

  useEffect(() => {
    onPhase?.(phase);
  }, [phase, onPhase]);

  /* Worker heartbeat, read once on mount. Only a real failure is
     surfaced; the resting heartbeat is the service breathing, not
     a warning. */
  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const w = await fetchWorker();
        if (!cancelled && w) setWorker(w);
      } catch {
        /* no heartbeat endpoint → the line behaves as it always has */
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const workerFailed = worker?.state === "no-provider" || worker?.state === "error";

  const clearAudioElements = useCallback(() => {
    document.querySelectorAll("audio[data-livekit]").forEach((el) => el.remove());
  }, []);

  const endCall = useCallback(
    (note: string = "Line closed. The room is yours again.") => {
      intentionalEndRef.current = true;
      const activeRoom = roomRef.current;
      const connectingRoom = connectingRoomRef.current;
      roomRef.current = null;
      connectingRoomRef.current = null;
      activeRoom?.disconnect();
      if (connectingRoom !== activeRoom) connectingRoom?.disconnect();
      clearAudioElements();
      setPeerSpeaking(false);
      setMicSpeaking(false);
      setAudioBlocked(false);
      setSeconds(0);
      setStatus("idle");
      setMessage(note);
    },
    [clearAudioElements],
  );

  const enablePlayback = useCallback(() => {
    const room = roomRef.current ?? connectingRoomRef.current;
    if (!room || intentionalEndRef.current) return;
    // LiveKit must receive the browser gesture directly, without first
    // awaiting a token, reconnection, or a different asynchronous action.
    void room.startAudio().then(() => {
      if (!intentionalEndRef.current
          && (roomRef.current ?? connectingRoomRef.current) === room
          && room.canPlaybackAudio) {
        setAudioBlocked(false);
      }
    }).catch(() => {
      // Keep the prompt visible if the browser still disallows playback.
    });
  }, []);

  const toggleMute = useCallback(() => {
    const room = roomRef.current;
    if (!room || status !== "connected" || mutePendingRoomRef.current === room) return;
    const next = !mutedRef.current;
    // Keep the desired state for reconnect, but do not claim the mic is
    // muted until the SDK acknowledges the change. Serialize same-room
    // changes so failures cannot restore an unconfirmed optimistic state.
    mutePendingRoomRef.current = room;
    setMessage(next ? "Muting microphone…" : "Turning microphone on…");
    const change = ++muteChangeRef.current;
    mutedRef.current = next;
    setMuted(next);
    if (next) setMicSpeaking(false);
    void room.localParticipant.setMicrophoneEnabled(!next, {
      noiseSuppression: true,
      echoCancellation: true,
      autoGainControl: true,
    }).then(() => {
      if (mutePendingRoomRef.current === room) mutePendingRoomRef.current = null;
      if (roomRef.current !== room || muteChangeRef.current !== change) return;
      setMessage(next ? "Microphone muted." : "Microphone on.");
    }, () => {
      if (mutePendingRoomRef.current === room) mutePendingRoomRef.current = null;
      if (roomRef.current !== room || muteChangeRef.current !== change) return;
      mutedRef.current = !next;
      setMuted(!next);
      setMessage(next
        ? "Mute failed — your microphone may still be on. Retry or end the call."
        : "Could not turn your microphone on. Retry unmute.");
    });
  }, [status]);

  /* Call clock and the two self-rest rules. */
  useEffect(() => {
    if (status !== "connected") return;
    const timer = window.setInterval(() => {
      const now = Date.now();
      const elapsed = now - connectedAtRef.current;
      setSeconds(Math.floor(elapsed / 1000));
      // The SDK reports speaker changes, not a heartbeat during speech.
      const speakingNow = peerSpeaking || (micSpeaking && !mutedRef.current);
      if (elapsed > HARD_CAP_MS) {
        endCall("Thirty minutes on one line is the cap. Start again whenever you like.");
      } else if (!speakingNow && now - lastActivityRef.current > IDLE_TIMEOUT_MS) {
        endCall("Three quiet minutes, so I closed the line — your voice minutes are worth more than an open room.");
      }
    }, 1000);
    return () => window.clearInterval(timer);
  }, [status, endCall, peerSpeaking, micSpeaking]);

  /* Teardown on unmount. */
  useEffect(() => {
    return () => {
      intentionalEndRef.current = true;
      const activeRoom = roomRef.current;
      const connectingRoom = connectingRoomRef.current;
      roomRef.current = null;
      connectingRoomRef.current = null;
      activeRoom?.disconnect();
      if (connectingRoom !== activeRoom) connectingRoom?.disconnect();
      document.querySelectorAll("audio[data-livekit]").forEach((el) => el.remove());
    };
  }, []);

  /* Expose the line's controls so the halo itself can start and
     end the call — the orb is the room, not a picture of it. The
     effect re-runs on every status/message change, so the ref
     always holds the current render's closures. */
  useEffect(() => {
    if (!linkRef) return;
    linkRef.current = {
      start: () => { void startCall(); },
      end: () => endCall(),
      toggleMute,
    };
    return () => {
      if (linkRef) linkRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [linkRef, endCall, toggleMute, status, message]);

  async function startCall() {
    /* TASK-VOI-032: the microphone's browser-side audio processing,
       pinned explicitly at every enable site instead of left to SDK
       defaults. Steady room noise (a fan) reaches Gemini's
       server-side activity detection, which — at the worker's start
       sensitivity — decides barge-in; the browser's noise
       suppression is the first filter in that chain, so it is
       stated here as a contract, not assumed. These are
       best-effort browser preferences, not guarantees: the
       worker-side sensitivity is the gate that decides, this only
       attenuates what reaches it. The mute toggle also uses these preferences if it needs to
       publish a new track after a muted reconnect. This const
       lives inside startCall on purpose: the startup-regression
       harness executes this function standalone from source, so
       anything it references must be defined in here. */
    const MIC_CAPTURE_OPTIONS = {
      noiseSuppression: true,
      echoCancellation: true,
      autoGainControl: true,
    };
    if (connectingRoomRef.current || roomRef.current || status === "connecting" || status === "connected") return;
    const generation = ++callGenerationRef.current;
    const ownsCall = () => callGenerationRef.current === generation;
    mutedRef.current = false;
    setMuted(false);
    setStatus("connecting");
    setMessage("Reaching FRIDAY…");
    setPeerSpeaking(false);
    setMicSpeaking(false);
    setAudioBlocked(false);
    intentionalEndRef.current = false;

    /* A fresh room for every call. The old shared room collected
       one agent per call and left them talking to nobody; a new
       room gives each conversation exactly one agent and a clean
       lifecycle — when the call ends, the room empties. */
    const suffix =
      typeof crypto !== "undefined" && crypto.randomUUID
        ? crypto.randomUUID().slice(0, 8)
        : Math.random().toString(36).slice(2, 10);
    const roomName = `friday-${suffix}`;

    const room = new Room({ adaptiveStream: true, dynacast: true });
    // Own the room before requesting a token so hang-up can close it immediately.
    connectingRoomRef.current = room;
    let startupComplete = false;
    let startupFailed = false;
    let startupDisconnected = false;
    try {
      void room.startAudio().catch(() => {});
    } catch {
      /* playback warm-up is best-effort */
    }

    try {
      const identity = `owner-${suffix}`;
      const body = await requestJson<{ server_url: string; token: string }>(
        `/api/livekit/token?room=${encodeURIComponent(roomName)}&identity=${encodeURIComponent(identity)}`,
      );
      if (!ownsCall() || intentionalEndRef.current) return;

      let lastRtt: number | null = null;
      let lastLoss: number | null = null;
      const bindRoomMediaHandlers = (targetRoom: Room) => {
        const ownsMedia = () => !intentionalEndRef.current
          && (roomRef.current ?? connectingRoomRef.current) === targetRoom;
        let wasSpeaking = false;
        // Each room owns only the elements it attached. A late unsubscribe
        // from a replaced room must not detach another room's audio.
        const ownedAudio = new WeakMap<Track, HTMLAudioElement>();
        const attachAudio = (track: Track) => {
          if (!ownsMedia() || track.kind !== Track.Kind.Audio) return;
          const previous = ownedAudio.get(track);
          // The SDK may retain detached DOM elements after a room is replaced.
          // Only connected elements prove playback is already attached; never
          // create a second element for a live subscription we already own.
          if (previous?.isConnected || track.attachedElements.some((el) => el.isConnected)) return;
          if (previous) {
            ownedAudio.delete(track);
            track.detach(previous);
          }
          const element = track.attach() as HTMLAudioElement;
          ownedAudio.set(track, element);
          element.setAttribute("data-livekit", "true");
          element.autoplay = true;
          element.setAttribute("playsinline", "true");
          element.volume = 1.0;
          document.body.appendChild(element);
          void element.play().then(() => {
            // A replacement can play immediately without emitting a playback
            // status change, even though the previous room showed a block.
            if (ownsMedia() && element.isConnected) setAudioBlocked(false);
          }, () => {
            // Unsubscribing removes the element and can reject its pending play().
            if (!ownsMedia() || !element.isConnected) return;
            setAudioBlocked(true);
            void targetRoom.startAudio().catch(() => {});
          });
        };

        targetRoom.on(RoomEvent.AudioPlaybackStatusChanged, () => {
          if (ownsMedia()) setAudioBlocked(!targetRoom.canPlaybackAudio);
        });
        targetRoom.on(RoomEvent.TrackSubscribed, (track) => {
          if (track.kind === Track.Kind.Audio) attachAudio(track);
        });
        targetRoom.on(RoomEvent.TranscriptionReceived, (segments, participant) => {
          if (!ownsMedia() || !Array.isArray(segments)) return;
          const speaker = resolveTranscriptSpeaker(participant?.identity, participant?.name);
          for (const segment of segments) {
            if (typeof segment?.id !== "string" || !segment.id.trim()
                || typeof segment.text !== "string" || !segment.text.trim()
                || typeof segment.final !== "boolean") continue;
            onLiveTurn?.({
              // SDK segment IDs are scoped to the participant, not the display role.
              // Keep this key space separate from owner data-channel IDs.
              id: JSON.stringify(["sdk", participant?.identity ?? null, segment.id]),
              role: speaker.role,
              speakerLabel: speaker.label,
              text: segment.text,
              final: segment.final,
            });
          }
        });
        targetRoom.on(RoomEvent.DataReceived, (payload, _participant, _kind, topic) => {
          if (!ownsMedia() || topic !== USER_TRANSCRIPT_TOPIC) return;
          try {
            const turn = JSON.parse(new TextDecoder().decode(payload)) as {
              id?: unknown;
              text?: unknown;
              final?: unknown;
            };
            if (typeof turn?.id === "string" && turn.id.trim()
                && typeof turn.text === "string" && turn.text.trim()
                && typeof turn.final === "boolean") {
              onLiveTurn?.({
                id: `owner:${turn.id}`,
                role: "owner",
                speakerLabel: "Surendra",
                text: turn.text,
                final: turn.final === true,
              });
            }
          } catch {
            /* a malformed transcript payload is dropped, never fatal */
          }
        });
        targetRoom.on(RoomEvent.TrackUnsubscribed, (track) => {
          const element = ownedAudio.get(track);
          if (!element) return;
          ownedAudio.delete(track);
          track.detach(element);
          element.remove();
        });
        targetRoom.on(RoomEvent.ActiveSpeakersChanged, (speakers) => {
          // A malformed event is not evidence that speaking has stopped.
          if (!ownsMedia() || !Array.isArray(speakers)
              || speakers.some((s) => typeof s?.identity !== "string" || !s.identity.trim())) return;
          const peer = speakers.some((s) => s.identity && !s.identity.startsWith("owner-"));
          // Buffered speaker updates must not make a muted mic look active.
          const self = !mutedRef.current && speakers.some((s) => s.identity?.startsWith("owner-"));
          const speakingNow = peer || self;
          // Count speech and its transition back to silence, not repeated empty
          // speaker updates (which can otherwise keep a quiet call open).
          if (speakingNow || wasSpeaking) {
            const now = Date.now();
            lastActivityRef.current = now;
            if (speakingNow) lastVoiceRef.current = now;
          }
          wasSpeaking = speakingNow;
          setPeerSpeaking(peer);
          setMicSpeaking(self);
          if (peer) {
            setMessage((current) => (current.startsWith("I'm listening") ? "We're talking — interrupt me any time." : current));
          }
        });
        targetRoom.on(RoomEvent.ConnectionQualityChanged, (_quality: unknown, participant: unknown) => {
          if (!ownsMedia()) return;
          const p = participant as
            | { isLocal?: boolean; connectionQuality?: { rtt?: unknown; roundTripTime?: unknown; loss?: unknown; fractionLost?: unknown } }
            | undefined;
          if (!p?.isLocal) return;
          const info = p.connectionQuality;
          if (info && typeof info === "object") {
            const rtt = info.rtt ?? info.roundTripTime;
            const loss = info.loss ?? info.fractionLost;
            if (typeof rtt === "number" && Number.isFinite(rtt) && rtt > 0) lastRtt = rtt;
            if (typeof loss === "number" && loss >= 0 && loss <= 1) lastLoss = loss * 100;
          }
        });
      };

      let reconnectAttempts = 0;
      let reconnecting = false;
      const MAX_RECONNECT = 2;

      const postDiagnostics = async (finalStatus: string, durationSec: number) => {
        try {
          await fetch(`${apiBase()}/api/voice/diagnostics/report`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              session_id: sessionIdRef.current,
              started_at: new Date(sessionStartRef.current).toISOString(),
              ended_at: new Date().toISOString(),
              duration_sec: Math.round(durationSec),
              rtt_ms: lastRtt,
              packet_loss_pct: lastLoss,
              reconnect_count: reconnectAttempts,
              quality: finalStatus,
            }),
          });
        } catch {
          /* diagnostics never block the conversation */
        }
      };

      const settleClosed = async (duration: number) => {
        if (!ownsCall()) return;
        void postDiagnostics(duration > 0 ? (lastRtt != null && lastRtt < 250 ? "good" : "degraded") : "no-session-yet", duration);
        roomRef.current = null;
        clearAudioElements();
        setPeerSpeaking(false);
        setMicSpeaking(false);
        setSeconds(0);
        setStatus("idle");
        setMessage("Line closed. The room is yours again.");
      };

      const bindDisconnectHandler = (targetRoom: Room) => targetRoom.on(RoomEvent.Disconnected, async () => {
        /* A failed opening owns its own cleanup and its error —
           it was never a live session, so no reconnect, no overwrite. */
        if (startupFailed || !ownsCall()) return;
        if (!startupComplete) {
          startupDisconnected = true;
          return;
        }
        // An old room can report its drop after the replacement is active.
        // It no longer owns the call or its connected state.
        if (roomRef.current && roomRef.current !== targetRoom) return;
        if (roomRef.current === targetRoom) roomRef.current = null;
        if (reconnecting) return;
        const duration = (Date.now() - sessionStartRef.current) / 1000;
        /* Intentional end: report the session and settle. A line
           the owner closed stays closed. */
        if (intentionalEndRef.current) {
          await settleClosed(duration);
          return;
        }
        clearAudioElements();
        setPeerSpeaking(false);
        setMicSpeaking(false);
        // Freeze the quiet deadline from the last owned room. Events from a
        // room still connecting must not renew permission to reopen the mic.
        const idleReconnectDeadline = lastActivityRef.current + IDLE_TIMEOUT_MS;
        const withinReconnectBudget = () => {
          const now = Date.now();
          return now < idleReconnectDeadline && now - connectedAtRef.current < HARD_CAP_MS;
        };
        while (
          ownsCall() && !intentionalEndRef.current && !roomRef.current &&
          reconnectAttempts < MAX_RECONNECT && withinReconnectBudget()
        ) {
          reconnecting = true;
          reconnectAttempts += 1;
          setStatus("connecting");
          setMessage(`The line stumbled — pulling it back (${reconnectAttempts}/${MAX_RECONNECT})…`);
          let attemptRoom: Room | null = null;
          try {
            await new Promise((r) => window.setTimeout(r, 1000 * reconnectAttempts));
            if (!withinReconnectBudget()) break;
            if (ownsCall() && !intentionalEndRef.current && !roomRef.current) {
              const fresh = new Room({ adaptiveStream: true, dynacast: true });
              attemptRoom = fresh;
              connectingRoomRef.current = fresh;
              void fresh.startAudio().catch(() => {});
              bindRoomMediaHandlers(fresh);
              bindDisconnectHandler(fresh);
              await fresh.connect(body.server_url, body.token);
              if (!ownsCall() || intentionalEndRef.current) return;
              if (!withinReconnectBudget()) break;
              if (!mutedRef.current) {
                await fresh.localParticipant.setMicrophoneEnabled(true, MIC_CAPTURE_OPTIONS);
              }
              if (!ownsCall() || intentionalEndRef.current) return;
              if (!withinReconnectBudget()) break;
              if (fresh.state !== ConnectionState.Connected) {
                throw new Error("The replacement room disconnected during reconnect.");
              }
              roomRef.current = fresh;
              connectingRoomRef.current = null;
              // A transport reconnect is not conversation activity.
              // Keep the original quiet deadline until someone speaks.
              setStatus("connected");
              setMessage("Back. Where were we?");
              return;
            }
          } catch {
            /* Try the next bounded attempt, if the owner has not ended the call. */
          } finally {
            reconnecting = false;
            if (attemptRoom && attemptRoom !== roomRef.current) {
              if (connectingRoomRef.current === attemptRoom) connectingRoomRef.current = null;
              void attemptRoom.disconnect().catch(() => {});
            }
          }
        }
        if (ownsCall() && !intentionalEndRef.current && !roomRef.current) await settleClosed(duration);
      });

      bindRoomMediaHandlers(room);
      bindDisconnectHandler(room);
      await room.connect(body.server_url, body.token);
      if (!ownsCall() || intentionalEndRef.current || startupDisconnected) {
        throw new Error("The line was closed while it was opening.");
      }
      await room.localParticipant.setMicrophoneEnabled(true, MIC_CAPTURE_OPTIONS);
      if (!ownsCall() || intentionalEndRef.current || startupDisconnected) {
        throw new Error("The line dropped while it was opening. Try again.");
      }

      startupComplete = true;
      roomRef.current = room;
      connectingRoomRef.current = null;
      connectedAtRef.current = Date.now();
      lastActivityRef.current = Date.now();
      sessionIdRef.current = `voice-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
      sessionStartRef.current = Date.now();
      setSeconds(0);
      setStatus("connected");
      setMessage("I'm listening — give me a second to say hello first.");
    } catch (error) {
      const reason = error instanceof Error ? error.message : "The voice line couldn't open.";
      const wasIntentionalEnd = intentionalEndRef.current;
      startupFailed = true;
      if (!ownsCall()) {
        void room.disconnect().catch(() => {});
        return;
      }
      if (connectingRoomRef.current === room) connectingRoomRef.current = null;
      intentionalEndRef.current = true;
      // An opening room is never reusable. Release it, but do not keep the
      // call controls locked while the SDK waits on a failed transport.
      try {
        void room.disconnect().catch(() => {});
      } catch {
        /* keep the original error */
      }
      if (!ownsCall()) return;
      roomRef.current = null;
      clearAudioElements();
      if (wasIntentionalEnd) {
        setStatus("idle");
        setMessage("Line closed. The room is yours again.");
        return;
      }
      setStatus("error");
      setMessage(
        reason.includes("permission") || reason.toLowerCase().includes("denied")
          ? "Mic permission denied — your browser blocked the microphone. Allow it for this site, then start again."
          : reason,
      );
    }
  }

  return (
    <div className="voice-cluster">
      <p className="voice-state" aria-live="polite">
        <span className="voice-line-text">{message}</span>
        {status === "connected" && (
          <span className="voice-clock">
            <span className="voice-dot" aria-hidden="true" />
            {durationClock(seconds)}
          </span>
        )}
      </p>

      {workerFailed && status === "idle" && (
        <p className="voice-warning" role="alert">
          The voice service isn&apos;t answering right now: {worker?.detail || worker?.state}
        </p>
      )}

      <div className="voice-actions">
        <button
          type="button"
          className={`voice-main ${status === "connected" ? "is-live" : ""}`}
          onClick={() => {
            if (status === "connected") {
              endCall();
            } else {
              void startCall();
            }
          }}
          disabled={status === "connecting" || (workerFailed && status === "idle")}
          aria-label={status === "connected" ? "End the voice call" : "Start a voice call with FRIDAY"}
        >
          {status === "connecting" ? (
            <>
              <Radio size={16} className="spin" aria-hidden="true" /> Connecting
            </>
          ) : status === "connected" ? (
            <>
              <PhoneOff size={16} aria-hidden="true" /> End the line
            </>
          ) : (
            <>
              <PhoneCall size={16} aria-hidden="true" /> Start the line
            </>
          )}
        </button>

        {status === "connecting" && (
          <button
            type="button"
            className="voice-mute"
            onClick={() => endCall()}
          >
            <PhoneOff size={16} aria-hidden="true" /> Cancel call
          </button>
        )}

        {status === "connected" && (
          <button
            type="button"
            className={`voice-mute ${confirmedMuted ? "is-muted" : ""}`}
            onClick={toggleMute}
            disabled={mutePending}
            aria-label={mutePending ? "Changing microphone" : muted ? "Unmute the microphone" : "Mute the microphone"}
            aria-pressed={confirmedMuted}
          >
            {confirmedMuted ? <MicOff size={16} aria-hidden="true" /> : <Mic size={16} aria-hidden="true" />}
            {mutePending ? (muted ? "Muting…" : "Unmuting…") : muted ? "Muted" : "Mute"}
          </button>
        )}
      </div>

      {audioBlocked && (status === "connected" || status === "connecting") && (
        <p className="voice-note">
          Your browser blocked sound.{" "}
          <button type="button" onClick={enablePlayback}>Enable call audio</button>
        </p>
      )}
      <p className="voice-note">The mic stays open for the whole conversation. English and Telugu both work.</p>
    </div>
  );
}
