import assert from "node:assert/strict";
import { test } from "node:test";
import { issuePrivateVoiceRoom } from "./voiceOwnerIssuance.ts";

const ORIGIN = "https://friday.fixture.invalid";
const KEY = "fixture-one-time-key";
const NOW = 1800000000000;
const ticket = { token: "fvi1.fixture", voice_control_session: "fvc1.fixture",
  audience: "/api/livekit/owner-token", expires_at: NOW / 1000 + 30 };
const room = { server_url: "wss://rtc.fixture.invalid", token: "fixture-room-token",
  room: "friday-owner-fixture", identity: "owner-owner-fixture", owner_binding_status: "issued",
  owner_session_id: "fixture-id", owner_session_expires_at: String(NOW / 1000 + 300) };
const response = (body: unknown, status = 200) => new Response(JSON.stringify(body), {status});

test("explicit key appears only in exact same-origin exchange; one-use room proof is separate", async () => {
  const calls: [string, RequestInit | undefined][] = [];
  const fetcher = (async (url, init) => {
    calls.push([String(url), init]);
    return response(calls.length === 1 ? ticket : room);
  }) as typeof fetch;
  const result = await issuePrivateVoiceRoom(KEY, () => true, {origin: ORIGIN, now: () => NOW, fetcher});
  assert.equal(result.owner_binding_status, "issued");
  assert.deepEqual(calls.map(c => c[0]), [ORIGIN + "/api/livekit/owner-issuance", ORIGIN + "/api/livekit/owner-token"]);
  const exchange = calls[0][1]!;
  assert.deepEqual(exchange.headers, {"X-FRIDAY-API-Key": KEY});
  assert.equal(exchange.redirect, "error");
  const mint = calls[1][1]!;
  assert.deepEqual(mint.headers, {"X-FRIDAY-Voice-Issuance": ticket.token,
    "X-FRIDAY-Voice-Control-Session": ticket.voice_control_session});
  assert.equal(mint.credentials, "omit");
  assert.equal(mint.redirect, "error");
  assert.equal(mint.cache, "no-store");
  assert(!JSON.stringify(mint).includes(KEY));
});

test("expired/cancelled issuance is revoked and never consumed", async () => {
  for (const expired of [true, false]) {
    let active = true;
    const calls: [string, RequestInit | undefined][] = [];
    const fetcher = (async (url, init) => {
      calls.push([String(url), init]);
      if (calls.length === 1) {
        if (!expired) active = false;
        return response({...ticket, expires_at: expired ? NOW/1000 : ticket.expires_at});
      }
      return response({revoked: true});
    }) as typeof fetch;
    await assert.rejects(issuePrivateVoiceRoom(KEY, () => active, {origin: ORIGIN, now: () => NOW, fetcher}));
    assert.equal(calls.length, 2);
    assert.equal(calls[1][0], ORIGIN + "/api/livekit/owner-issuance");
    assert.equal(calls[1][1]?.method, "DELETE");
    assert(!JSON.stringify(calls[1]).includes(KEY));
  }
});

test("wrong scope, refusal, anonymous result or insecure origin never retries/falls back", async () => {
  for (const [first, second, expected] of [
    [response({...ticket, audience: "/api/chat"}), response(room), 1],
    [response(ticket, 401), response(room), 1],
    [response(ticket), response({...room, owner_binding_status: "anonymous"}), 2],
    [response(ticket), response({}, 401), 2],
  ] as const) {
    let count = 0;
    const fetcher = (async () => ++count === 1 ? first : second) as typeof fetch;
    await assert.rejects(issuePrivateVoiceRoom(KEY, () => true, {origin: ORIGIN, now: () => NOW, fetcher}));
    assert.equal(count, expected);
  }
  const fetcher = (async () => { throw new Error("must not send raw key"); }) as typeof fetch;
  await assert.rejects(issuePrivateVoiceRoom(KEY, () => true, {origin: "http://remote.invalid", fetcher}), /trusted/);
});
