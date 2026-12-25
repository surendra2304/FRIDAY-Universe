"use client";

import { ArrowUp, Square } from "lucide-react";
import { useCallback, useEffect, useRef, useState, type RefObject } from "react";
import ShinyText from "../reactbits/ShinyText";
import { ControlGate } from "../ControlGate";
import { CHAT_CEILING_MS, clockTime, fetchHistory, sendChat } from "@/lib/wire";
import { createChatAttemptController, type AttemptResult } from "@/lib/chatAttempt";
import { hasStoredControlKey, isControlAuthError, startControlSessionRefresh } from "@/lib/controlSession";
import type { LiveTurn } from "../VoiceCall";

/* ================================================================
   The stream — the written half of the conversation, living
   under the halo on the same stage as the voice line.

   On load it picks the thread back up from the durable history
   (newest twenty exchanges, oldest first, forty bubbles at
   most), so a reload is a pause, never an amnesia. Sending rides
   the five-minute chat ceiling that the backend contract sets;
   a send that outlives it says so honestly instead of hanging.
   ================================================================ */

const RESTORE_LIMIT = 20;
const MAX_BUBBLES = 40;

interface Bubble {
  id: string;
  role: "owner" | "friday";
  text: string;
  at: number;
  error?: boolean;
}

let bubbleSeq = 0;
function nextId(): string {
  bubbleSeq += 1;
  return `b-${Date.now()}-${bubbleSeq}`;
}

export function Conversation({
  onBusyChange,
  composerRef,
  liveTurns,
}: {
  onBusyChange?: (busy: boolean) => void;
  composerRef?: RefObject<HTMLTextAreaElement | null>;
  /* TASK-P18-05: live voice turns streamed from the room; partials
     render dimmed until their final settles the same id. */
  liveTurns?: LiveTurn[];
}) {
  const [bubbles, setBubbles] = useState<Bubble[]>([]);
  const [restored, setRestored] = useState(false);
  const [historyAccess, setHistoryAccess] = useState<"locked" | "rejected" | "unavailable" | "ready">("ready");
  const [restoreAttempt, setRestoreAttempt] = useState(0);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);
  const [waitSeconds, setWaitSeconds] = useState(0);
  const startedAt = useRef(0);
  const sentSinceMount = useRef(false);
  const [attempts] = useState(() => createChatAttemptController(sendChat));
  /* TASK-FRD-038: the paste-once key gate, raised when a chat call
     answers 401 — "required" when this browser holds no key,
     "rejected" when the stored key was refused. */
  const [gateReason, setGateReason] = useState<"required" | "rejected" | null>(null);
  const streamRef = useRef<HTMLDivElement | null>(null);
  const localComposerRef = useRef<HTMLTextAreaElement | null>(null);
  const textareaRef = composerRef ?? localComposerRef;

  /* Keep a stored session warm across the visit, so the first send
     after the 20-minute TTL does not pay a mint round-trip. */
  useEffect(() => {
    if (hasStoredControlKey()) void startControlSessionRefresh();
  }, []);

  /* Restore private durable history only after explicit owner authentication. */
  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const entries = await fetchHistory(RESTORE_LIMIT);
        if (cancelled) return;
        setHistoryAccess("ready");
        if (entries.length === 0) return;
        const restoredBubbles: Bubble[] = [];
        for (const entry of [...entries].reverse()) {
          const at = new Date(entry.timestamp).getTime() || Date.now();
          if (entry.user_input) restoredBubbles.push({ id: nextId(), role: "owner", text: entry.user_input, at });
          if (entry.friday_reply) restoredBubbles.push({ id: nextId(), role: "friday", text: entry.friday_reply, at });
        }
        // A late restore must never replace an in-flight or freshly completed local exchange.
        if (!cancelled && !sentSinceMount.current && restoredBubbles.length > 0) {
          setBubbles(restoredBubbles.slice(-MAX_BUBBLES));
          setRestored(true);
        }
      } catch (error) {
        if (cancelled) return;
        if (isControlAuthError(error)) {
          setHistoryAccess(error.code === "control-key-rejected" ? "rejected" : "locked");
        } else {
          setHistoryAccess("unavailable");
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [restoreAttempt]);

  /* Unmount only cancels the local wait, never claims to cancel server work. */
  useEffect(() => () => attempts.stop(false), [attempts]);

  useEffect(() => {
    if (!busy) return;
    const update = () => setWaitSeconds(Math.floor((Date.now() - startedAt.current) / 1000));
    update();
    const timer = window.setInterval(update, 1000);
    return () => window.clearInterval(timer);
  }, [busy]);

  /* Keep the newest words in view. */
  useEffect(() => {
    const el = streamRef.current;
    if (el) el.scrollTo({ top: el.scrollHeight, behavior: "smooth" });
  }, [bubbles, busy, liveTurns]);

  /* TASK-P18-04: the composer textarea grows with the draft, up to
     the 120px cap both themes set in CSS, then scrolls inside
     itself. Resetting to auto first lets it shrink again after a
     send clears the draft. */
  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 120)}px`;
  }, [draft, textareaRef]);

  const appendError = useCallback((text: string) => {
    setBubbles(current => [...current, { id: nextId(), role: "friday" as const, text, at: Date.now(), error: true }].slice(-MAX_BUBBLES));
  }, []);

  const settle = useCallback((result: AttemptResult) => {
    setBusy(false);
    setWaitSeconds(0);
    onBusyChange?.(false);
    if (result.kind === "stopped") {
      appendError("Stopped waiting here. FRIDAY may still be executing that request; its outcome is unknown. Check the task status or conversation history before sending it again.");
      return;
    }
    if (result.kind === "reply") {
      const answer = typeof result.reply?.reply === "string" && result.reply.reply.trim() ? result.reply.reply : null;
      if (!answer) {
        appendError("FRIDAY returned no usable reply. The request outcome is unconfirmed; check its status before retrying.");
        return;
      }
      setBubbles(current => [...current, { id: nextId(), role: "friday" as const, text: answer, at: Date.now() }].slice(-MAX_BUBBLES));
      return;
    }
    if (isControlAuthError(result.error)) {
      // Authentication failure is explicit; restore the rejected text only
      // if the user hasn’t already typed a newer draft.
      setDraft(current => current.trim() ? current : result.text);
      if (result.error.code === "control-history-read-required") {
        appendError("Open Unlock history to read saved messages. Chat does not automatically use full owner authority.");
        return;
      }
      if (result.error.code === "control-unavailable") {
        appendError("The owner session is unavailable. Your rejected message remains in the composer if it was empty. Reconnect before sending it.");
        return;
      }
      const rejected = result.error.code === "control-key-rejected";
      setGateReason(rejected ? "rejected" : "required");
      appendError(rejected
        ? "The owner key was rejected. Connect the current key, then send the message when ready."
        : "An owner key is required. Connect it below, then send the message when ready.");
      return;
    }
    const timedOut = result.error instanceof DOMException && result.error.name === "AbortError";
    appendError(timedOut
      ? `No confirmed reply within ${Math.round(CHAT_CEILING_MS / 1000)} seconds. FRIDAY may still be working; check the task or history before retrying.`
      : "The connection ended before a confirmed reply. FRIDAY may have received the request; its outcome is unknown. Check its status before retrying.");
  }, [appendError, onBusyChange]);

  const send = useCallback(() => {
    const text = draft.trim();
    attempts.start(text, () => {
      sentSinceMount.current = true;
      startedAt.current = Date.now();
      setDraft(current => current.trim() === text ? "" : current);
      setWaitSeconds(0);
      setBusy(true);
      onBusyChange?.(true);
      setBubbles(current => [...current, { id: nextId(), role: "owner" as const, text, at: Date.now() }].slice(-MAX_BUBBLES));
    }, settle);
  }, [draft, attempts, onBusyChange, settle]);

  return (
    <section className="stream-wrap" aria-label="Conversation">
      <div className="stream" ref={streamRef}>
        {bubbles.length === 0 && !busy && !(liveTurns && liveTurns.length > 0) && (
          <p className="stream-empty">
            Nothing here yet. Start the line and speak, or write the first thing below — either way, it lands in
            the same conversation.
          </p>
        )}
        {restored && bubbles.length > 0 && <div className="stream-divider">Picked up from before</div>}
        {bubbles.map((bubble) => (
          <article key={bubble.id} className={`bubble ${bubble.role}${bubble.error ? " is-error" : ""}`}>
            <p className="bubble-text">{bubble.text}</p>
            <time className="bubble-time" dateTime={new Date(bubble.at).toISOString()}>
              {clockTime(bubble.at)}
            </time>
          </article>
        ))}
        {(liveTurns ?? []).map((turn) => (
          <article key={turn.id} className={`bubble ${turn.role}${turn.final ? "" : " is-partial"}`}>
            <p className="live-speaker-label">{turn.speakerLabel}</p>
            <p className="bubble-text">{turn.text}</p>
          </article>
        ))}
        {busy && (
          <p className="stream-working" aria-live="polite">
            <ShinyText text={waitSeconds >= 30 ? "Still waiting for a confirmed reply…" : "FRIDAY is on it…"} speed={2.4} />
            <span className="stream-wait-time"> {waitSeconds}s</span>
          </p>
        )}
      </div>

      {historyAccess !== "ready" && !gateReason && (
        <div className="stream-divider" role="status">
          {historyAccess === "unavailable" ? "Saved history is unavailable." : "Saved history is private."}{" "}
          <button type="button" className="control-gate-button"
            onClick={() => historyAccess === "unavailable" ? setRestoreAttempt((x) => x + 1) : setGateReason(historyAccess === "rejected" ? "rejected" : "required")}>
            {historyAccess === "unavailable" ? "Retry history" : "Unlock history"}
          </button>
        </div>
      )}
      {gateReason && <ControlGate reason={gateReason} onConnected={() => { setGateReason(null); setRestoreAttempt((x) => x + 1); }} />}

      <form
        className="composer"
        onSubmit={(e) => {
          e.preventDefault();
          void send();
        }}
      >
        <textarea
          ref={textareaRef}
          className="composer-input"
          rows={1}
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
              e.preventDefault();
              void send();
            }
          }}
          placeholder="Write it instead…"
          aria-label="Write a message to FRIDAY"
        />
        {busy ? (
          <button key="stop-waiting" type="button" className="composer-stop" onClick={(event) => { event.preventDefault(); attempts.stop(); }} aria-label="Stop waiting for reply" title="Stop waiting here (server work may continue)">
            <Square size={14} aria-hidden="true" /> Stop waiting
          </button>
        ) : (
          <button key="send-message" type="submit" className="composer-send" disabled={draft.trim().length === 0} aria-label="Send message">
            <ArrowUp size={18} aria-hidden="true" />
          </button>
        )}
      </form>
    </section>
  );
}
