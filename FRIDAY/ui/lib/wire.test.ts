/* Clock-rendering tests for lib/wire.ts (TASK-FRD-029).
   No test runner is configured in FRIDAY/ui; this file runs with plain
   Node (>= 22, native type stripping):  node lib/wire.test.ts
   It exits non-zero on the first failed expectation. */
import assert from "node:assert/strict";
import {
  activityFrameTime,
  clockTime,
  clockTimeOrBlank,
  voiceWorkerStateLabel,
} from "./wire.ts";

assert.equal(voiceWorkerStateLabel("registered"), "standby");
assert.equal(voiceWorkerStateLabel("job-received"), "connecting");
assert.equal(voiceWorkerStateLabel("ready"), "live");
assert.equal(voiceWorkerStateLabel("degraded"), "troubled");
assert.equal(voiceWorkerStateLabel("closed"), "ended");
assert.equal(voiceWorkerStateLabel("future-state"), "future-state");

// A full ISO instant renders as the fleet-zone wall clock either way.
// 2026-11-19T11:13:05Z is 16:43:05 in Asia/Kolkata (UTC+5:30).
assert.equal(clockTime("2026-11-19T11:13:05.000Z"), "16:43:05");
assert.equal(clockTimeOrBlank("2026-11-19T11:13:05.000Z"), "16:43:05");

// Epoch milliseconds (the activity socket's Date.now() fallback) parse.
assert.equal(clockTimeOrBlank(0), "05:30:00");

// The autonomous log's old bare time-of-day string has no date, so
// Date cannot parse it: clockTime keeps its placeholder for the
// callers that rely on it, clockTimeOrBlank renders nothing — the
// activity log must show no time rather than "--:--:--" (FRD-029).
assert.equal(clockTime("16:43:05"), "--:--:--");
assert.equal(clockTimeOrBlank("16:43:05"), "");

// Missing values: placeholder from clockTime, blank from the OrBlank.
assert.equal(clockTime(""), "--:--:--");
assert.equal(clockTime(null), "--:--:--");
assert.equal(clockTime(undefined), "--:--:--");
assert.equal(clockTimeOrBlank(""), "");
assert.equal(clockTimeOrBlank(null), "");
assert.equal(clockTimeOrBlank(undefined), "");

// TASK-FRD-030: the live-append clock for activity socket frames. A
// frame's recorded_at wins over its timestamp — in particular a frame
// whose timestamp is the backlog's bare time-of-day fallback still
// renders its real time when recorded_at rides along (the FRD-030 bug
// was live rows rendering blank while the seed path showed the time).
assert.equal(
  activityFrameTime({ recorded_at: "2026-11-19T11:13:05.000Z", timestamp: "16:43:05" }),
  "16:43:05",
);
assert.equal(activityFrameTime({ timestamp: "2026-11-19T11:13:05.000Z" }), "16:43:05");
// A legacy frame (no recorded_at, bare timestamp) honestly shows no time.
assert.equal(activityFrameTime({ timestamp: "16:43:05" }), "");
assert.equal(activityFrameTime({ recorded_at: "", timestamp: "16:43:05" }), "");
// A frame carrying no time at all falls back to its arrival time.
assert.match(activityFrameTime({}), /^\d{2}:\d{2}:\d{2}$/);

// TASK-FRD-038 checkpoint 2: sendChat carries the D-023 control session.
// The global fetch is stubbed per case; module state is reset between
// cases so no token or stored key leaks across them.
import { sendChat, requestJson } from "./wire.ts";
import {
  CONTROL_KEY_STORAGE,
  CONTROL_SESSION_HEADER,
  OWNER_READ_SESSION_HEADER,
  ControlAuthError,
  clearControlSession,
  isControlAuthError,
  setControlSessionStorage,
  storeControlKey,
} from "./controlSession.ts";

{
  const realFetch = globalThis.fetch;
  const storage = new Map<string, string>();
  const fakeStorage = {
    getItem: (k: string) => (storage.has(k) ? storage.get(k)! : null),
    setItem: (k: string, v: string) => {
      storage.set(k, v);
    },
    removeItem: (k: string) => {
      storage.delete(k);
    },
  };

  type Route = (url: string, headers: Record<string, string>) => {
    status: number;
    body: unknown;
  };
  const installFetch = (route: Route) => {
    const calls: { url: string; headers: Record<string, string> }[] = [];
    globalThis.fetch = (async (url: string, init?: { headers?: Record<string, string> }) => {
      const headers = (init?.headers ?? {}) as Record<string, string>;
      calls.push({ url, headers });
      const res = route(url, headers);
      return {
        ok: res.status >= 200 && res.status < 300,
        status: res.status,
        statusText: res.status === 200 ? "OK" : "Unauthorized",
        json: async () => res.body,
        text: async () => JSON.stringify(res.body),
      };
    }) as typeof fetch;
    return calls;
  };

  const reset = () => {
    clearControlSession();
    storage.clear();
    setControlSessionStorage(fakeStorage);
  };

  const TOKEN_1 = "fcs1.1800001200.aaaa";
  const TOKEN_2 = "fcs1.1800001500.bbbb";
  const mintBody = (token: string) => ({
    status: "ok",
    token,
    expires_at: new Date(Date.now() + 1_200_000).toISOString(),
    ttl_seconds: 1200,
  });

  try {
    // 1. No key stored: the chat goes out bare (loopback works keyless)
    // and a 401 raises the gate instead of a generic error.
    reset();
    let calls = installFetch((url) => {
      if (url === "/api/chat") return { status: 200, body: { reply: "hello" } };
      throw new Error(`unexpected fetch ${url}`);
    });
    assert.equal((await sendChat("hi")).reply, "hello");
    assert.equal(calls.length, 1);
    assert.equal(calls[0].headers[CONTROL_SESSION_HEADER], undefined);

    reset();
    calls = installFetch(() => ({ status: 401, body: { error: "HTTP_401" } }));
    await assert.rejects(
      sendChat("hi"),
      (e: unknown) => isControlAuthError(e) && (e as ControlAuthError).code === "control-auth-required",
    );
    assert.equal(calls.length, 1); // no retry without a key to mint with

    // 2. Key stored: mint once, chat carries the token.
    reset();
    storeControlKey("owner-key");
    calls = installFetch((url, headers) => {
      if (url === "/api/control/session") {
        assert.equal(headers["x-friday-api-key"], "owner-key");
        return { status: 200, body: mintBody(TOKEN_1) };
      }
      assert.equal(headers[CONTROL_SESSION_HEADER], TOKEN_1);
      return { status: 200, body: { reply: "hello" } };
    });
    assert.equal((await sendChat("hi")).reply, "hello");
    assert.equal(calls.filter((c) => c.url === "/api/control/session").length, 1);
    assert.equal(calls.filter((c) => c.url === "/api/chat").length, 1);

    // 3. Stale token: chat 401s, a fresh mint retries once and succeeds.
    reset();
    storeControlKey("owner-key");
    let chats = 0;
    let mints = 0;
    calls = installFetch((url, headers) => {
      if (url === "/api/control/session") {
        mints += 1;
        return { status: 200, body: mintBody(mints === 1 ? TOKEN_1 : TOKEN_2) };
      }
      chats += 1;
      if (chats === 1) return { status: 401, body: { error: "HTTP_401" } };
      assert.equal(headers[CONTROL_SESSION_HEADER], TOKEN_2);
      return { status: 200, body: { reply: "hello again" } };
    });
    assert.equal((await sendChat("hi")).reply, "hello again");
    assert.equal(mints, 2);
    assert.equal(chats, 2);

    // 4. The stored key is refused at mint time: no chat attempt, the
    // gate learns the key itself is wrong.
    reset();
    storeControlKey("wrong-key");
    calls = installFetch((url) => {
      if (url === "/api/control/session") return { status: 401, body: {} };
      throw new Error(`unexpected fetch ${url}`);
    });
    await assert.rejects(
      sendChat("hi"),
      (e: unknown) => isControlAuthError(e) && (e as ControlAuthError).code === "control-key-rejected",
    );
    assert.equal(calls.filter((c) => c.url === "/api/chat").length, 0);

    // 5. A 401 that survives the refresh means the key is rejected.
    reset();
    storeControlKey("owner-key");
    calls = installFetch((url) => {
      if (url === "/api/control/session") return { status: 200, body: mintBody(TOKEN_1) };
      return { status: 401, body: { error: "HTTP_401" } };
    });
    await assert.rejects(
      sendChat("hi"),
      (e: unknown) => isControlAuthError(e) && (e as ControlAuthError).code === "control-key-rejected",
    );
    assert.equal(calls.filter((c) => c.url === "/api/chat").length, 2);
    assert.equal(storage.get(CONTROL_KEY_STORAGE), "owner-key"); // the key stays stored; the gate clears it on a fresh paste

    // Explicit-key mint supplies a scoped proof, then same-origin chat
    // carries both independently minted tokens, never the stored raw key.
    reset();
    storeControlKey("owner-key");
    const proofMint = (token: string, salt: string) => {
      const expiry = Math.floor(Date.now() / 1000) + 300;
      return { ...mintBody(token), owner_read_token: `for1.${expiry}.${salt.repeat(32)}.${"a".repeat(64)}`,
               owner_read_expires_at: new Date(expiry * 1000).toISOString() };
    };
    let proofMints = 0;
    let proofChats = 0;
    calls = installFetch((url, headers) => {
      if (url === "/api/control/session") {
        proofMints++;
        assert.equal(headers["x-friday-api-key"], "owner-key");
        return { status: 200, body: proofMint(proofMints === 1 ? TOKEN_1 : TOKEN_2, proofMints === 1 ? "1" : "2") };
      }
      if (url === "/api/agents/status") {
        assert.equal(headers[OWNER_READ_SESSION_HEADER], undefined);
        return { status: 200, body: {} };
      }
      assert.equal(url, "/api/chat");
      proofChats++;
      assert.equal(headers["x-friday-api-key"], undefined);
      assert.equal(headers[CONTROL_SESSION_HEADER], proofChats === 1 ? TOKEN_1 : TOKEN_2);
      assert.ok(headers[OWNER_READ_SESSION_HEADER].includes(`.${(proofChats === 1 ? "1" : "2").repeat(32)}.`));
      return proofChats === 1 ? { status: 401, body: {} } : { status: 200, body: { reply: "verified fixture" } };
    });
    assert.equal((await sendChat("Which models are configured in Inference?")).reply, "verified fixture");
    assert.equal(proofMints, 2);
    assert.equal(proofChats, 2);
    await requestJson("/api/agents/status", {}, { auth: true, ownerRead: true });
    assert.deepEqual([...storage.keys()], [CONTROL_KEY_STORAGE]);

    // A URL override cannot receive the new private evidence capability.
    // Existing legacy control behavior is left untouched.
    reset();
    storeControlKey("owner-key");
    const previousWindow = Object.getOwnPropertyDescriptor(globalThis,"window");
    Object.defineProperty(globalThis,"window",{ configurable:true, value:{ location:{ origin:"https://owner.invalid", search:"?api=https%3A%2F%2Fother.invalid" } } });
    try {
      calls = installFetch((url, headers) => {
        if (url === "/api/control/session") return { status: 200, body: proofMint(TOKEN_1, "1") };
        assert.equal(url,"https://other.invalid/api/chat");
        assert.equal(headers[OWNER_READ_SESSION_HEADER], undefined);
        return { status:200, body:{reply:"legacy fixture"} };
      });
      assert.equal((await sendChat("Hello")).reply,"legacy fixture");
    } finally {
      if (previousWindow) Object.defineProperty(globalThis,"window",previousWindow);
      else Reflect.deleteProperty(globalThis,"window");
    }

    // 6. Already-cancelled requests never mint or send chat.
    reset();
    const already = new AbortController(); already.abort();
    calls = installFetch(() => { throw new Error("cancelled call should not fetch"); });
    await assert.rejects(sendChat("never dispatch", already.signal), { name: "AbortError" });
    assert.equal(calls.length,0);

    // 7. Cancellation during token mint must not dispatch after a late mint.
    reset();
    storeControlKey("owner-key");
    const stopped = new AbortController();
    let finishMint!: (response: Response)=>void;
    let chatCalls=0;
    const mintStarted = new Promise<void>(ready=>{
      globalThis.fetch = ((url: string) => {
        if (url === "/api/control/session") {
          return new Promise<Response>(resolve=>{finishMint=resolve;ready();});
        }
        chatCalls++;
        throw new Error("must not dispatch after cancelled mint");
      }) as typeof fetch;
    });
    const beforeDispatch = sendChat("never dispatch late", stopped.signal);
    await mintStarted;
    stopped.abort();
    await assert.rejects(beforeDispatch,{name:"AbortError"});
    finishMint(new Response(JSON.stringify(mintBody(TOKEN_1)),{status:200}));
    await new Promise(resolve=>setTimeout(resolve,0));
    assert.equal(chatCalls,0);

    // 8. Cancellation of the local wait cannot trigger a duplicate submission.
    reset();
    const active = new AbortController();
    let fulfill!: (response:Response)=>void;
    let sent=0;
    const dispatchStarted=new Promise<void>(ready=>{
      globalThis.fetch=((url:string,init?:RequestInit)=>{
        assert.equal(url,"/api/chat"); sent++;
        assert.equal(init?.signal?.aborted,false);
        return new Promise<Response>(resolve=>{fulfill=resolve;ready();});
      }) as typeof fetch;
    });
    const waiting=sendChat("potential mutation",active.signal);
    await dispatchStarted;
    active.abort();
    await assert.rejects(waiting,{name:"AbortError"});
    fulfill(new Response(JSON.stringify({reply:"late response"}),{status:200}));
    await new Promise(resolve=>setTimeout(resolve,0));
    assert.equal(sent,1);

    // 9. A transport exception is ambiguous and not retried.
    reset();
    calls=installFetch(()=>{throw new Error("transport lost");});
    await assert.rejects(sendChat("mutation"),/transport lost/);
    assert.equal(calls.length,1);
  } finally {
    globalThis.fetch = realFetch;
    clearControlSession();
    setControlSessionStorage(null);
  }
}

// TASK-WEB-004-FIX-02: the Tour crew chip and the Fleet sheet must count
// "answering" the same way. The live /api/agents/status snapshot below is
// from 2026-11-28 05:17 IST (bridge curl, HTTP 200): 1 ONLINE + 4
// REACHABLE + 4 DEGRADED. The Tour sheet's old rule
// (status === "online", exact lowercase) counted 0 of 9 on this snapshot
// while the Fleet sheet (toneFor === "good") counted 5 — the IG-WEB-06
// FAIL. countAnswering is the one shared rule both sheets use.
import { countAnswering, toneFor, type FleetAgent } from "./wire.ts";

const liveAgents: FleetAgent[] = [
  { id: "inference", name: "Inference", status: "REACHABLE" },
  { id: "memora", name: "Memora", status: "ONLINE" },
  { id: "stratex", name: "Stratex", status: "DEGRADED" },
  { id: "intelx", name: "IntelX", status: "DEGRADED" },
  { id: "futuris", name: "Futuris", status: "DEGRADED" },
  { id: "cortex", name: "Cortex", status: "REACHABLE" },
  { id: "forge", name: "Forge", status: "DEGRADED" },
  { id: "sentinel", name: "Sentinel", status: "REACHABLE" },
  { id: "vyralx", name: "VyralX", status: "REACHABLE" },
];
assert.equal(countAnswering(liveAgents), 5);
// The Fleet sheet's inline rule agrees with the shared helper on the
// same snapshot — the two counts can no longer diverge.
assert.equal(
  countAnswering(liveAgents),
  liveAgents.filter((a) => toneFor(a.status) === "good").length,
);
// Tone classes: only "good" counts. DEGRADED is warn, not answering;
// OFFLINE/UNREACHABLE are bad; unknown or missing status is muted.
assert.equal(countAnswering([
  { id: "a", name: "A", status: "OK" },
  { id: "b", name: "B", status: "HEALTHY" },
  { id: "c", name: "C", status: "DEGRADED" },
  { id: "d", name: "D", status: "OFFLINE" },
  { id: "e", name: "E", status: "SOMETHING-NEW" },
  { id: "f", name: "F", status: "" },
]), 2);
assert.equal(countAnswering([]), 0);

console.log("wire.test.ts: all expectations passed");
