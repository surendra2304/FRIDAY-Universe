import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { test } from "node:test";

const source = readFileSync(process.argv[2] ?? new URL("../components/VoiceCall.tsx", import.meta.url), "utf8");

// Execute the production callbacks without a browser, microphone, or LiveKit server.
function body(start, end) {
  assert.ok(source.includes(start) && source.includes(end));
  return source.slice(source.indexOf(start) + start.length, source.indexOf(end, source.indexOf(start) + start.length));
}

function setup() {
  const state = { muted: false };
  const refs = { roomRef: { current: null }, mutedRef: { current: false }, muteChangeRef: { current: 0 } };
  const actions = [];
  let reject;
  const stale = { localParticipant: { setMicrophoneEnabled: (on, options) => {
    actions.push(["old", on, options]);
    return new Promise((_, fail) => { reject = fail; });
  } } };
  const fresh = { localParticipant: { setMicrophoneEnabled: async (on, options) => {
    actions.push(["new", on, options]);
  } } };
  refs.roomRef.current = stale;
  const capture = { noiseSuppression: true, echoCancellation: true, autoGainControl: true };
  const setter = (v) => { state.muted = v; };
  const toggle = new Function("roomRef", "mutedRef", "muteChangeRef", "muted", "setMuted", "status",
    source.match(/const toggleMute = useCallback\(\(\) => \{([\s\S]*?)\n  \}, \[/)[1]);
  const reconnectFragment = body("                return;\n              }\n", "\n              if (intentionalEndRef.current) {\n                await fresh.disconnect();\n                if (connectingRoomRef.current === fresh) connectingRoomRef.current = null;\n                return;\n              }\n              if (fresh.state");
  const reconnect = new Function("fresh", "mutedRef", "MIC_CAPTURE_OPTIONS", "return (async () => {" + reconnectFragment + "})();");
  return {
    actions, state, refs, capture,
    toggle() { toggle(refs.roomRef, refs.mutedRef, refs.muteChangeRef, state.muted, setter, "connected"); },
    async reconnect() { await reconnect(fresh, refs.mutedRef, capture); refs.roomRef.current = fresh; },
    reject() { reject(new Error("old room gone")); },
  };
}

test("mute remains effective after audio room replacement", async () => {
  const h = setup();
  h.toggle();
  assert.equal(h.state.muted, true);
  await h.reconnect();
  assert.deepEqual(h.actions.map(([room, on]) => [room, on]), [["old", false]]);
  h.reject();
  await Promise.resolve();
  assert.equal(h.state.muted, true);
  h.toggle();
  assert.deepEqual(h.actions.at(-1), ["new", true, h.capture]);
});

test("an unmuted connection restores the mic with the original capture options", async () => {
  const h = setup();
  await h.reconnect();
  assert.deepEqual(h.actions, [["new", true, h.capture]]);
});

function disconnectedHarness(active) {
  const activeRoom = {};
  const abandonedRoom = {};
  const state = { settled: 0, cleared: 0 };
  const roomRef = { current: active ? activeRoom : null };
  const handlerBody = source.match(
    /const bindDisconnectHandler = \(targetRoom: Room\) => targetRoom\.on\(RoomEvent\.Disconnected, async \(\) => \{([\s\S]*?)\n      \}\);/,
  )?.[1];
  assert.ok(handlerBody, "disconnect handler must be exercised");
  const run = new Function(
    "targetRoom", "roomRef", "intentionalEndRef", "settleClosed", "clearAudioElements",
    "setPeerSpeaking", "setMicSpeaking",
    `return (async () => {
      let startupFailed = false, startupComplete = true, startupDisconnected = false;
      let reconnecting = false, reconnectAttempts = 0;
      const sessionStartRef = { current: 1 };
      const MAX_RECONNECT = 0;
      ${handlerBody}
    })();`,
  );
  return {
    state, roomRef, activeRoom, abandonedRoom,
    emit(target, intentional = false) {
      return run(target, roomRef, { current: intentional },
        async () => { state.settled++; }, () => { state.cleared++; }, () => {}, () => {});
    },
  };
}

test("a delayed disconnect from the old room cannot end its replacement", async () => {
  const h = disconnectedHarness(true);
  await h.emit(h.abandonedRoom);
  assert.equal(h.roomRef.current, h.activeRoom);
  assert.deepEqual(h.state, { settled: 0, cleared: 0 });
});

test("the active room may still close if reconnect is unavailable", async () => {
  const h = disconnectedHarness(true);
  await h.emit(h.activeRoom);
  assert.equal(h.roomRef.current, null);
  assert.deepEqual(h.state, { settled: 1, cleared: 1 });
});

test("an intentional hangup still settles the session after the reference is cleared", async () => {
  const h = disconnectedHarness(false);
  await h.emit(h.activeRoom, true);
  assert.deepEqual(h.state, { settled: 1, cleared: 0 });
});
