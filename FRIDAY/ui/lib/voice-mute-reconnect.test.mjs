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


function mediaHarness() {
  const turns = [];
  const speaking = [];
  const blocked = [];
  const children = [];
  const roomRef = { current: null };
  const connectingRoomRef = { current: null };
  const intentionalEndRef = { current: false };
  const production = body(
    "      const bindRoomMediaHandlers = (targetRoom: Room) => {",
    "\n      };\n\n      let reconnectAttempts",
  ).replace("(track: Track)", "(track)").replace(" as HTMLAudioElement", "")
    .replace(/ as \{[\s\S]*?\n            \};/, ";")
    .replace("(_quality: unknown, participant: unknown)", "(_quality, participant)")
    .replace(/ as\n            \| \{ isLocal[\s\S]*?\| undefined;/, ";");
  const bind = new Function(
    "targetRoom", "roomRef", "connectingRoomRef", "intentionalEndRef", "Track", "RoomEvent",
    "document", "setAudioBlocked", "onLiveTurn", "resolveTranscriptSpeaker",
    "lastActivityRef", "lastVoiceRef", "setPeerSpeaking", "setMicSpeaking", "setMessage",
    "USER_TRANSCRIPT_TOPIC", production,
  );
  const makeRoom = () => {
    const handlers = new Map();
    const room = {
      on(event, fn) { handlers.set(event, fn); },
      emit(event, ...args) { handlers.get(event)(...args); },
      attempts: 0,
      async startAudio() { this.attempts++; },
    };
    bind(room, roomRef, connectingRoomRef, intentionalEndRef, { Kind: { Audio: "audio" } },
      new Proxy({}, { get: (_, event) => event }), { body: { appendChild: (el) => children.push(el) } },
      (v) => blocked.push(v), (turn) => turns.push(turn), () => ({ role: "agent", label: "FRIDAY" }),
      { current: 0 }, { current: 0 }, (v) => speaking.push(v), () => {}, () => {}, "test-owner-transcript");
    return room;
  };
  const fixtureTrack = () => {
    let reject;
    const element = { setAttribute() {}, play: () => new Promise((_, fail) => { reject = fail; }) };
    return { kind: "audio", attachedElements: [], attach: () => element,
      failPlay: () => reject(new Error("autoplay blocked")) };
  };
  return { turns, speaking, blocked, children, roomRef, connectingRoomRef, intentionalEndRef, makeRoom, fixtureTrack };
}

test("only the current voice room can add Telugu or English turns and speaking state", () => {
  const h = mediaHarness();
  const original = h.makeRoom();
  const replacement = h.makeRoom();
  h.connectingRoomRef.current = original;
  original.emit("TranscriptionReceived", [{ id: "te", text: "నమస్కారం", final: true }]);
  h.roomRef.current = replacement;
  h.connectingRoomRef.current = null;
  original.emit("TranscriptionReceived", [{ id: "late", text: "old turn", final: true }]);
  original.emit("DataReceived", new TextEncoder().encode('{"id":"late-data","text":"old"}'), null, null, "test-owner-transcript");
  original.emit("ActiveSpeakersChanged", [{ identity: "old-agent" }]);
  replacement.emit("TranscriptionReceived", [{ id: "en", text: "I’m back.", final: true }]);
  replacement.emit("ActiveSpeakersChanged", [{ identity: "current-agent" }]);
  h.intentionalEndRef.current = true;
  replacement.emit("TranscriptionReceived", [{ id: "ended", text: "after hangup", final: true }]);
  assert.deepEqual(h.turns.map(({id, text}) => [id, text]), [["te", "నమస్కారం"], ["en", "I’m back."]]);
  assert.deepEqual(h.speaking, [true]);
});

test("stale audio cannot attach or change the replacement room’s playback prompt", async () => {
  const h = mediaHarness();
  const original = h.makeRoom();
  const replacement = h.makeRoom();
  const inFlight = h.fixtureTrack();
  h.roomRef.current = original;
  original.emit("TrackSubscribed", inFlight);
  h.roomRef.current = replacement;
  original.emit("TrackSubscribed", h.fixtureTrack());
  inFlight.failPlay();
  await Promise.resolve();
  assert.equal(h.children.length, 1);
  assert.deepEqual(h.blocked, []);
  assert.equal(original.attempts, 0);

  const current = h.fixtureTrack();
  replacement.emit("TrackSubscribed", current);
  current.failPlay();
  await Promise.resolve();
  assert.equal(h.children.length, 2);
  assert.deepEqual(h.blocked, [true]);
  assert.equal(replacement.attempts, 1);
});
