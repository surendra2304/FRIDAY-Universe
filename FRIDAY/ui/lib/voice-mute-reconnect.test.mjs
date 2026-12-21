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
