/* Control-session tests for lib/controlSession.ts (TASK-FRD-038).
   No test runner is configured in FRIDAY/ui; this file runs with plain
   Node (>= 22, native type stripping):  node lib/controlSession.test.ts
   It exits non-zero on the first failed expectation. */
import assert from "node:assert/strict";
import {
  CONTROL_KEY_STORAGE,
  CONTROL_SESSION_HEADER,
  ControlAuthError,
  clearControlSession,
  clearStoredControlKey,
  controlAuthHeaders,
  ownerReadAuthHeaders,
  OWNER_READ_SESSION_HEADER,
  getControlSession,
  hasStoredControlKey,
  isControlAuthError,
  mintControlSession,
  parseControlSession,
  readStoredControlKey,
  setControlSessionStorage,
  startControlSessionRefresh,
  stopControlSessionRefresh,
  authenticateControlSession,
} from "./controlSession.ts";

/* A tiny in-memory stand-in for localStorage. */
function memoryStorage(initial: Record<string, string> = {}): Map<string, string> & {
  getItem(k: string): string | null;
  setItem(k: string, v: string): void;
  removeItem(k: string): void;
} {
  const map = new Map<string, string>(Object.entries(initial));
  const storage = map as Map<string, string> & {
    getItem(k: string): string | null;
    setItem(k: string, v: string): void;
    removeItem(k: string): void;
  };
  storage.getItem = (k) => (map.has(k) ? map.get(k)! : null);
  storage.setItem = (k, v) => {
    map.set(k, v);
  };
  storage.removeItem = (k) => {
    map.delete(k);
  };
  return storage;
}

type FetchCall = { url: string; headers: Record<string, string>; cache?: string };
function mockFetch(
  handler: (call: FetchCall) => { ok: boolean; status: number; statusText: string; body: unknown },
): { fetchImpl: (url: string, init?: { headers?: Record<string, string>; cache?: string }) => Promise<{ ok: boolean; status: number; statusText: string; json: () => Promise<unknown>; text: () => Promise<string> }>; calls: FetchCall[] } {
  const calls: FetchCall[] = [];
  const fetchImpl = async (url: string, init?: { headers?: Record<string, string>; cache?: string }) => {
    const call = { url, headers: init?.headers ?? {}, cache: init?.cache };
    calls.push(call);
    const res = handler(call);
    return {
      ok: res.ok,
      status: res.status,
      statusText: res.statusText,
      json: async () => res.body,
      text: async () => JSON.stringify(res.body),
    };
  };
  return { fetchImpl, calls };
}

const NOW = 1_800_000_000_000; // fixed clock for the mint tests
const TOKEN = "fcs1.1800001200.deadbeef";
const mintOk = () => ({
  ok: true,
  status: 200,
  statusText: "OK",
  body: { status: "ok", token: TOKEN, expires_at: new Date(NOW + 1_200_000).toISOString(), ttl_seconds: 1200 },
});

// --- parseControlSession -------------------------------------------------
{
  const session = parseControlSession(
    { token: TOKEN, expires_at: new Date(NOW + 1_200_000).toISOString(), ttl_seconds: 1200 },
    NOW,
  );
  assert.equal(session.token, TOKEN);
  assert.equal(session.expiresAtMs, NOW + 1_200_000);
  // No expires_at: fall back to ttl_seconds.
  assert.equal(parseControlSession({ token: TOKEN, ttl_seconds: 600 }, NOW).expiresAtMs, NOW + 600_000);
  // A malformed answer is a control-unavailable, never a crash.
  assert.throws(() => parseControlSession({ token: "not-a-token" }, NOW), (e: unknown) => isControlAuthError(e) && (e as ControlAuthError).code === "control-unavailable");
  assert.throws(() => parseControlSession(null, NOW), (e: unknown) => isControlAuthError(e));
}

// --- mintControlSession --------------------------------------------------
{
  const { fetchImpl, calls } = mockFetch(() => mintOk());
  const session = await mintControlSession("owner-key", { fetchImpl, now: () => NOW });
  assert.equal(session.token, TOKEN);
  assert.equal(calls.length, 1);
  assert.equal(calls[0].url, "/api/control/session");
  assert.equal(calls[0].headers["x-friday-api-key"], "owner-key");
  assert.equal(calls[0].cache, "no-store");

  // A 401 from the mint is a key rejection, not a generic failure.
  const denied = mockFetch(() => ({ ok: false, status: 401, statusText: "Unauthorized", body: {} }));
  await assert.rejects(
    mintControlSession("wrong-key", { fetchImpl: denied.fetchImpl, now: () => NOW }),
    (e: unknown) => isControlAuthError(e) && (e as ControlAuthError).code === "control-key-rejected",
  );
  // A 503 is unavailable (backend not configured), not a key problem.
  const down = mockFetch(() => ({ ok: false, status: 503, statusText: "Service Unavailable", body: {} }));
  await assert.rejects(
    mintControlSession("owner-key", { fetchImpl: down.fetchImpl, now: () => NOW }),
    (e: unknown) => isControlAuthError(e) && (e as ControlAuthError).code === "control-unavailable",
  );
}


const ownerMint = (time = NOW) => {
  const expiry = Math.floor(time / 1000) + 300;
  return { ...mintOk(), body: { ...mintOk().body,
    expires_at: new Date(time + 1_200_000).toISOString(),
    owner_read_token: `for1.${expiry}.${"1".repeat(32)}.${"a".repeat(64)}`,
    owner_read_expires_at: new Date(expiry * 1000).toISOString(),
  }};
};
{
  const storage = memoryStorage({ [CONTROL_KEY_STORAGE]: "legacy-synthetic-key" });
  let gets=0,sets=0;
  storage.getItem = () => {gets++;throw new Error("legacy raw key must never be read");};
  storage.setItem = () => {sets++;throw new Error("raw key must never be written");};
  setControlSessionStorage(storage);
  const good=mockFetch(()=>ownerMint());
  let now=NOW;
  const opts={fetchImpl:good.fetchImpl,now:()=>now};
  try {
    assert.equal(readStoredControlKey(opts),null);
    assert.equal(hasStoredControlKey(opts),false);
    assert.equal(await getControlSession(opts),null);
    assert.equal(good.calls.length,0);
    // Keyless-looking successful token, and explicit bad key, may not delete the old value.
    await assert.rejects(authenticateControlSession("wrong",{...opts,fetchImpl:mockFetch(()=>mintOk()).fetchImpl}));
    assert.equal(storage.get(CONTROL_KEY_STORAGE),"legacy-synthetic-key");
    await assert.rejects(authenticateControlSession("wrong",{...opts,fetchImpl:mockFetch(()=>({ok:false,status:401,statusText:"Unauthorized",body:{}})).fetchImpl}));
    assert.equal(storage.get(CONTROL_KEY_STORAGE),"legacy-synthetic-key");
    const session=await authenticateControlSession(" explicit ",opts);
    assert.equal(session.token,TOKEN);
    assert.equal(storage.has(CONTROL_KEY_STORAGE),false);
    assert.equal(readStoredControlKey(opts),"explicit");
    assert.equal((await ownerReadAuthHeaders(opts))[OWNER_READ_SESSION_HEADER],session.ownerReadToken);
    assert.equal((await controlAuthHeaders(opts))[OWNER_READ_SESSION_HEADER],undefined);
    assert.equal(good.calls.length,1);
    now+=290_000;
    assert.equal((await ownerReadAuthHeaders(opts))[OWNER_READ_SESSION_HEADER],session.ownerReadToken);
    assert.equal(good.calls.length,1);
    now+=10_000;
    await assert.rejects(ownerReadAuthHeaders(opts),(e:any)=>e.code==="control-auth-required");
    assert.equal(readStoredControlKey(opts),null);
    assert.equal(good.calls.length,1);
    assert.equal(gets,0);assert.equal(sets,0);
    assert.throws(()=>parseControlSession({...mintOk().body,owner_read_token:"bad-proof",owner_read_expires_at:"bad"},NOW));
  } finally {clearControlSession();setControlSessionStorage(null);}
}
// Late successful mint cannot revive a cleared session or delete an unrelated legacy key.
{
  const storage=memoryStorage({[CONTROL_KEY_STORAGE]:"legacy-synthetic"});
  let resolve!: (v:any)=>void;
  const pending=authenticateControlSession("explicit",{storage,now:()=>NOW,fetchImpl:()=>new Promise(r=>{resolve=r;})});
  clearControlSession();
  const res=ownerMint();
  resolve({...res,json:async()=>res.body,text:async()=>""});
  await assert.rejects(pending);
  assert.equal(storage.get(CONTROL_KEY_STORAGE),"legacy-synthetic");
  assert.equal(readStoredControlKey(),null);
}
console.log("controlSession.test.ts: all expectations passed");
