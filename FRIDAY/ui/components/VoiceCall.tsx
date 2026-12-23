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
  const [transportReconnecting, setTransportReconnecting] = useState(false);
  const [micSpeaking, setMicSpeaking] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const [audioBlocked, setAudioBlocked] = useState(false);
  const [muted, setMuted] = useState(false);
  const [worker, setWorker] = useState<WorkerStatus | null>(null);
  const roomRef = useRef<Room | null>(null);
  const connectingRoomRef = useRef<Room | null>(null);
  const callEpochRef = useRef(0);
  const mutedIntentRef = useRef(false);
  const muteRequestRef = useRef<Room | null>(null);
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

  const phase: VoicePhase =
    status === "connected" && transportReconnecting
      ? "opening"
      : status === "connected"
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
      callEpochRef.current += 1;
      connectedAtRef.current = 0;
      mutedIntentRef.current = false;
      muteRequestRef.current = null;
      const activeRoom = roomRef.current;
      const connectingRoom = connectingRoomRef.current;
      roomRef.current = null;
      connectingRoomRef.current = null;
      activeRoom?.disconnect();
      if (connectingRoom !== activeRoom) connectingRoom?.disconnect();
      clearAudioElements();
      setTransportReconnecting(false);
      setPeerSpeaking(false);
      setMicSpeaking(false);
      setAudioBlocked(false);
      setMuted(false);
      setSeconds(0);
      setStatus("idle");
      setMessage(note);
    },
    [clearAudioElements],
  );

  const toggleMute = useCallback(async () => {
    const room = roomRef.current;
    if (!room || status !== "connected" || muteRequestRef.current === room) return;
    const epoch = callEpochRef.current;
    const next = !mutedIntentRef.current;
    mutedIntentRef.current = next;
    muteRequestRef.current = room;
    // Intent is persisted independently of React rendering; replacement
    // rooms must never publish a microphone after the owner requested mute.
    setMuted(next);
    try {
      await room.localParticipant.setMicrophoneEnabled(!next, {
        noiseSuppression: true, echoCancellation: true, autoGainControl: true,
      });
    } catch {
      if (callEpochRef.current !== epoch || roomRef.current !== room) return;
      if (next) {
        endCall("Microphone mute failed, so I closed the line.");
      } else {
        mutedIntentRef.current = true;
        setMuted(true);
        setMessage("Microphone could not be unmuted. It remains muted.");
      }
    } finally {
      if (muteRequestRef.current === room) muteRequestRef.current = null;
    }
  }, [status, endCall]);

  // LiveKit needs a genuine click/tap to unlock remote playback. Recover
  // the current call instead of reopening the room or republishing the mic.
  const retryAudio = useCallback(async () => {
    const room = roomRef.current;
    if (!room || status !== "connected") return;
    const epoch = callEpochRef.current;
    const ownsPlayback = () => callEpochRef.current === epoch &&
      !intentionalEndRef.current && roomRef.current === room;
    try {
      await room.startAudio();
      if (ownsPlayback()) setAudioBlocked(!room.canPlaybackAudio);
    } catch {
      if (ownsPlayback()) setAudioBlocked(true);
    }
  }, [status]);

  /* Keep one elapsed clock and hard cap across replacement-room reconnects. */
  useEffect(() => {
    if (status !== "connected" && status !== "connecting") return;
    const epoch = callEpochRef.current;
    const timer = window.setInterval(() => {
      if (callEpochRef.current !== epoch || !connectedAtRef.current) return;
      const now = Date.now();
      const elapsed = now - connectedAtRef.current;
      setSeconds(Math.floor(elapsed / 1000));
      if (elapsed >= HARD_CAP_MS) {
        endCall("Thirty minutes on one line is the cap. Start again whenever you like.");
      } else if (status === "connected" && now - lastActivityRef.current > IDLE_TIMEOUT_MS) {
        endCall("Three quiet minutes, so I closed the line — your voice minutes are worth more than an open room.");
      }
    }, 1000);
    return () => window.clearInterval(timer);
  }, [status, endCall]);

  /* Teardown on unmount. */
  useEffect(() => {
    return () => {
      intentionalEndRef.current = true;
      callEpochRef.current += 1;
      connectedAtRef.current = 0;
      mutedIntentRef.current = false;
      muteRequestRef.current = null;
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
       attenuates what reaches it. The mute toggle needs no options
       — it toggles the track these settings created. This const
       lives inside startCall on purpose: the startup-regression
       harness executes this function standalone from source, so
       anything it references must be defined in here. */
    const MIC_CAPTURE_OPTIONS = {
      noiseSuppression: true,
      echoCancellation: true,
      autoGainControl: true,
    };
    if (status === "connecting" || status === "connected" || roomRef.current || connectingRoomRef.current) return;
    const epoch = ++callEpochRef.current;
    const sameCall = () => callEpochRef.current === epoch;
    const ownsCall = () => sameCall() && !intentionalEndRef.current;
    connectedAtRef.current = 0;
    mutedIntentRef.current = false;
    muteRequestRef.current = null;
    setMuted(false);
    setStatus("connecting");
    setMessage("Reaching FRIDAY…");
    setTransportReconnecting(false);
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
    connectingRoomRef.current = room;
    let accessingMic = false;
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
      if (!ownsCall()) throw new Error("The line was closed while it was opening.");

      let lastRtt: number | null = null;
      let lastLoss: number | null = null;
      const bindRoomMediaHandlers = (targetRoom: Room) => {
        const currentMediaRoom = () => ownsCall() &&
          (roomRef.current === targetRoom || connectingRoomRef.current === targetRoom);
        const attachAudio = (track: Track) => {
          if (!currentMediaRoom() || track.kind !== Track.Kind.Audio || track.attachedElements.length > 0) return;
          const element = track.attach() as HTMLAudioElement;
          element.setAttribute("data-livekit", "true");
          element.autoplay = true;
          element.setAttribute("playsinline", "true");
          element.volume = 1.0;
          document.body.appendChild(element);
          element.play().catch(() => {
            if (!currentMediaRoom() || !element.paused) return;
            setAudioBlocked(true);
          });
        };

        targetRoom.on(RoomEvent.Reconnecting, () => {
          if (!currentMediaRoom() || roomRef.current !== targetRoom) return;
          setTransportReconnecting(true);
          setPeerSpeaking(false);
          setMicSpeaking(false);
          setMessage("Voice connection interrupted. Reconnecting; previous request outcome may be unknown.");
        });
        targetRoom.on(RoomEvent.Reconnected, () => {
          if (!currentMediaRoom() || roomRef.current !== targetRoom ||
              targetRoom.state !== ConnectionState.Connected) return;
          setTransportReconnecting(false);
          setPeerSpeaking(false);
          setMicSpeaking(false);
          setAudioBlocked(!targetRoom.canPlaybackAudio);
          setMessage("Voice connection restored. Check task history before repeating a request.");
        });
        targetRoom.on(RoomEvent.AudioPlaybackStatusChanged, () => {
          if (currentMediaRoom()) setAudioBlocked(!targetRoom.canPlaybackAudio);
        });
        targetRoom.on(RoomEvent.TrackSubscribed, (track) => {
          if (track.kind === Track.Kind.Audio) attachAudio(track);
        });
        targetRoom.on(RoomEvent.TranscriptionReceived, (segments, participant) => {
          if (!currentMediaRoom()) return;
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
          if (!currentMediaRoom() || topic !== USER_TRANSCRIPT_TOPIC) return;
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
          track.detach().forEach((el) => el.remove());
        });
        targetRoom.on(RoomEvent.ActiveSpeakersChanged, (speakers) => {
          if (!currentMediaRoom() || targetRoom.state !== ConnectionState.Connected) return;
          lastActivityRef.current = Date.now();
          const peer = speakers.some((s) => s.identity && !s.identity.startsWith("owner-"));
          const self = speakers.some((s) => s.identity?.startsWith("owner-"));
          if (peer || self) lastVoiceRef.current = Date.now();
          setPeerSpeaking(peer);
          setMicSpeaking(self);
          if (peer) {
            setMessage((current) => (current.startsWith("Audio connected") ? "We're talking." : current));
          }
        });
        targetRoom.on(RoomEvent.ConnectionQualityChanged, (_quality: unknown, participant: unknown) => {
          if (!currentMediaRoom()) return;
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
      let diagnosticsReported = false;
      let sessionIdentifier = "";
      let sessionStartedAt = 0;
      const MAX_RECONNECT = 2;

      const postDiagnostics = async (finalStatus: string, durationSec: number) => {
        if (diagnosticsReported || !sessionIdentifier || !sessionStartedAt) return;
        diagnosticsReported = true;
        try {
          await fetch(`${apiBase()}/api/voice/diagnostics/report`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              session_id: sessionIdentifier,
              started_at: new Date(sessionStartedAt).toISOString(),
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

      const settleClosed = (duration: number, dropped = false) => {
        void postDiagnostics(duration > 0 ? (lastRtt != null && lastRtt < 250 ? "good" : "degraded") : "no-session-yet", duration);
        // Diagnostics may be slow; never let an older call clear a newer room.
        if (!sameCall()) return;
        roomRef.current = null;
        connectedAtRef.current = 0;
        clearAudioElements();
        setTransportReconnecting(false);
        setPeerSpeaking(false);
        setMicSpeaking(false);
        setSeconds(0);
        setStatus("idle");
        setMessage(dropped ? "Voice line disconnected. Previous request outcome may be unknown; check task history before repeating." : "Line closed. The room is yours again.");
      };

      const closeAtHardCap = () => {
        if (!ownsCall() || !connectedAtRef.current ||
            Date.now() - connectedAtRef.current < HARD_CAP_MS) return false;
        void postDiagnostics("degraded", (Date.now() - sessionStartedAt) / 1000);
        endCall("Thirty minutes on one line is the cap. Start again whenever you like.");
        return true;
      };

      const bindDisconnectHandler = (targetRoom: Room) => targetRoom.on(RoomEvent.Disconnected, async () => {
        /* A failed opening owns its own cleanup and its error —
           it was never a live session, so no reconnect, no overwrite. */
        if (startupFailed) return;
        if (!sameCall()) {
          if (startupComplete) settleClosed((Date.now() - sessionStartedAt) / 1000);
          return;
        }
        if (!startupComplete) {
          startupDisconnected = true;
          return;
        }
        const duration = (Date.now() - sessionStartedAt) / 1000;
        if (reconnecting) return;
        // An old disconnected room must not trigger another replacement.
        if (roomRef.current !== targetRoom && !intentionalEndRef.current) return;
        if (roomRef.current === targetRoom) roomRef.current = null;
        /* Intentional end: report the session and settle. A line
           the owner closed stays closed. */
        if (intentionalEndRef.current) {
          settleClosed(duration);
          return;
        }
        if (closeAtHardCap()) return;
        clearAudioElements();
        setTransportReconnecting(false);
        setPeerSpeaking(false);
        setMicSpeaking(false);
        if (reconnectAttempts < MAX_RECONNECT && Date.now() - lastActivityRef.current < IDLE_TIMEOUT_MS) {
          reconnecting = true;
          reconnectAttempts += 1;
          setStatus("connecting");
          setMessage(`The line stumbled — pulling it back (${reconnectAttempts}/${MAX_RECONNECT})…`);
          let replacementRoom: Room | null = null;
          try {
            await new Promise((r) => window.setTimeout(r, 1000 * reconnectAttempts));
            if (closeAtHardCap()) return;
            if (ownsCall() && !roomRef.current) {
              const fresh = new Room({ adaptiveStream: true, dynacast: true });
              replacementRoom = fresh;
              connectingRoomRef.current = fresh;
              setAudioBlocked(false);
              void fresh.startAudio().catch(() => {});
              bindRoomMediaHandlers(fresh);
              bindDisconnectHandler(fresh);
              await fresh.connect(body.server_url, body.token);
              if (closeAtHardCap()) return;
              if (!ownsCall()) {
                await fresh.disconnect();
                if (connectingRoomRef.current === fresh) connectingRoomRef.current = null;
                return;
              }
              // A muted owner granted no permission to re-publish on a
              // replacement room; keep it muted until explicitly unmuted.
              if (!mutedIntentRef.current) {
                await fresh.localParticipant.setMicrophoneEnabled(true, MIC_CAPTURE_OPTIONS);
              }
              if (closeAtHardCap()) return;
              if (!ownsCall()) {
                await fresh.disconnect();
                if (connectingRoomRef.current === fresh) connectingRoomRef.current = null;
                return;
              }
              if (fresh.state !== ConnectionState.Connected) {
                throw new Error("The replacement room disconnected during reconnect.");
              }
              roomRef.current = fresh;
              connectingRoomRef.current = null;
              lastActivityRef.current = Date.now();
              if (!fresh.canPlaybackAudio) setAudioBlocked(true);
              setStatus("connected");
              setMessage(mutedIntentRef.current
                ? "Audio reconnected; microphone remains muted. Prior request outcome may be unknown."
                : "Audio reconnected. FRIDAY may still be joining; check task history before repeating a request.");
              return;
            }
          } catch {
            /* fall through to the honest closed path */
          } finally {
            reconnecting = false;
            if (replacementRoom && connectingRoomRef.current === replacementRoom && replacementRoom !== roomRef.current) {
              connectingRoomRef.current = null;
              void replacementRoom.disconnect();
            }
          }
        }
        settleClosed(duration, !intentionalEndRef.current);
      });

      bindRoomMediaHandlers(room);
      bindDisconnectHandler(room);
      connectingRoomRef.current = room;
      await room.connect(body.server_url, body.token);
      if (!ownsCall() || startupDisconnected) {
        throw new Error("The line was closed while it was opening.");
      }
      accessingMic = true;
      await room.localParticipant.setMicrophoneEnabled(true, MIC_CAPTURE_OPTIONS);
      accessingMic = false;
      if (!ownsCall() || startupDisconnected || room.state !== ConnectionState.Connected) {
        throw new Error("The line dropped while it was opening. Try again.");
      }

      startupComplete = true;
      roomRef.current = room;
      connectingRoomRef.current = null;
      connectedAtRef.current = Date.now();
      lastActivityRef.current = Date.now();
      sessionIdRef.current = `voice-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
      sessionStartRef.current = Date.now();
      sessionIdentifier = sessionIdRef.current;
      sessionStartedAt = sessionStartRef.current;
      setSeconds(0);
      if (!room.canPlaybackAudio) setAudioBlocked(true);
      setStatus("connected");
      setMessage("Audio connected. FRIDAY may still be joining; speak when ready.");
    } catch (error) {
      const reason = error instanceof Error ? error.message : "The voice line couldn't open.";
      const wasIntentionalEnd = intentionalEndRef.current;
      startupFailed = true;
      if (connectingRoomRef.current === room) connectingRoomRef.current = null;
      if (sameCall()) intentionalEndRef.current = true;
      /* roomRef is only assigned once the mic publishes; the
         locally allocated room is cleaned up either way, and a
         cleanup failure never masks the original error. */
      try {
        await room.disconnect();
      } catch {
        /* keep the original error */
      }
      if (!sameCall()) return;
      if (roomRef.current === room) roomRef.current = null;
      clearAudioElements();
      if (wasIntentionalEnd) {
        setStatus("idle");
        setMessage("Line closed. The room is yours again.");
        return;
      }
      setStatus("error");
      const errorName = typeof error === "object" && error !== null && "name" in error ? String(error.name) : "";
      const lowerReason = reason.toLowerCase();
      if (accessingMic && (errorName === "NotFoundError" || errorName === "DevicesNotFoundError" || lowerReason.includes("no device") || lowerReason.includes("device not found"))) {
        setMessage("No microphone detected. Connect or select one, then start again.");
      } else if (accessingMic && (errorName === "NotReadableError" || errorName === "TrackStartError")) {
        setMessage("Microphone unavailable. Close other apps using it or select another device, then start again.");
      } else if (errorName === "NotAllowedError" || errorName === "PermissionDeniedError" || lowerReason.includes("permission") || lowerReason.includes("denied")) {
        setMessage("Mic permission denied — open the browser's site permissions, allow microphone access, then start again.");
      } else {
        setMessage(reason);
      }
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
              setMuted(false);
              void startCall();
            }
          }}
          disabled={status === "connecting" || (workerFailed && status === "idle")}
          aria-label={status === "connected" ? "End the voice call" : status === "connecting" ? "Voice call is connecting" : "Start a voice call with FRIDAY"}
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
            aria-label={muted ? "Unmute the microphone" : "Mute the microphone"}
            aria-pressed={muted}
          >
            {muted ? <MicOff size={16} aria-hidden="true" /> : <Mic size={16} aria-hidden="true" />}
            {muted ? "Muted" : "Mute"}
          </button>
        )}
      </div>

      {audioBlocked && status === "connected" && !transportReconnecting && (
        <div className="voice-note" role="status">
          Your browser is blocking FRIDAY's sound.{" "}
          <button type="button" className="voice-mute" onClick={retryAudio}>
            Enable sound
          </button>
        </div>
      )}
      <p className="voice-note">{transportReconnecting ? "Connection interrupted. The microphone may still be active locally; mute or end the call to stop it." : "Your microphone stays active until you mute it or end the call."}</p>
    </div>
  );
}
