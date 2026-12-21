"use client";

import { Mic, MicOff, PhoneCall, PhoneOff, Radio } from "lucide-react";
import { ConnectionState, createLocalAudioTrack, type LocalAudioTrack, Room, RoomEvent, Track } from "livekit-client";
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
  const [micPending, setMicPending] = useState(false);
  const pendingMicRoom = useRef<Room | null>(null);
  const mutedIntentRef = useRef(false);
  const [worker, setWorker] = useState<WorkerStatus | null>(null);
  const roomRef = useRef<Room | null>(null);
  const connectingRoomRef = useRef<Room | null>(null);
  /* Both stamps are set the moment a call connects; nothing reads
     them before that. */
  const lastActivityRef = useRef<number>(0);
  const connectedAtRef = useRef<number>(0);
  const sessionIdRef = useRef<string>("");
  const sessionStartRef = useRef<number>(0);
  /* Intentional-end guard: a line the owner closed on purpose must
     never pull itself back through the drop-reconnect path. */
  const intentionalEndRef = useRef(false);
  const callGenerationRef = useRef(0);
  const lastVoiceRef = useRef<number>(0);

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

  const audioElements = useRef(new Map<Track, HTMLAudioElement>());
  const clearAudioElements = useCallback(() => {
    audioElements.current.forEach((element, track) => {
      track.detach(element);
      element.remove();
    });
    audioElements.current.clear();
  }, []);

  const micRef = useRef<{ room: Room; track: LocalAudioTrack } | null>(null);
  const stopMicrophone = useCallback((room: Room) => {
    const mic = micRef.current;
    if (mic?.room !== room) return;
    micRef.current = null;
    mic.track.stop();
  }, []);

  const enableMicrophone = useCallback(async (room: Room) => {
    const ownsRoom = () => !intentionalEndRef.current && room.state === ConnectionState.Connected &&
      (roomRef.current === room || connectingRoomRef.current === room);
    if (!ownsRoom()) throw new Error("The line closed before microphone setup.");
    if (micRef.current?.room === room) {
      // LiveKit can reacquire a device during unmute. Stop the original
      // track again if its room was retired while that awaited permission.
      const { track } = micRef.current;
      try {
        await track.unmute();
      } finally {
        if (!ownsRoom()) track.stop();
      }
      if (!ownsRoom()) throw new Error("The line closed during unmute.");
      return;
    }

    // Keep acquisition separate from publication. End cannot dismiss a browser
    // permission prompt, and disconnect only stops already published tracks.
    const track = await createLocalAudioTrack({
      noiseSuppression: true, echoCancellation: true, autoGainControl: true,
    });
    if (!ownsRoom()) {
      track.stop();
      throw new Error("The line closed during microphone setup.");
    }
    micRef.current = { room, track };
    try {
      await room.localParticipant.publishTrack(track);
      if (!ownsRoom()) throw new Error("The line closed during microphone publication.");
    } catch (error) {
      stopMicrophone(room);
      throw error;
    }
  }, [stopMicrophone]);

  const releaseRooms = useCallback(() => {
    intentionalEndRef.current = true;
    const activeRoom = roomRef.current;
    const connectingRoom = connectingRoomRef.current;
    roomRef.current = null;
    connectingRoomRef.current = null;
    pendingMicRoom.current = null;
    if (micRef.current) stopMicrophone(micRef.current.room);
    clearAudioElements();
    void activeRoom?.disconnect().catch(() => {});
    if (connectingRoom !== activeRoom) void connectingRoom?.disconnect().catch(() => {});
  }, [clearAudioElements, stopMicrophone]);

  const endCall = useCallback(
    (note: string = "Line closed. The room is yours again.") => {
      releaseRooms();
      setPeerSpeaking(false);
      setMicSpeaking(false);
      setAudioBlocked(false);
      setMuted(false);
      setSeconds(0);
      setStatus("idle");
      setMessage(note);
    },
    [releaseRooms],
  );

  const toggleMute = useCallback(() => {
    const room = roomRef.current;
    if (!room || status !== "connected" || pendingMicRoom.current === room) return;
    const next = !mutedIntentRef.current;
    pendingMicRoom.current = room;
    setMicPending(true);
    // Reconnect silently during either transition. Only a successful,
    // explicit unmute in the current room may clear this privacy latch.
    mutedIntentRef.current = true;
    const change = next ? room.localParticipant.setMicrophoneEnabled(false) : enableMicrophone(room);
    void change.then(() => {
      if (roomRef.current !== room) return;
      mutedIntentRef.current = next;
      setMuted(next);
      setMessage(next ? "Your microphone is muted." : "Your microphone is on.");
    }).catch(() => {
      if (roomRef.current === room) endCall("Microphone change failed. Closing the call.");
    }).finally(() => {
      if (pendingMicRoom.current === room) pendingMicRoom.current = null;
      if (roomRef.current === room) setMicPending(false);
    });
  }, [enableMicrophone, endCall, status]);

  /* Call clock and the two self-rest rules. */
  useEffect(() => {
    if (status !== "connected") return;
    const timer = window.setInterval(() => {
      setSeconds(Math.floor((Date.now() - connectedAtRef.current) / 1000));
      if (Date.now() - lastActivityRef.current > IDLE_TIMEOUT_MS) {
        endCall("Three quiet minutes, so I closed the line — your voice minutes are worth more than an open room.");
      } else if (Date.now() - connectedAtRef.current > HARD_CAP_MS) {
        endCall("Thirty minutes on one line is the cap. Start again whenever you like.");
      }
    }, 1000);
    return () => window.clearInterval(timer);
  }, [status, endCall]);

  /* Teardown on unmount. */
  useEffect(() => {
    const generation = callGenerationRef;
    return () => {
      ++generation.current;
      releaseRooms();
    };
  }, [releaseRooms]);

  /* Expose the line's controls so the halo itself can start and
     end the call — the orb is the room, not a picture of it. The
     effect re-runs on every status/message change, so the ref
     always holds the current render's closures. */
  useEffect(() => {
    if (!linkRef) return;
    linkRef.current = {
      start: () => {
        void startCall();
      },
      end: () => endCall(),
      toggleMute,
    };
    return () => {
      if (linkRef) linkRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [linkRef, endCall, toggleMute, status, message]);

  async function startCall() {
    if (status === "connecting" || status === "connected" || roomRef.current || connectingRoomRef.current) return;
    setStatus("connecting");
    setMessage("Reaching FRIDAY…");
    setPeerSpeaking(false);
    setMicSpeaking(false);
    setAudioBlocked(false);
    // A redial resets intentionalEndRef. Only this generation may publish
    // audio, reconnect, or update the shared controls after an await.
    const generation = ++callGenerationRef.current;
    const superseded = () => generation !== callGenerationRef.current;
    intentionalEndRef.current = false;
    lastVoiceRef.current = 0;
    mutedIntentRef.current = false;
    setMicPending(false);
    setMuted(false);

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
      if (intentionalEndRef.current || superseded()) return;

      let lastRtt: number | null = null;
      let lastLoss: number | null = null;
      const bindRoomMediaHandlers = (targetRoom: Room) => {
        const ownsRoom = () => !superseded() && !intentionalEndRef.current &&
          (roomRef.current === targetRoom || connectingRoomRef.current === targetRoom);
        const attachAudio = (track: Track) => {
          if (!ownsRoom()) return;
          if (track.kind !== Track.Kind.Audio || track.attachedElements.length > 0) return;
          const element = track.attach() as HTMLAudioElement;
          element.setAttribute("data-livekit", "true");
          element.autoplay = true;
          element.setAttribute("playsinline", "true");
          element.volume = 1.0;
          audioElements.current.set(track, element);
          document.body.appendChild(element);
          element.play().catch(() => {
            if (!ownsRoom()) return;
            setAudioBlocked(true);
            void targetRoom.startAudio().catch(() => {});
          });
        };

        targetRoom.on(RoomEvent.TrackSubscribed, (track) => {
          if (track.kind === Track.Kind.Audio) attachAudio(track);
        });
        targetRoom.on(RoomEvent.TranscriptionReceived, (segments, participant) => {
          if (!ownsRoom()) return;
          const speaker = resolveTranscriptSpeaker(participant?.identity, participant?.name);
          for (const segment of segments) {
            if (!segment.text) continue;
            onLiveTurn?.({
              id: segment.id,
              role: speaker.role,
              speakerLabel: speaker.label,
              text: segment.text,
              final: segment.final,
            });
          }
        });
        targetRoom.on(RoomEvent.DataReceived, (payload, _participant, _kind, topic) => {
          if (!ownsRoom() || topic !== USER_TRANSCRIPT_TOPIC) return;
          try {
            const turn = JSON.parse(new TextDecoder().decode(payload)) as {
              id?: unknown;
              text?: unknown;
              final?: unknown;
            };
            if (typeof turn.id === "string" && typeof turn.text === "string" && turn.text) {
              onLiveTurn?.({
                id: turn.id,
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
          if (!ownsRoom()) return;
          const element = audioElements.current.get(track);
          if (!element) return;
          audioElements.current.delete(track);
          track.detach(element);
          element.remove();
        });
        targetRoom.on(RoomEvent.ActiveSpeakersChanged, (speakers) => {
          if (!ownsRoom()) return;
          lastActivityRef.current = Date.now();
          const peer = speakers.some((s) => s.identity && !s.identity.startsWith("owner-"));
          const self = speakers.some((s) => s.identity?.startsWith("owner-"));
          if (peer || self) lastVoiceRef.current = Date.now();
          setPeerSpeaking(peer);
          setMicSpeaking(self);
          if (peer) {
            setMessage((current) => (current.startsWith("I'm listening") ? "We're talking — interrupt me any time." : current));
          }
        });
        targetRoom.on(RoomEvent.ConnectionQualityChanged, (_quality: unknown, participant: unknown) => {
          if (!ownsRoom()) return;
          const p = participant as
            | { isLocal?: boolean; connectionQuality?: { rtt?: unknown; roundTripTime?: unknown; loss?: unknown; fractionLost?: unknown } }
            | undefined;
          if (!p?.isLocal) return;
          const info = p.connectionQuality;
          if (info && typeof info === "object") {
            const rtt = info.rtt ?? info.roundTripTime;
            const loss = info.loss ?? info.fractionLost;
            if (typeof rtt === "number" && rtt > 0) lastRtt = rtt;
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

      const settleClosed = (duration: number) => {
        if (superseded() || roomRef.current) return;
        void postDiagnostics(duration > 0 ? (lastRtt != null && lastRtt < 250 ? "good" : "degraded") : "no-session-yet", duration);
        if (intentionalEndRef.current) return;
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
        if (startupFailed || superseded()) return;
        stopMicrophone(targetRoom);
        if (pendingMicRoom.current === targetRoom) pendingMicRoom.current = null;
        if (!startupComplete) {
          startupDisconnected = true;
          return;
        }
        // Only a promoted room can initiate recovery. In particular, cleanup
        // of a failed replacement can emit Disconnected after finally runs.
        if (reconnecting) return;
        if (roomRef.current !== targetRoom && !intentionalEndRef.current) return;
        if (roomRef.current === targetRoom) roomRef.current = null;
        const duration = (Date.now() - sessionStartRef.current) / 1000;
        /* Intentional end: report the session and settle. A line
           the owner closed stays closed. */
        if (intentionalEndRef.current) {
          settleClosed(duration);
          return;
        }
        clearAudioElements();
        setPeerSpeaking(false);
        setMicSpeaking(false);
        if (reconnectAttempts < MAX_RECONNECT && Date.now() - lastActivityRef.current < IDLE_TIMEOUT_MS) {
          reconnecting = true;
          reconnectAttempts += 1;
          setStatus("connecting");
          setMessage(`The line stumbled — pulling it back (${reconnectAttempts}/${MAX_RECONNECT})…`);
          try {
            await new Promise((r) => window.setTimeout(r, 1000 * reconnectAttempts));
            if (!superseded() && !intentionalEndRef.current && !roomRef.current) {
              const fresh = new Room({ adaptiveStream: true, dynacast: true });
              connectingRoomRef.current = fresh;
              void fresh.startAudio().catch(() => {});
              bindRoomMediaHandlers(fresh);
              bindDisconnectHandler(fresh);
              await fresh.connect(body.server_url, body.token);
              if (intentionalEndRef.current || superseded()) {
                await fresh.disconnect();
                if (connectingRoomRef.current === fresh) connectingRoomRef.current = null;
                return;
              }
              if (!mutedIntentRef.current) await enableMicrophone(fresh);
              if (intentionalEndRef.current || superseded()) {
                await fresh.disconnect();
                if (connectingRoomRef.current === fresh) connectingRoomRef.current = null;
                return;
              }
              if (fresh.state !== ConnectionState.Connected) {
                throw new Error("The replacement room disconnected during reconnect.");
              }
              roomRef.current = fresh;
              connectingRoomRef.current = null;
              connectedAtRef.current = Date.now();
              lastActivityRef.current = Date.now();
              setStatus("connected");
              setMuted(mutedIntentRef.current);
              setMicPending(false);
              setMessage(mutedIntentRef.current ? "Back. Your microphone is muted." : "Back. Where were we?");
              return;
            }
          } catch {
            /* fall through to the honest closed path */
          } finally {
            reconnecting = false;
            if (!superseded() && connectingRoomRef.current && connectingRoomRef.current !== roomRef.current) {
              const pendingRoom = connectingRoomRef.current;
              connectingRoomRef.current = null;
              stopMicrophone(pendingRoom);
              void pendingRoom.disconnect().catch(() => {});
            }
          }
        }
        settleClosed(duration);
      });

      bindRoomMediaHandlers(room);
      bindDisconnectHandler(room);
      connectingRoomRef.current = room;
      await room.connect(body.server_url, body.token);
      if (intentionalEndRef.current || superseded() || startupDisconnected) {
        throw new Error("The line was closed while it was opening.");
      }
      await enableMicrophone(room);
      if (intentionalEndRef.current || superseded() || startupDisconnected) {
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
      stopMicrophone(room);
      if (connectingRoomRef.current === room) connectingRoomRef.current = null;
      if (!superseded()) intentionalEndRef.current = true;
      /* roomRef is only assigned once the mic publishes; the
         locally allocated room is cleaned up either way, and a
         cleanup failure never masks the original error. */
      try {
        await room.disconnect();
      } catch {
        /* keep the original error */
      }
      if (superseded()) return;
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

        {status === "connected" && (
          <button
            type="button"
            className={`voice-mute ${muted ? "is-muted" : ""}`}
            onClick={toggleMute}
            disabled={micPending}
            aria-label={muted ? "Unmute the microphone" : "Mute the microphone"}
            aria-pressed={muted}
          >
            {muted ? <MicOff size={16} aria-hidden="true" /> : <Mic size={16} aria-hidden="true" />}
            {micPending ? "Updating…" : muted ? "Muted" : "Mute"}
          </button>
        )}
      </div>

      {audioBlocked && (
        <p className="voice-note">Your browser is holding the sound back — tap once anywhere, then start again.</p>
      )}
      <p className="voice-note">Speak in English, Telugu or both. Use the microphone button to mute or unmute.</p>
    </div>
  );
}
