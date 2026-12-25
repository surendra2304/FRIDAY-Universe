export const CONTROL_SESSION_HEADER = "X-FRIDAY-Control-Token";
export const OWNER_READ_SESSION_HEADER = "X-FRIDAY-Owner-Read-Token";
export const CONTROL_SESSION_MINT_PATH = "/api/control/session";
export const CONTROL_TOKEN_TTL_SECONDS = 1200; // 20 minutes, server-side
const OWNER_VOLATILE_MAX_MS = 300_000;
const MINT_MAX_MS = 30_000;
// Only remove this legacy key after an explicit, verified owner mint.
// Never retrieve or reuse an old persistent raw credential.
export const CONTROL_KEY_STORAGE = "friday_prime_key";

export type ControlAuthCode =
  | "control-auth-required" // no key in this browser; the gate must ask for one
  | "control-key-rejected" // explicit owner credential was refused
  | "control-history-read-required" // use explicit private history view, never elevate chat
  | "control-unavailable"; // the backend cannot mint right now (503 / network)

export class ControlAuthError extends Error {
  code: ControlAuthCode;
  constructor(code: ControlAuthCode, message: string) {
    super(message);
    this.name = "ControlAuthError";
    this.code = code;
  }
}

export function isControlAuthError(error: unknown): error is ControlAuthError {
  return error instanceof ControlAuthError;
}

export interface ControlSession {
  token: string;
  expiresAtMs: number;
  ownerReadToken?: string;
  ownerReadExpiresAtMs?: number;
}

export type StorageLike = Pick<Storage, "getItem" | "setItem" | "removeItem">;
export type FetchLike = (
  input: string,
  init?: { headers?: Record<string, string>; cache?: string; redirect?: "error"; mode?: "same-origin"; credentials?: "same-origin" },
) => Promise<{
  ok: boolean;
  status: number;
  statusText: string;
  json: () => Promise<unknown>;
  text: () => Promise<string>;
}>;

export interface ControlSessionOptions {
  fetchImpl?: FetchLike;
  /** Optional original same-origin base. Empty = fixed relative. */
  base?: string;
  storage?: StorageLike | null;
  now?: () => number;
}

/* ------------------------------------------------------------ storage */

/* undefined = resolve localStorage (browser) or null (Node / private
   mode); null = explicitly no storage; an object = use it. The setter
   is the test seam — the app never calls it. */
let storageOverride: StorageLike | null | undefined;

export function setControlSessionStorage(storage: StorageLike | null): void {
  storageOverride = storage;
}

function resolveStorage(explicit?: StorageLike | null): StorageLike | null {
  if (explicit !== undefined) return explicit;
  if (storageOverride !== undefined) return storageOverride;
  try {
    if (typeof localStorage !== "undefined") return localStorage;
  } catch {
    /* private mode / denied: act as if there were no storage */
  }
  return null;
}

function safeRemove(storage: StorageLike | null, key: string): void {
  if (!storage) return;
  try {
    storage.removeItem(key);
  } catch {
    /* already gone, or private mode */
  }
}

/* Explicit volatile session, never read from storage. */
let cachedSession: ControlSession | null = null;
let volatileOwner: {key:string; expiresAtMs:number} | null = null;
let generation = 0;
let expiryTimer: ReturnType<typeof setTimeout> | null = null;
let needsExplicitOwner = false;

function expireIfNeeded(nowMs: number): void {
  if (volatileOwner && volatileOwner.expiresAtMs <= nowMs) {
    clearControlSession();
    needsExplicitOwner = true;
  }
}
export function readStoredControlKey(options?: ControlSessionOptions): string | null {
  expireIfNeeded((options?.now ?? Date.now)());
  return volatileOwner?.key ?? null;
}
export function hasStoredControlKey(options?: ControlSessionOptions): boolean {
  return readStoredControlKey(options) !== null;
}
export function clearStoredControlKey(options?: ControlSessionOptions): void {
  safeRemove(resolveStorage(options?.storage), CONTROL_KEY_STORAGE);
  clearControlSession();
}
export function clearControlSession(): void {
  generation++;
  cachedSession = null;
  volatileOwner = null;
  needsExplicitOwner = false;
  stopControlSessionRefresh();
}
if (typeof window !== "undefined" && typeof window.addEventListener === "function") {
  window.addEventListener("pagehide", clearControlSession);
}

/* --------------------------------------------------------------- minting */

function isValidControlToken(token: unknown): token is string {
  if (typeof token !== "string") return false;
  const parts = token.split(".");
  return parts.length === 3 && parts[0] === "fcs1" && parts[1].length > 0 && parts[2].length > 0;
}

export function parseControlSession(data: unknown, nowMs: number): ControlSession {
  if (!data || typeof data !== "object") {
    throw new ControlAuthError("control-unavailable", "The control session answer was not usable JSON.");
  }
  const record = data as Record<string, unknown>;
  if (!isValidControlToken(record.token)) {
    throw new ControlAuthError("control-unavailable", "The control session answer carried no usable token.");
  }
  let expiresAtMs = Number.NaN;
  if (typeof record.expires_at === "string" && record.expires_at) {
    expiresAtMs = Date.parse(record.expires_at);
  }
  if (!Number.isFinite(expiresAtMs)) {
    const ttl = typeof record.ttl_seconds === "number" ? record.ttl_seconds : CONTROL_TOKEN_TTL_SECONDS;
    expiresAtMs = nowMs + ttl * 1000;
  }
  if (!Number.isFinite(expiresAtMs) || expiresAtMs <= nowMs) throw new ControlAuthError("control-unavailable", "The control session is expired.");
  const session: ControlSession = { token: record.token as string, expiresAtMs };
  // Older servers may not issue this read-only capability. A malformed
  // issued capability is rejected rather than silently downgraded.
  if ("owner_read_token" in record || "owner_read_expires_at" in record) {
    const proof = record.owner_read_token;
    const expiry = typeof record.owner_read_expires_at === "string" ? Date.parse(record.owner_read_expires_at) : Number.NaN;
    const match = typeof proof === "string" ? /^for1\.([0-9]{1,12})\.([0-9a-f]{32})\.([0-9a-f]{64})$/.exec(proof) : null;
    if (!match || !Number.isFinite(expiry) || expiry !== Number(match[1]) * 1000 || expiry <= nowMs || expiry > expiresAtMs) {
      throw new ControlAuthError("control-unavailable", "The owner evidence session answer was not usable.");
    }
    session.ownerReadToken = proof as string;
    session.ownerReadExpiresAtMs = expiry;
  }
  return session;
}

export async function mintControlSession(
  key: string,
  options?: ControlSessionOptions,
): Promise<ControlSession> {
  const fetchImpl = (options?.fetchImpl ?? globalThis.fetch) as FetchLike;
  const now = options?.now ?? Date.now;
  const base = (options?.base ?? "").replace(/\/+$/, "");
  if (base && (typeof window === "undefined" || base !== window.location.origin)) {
    throw new ControlAuthError("control-auth-required", "Owner key mint is restricted to the original FRIDAY origin.");
  }
  if (!key.trim()) throw new ControlAuthError("control-auth-required", "Enter the owner key.");
  const res = await fetchImpl(`${base}${CONTROL_SESSION_MINT_PATH}`, {
    headers: { "x-friday-api-key": key.trim() },
    cache: "no-store",
    redirect: "error",
    mode: "same-origin",
    credentials: "same-origin",
  });
  if (res.status === 401 || res.status === 403) {
    throw new ControlAuthError(
      "control-key-rejected",
      "The owner key was rejected while minting a FRIDAY control session.",
    );
  }
  if (!res.ok) {
    throw new ControlAuthError(
      "control-unavailable",
      `FRIDAY could not mint a control session (${res.status} ${res.statusText}).`,
    );
  }
  return parseControlSession(await res.json(), now());
}


/** Only the explicit owner interaction may mint. A successful response must
 * contain a valid, server-issued owner-read proof, not a keyless fcs1 token.
 * A failed or superseded request never deletes the legacy stored credential.
 */
export async function authenticateControlSession(key: string, options?: ControlSessionOptions): Promise<ControlSession> {
  clearControlSession();
  const epoch = generation;
  const now = options?.now ?? Date.now;
  const started = now();
  let timeout: ReturnType<typeof setTimeout> | undefined;
  try {
    const session = await Promise.race([
      mintControlSession(key, options),
      new Promise<never>((_,reject) => { timeout = setTimeout(() => reject(new ControlAuthError("control-unavailable","Owner verification timed out.")), MINT_MAX_MS); }),
    ]);
    if (generation !== epoch || now() - started > MINT_MAX_MS || !session.ownerReadToken || !session.ownerReadExpiresAtMs) {
      throw new ControlAuthError("control-auth-required","Explicit owner verification is required.");
    }
    const expiresAtMs = Math.min(session.ownerReadExpiresAtMs, session.expiresAtMs, now() + OWNER_VOLATILE_MAX_MS);
    if (expiresAtMs <= now()) throw new ControlAuthError("control-unavailable","Owner verification has expired.");
    cachedSession = session;
    volatileOwner = { key: key.trim(), expiresAtMs };
    safeRemove(resolveStorage(options?.storage), CONTROL_KEY_STORAGE);
    await startControlSessionRefresh(options);
    return session;
  } catch (err) {
    if (generation === epoch) clearControlSession();
    throw err;
  } finally {
    if (timeout !== undefined) clearTimeout(timeout);
  }
}
export async function getControlSession(options?: ControlSessionOptions): Promise<ControlSession | null> {
  expireIfNeeded((options?.now ?? Date.now)());
  if (needsExplicitOwner) throw new ControlAuthError("control-auth-required","Owner verification expired. Enter your key again.");
  return cachedSession;
}
export async function controlAuthHeaders(options?: ControlSessionOptions): Promise<Record<string,string>> {
  return controlSessionHeaders(await getControlSession(options), false, (options?.now ?? Date.now)());
}
export function controlSessionHeaders(session: ControlSession | null, includeOwnerRead = false, nowMs = Date.now()): Record<string,string> {
  if (!session || session.expiresAtMs <= nowMs) return {};
  const headers: Record<string,string> = { [CONTROL_SESSION_HEADER]: session.token };
  if (includeOwnerRead && session.ownerReadToken && (session.ownerReadExpiresAtMs ?? 0) > nowMs) {
    headers[OWNER_READ_SESSION_HEADER] = session.ownerReadToken;
  }
  return headers;
}
export async function ownerReadAuthHeaders(options?: ControlSessionOptions): Promise<Record<string,string>> {
  const now = options?.now ?? Date.now;
  const session = await getControlSession(options);
  return controlSessionHeaders(session, true, now());
}
/** Compatibility names used by Conversation: schedule removal, not renewal. */
export function stopControlSessionRefresh(): void {
  if (expiryTimer !== null) clearTimeout(expiryTimer);
  expiryTimer = null;
}
export async function startControlSessionRefresh(options?: ControlSessionOptions): Promise<void> {
  stopControlSessionRefresh();
  if (!volatileOwner) return;
  const now = options?.now ?? Date.now;
  const epoch = generation;
  expiryTimer = setTimeout(() => {
    if (generation === epoch) {
      clearControlSession();
      needsExplicitOwner = true;
    }
  }, Math.max(0, volatileOwner.expiresAtMs - now()));
  // Node's native tests should not keep the process alive.
  if (typeof expiryTimer === "object" && "unref" in expiryTimer) expiryTimer.unref();
}
