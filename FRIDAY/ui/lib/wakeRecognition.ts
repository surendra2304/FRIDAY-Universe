export type WakeBlockReason = "unsupported" | "mic-denied" | "no-mic" | "unavailable";
export function wakeBlockMessage(reason: WakeBlockReason): string {
  switch (reason) {
    case "mic-denied": return "Wake word paused: allow microphone access in the browser's site permissions, then enable it again.";
    case "no-mic": return "Wake word paused: no microphone is available. Connect or select one, then enable it again.";
    case "unsupported": return "Wake word is not supported in this browser. Use Start voice call instead.";
    default: return "Wake-word recognition stopped. Enable it again to retry, or start a voice call manually.";
  }
}
interface RecognitionLike {
  continuous: boolean; interimResults: boolean; lang: string;
  onstart: (() => void) | null;
  onresult: ((event: { resultIndex: number; results: ArrayLike<{ 0: { transcript: string }; isFinal: boolean }> }) => void) | null;
  onerror: ((event: { error: string }) => void) | null;
  onend: (() => void) | null;
  start(): void; stop(): void; abort(): void;
}
export type RecognitionCtor = new () => RecognitionLike;

export function listenForWake(
  rec: RecognitionLike,
  isWake: (text: string) => boolean,
  callbacks: { wake: () => void; blocked: (reason: WakeBlockReason) => void; ready: () => void },
  schedule = (fn: () => void, ms: number) => setTimeout(fn, ms),
  cancel = (id: ReturnType<typeof setTimeout>) => clearTimeout(id),
  now = () => Date.now(),
) {
  let stopped = false;
  let retries = 0;
  let startedAt: number | null = null;
  let pending: ReturnType<typeof setTimeout> | null = null;
  function stop() {
    if (stopped) return;
    stopped = true;
    if (pending !== null) cancel(pending);
    pending = null;
    rec.onstart = rec.onresult = rec.onerror = rec.onend = null;
    try { rec.abort(); } catch { /* already stopped */ }
  }
  function blocked(reason: WakeBlockReason) { stop(); callbacks.blocked(reason); }
  function start() {
    if (stopped) return;
    try { rec.start(); } catch (error) {
      const name = typeof error === "object" && error !== null && "name" in error ? String(error.name) : "";
      blocked(name === "NotAllowedError" || name === "SecurityError" ? "mic-denied" : name === "NotFoundError" ? "no-mic" : "unavailable");
    }
  }
  rec.continuous = true;
  rec.interimResults = true;
  rec.lang = "en-IN";
  rec.onstart = () => { if (!stopped) { startedAt = now(); callbacks.ready(); } };
  rec.onresult = (event) => {
    if (stopped) return;
    retries = 0;
    for (let i = event.resultIndex; i < event.results.length; i++) {
      if (isWake(event.results[i]?.[0]?.transcript ?? "")) {
        stop();
        callbacks.wake();
        return;
      }
    }
  };
  rec.onerror = ({ error }) => {
    if (stopped) return;
    if (error === "not-allowed" || error === "service-not-allowed") blocked("mic-denied");
    else if (error === "audio-capture") blocked("no-mic");
    else if (error !== "no-speech" && error !== "network" && error !== "aborted") blocked("unavailable");
  };
  rec.onend = () => {
    if (stopped || pending !== null) return;
    if (startedAt !== null && now() - startedAt >= 10_000) retries = 0;
    startedAt = null;
    if (++retries > 3) { blocked("unavailable"); return; }
    pending = schedule(() => { pending = null; start(); }, 1000 * retries);
  };
  start();
  return stop;
}
