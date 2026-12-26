import type { ChatReply } from "./wire.ts";

/** Owns one local wait, not the server's execution. A stopped or superseded
 * promise is never allowed to append a reply or clear a newer draft. */
export type AttemptResult =
  | { kind: "reply"; text: string; reply: ChatReply }
  | { kind: "error"; text: string; error: unknown }
  | { kind: "stopped"; text: string };

type Send = (text: string, signal: AbortSignal) => Promise<ChatReply>;
type Attempt = { text: string; controller: AbortController; settle: (result: AttemptResult) => void };

export function createChatAttemptController(send: Send) {
  let active: Attempt | null = null;
  function start(text: string, onStart: () => void, settle: (result: AttemptResult) => void): boolean {
    if (active || !text.trim()) return false;
    const attempt: Attempt = { text, controller: new AbortController(), settle };
    active = attempt;
    onStart();
    const finish = (result: AttemptResult) => {
      if (active !== attempt) return;
      active = null;
      settle(result);
    };
    // Do not dispatch if Stop waiting was clicked before this microtask ran.
    void Promise.resolve().then(() => {
      if (active !== attempt || attempt.controller.signal.aborted) return;
      return send(text, attempt.controller.signal).then(
        reply => finish({ kind: "reply", text, reply }),
        error => finish({ kind: "error", text, error }),
      );
    }).catch(error => finish({ kind: "error", text, error }));
    return true;
  }
  function stop(notify = true) {
    if (!active) return;
    const attempt = active;
    active = null;
    attempt.controller.abort();
    if (notify) attempt.settle({ kind: "stopped", text: attempt.text });
  }
  return { start, stop, busy: () => active !== null };
}
