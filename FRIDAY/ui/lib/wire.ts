/* ================================================================
   wire.ts — the Halo console's line to the FRIDAY backend.

   Written fresh for TASK-WEB-002. This module is plumbing, not
   design: every shape below is dictated by the JSON that
   FRIDAY/src/friday/api/server.py actually returns, and every
   path is an endpoint that already exists in production.

     POST /api/chat                          { message } -> reply
     GET  /api/v1/conversation/history       durable thread restore
     GET  /api/livekit/token                 voice room credentials
     GET  /api/voice/diagnostics             voice worker lifecycle status
     POST /api/voice/diagnostics/report      session quality report
     GET  /api/agents/status                 fleet reachability
     GET  /api/agents/live                   who is doing what now
     GET  /api/system_telemetry              host vitals
     GET  /api/autonomous/status             autonomy ledger
     GET  /api/tasks/timeline                delegation ledger
     GET  /api/memory/browser                the owner's memories (Memora)
     WS   /api/ws/activity                   live activity frames
   ================================================================ */

/* TASK-FRD-038 checkpoint 2: the D-023 credential flow. Chat (and the
   thread restore) present the fcs1 control session when this browser
   holds the owner key; without a key they go out unauthenticated, so
   loopback callers keep working keyless and a remote 401 surfaces as
   a ControlAuthError the UI answers with the key gate. */
import {
  ControlAuthError,
  controlAuthHeaders,
  controlSessionHeaders,
  ownerReadAuthHeaders,
  hasStoredControlKey,
  refreshControlSession,
  readStoredControlKey,
} from "./controlSession.ts";

export interface FleetAgent {
  id: string;
  name: string;
  role?: string;
  icon?: string;
  status: string;
  latency_ms?: number;
  endpoint?: string;
  details?: string;
  last_checked?: string;
}

export interface FleetSnapshot {
  status: string;
  scope?: string;
  timestamp?: string;
  agent_count: number;
  status_counts?: Record<string, number>;
  agents: FleetAgent[];
  note?: string;
}

export interface HostTelemetry {
  status: string;
  cpu_percent?: number;
  cpu_cores?: number;
  ram_percent?: number;
  ram_total_gb?: number;
  ram_used_gb?: number;
  ram_avail_gb?: number;
  os?: string;
  operator?: string;
  timestamp?: string;
}

export interface AutonomyAction {
  timestamp?: string;
  recorded_at?: string;
  action_type?: string;
  target?: string;
  directive?: string;
  result?: string;
  success?: boolean;
}

export interface AutonomySnapshot {
  autonomous_mode?: boolean;
  full_access_mode?: boolean;
  sensitive_actions_auto_approved?: boolean;
  active_agent?: string | null;
  active_directive?: string | null;
  history_count?: number;
  agent_activity?: Record<string, { directive?: string; result?: string; success?: boolean; recorded_at?: string; timestamp?: string }>;
  recent_actions?: AutonomyAction[];
}

export interface LiveAgent {
  id: string;
  reachability: string;
  latency_ms?: number;
  last_checked?: string;
  in_flight?: { task_id?: string; description?: string; status: string; since: string } | null;
  last_outcome?: { task_id?: string; description?: string; status: string; at: string } | null;
  total_records?: number;
}

export interface AgentsLiveSnapshot {
  status: string;
  scope: string;
  timestamp: string;
  ledger_total: number;
  private_details_visible?: boolean;
  agents: LiveAgent[];
  note?: string;
}

export interface TimelineEvent {
  task_id: string;
  description: string;
  owner_agent: string;
  status: string;
  chip: "queued" | "running" | "done" | "failed";
  created_at: string;
  updated_at: string;
  result?: string;
  error?: string;
  history_len?: number;
}

export interface TimelineSnapshot {
  status: string;
  scope: string;
  timestamp: string;
  total_records: number;
  returned: number;
  chip_counts?: Record<string, number>;
  events: TimelineEvent[];
  note?: string;
}

export interface ActivityFrame {
  type?: string;
  agent?: string;
  action?: string;
  target?: string;
  directive?: string;
  result?: string;
  status?: string;
  detail?: string;
  command?: string;
  agents_involved?: string;
  success?: boolean;
  timestamp?: string;
  /* Full ISO instant the action was recorded (TASK-FRD-030); the
     backend ships it on both live frame producers — the broadcast and
     the connect backlog — exactly as the status seed payload does. */
  recorded_at?: string;
}

export interface HistoryEntry {
  id?: string;
  user_input: string;
  friday_reply: string;
  timestamp: string;
  input_type?: string;
  status?: string;
  agents_involved?: string[];
}

export interface WorkerStatus {
  state?: string;
  provider?: string;
  detail?: string;
  updated_at?: string;
}

/** Render the voice worker states using the owner-facing surface contract. */
export function voiceWorkerStateLabel(state?: string): string {
  if (!state) return "";
  const labels: Record<string, string> = {
    registered: "standby",
    "job-received": "connecting",
    ready: "live",
    recovering: "recovering",
    degraded: "troubled",
    unavailable: "unavailable",
    closed: "ended",
  };
  return labels[state] ?? state;
}

/* GET /api/memory/browser — the owner's memory, visible: the most
   recent ACTIVE memories from the live Memora store, each with an
   importance tier and score, plus a tier breakdown. Read-only;
   an unreachable store answers status "unreachable" with an
   empty list — never a fabricated one. */
export interface MemoryEntry {
  id: string;
  text: string;
  tier: string; // "pinned" | "normal" | "trivial" | "other"
  score: number;
  category: string;
  created_at: string;
  active_goal: boolean;
}

export interface MemoryBrowserSnapshot {
  status: string; // "ok" | "unreachable"
  count?: number;
  memories: MemoryEntry[];
  summary?: { tiers?: Record<string, number>; active_goals?: number };
  error?: string;
}

export interface ChatReply {
  reply: string;
  mode?: string;
  [key: string]: unknown;
}

/* ------------------------------------------------------------ transport */

export function apiBase(): string {
  if (typeof window === "undefined") return "";
  const override = new URLSearchParams(window.location.search).get("api");
  if (override) return override.replace(/\/+$/, "");
  return window.location.origin;
}

async function throwForBadResponse(res: Response): Promise<never> {
  let detail = "";
  try {
    detail = (await res.text()).slice(0, 200);
  } catch {
    /* an unreadable body still leaves the status line */
  }
  throw new Error(`${res.status} ${res.statusText}${detail ? ` — ${detail}` : ""}`);
}

/** Bound asynchronous token mint/refresh and any transport that ignores a
 * cancellation signal. The underlying credential mint carries no chat body;
 * a stopped wait can never dispatch after that late mint resolves. */
function abortAware<T>(promise: Promise<T>, signal?: AbortSignal | null): Promise<T> {
  if (!signal) return promise;
  return new Promise((resolve, reject) => {
    const abort = () => {
      signal.removeEventListener("abort", abort);
      reject(new DOMException("Request cancelled", "AbortError"));
    };
    if (signal.aborted) { void promise.catch(() => {}); abort(); return; }
    signal.addEventListener("abort", abort, { once: true });
    promise.then(
      value => { signal.removeEventListener("abort", abort); resolve(value); },
      error => { signal.removeEventListener("abort", abort); reject(error); },
    );
  });
}

export async function requestJson<T>(path: string, init?: RequestInit, opts?: { auth?: boolean; ownerRead?: boolean }): Promise<T> {
  const baseHeaders: Record<string, string> = {
    "Content-Type": "application/json",
    ...((init?.headers as Record<string, string> | undefined) ?? {}),
  };
  const scopedOwnerChat = opts?.ownerRead === true && path === "/api/chat" && (typeof window === "undefined" || apiBase() === window.location.origin);
  const call = (headers: Record<string, string>) => {
    if (init?.signal?.aborted) throw new DOMException("Request cancelled", "AbortError");
    return abortAware(fetch(scopedOwnerChat ? path : `${apiBase()}${path}`, {
      cache: "no-store",
      ...init,
      ...(scopedOwnerChat ? { credentials: "same-origin", mode: "same-origin", redirect: "error" } as const : {}),
      headers,
    }), init?.signal);
  };
  if (!opts?.auth) {
    const res = await call(baseHeaders);
    if (!res.ok) await throwForBadResponse(res);
    return (await res.json()) as T;
  }
  /* Authenticated call (TASK-FRD-038): attach the fcs1 session when
     this browser holds the owner key; without a key the request goes
     out bare, exactly as before. */
  if (init?.signal?.aborted) throw new DOMException("Request cancelled", "AbortError");
  const first = await call({ ...baseHeaders, ...(await abortAware(scopedOwnerChat ? ownerReadAuthHeaders() : controlAuthHeaders(), init?.signal)) });
  if (first.ok) return (await first.json()) as T;
  if (first.status !== 401) await throwForBadResponse(first);
  if (!hasStoredControlKey()) {
    throw new ControlAuthError(
      "control-auth-required",
      "FRIDAY needs the owner key in this browser before it can answer — paste it once and the chat reconnects.",
    );
  }
  /* One refresh-and-retry: the cached token may predate a key rotation
     or a server restart. A second 401 means the stored key itself is
     refused, not a stale token. */
  if (init?.signal?.aborted) throw new DOMException("Request cancelled", "AbortError");
  const fresh = await abortAware(refreshControlSession(), init?.signal);
  const retry = await call({ ...baseHeaders, ...controlSessionHeaders(fresh, scopedOwnerChat) });
  if (retry.ok) return (await retry.json()) as T;
  if (retry.status === 401) {
    throw new ControlAuthError(
      "control-key-rejected",
      "The stored owner key was rejected — it may have rotated on the server. Paste the current key.",
    );
  }
  return throwForBadResponse(retry);
}

/* ---------------------------------------------------------------- calls */

/** The chat ceiling is a contract, not a preference: five minutes. */
export const CHAT_CEILING_MS = 300_000;

export async function sendChat(message: string, externalSignal?: AbortSignal): Promise<ChatReply> {
  const controller = new AbortController();
  const cancel = () => controller.abort();
  if (externalSignal?.aborted) cancel();
  externalSignal?.addEventListener("abort", cancel, { once: true });
  const timer = setTimeout(cancel, CHAT_CEILING_MS);
  try {
    // The backend enforces strict owner-key authorization when exact
    // retained history is requested. Route likely recall phrases using
    // the explicit key only on the fixed same-origin chat endpoint. This
    // is a convenience hint, never the authorization boundary.
    const key = readStoredControlKey();
    const recallCandidate = /\b(?:previous|preceding|last|first|earliest|most recent|second|third|older)\s+(?:user\s+)?(?:message|word|question|sentence|turn|phrase)\b|\bwhat\s+did\s+i\s+(?:say|ask|write|send)\s+(?:immediately\s+)?(?:before\s+this|last)\b/i.test(message);
    if (recallCandidate && typeof window !== "undefined" && apiBase() !== window.location.origin) {
      throw new ControlAuthError("control-auth-required", "Exact retained history requires the original same-origin FRIDAY chat.");
    }
    if (recallCandidate && key && typeof window !== "undefined") {
      const res = await abortAware(fetch("/api/chat", {
        method: "POST",
        body: JSON.stringify({ message }),
        signal: controller.signal,
        headers: { "Content-Type": "application/json", "X-FRIDAY-API-Key": key },
        cache: "no-store",
        credentials: "same-origin",
        mode: "same-origin",
        redirect: "error",
      }), controller.signal);
      if (res.status === 401 || res.status === 403) {
        throw new ControlAuthError("control-key-rejected", "The owner key is required for exact retained chat history.");
      }
      if (!res.ok) await throwForBadResponse(res);
      return (await res.json()) as ChatReply;
    }
    return await abortAware(requestJson<ChatReply>(
      "/api/chat",
      {
        method: "POST",
        body: JSON.stringify({ message }),
        signal: controller.signal,
      },
      { auth: true, ownerRead: true },
    ), controller.signal);
  } finally {
    clearTimeout(timer);
    externalSignal?.removeEventListener("abort", cancel);
  }
}

export async function fetchHistory(limit: number): Promise<HistoryEntry[]> {
  // Private history cannot accept keylessly minted legacy session tokens.
  // Never use apiBase() here: its ?api= override is user-controlled and must
  // not receive the browser's owner credential. Relative same-origin URL only;
  // redirects are not followed, and no response is cached.
  const key = readStoredControlKey();
  if (!key) {
    throw new ControlAuthError("control-auth-required", "The owner key is required to restore saved history.");
  }
  const res = await fetch(`/api/v1/conversation/history?limit=${encodeURIComponent(String(limit))}`, {
    headers: { "X-FRIDAY-API-Key": key },
    cache: "no-store",
    credentials: "same-origin",
    mode: "same-origin",
    redirect: "error",
  });
  if (res.status === 401 || res.status === 403) {
    throw new ControlAuthError("control-key-rejected", "The owner key was rejected for private history.");
  }
  if (!res.ok) await throwForBadResponse(res);
  const page = await res.json() as { entries?: HistoryEntry[] };
  return Array.isArray(page?.entries) ? page.entries : [];
}

export function fetchFleet(): Promise<FleetSnapshot> {
  return requestJson<FleetSnapshot>("/api/agents/status");
}

export function fetchLive(): Promise<AgentsLiveSnapshot> {
  // Anonymous readers retain status; only an explicit owner credential may
  // request task descriptions, and only on the same origin.
  return readStoredControlKey()
    ? privateOwnerJson<AgentsLiveSnapshot>("/api/agents/live")
    : requestJson<AgentsLiveSnapshot>("/api/agents/live");
}

export function fetchTelemetry(): Promise<HostTelemetry> {
  return requestJson<HostTelemetry>("/api/system_telemetry");
}

export function fetchAutonomy(): Promise<AutonomySnapshot> {
  return requestJson<AutonomySnapshot>("/api/autonomous/status");
}

export function fetchTimeline(): Promise<TimelineSnapshot> {
  return privateOwnerJson<TimelineSnapshot>("/api/tasks/timeline");
}

export async function fetchWorker(): Promise<WorkerStatus | null> {
  const res = await requestJson<{ worker?: WorkerStatus }>("/api/voice/diagnostics");
  return res?.worker ?? null;
}

export function fetchMemories(): Promise<MemoryBrowserSnapshot> {
  return privateOwnerJson<MemoryBrowserSnapshot>("/api/memory/browser");
}

async function privateOwnerJson<T>(
  path: "/api/tasks/timeline" | "/api/memory/browser" | "/api/private/activity-session" | "/api/agents/live",
  extra: Record<string,string> = {},
): Promise<T> {
  const key = readStoredControlKey();
  if (!key) throw new ControlAuthError("control-auth-required", "Owner key required for private data.");
  const res = await fetch(path, {
    headers: { ...extra, "X-FRIDAY-API-Key": key },
    cache: "no-store", credentials: "same-origin", mode: "same-origin", redirect: "error",
  });
  if (!res.ok) await throwForBadResponse(res);
  return await res.json() as T;
}

export function openActivitySocket(onFrame: (frame: ActivityFrame) => void): { close: () => void } | null {
  if (typeof window === "undefined") return null;
  let socket: WebSocket | null = null;
  let closed = false;
  let retry: ReturnType<typeof setTimeout> | undefined;
  async function connect(): Promise<void> {
    if (closed) return;
    try {
      const session = await privateOwnerJson<{token: string; expires_at: number}>(
        "/api/private/activity-session", { "X-FRIDAY-Activity-Origin": location.origin });
      if (closed || !/^fas1\.[0-9]{1,12}\.[0-9a-f]{64}$/.test(session.token)) return;
      const url = `${location.origin.replace(/^http/, "ws")}/api/ws/activity`;
      socket = new WebSocket(url, ["friday-private-activity", session.token]);
      socket.onmessage = event => {
        if (closed) return;
        try {
          const parsed = JSON.parse(String(event.data)) as ActivityFrame;
          if (parsed && typeof parsed === "object") onFrame(parsed);
        } catch { /* drop malformed frames */ }
      };
      socket.onclose = () => {
        // Renew only a normally expired session, never loop on an auth denial.
        if (!closed && Date.now() / 1000 >= session.expires_at - 1)
          retry = setTimeout(() => void connect(), 1000);
      };
    } catch { /* locked/unavailable activity must not expose data */ }
  }
  void connect();
  return { close: () => { closed = true; if (retry) clearTimeout(retry); socket?.close(); } };
}

/* ------------------------------------------------------------- wording */

/** Parse a timestamp the backend sent; null when there is no real
    instant to show (missing, empty, or a format Date cannot read —
    e.g. the autonomous log's old bare "HH:MM:SS" with no date). */
function parseClockDate(value?: string | number | Date | null): Date | null {
  if (value === undefined || value === null || value === "") return null;
  const date = value instanceof Date ? value : new Date(value);
  return Number.isNaN(date.getTime()) ? null : date;
}

function formatClock(date: Date): string {
  return date.toLocaleTimeString("en-IN", {
    timeZone: "Asia/Kolkata",
    hour12: false,
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

/** Wall-clock in the fleet's home zone, for timestamps the owner reads. */
export function clockTime(value?: string | number | Date | null): string {
  const date = parseClockDate(value);
  return date ? formatClock(date) : "--:--:--";
}

/** Same clock, but renders nothing instead of the placeholder when
    the entry genuinely carries no parseable time (TASK-FRD-029:
    the activity log showed "--:--:--" on every row because the
    backend's bare time-of-day string never parses). */
export function clockTimeOrBlank(value?: string | number | Date | null): string {
  const date = parseClockDate(value);
  return date ? formatClock(date) : "";
}

/** The activity socket's live-append clock (TASK-FRD-030): a frame's
    own recorded_at instant wins — the same preference the seeded log
    applies — then its timestamp, and for the frame types that carry
    no time at all, the moment the frame arrived. Before FRD-030 the
    live handler read only `timestamp`, and the socket's backlog
    collapsed recorded_at into that one key with a bare time-of-day
    fallback, so live-appended rows rendered no time even though the
    entry's instant existed on the seed path. */
export function activityFrameTime(frame: ActivityFrame): string {
  return clockTimeOrBlank((frame.recorded_at || frame.timestamp) ?? Date.now());
}

/** Call timer: seconds as MM:SS. */
export function durationClock(totalSeconds: number): string {
  const s = Math.max(0, Math.floor(totalSeconds));
  const m = Math.floor(s / 60);
  return `${String(m).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
}

/** Compact age — "now", "45s", "3m", "2h", "5d"; "" when unparseable. */
export function ageLabel(value?: string | number | Date | null): string {
  if (value === undefined || value === null || value === "") return "";
  const then = value instanceof Date ? value.getTime() : new Date(value).getTime();
  if (!Number.isFinite(then)) return "";
  const seconds = Math.max(0, Math.round((Date.now() - then) / 1000));
  if (seconds < 5) return "now";
  if (seconds < 60) return `${seconds}s`;
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}m`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h`;
  return `${Math.floor(hours / 24)}d`;
}

/** One display line from a long directive/result string. */
export function oneLine(text?: string | null, maxLen = 160): string {
  if (!text) return "";
  const flat = String(text).replace(/\s+/g, " ").trim();
  if (flat.length <= maxLen) return flat;
  return `${flat.slice(0, Math.max(1, maxLen - 1))}…`;
}

export type Tone = "good" | "warn" | "bad" | "muted";

export function toneFor(status?: string | null): Tone {
  const s = String(status ?? "").toUpperCase();
  if (["ONLINE", "REACHABLE", "OK", "HEALTHY", "COMPLETED", "DONE", "SUCCESS"].includes(s)) return "good";
  if (["DEGRADED", "WARN", "PENDING", "RUNNING", "QUEUED"].includes(s)) return "warn";
  if (["OFFLINE", "UNREACHABLE", "FAILED", "ERROR", "ROUTING_FAILED"].includes(s)) return "bad";
  return "muted";
}

/** How many agents are answering: the one shared rule for the "N of M
    answering" count. TASK-WEB-004-FIX-02: the Tour sheet counted
    `status === "online"` (exact lowercase) while the Fleet sheet counted
    `toneFor(status) === "good"` — on live data the backend ships
    UPPERCASE statuses (ONLINE/REACHABLE/DEGRADED), so the Tour chip
    read 0 of 9 while the Fleet sheet read 6 of 9 in the same session
    (IG-WEB-06 FAIL). Both sheets now use this helper; a new status
    string only needs one mapping update in toneFor. */
export function countAnswering(agents: FleetAgent[]): number {
  return agents.filter((a) => toneFor(a.status) === "good").length;
}
