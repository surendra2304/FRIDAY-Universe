import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import * as nodeModule from "node:module";
import { test } from "node:test";

const source = readFileSync(process.argv[2] ?? new URL("../components/VoiceCall.tsx", import.meta.url), "utf8");

// Execute the production callbacks without a browser, microphone, or LiveKit server.
function body(start, end) {
  assert.ok(source.includes(start) && source.includes(end));
  return source.slice(source.indexOf(start) + start.length, source.indexOf(end, source.indexOf(start) + start.length));
}

function setup() {
  const state = { muted: false, micSpeaking: true, message: '' };
  const refs = { roomRef: { current: null }, mutedRef: { current: false }, muteChangeRef: { current: 0 }, mutePendingRoomRef: { current: null } };
  const actions = [];
  let reject, resolve;
  const stale = { localParticipant: { setMicrophoneEnabled: (on, options) => {
    actions.push(["old", on, options]);
    return new Promise((ok, fail) => { resolve = ok; reject = fail; });
  } } };
  const fresh = { localParticipant: { setMicrophoneEnabled: async (on, options) => {
    actions.push(["new", on, options]);
  } } };
  refs.roomRef.current = stale;
  const capture = { noiseSuppression: true, echoCancellation: true, autoGainControl: true };
  const setter = (v) => { state.muted = v; };
  const toggle = new Function("roomRef", "mutedRef", "muteChangeRef", "mutePendingRoomRef", "muted", "setMuted", "status", "setMicSpeaking", "setMessage",
    source.match(/const toggleMute = useCallback\(\(\) => \{([\s\S]*?)\n  \}, \[/)[1]);
  const reconnectFragment = source.includes("let attemptRoom")
    ? "if (!mutedRef.current) {" + body("              if (!mutedRef.current) {", "\n              if (!ownsCall() || intentionalEndRef.current) return;")
    : body("                return;\n              }\n", "\n              if (intentionalEndRef.current) {\n                await fresh.disconnect();\n                if (connectingRoomRef.current === fresh) connectingRoomRef.current = null;\n                return;\n              }\n              if (fresh.state");
  const reconnect = new Function("fresh", "mutedRef", "MIC_CAPTURE_OPTIONS", "return (async () => {" + reconnectFragment + "})();");
  return {
    actions, state, refs, capture,
    toggle() { toggle(refs.roomRef, refs.mutedRef, refs.muteChangeRef, refs.mutePendingRoomRef, state.muted, setter, "connected", (v) => { state.micSpeaking = v; }, (v) => { state.message = typeof v === 'function' ? v(state.message) : v; }); },
    async reconnect() { await reconnect(fresh, refs.mutedRef, capture); refs.roomRef.current = fresh; state.message = ""; },
    reject() { reject(new Error("old room gone")); },
    resolve() { resolve(); },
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
  )?.[1]?.replace("let attemptRoom: Room | null", "let attemptRoom");
  assert.ok(handlerBody, "disconnect handler must be exercised");
  const run = new Function(
    "targetRoom", "roomRef", "intentionalEndRef", "settleClosed", "clearAudioElements",
    "setPeerSpeaking", "setMicSpeaking",
    `return (async () => {
      const ownsCall = () => true;
      let startupFailed = false, startupComplete = true, startupDisconnected = false;
      let reconnecting = false, reconnectAttempts = 0;
      const sessionStartRef = { current: 1 };
      const lastActivityRef = { current: 1 };
      const IDLE_TIMEOUT_MS = 3 * 60_000;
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
  const micSpeaking = [];
  const mutedRef = { current: false };
  const blocked = [];
  const children = [];
  const roomRef = { current: null };
  const connectingRoomRef = { current: null };
  const intentionalEndRef = { current: false };
  const lastActivityRef = { current: 0 };
  const lastVoiceRef = { current: 0 };
  const clock = { now: 0 };
  const production = body(
    "      const bindRoomMediaHandlers = (targetRoom: Room) => {",
    "\n      };\n\n      let reconnectAttempts",
  ).replace("(track: Track)", "(track)").replace(" as HTMLAudioElement", "").replace("new WeakMap<Track, HTMLAudioElement>()", "new WeakMap()")
    .replace(/ as \{[\s\S]*?\n            \};/, ";")
    .replace("(_quality: unknown, participant: unknown)", "(_quality, participant)")
    .replace(/ as\n            \| \{ isLocal[\s\S]*?\| undefined;/, ";");
  const bind = new Function(
    "targetRoom", "roomRef", "connectingRoomRef", "intentionalEndRef", "Track", "RoomEvent",
    "document", "setAudioBlocked", "onLiveTurn", "resolveTranscriptSpeaker",
    "lastActivityRef", "lastVoiceRef", "setPeerSpeaking", "setMicSpeaking", "setMessage",
    "USER_TRANSCRIPT_TOPIC", "Date", "mutedRef",
    "let lastRtt = null, lastLoss = null;\n" + production + "\nreturn () => ({ lastRtt, lastLoss });",
  );
  const makeRoom = () => {
    const handlers = new Map();
    const room = {
      on(event, fn) { handlers.set(event, fn); },
      emit(event, ...args) { handlers.get(event)(...args); },
      attempts: 0,
      canPlaybackAudio: true,
      async startAudio() { this.attempts++; },
    };
    room.diagnostics = bind(room, roomRef, connectingRoomRef, intentionalEndRef, { Kind: { Audio: "audio" } },
      new Proxy({}, { get: (_, event) => event }), { body: { appendChild: (el) => { el.isConnected = true; children.push(el); } } },
      (v) => blocked.push(v), (turn) => turns.push(turn), () => ({ role: "friday", label: "FRIDAY" }),
      lastActivityRef, lastVoiceRef, (v) => speaking.push(v), (v) => micSpeaking.push(v), () => {}, "test-owner-transcript",
      { now: () => clock.now }, mutedRef);
    return room;
  };
  const fixtureTrack = () => {
    let resolve, reject;
    const element = { isConnected: false, setAttribute() {}, remove() { this.isConnected = false; }, play: () => new Promise((ready, fail) => { resolve = ready; reject = fail; }) };
    return { kind: "audio", attachedElements: [], attach: () => element, detach: (owned) => owned ? owned : [element],
      startPlayback: () => resolve(), failPlay: () => reject(new Error("autoplay blocked")) };
  };
  return { turns, speaking, micSpeaking, mutedRef, blocked, children, roomRef, connectingRoomRef, intentionalEndRef,
    makeRoom, fixtureTrack, lastActivityRef, lastVoiceRef, clock };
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
  assert.deepEqual(h.turns.map(({ text }) => text), ["నమస్కారం", "I’m back."]);
  assert.notEqual(h.turns[0].id, h.turns[1].id);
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


function retryHarness({ outcomes, muted = false, replaceCall = false, ageMs = 0, onBackoff, idleAgeMs = 0, connectDelayMs = 0, micDelayMs = 0 }) {
  const state = { attempted: 0, disconnected: 0, publishedMic: 0, settled: 0, delays: [] };
  const roomRef = { current: {} };
  const connectingRoomRef = { current: null };
  const intentionalEndRef = { current: false };
  const anotherCall = {};
  const initialConnectionTime = 1_000_000;
  const connectedAtRef = {current: initialConnectionTime};
  let clock = initialConnectionTime + ageMs;
  const lastActivityRef = {current: clock - idleAgeMs};
  let owns = true;
  class Room {
    state = "disconnected";
    localParticipant = { setMicrophoneEnabled: async () => { state.publishedMic++; clock += micDelayMs; } };
    async startAudio() {}
    async connect() {
      clock += connectDelayMs;
      const ok = outcomes[state.attempted++];
      if (!ok) throw new Error("synthetic reconnect failure");
      this.state = "connected";
    }
    async disconnect() { state.disconnected++; }
  }
  const handler = source.match(
    /const bindDisconnectHandler = \(targetRoom: Room\) => targetRoom\.on\(RoomEvent\.Disconnected, async \(\) => \{([\s\S]*?)\n      \}\);/,
  )?.[1].replace("let attemptRoom: Room | null", "let attemptRoom");
  const run = new Function("targetRoom", "roomRef", "connectingRoomRef", "intentionalEndRef", "Room",
    "window", "state", "ownsCall", "mutedRef", "Date", "connectedAtRef", "lastActivityRef", `return (async () => {
      const sessionStartRef = {current: Date.now()};
      const ConnectionState = { Connected: "connected" };
      const body = { server_url: "synthetic", token: "synthetic" };
      const MIC_CAPTURE_OPTIONS = {};
      const MAX_RECONNECT = 2, IDLE_TIMEOUT_MS = 120000, HARD_CAP_MS = 30 * 60_000;
      const noop = () => {};
      const settleClosed = async () => { state.settled++; };
      const clearAudioElements = noop, setPeerSpeaking = noop, setMicSpeaking = noop;
      const setStatus = noop, setMessage = noop, bindRoomMediaHandlers = noop, bindDisconnectHandler = noop;
      let reconnecting = false, reconnectAttempts = 0;
      let startupFailed = false, startupComplete = true, startupDisconnected = false;
      ${handler}
    })();`);
  const window = { setTimeout(resolve, delay) {
    state.delays.push(delay);
    clock += delay;
    if (replaceCall) { owns = false; connectingRoomRef.current = anotherCall; }
    onBackoff?.(() => { intentionalEndRef.current = true; });
    resolve();
  }};
  return { state, anotherCall, roomRef, connectingRoomRef, connectedAtRef, initialConnectionTime, lastActivityRef,
    run: () => run(roomRef.current, roomRef, connectingRoomRef, intentionalEndRef, Room,
      window, state, () => owns, { current: muted }, { now: () => clock }, connectedAtRef, lastActivityRef) };
}

test("a failed first reconnect retries once and recovers without publishing a muted mic", async () => {
  const h = retryHarness({ outcomes: [false, true], muted: true });
  await h.run();
  assert.deepEqual(h.state.delays, [1000, 2000]);
  assert.equal(h.state.attempted, 2);
  assert.equal(h.state.publishedMic, 0);
  assert.equal(h.state.disconnected, 1);
  assert.equal(h.state.settled, 0);
  assert.equal(h.roomRef.current.state, "connected");
});

test("two failed reconnects stop and settle once", async () => {
  const h = retryHarness({ outcomes: [false, false] });
  await h.run();
  assert.equal(h.state.attempted, 2);
  assert.equal(h.state.disconnected, 2);
  assert.equal(h.state.settled, 1);
  assert.equal(h.connectingRoomRef.current, null);
});

test("a retry whose owner has started a new call cannot connect or clear that new room", async () => {
  const h = retryHarness({ outcomes: [true], replaceCall: true });
  await h.run();
  assert.equal(h.state.attempted, 0);
  assert.equal(h.state.settled, 0);
  assert.equal(h.connectingRoomRef.current, h.anotherCall);
});


function startupHarness() {
  const rooms = [];
  const responses = [];
  const state = { status: "idle", connects: 0, mic: 0 };
  const refs = Object.fromEntries([
    "connectingRoomRef", "roomRef", "intentionalEndRef", "mutedRef",
    "callGenerationRef", "connectedAtRef", "lastActivityRef", "sessionIdRef",
    "sessionStartRef",
  ].map(name => [name, { current: null }]));
  refs.callGenerationRef.current = 0;
  class Room {
    constructor() { rooms.push(this); }
    disconnects = 0;
    localParticipant = { setMicrophoneEnabled: async () => { state.mic++; } };
    async startAudio() {}
    on() {}
    async connect() { state.connects++; if (this.connectError) throw this.connectError; }
    async disconnect() { this.disconnects++; if (this.cleanup) await this.cleanup; }
  }
  const noop = () => {};
  const context = {
    ...refs,
    Room,
    RoomEvent: {},
    status: "idle", // the status captured by a render, before React commits another render
    clearAudioElements: noop,
    setStatus: v => { state.status = v; },
    setMuted: noop, setMessage: noop, setPeerSpeaking: noop, setMicSpeaking: noop,
    setAudioBlocked: noop, setSeconds: noop,
    requestJson: () => new Promise(resolve => responses.push(resolve)),
  };
  const stripTypes = nodeModule.stripTypeScriptTypes ?? (text => {
    const ts = nodeModule.createRequire(import.meta.url)("typescript");
    return ts.transpileModule(text, { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText;
  });
  const start = new Function(...Object.keys(context), "return " + stripTypes(
    body("  async function startCall() {", "\n  }\n\n  return (")
      .replace(/^/, "(async () => {") + "\n})();",
  ));
  const end = new Function(...Object.keys(context), body(
    '(note: string = "Line closed. The room is yours again.") => {', "\n    },\n    [clearAudioElements]",
  ).replace("setMessage(note);", 'setMessage("closed");'));
  return { rooms, responses, state,
    start: () => start(...Object.values(context)),
    end: () => end(...Object.values(context)),
    resolve: index => responses[index]({ server_url: "fixture", token: "fixture" }),
  };
}

test("hang-up closes the pending room before the join request returns", async () => {
  const h = startupHarness();
  const opened = h.start();
  h.end();
  assert.equal(h.rooms[0].disconnects, 1);
  h.resolve(0);
  await opened;
  assert.deepEqual(h.state, { status: "idle", connects: 0, mic: 0 });
});

test("two immediate starts open only one room and publish the mic once", async () => {
  const h = startupHarness();
  const opened = h.start();
  const duplicate = h.start();
  assert.equal(h.responses.length, 1);
  h.resolve(0);
  await Promise.all([opened, duplicate]);
  assert.equal(h.rooms.length, 1);
  assert.deepEqual(h.state, { status: "connected", connects: 1, mic: 1 });
});

test("unsubscribing pending audio does not show an autoplay warning in the same room", async () => {
  const h = mediaHarness();
  const room = h.makeRoom();
  h.roomRef.current = room;
  const pending = h.fixtureTrack();
  room.emit("TrackSubscribed", pending);
  room.emit("TrackUnsubscribed", pending);
  pending.failPlay();
  await Promise.resolve();
  assert.equal(h.children[0].isConnected, false);
  assert.deepEqual(h.blocked, []);
  assert.equal(room.attempts, 0);
});


test("a recovered call keeps the original clock rather than renewing its budget", async () => {
  const h = retryHarness({ outcomes: [true], ageMs: 20 * 60_000 });
  await h.run();
  assert.equal(h.roomRef.current.state, "connected");
  assert.equal(h.connectedAtRef.current, h.initialConnectionTime);
});

test("a retry does not reopen the mic once the 30-minute call budget expires in backoff", async () => {
  const h = retryHarness({ outcomes: [true], ageMs: 30 * 60_000 - 999 });
  await h.run();
  assert.deepEqual(h.state.delays, [1000]);
  assert.equal(h.state.attempted, 0);
  assert.equal(h.state.publishedMic, 0);
  assert.equal(h.state.settled, 1);
});


test("only the current room may show or clear the browser audio prompt", () => {
  const h = mediaHarness();
  const first = h.makeRoom(), current = h.makeRoom();
  h.roomRef.current = first;
  first.canPlaybackAudio = false;
  first.emit("AudioPlaybackStatusChanged");
  h.roomRef.current = current;
  first.canPlaybackAudio = true;
  first.emit("AudioPlaybackStatusChanged");
  current.canPlaybackAudio = true;
  current.emit("AudioPlaybackStatusChanged");
  assert.deepEqual(h.blocked, [true, false]);
});

test("the enable-audio gesture retries browser sound in the existing room only", async () => {
  const audioStates = [];
  let resolve;
  let reject;
  let starts = 0;
  const room = { canPlaybackAudio: false, startAudio: () => {
    starts++;
    return new Promise((ok, fail) => { resolve = ok; reject = fail; });
  } };
  const roomRef = {current: room}, connectingRoomRef = {current: null}, intentionalEndRef = {current: false};
  const click = new Function("roomRef", "connectingRoomRef", "intentionalEndRef", "setAudioBlocked",
    body("  const enablePlayback = useCallback(() => {", "\n  }, []);"));
  const press = () => click(roomRef, connectingRoomRef, intentionalEndRef, v => audioStates.push(v));

  press();
  assert.equal(starts, 1); // startAudio is invoked in the same event, before yielding
  reject(new Error("still blocked"));
  await Promise.resolve();
  assert.deepEqual(audioStates, []);

  press();
  room.canPlaybackAudio = true;
  resolve();
  await Promise.resolve();
  assert.deepEqual(audioStates, [false]);
  assert.equal(roomRef.current, room);

  press();
  roomRef.current = {};
  resolve();
  await Promise.resolve();
  assert.deepEqual(audioStates, [false]);
});


// Evaluate the condition and click expression from the actual JSX control,
// then drive the same opening/closing callbacks used by that control.
function cancelCallControl(status, endCall) {
  const control = source.match(/\{(status === "connecting") && \(\s*<button\s+type="button"\s+className="voice-mute"\s+onClick=\{([^\n]+)\}\s*>\s*<PhoneOff[^>]+\/> Cancel call/);
  assert.ok(control, "a cancellation control must be wired during connection");
  return new Function("status", "endCall", `return ${control[1]} ? (${control[2]}) : null;`)(status, endCall);
}

test("Cancel call is actionable while opening and leaves no later mic publish", async () => {
  const h = startupHarness();
  const opening = h.start();
  cancelCallControl(h.state.status, h.end)();
  assert.equal(h.state.status, "idle");
  assert.equal(h.rooms[0].disconnects, 1);
  // A new call is still usable, even if the cancelled token arrives late.
  const next = h.start();
  h.resolve(0);
  await opening;
  assert.equal(h.state.connects, 0);
  h.resolve(1);
  await next;
  assert.deepEqual(h.state, { status: "connected", connects: 1, mic: 1 });
  assert.equal(cancelCallControl(h.state.status, h.end), null);
});

test("Cancel call during reconnect backoff prevents another room or mic publish", async () => {
  const h = retryHarness({ outcomes: [true], onBackoff: end => cancelCallControl("connecting", end)() });
  await h.run();
  assert.deepEqual(h.state.delays, [1000]);
  assert.equal(h.state.attempted, 0);
  assert.equal(h.state.publishedMic, 0);
  assert.equal(h.connectingRoomRef.current, null);
});


test("the quiet deadline expiring during backoff does not open another room", async () => {
  const h = retryHarness({ outcomes: [true], idleAgeMs: 120_000 - 1_000 });
  await h.run();
  assert.deepEqual(h.state.delays, [1000]);
  assert.equal(h.state.attempted, 0);
  assert.equal(h.state.publishedMic, 0);
  assert.equal(h.state.settled, 1);
});

test("the quiet deadline expiring during connect never publishes a mic", async () => {
  const h = retryHarness({ outcomes: [true], idleAgeMs: 118_000, connectDelayMs: 1_001 });
  await h.run();
  assert.equal(h.state.attempted, 1);
  assert.equal(h.state.publishedMic, 0);
  assert.equal(h.state.disconnected, 1);
  assert.equal(h.state.settled, 1);
});

test("a reconnect that finishes mic setup after the quiet deadline closes its room", async () => {
  const h = retryHarness({ outcomes: [true], idleAgeMs: 118_000, micDelayMs: 1_001 });
  await h.run();
  assert.equal(h.state.attempted, 1);
  assert.equal(h.state.publishedMic, 1);
  assert.equal(h.state.disconnected, 1);
  assert.equal(h.state.settled, 1);
  assert.equal(h.roomRef.current, null);
});


test("an opening failure unlocks the call while its own transport is still cleaning up", async () => {
  const h = startupHarness();
  const first = h.start();
  h.rooms[0].connectError = new Error("signaling stopped");
  let finishCleanup;
  h.rooms[0].cleanup = new Promise(resolve => { finishCleanup = resolve; });
  h.resolve(0);
  try {
    await new Promise(resolve => setImmediate(resolve));
    assert.equal(h.rooms[0].disconnects, 1);
    assert.equal(h.state.status, "error");
    assert.equal(h.state.mic, 0);
    const second = h.start();
    h.resolve(1);
    await second;
    assert.equal(h.state.status, "connected");
    assert.equal(h.state.mic, 1);
  } finally {
    finishCleanup();
    await first;
  }
  assert.equal(h.state.status, "connected");
  assert.equal(h.rooms[1].disconnects, 0);
});


test("a genuine speech-to-silence transition starts the quiet period only once", () => {
  const h = mediaHarness();
  const room = h.makeRoom();
  h.roomRef.current = room;
  h.clock.now = 100;
  room.emit("ActiveSpeakersChanged", [{ identity: "owner-fixture" }]);
  assert.equal(h.lastActivityRef.current, 100);
  assert.equal(h.lastVoiceRef.current, 100);
  h.clock.now = 4_100;
  room.emit("ActiveSpeakersChanged", []);
  assert.equal(h.lastActivityRef.current, 4_100);
  assert.equal(h.lastVoiceRef.current, 100);
  h.clock.now = 24_100;
  room.emit("ActiveSpeakersChanged", []);
  room.emit("ActiveSpeakersChanged", [{}]);
  assert.equal(h.lastActivityRef.current, 4_100);
});

test("empty updates in a replacement room do not inherit the old room's speaking state", () => {
  const h = mediaHarness();
  const old = h.makeRoom(), fresh = h.makeRoom();
  h.roomRef.current = old;
  h.clock.now = 100;
  old.emit("ActiveSpeakersChanged", [{ identity: "friday-agent" }]);
  assert.equal(h.lastActivityRef.current, 100);
  h.roomRef.current = fresh;
  h.clock.now = 4_100;
  old.emit("ActiveSpeakersChanged", []);
  fresh.emit("ActiveSpeakersChanged", []);
  assert.equal(h.lastActivityRef.current, 100);
  h.clock.now = 8_100;
  fresh.emit("ActiveSpeakersChanged", [{ identity: "friday-agent" }]);
  assert.equal(h.lastActivityRef.current, 8_100);
});


test("a quiet successful reconnect keeps the existing idle deadline", async () => {
  const h = retryHarness({ outcomes: [true], ageMs: 121_000, idleAgeMs: 118_000 });
  const lastSpeech = h.lastActivityRef.current;
  await h.run();
  assert.equal(h.roomRef.current.state, "connected");
  assert.equal(h.state.publishedMic, 1);
  assert.equal(h.lastActivityRef.current, lastSpeech);
});

test("owner and FRIDAY captions with the same source ID stay separate", () => {
  const h = mediaHarness();
  const room = h.makeRoom();
  h.roomRef.current = room;
  const owner = (text, final) => room.emit("DataReceived",
    new TextEncoder().encode(JSON.stringify({ id: "shared", text, final })),
    null, null, "test-owner-transcript");
  owner("నా ప్రశ్న", false);
  room.emit("TranscriptionReceived", [{ id: "shared", text: "My answer", final: true }]);
  owner("నా ప్రశ్న ఏమిటి?", true);
  assert.equal(h.turns[0].id, h.turns[2].id);
  assert.notEqual(h.turns[0].id, h.turns[1].id);
});

test("two participants with the same role can reuse a segment ID without merging captions", () => {
  const h = mediaHarness();
  const room = h.makeRoom();
  h.roomRef.current = room;
  const firstSpeaker = { identity: "guest-1", name: "Guest" };
  const secondSpeaker = { identity: "guest-2", name: "Guest" };
  const caption = (participant, text, final) => room.emit(
    "TranscriptionReceived", [{ id: "first", text, final }], participant,
  );
  caption(firstSpeaker, "నా", false);
  caption(secondSpeaker, "Hello.", true);
  caption(firstSpeaker, "నా ప్రశ్న.", true);
  assert.equal(h.turns.length, 3);
  assert.equal(h.turns[0].role, h.turns[1].role);
  assert.notEqual(h.turns[0].id, h.turns[1].id);
  assert.equal(h.turns[0].id, h.turns[2].id);
});

test("quality updates cannot change diagnostics after room replacement or hang-up", () => {
  const h = mediaHarness();
  const old = h.makeRoom(), replacement = h.makeRoom();
  const quality = (room, rtt, loss) =>
    room.emit("ConnectionQualityChanged", "good", { isLocal: true, connectionQuality: { rtt, loss } });
  h.roomRef.current = old;
  quality(old, 90, 0.04);
  assert.deepEqual(old.diagnostics(), { lastRtt: 90, lastLoss: 4 });
  h.roomRef.current = replacement;
  quality(old, 980, 0.9);
  assert.deepEqual(old.diagnostics(), { lastRtt: 90, lastLoss: 4 });
  quality(replacement, 42, 0.02);
  assert.deepEqual(replacement.diagnostics(), { lastRtt: 42, lastLoss: 2 });
  h.intentionalEndRef.current = true;
  quality(replacement, 280, 0.2);
  assert.deepEqual(replacement.diagnostics(), { lastRtt: 42, lastLoss: 2 });
});

test("non-finite latency is ignored without erasing valid voice diagnostics", () => {
  const h = mediaHarness();
  const room = h.makeRoom();
  h.roomRef.current = room;
  for (const rtt of [42, Infinity, NaN]) {
    room.emit("ConnectionQualityChanged", "good", {
      isLocal: true, connectionQuality: { rtt, fractionLost: 0 },
    });
  }
  assert.deepEqual(room.diagnostics(), { lastRtt: 42, lastLoss: 0 });
});

test("pressing mute immediately clears the visible microphone activity", async () => {
  const h = setup();
  h.toggle();
  assert.equal(h.state.muted, true);
  assert.equal(h.state.micSpeaking, false);
  h.reject();
  await Promise.resolve();
  await Promise.resolve();
});

test("delayed owner activity while muted cannot light up the mic or refresh speech time", () => {
  const h = mediaHarness();
  const room = h.makeRoom();
  const owner = { identity: "owner-fixture" };
  h.roomRef.current = room;
  h.mutedRef.current = true;
  h.clock.now = 100;
  room.emit("ActiveSpeakersChanged", [owner]);
  assert.equal(h.micSpeaking.at(-1), false);
  assert.equal(h.lastVoiceRef.current, 0);
  assert.equal(h.lastActivityRef.current, 0);

  h.clock.now = 200;
  room.emit("ActiveSpeakersChanged", [owner, { identity: "friday-agent" }]);
  assert.equal(h.micSpeaking.at(-1), false);
  assert.equal(h.speaking.at(-1), true);
  assert.equal(h.lastVoiceRef.current, 200);

  h.mutedRef.current = false;
  h.clock.now = 300;
  room.emit("ActiveSpeakersChanged", [owner]);
  assert.equal(h.micSpeaking.at(-1), true);
  assert.equal(h.lastVoiceRef.current, 300);
});

test("successful playback on the reconnected room clears the blocked audio prompt", async () => {
  const h = mediaHarness();
  const original = h.makeRoom(), replacement = h.makeRoom();
  h.roomRef.current = original;
  original.canPlaybackAudio = false;
  original.emit("AudioPlaybackStatusChanged");
  h.roomRef.current = replacement;
  const restored = h.fixtureTrack();
  replacement.emit("TrackSubscribed", restored);
  restored.startPlayback();
  await Promise.resolve();
  assert.deepEqual(h.blocked, [true, false]);
});

test("late playback from an old room or detached track does not clear a current block", async () => {
  const h = mediaHarness();
  const original = h.makeRoom(), replacement = h.makeRoom();
  const outdated = h.fixtureTrack(), detached = h.fixtureTrack();
  h.roomRef.current = original;
  original.emit("TrackSubscribed", outdated);
  h.roomRef.current = replacement;
  replacement.canPlaybackAudio = false;
  replacement.emit("AudioPlaybackStatusChanged");
  replacement.emit("TrackSubscribed", detached);
  replacement.emit("TrackUnsubscribed", detached);
  outdated.startPlayback();
  detached.startPlayback();
  await Promise.resolve();
  assert.deepEqual(h.blocked, [true]);
});

test("sustained speech stays connected but never extends the hard cap", () => {
  const effect = body(
    "  /* Call clock and the two self-rest rules. */\n",
    "\n  /* Teardown on unmount. */",
  );
  const runEffect = new Function(
    "useEffect", "status", "window", "Date", "setSeconds", "connectedAtRef", "lastActivityRef",
    "endCall", "IDLE_TIMEOUT_MS", "HARD_CAP_MS", "peerSpeaking", "micSpeaking", "mutedRef", effect,
  );
  const check = (now, peer, mic, muted, lastActivity, want) => {
    const ended = [];
    let seconds;
    runEffect(
      (cb) => cb(), "connected", { setInterval: fn => fn(), clearInterval: () => {} },
      { now: () => now }, v => { seconds = v; }, { current: 0 }, { current: lastActivity },
      note => ended.push(note), 180_000, 1_800_000, peer, mic, { current: muted },
    );
    assert.equal(seconds, Math.floor(now / 1000));
    assert.equal(ended.length, want ? 1 : 0);
    if (want) assert.match(ended[0], want);
  };
  check(181_000, true, false, true, 0);
  check(181_000, false, true, false, 0);
  check(181_000, false, true, true, 0, /quiet minutes/);
  check(181_000, false, false, false, 181_000);
  check(362_000, false, false, false, 181_000, /quiet minutes/);
  check(1_801_000, true, true, false, 0, /is the cap/);
});

test("malformed transcript segments cannot overwrite a legitimate Telugu or English turn", () => {
  const h = mediaHarness();
  const room = h.makeRoom();
  h.roomRef.current = room;
  const participant = {identity: "friday-agent"};
  const sdk = (...segments) => room.emit("TranscriptionReceived", segments, participant);
  const owner = (turn) => room.emit("DataReceived", new TextEncoder().encode(JSON.stringify(turn)),
    participant, null, "test-owner-transcript");
  sdk({id: " ", text: "missing identifier", final: true},
      {id: null, text: "missing identifier", final: true},
      {id: "sdk", text: 42, final: true},
      {id: "sdk", text: "   ", final: true},
      {id: "sdk", text: "నమస్కారం", final: true});
  owner({id: "", text: "missing identifier", final: true});
  owner({id: " ", text: "missing identifier", final: true});
  owner({id: "owner", text: "   ", final: true});
  owner({id: "owner", text: "Hello", final: true});
  assert.deepEqual(h.turns.map(turn => turn.text), ["నమస్కారం", "Hello"]);
});

test("a failed mute visibly warns that the microphone may still be open", async () => {
  const h = setup();
  h.toggle();
  h.reject();
  await Promise.resolve();
  await Promise.resolve();
  assert.equal(h.state.muted, false);
  assert.match(h.state.message, /microphone may still be on/i);
});

test("a rejected mute from an abandoned room cannot show a current privacy warning", async () => {
  const h = setup();
  h.toggle();
  await h.reconnect();
  h.reject();
  await Promise.resolve();
  await Promise.resolve();
  assert.equal(h.state.muted, true);
  assert.equal(h.state.message, "");
});

test("a successful mute retry replaces its earlier failure warning", async () => {
  const h = setup();
  h.toggle();
  h.reject();
  await Promise.resolve();
  await Promise.resolve();
  await Promise.resolve();
  assert.match(h.state.message, /microphone may still be on/i);
  h.toggle();
  h.resolve();
  await Promise.resolve();
  assert.equal(h.state.message, "Microphone muted.");
  assert.equal(h.state.muted, true);
});

test("rapid mute clicks cannot overlap SDK requests or falsely confirm privacy", async () => {
  const h = setup();
  h.toggle();
  h.toggle();
  assert.deepEqual(h.actions.map(([room,on]) => [room,on]), [["old",false]]);
  assert.match(h.state.message, /muting microphone/i);
  assert.equal(h.refs.mutePendingRoomRef.current, h.refs.roomRef.current);
  assert.match(source, /disabled=\{mutePending\}/);
  assert.match(source, /aria-pressed=\{confirmedMuted\}/);
  h.reject();
  await Promise.resolve();
  await Promise.resolve();
  assert.equal(h.state.muted,false);
  assert.match(h.state.message,/microphone may still be on/i);
  h.toggle();
  h.resolve();
  await Promise.resolve();
  await Promise.resolve();
  assert.equal(h.state.muted,true);
  assert.equal(h.state.message,"Microphone muted.");
  assert.equal(h.refs.mutePendingRoomRef.current, null);
});

test("malformed transcription batches and final markers cannot create phantom turns", () => {
  const h = mediaHarness();
  const room = h.makeRoom();
  h.roomRef.current = room;
  const participant = {identity: "friday-agent"};
  for (const payload of [null, undefined, {}, "not a batch"]) {
    assert.doesNotThrow(() => room.emit("TranscriptionReceived", payload, participant));
  }
  for (const final of ["true", 1, null, undefined]) {
    room.emit("TranscriptionReceived", [{id:"sdk", text:"not a verified turn", final}], participant);
    room.emit("DataReceived", new TextEncoder().encode(JSON.stringify({id:"owner",text:"not a verified turn",final})), participant, null, "test-owner-transcript");
  }
  assert.equal(h.turns.length, 0);
  room.emit("TranscriptionReceived", [{id:"sdk", text:"నమస్కారం", final:false}], participant);
  room.emit("TranscriptionReceived", [{id:"sdk", text:"నమస్కారం", final:true}], participant);
  room.emit("DataReceived", new TextEncoder().encode(JSON.stringify({id:"owner",text:"Hello",final:true})), participant, null, "test-owner-transcript");
  assert.deepEqual(h.turns.map(turn => [turn.text, turn.final]), [["నమస్కారం",false],["నమస్కారం",true],["Hello",true]]);
});

test("malformed speaker batches cannot crash or reset the real activity state", () => {
  const h = mediaHarness();
  const room = h.makeRoom();
  h.roomRef.current = room;
  room.emit("ActiveSpeakersChanged", [{identity: "friday-agent"}]);
  const count = h.speaking.length;
  assert.equal(h.speaking.at(-1), true);
  for (const malformed of [null, {}, "speaking", [null], [{identity:42}], [{identity:""}], [{identity:"owner-123"}, null]]) {
    assert.doesNotThrow(() => room.emit("ActiveSpeakersChanged", malformed));
    assert.equal(h.speaking.length, count);
    assert.equal(h.speaking.at(-1), true);
  }
  room.emit("ActiveSpeakersChanged", []);
  assert.equal(h.speaking.at(-1), false);
});

test("an old room's delayed unsubscribe cannot detach the current room's audio", () => {
  const h = mediaHarness();
  const original = h.makeRoom(), replacement = h.makeRoom();
  h.roomRef.current = original;
  h.roomRef.current = replacement;
  const current = h.fixtureTrack();
  replacement.emit("TrackSubscribed", current);
  assert.equal(h.children.length, 1);
  assert.equal(h.children[0].isConnected, true);
  original.emit("TrackUnsubscribed", current);
  assert.equal(h.children[0].isConnected, true);
  // The owning room still removes its own element when the track ends.
  replacement.emit("TrackUnsubscribed", current);
  assert.equal(h.children[0].isConnected, false);
});

test("a replacement room can attach a track whose old DOM elements are disconnected", () => {
  const h = mediaHarness();
  const room = h.makeRoom();
  h.roomRef.current = room;
  const track = h.fixtureTrack();
  track.attachedElements.push({ isConnected: false });
  room.emit("TrackSubscribed", track);
  assert.equal(h.children.length, 1);
  assert.equal(h.children[0].isConnected, true);
  room.emit("TrackUnsubscribed", track);
  assert.equal(h.children[0].isConnected, false);
});

test("duplicate subscription does not attach twice while the room already owns live audio", () => {
  const h = mediaHarness();
  const room = h.makeRoom();
  h.roomRef.current = room;
  const track = h.fixtureTrack();
  room.emit("TrackSubscribed", track);
  room.emit("TrackSubscribed", track);
  assert.equal(h.children.length, 1);
});

test("audio already attached to a connected external element is not duplicated", () => {
  const h = mediaHarness();
  const room = h.makeRoom();
  h.roomRef.current = room;
  const track = h.fixtureTrack();
  track.attachedElements.push({ isConnected: true });
  room.emit("TrackSubscribed", track);
  assert.equal(h.children.length, 0);
});
