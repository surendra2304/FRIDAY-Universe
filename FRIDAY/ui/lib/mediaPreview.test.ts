import assert from "node:assert/strict";
import { createPreviewController, type PreviewState } from "./mediaPreview.ts";
import { listenForWake, wakeBlockMessage, type RecognitionCtor } from "./wakeRecognition.ts";

class FakeTrack extends EventTarget {
  readyState = "live";
  stopped = false;
  stop() { this.stopped = true; this.readyState = "ended"; }
  revoke() { this.stop(); this.dispatchEvent(new Event("ended")); }
}
function mockStream(video: FakeTrack[], audio: FakeTrack[] = []) {
  return {
    getTracks: () => [...video, ...audio],
    getVideoTracks: () => video,
    getAudioTracks: () => audio,
    removeTrack(track: FakeTrack) { const at = audio.indexOf(track); if (at !== -1) audio.splice(at, 1); },
  } as unknown as MediaStream;
}
let checks = 0;
{
  const states: PreviewState[] = [];
  const track = new FakeTrack(), audio = new FakeTrack();
  const stream = mockStream([track], [audio]);
  let calls = 0;
  const controller = createPreviewController({ getUserMedia: async (options) => {
    ++calls; assert.deepEqual(options, { video: true, audio: false }); return stream;
  } }, state => states.push(state));
  assert.equal(calls, 0); // no capture on mount
  await controller.start("camera");
  assert.equal(calls, 1);
  assert.equal(states.at(-1)?.phase, "active");
  assert.equal(audio.stopped, true);
  await controller.start("camera");
  assert.equal(calls, 1);
  controller.stop();
  assert.equal(track.stopped, true);
  assert.equal(states.at(-1)?.phase, "idle");
  checks++;
}
{
  const states: PreviewState[] = [];
  const track = new FakeTrack();
  let give!: (stream: MediaStream) => void;
  const controller = createPreviewController({ getUserMedia: () => new Promise(resolve => { give = resolve; }) }, state => states.push(state));
  const pending = controller.start("camera");
  controller.stop();
  give(mockStream([track]));
  await pending;
  assert.equal(track.stopped, true);
  assert.equal(states.at(-1)?.phase, "idle");
  checks++;
}
{
  const states: PreviewState[] = [];
  const track = new FakeTrack();
  let give!: (stream: MediaStream) => void;
  const controller = createPreviewController({ getUserMedia: () => new Promise(resolve => { give = resolve; }) }, state => states.push(state));
  const pending = controller.start("camera");
  controller.dispose();
  give(mockStream([track]));
  await pending;
  assert.equal(track.stopped, true);
  assert.equal(states.at(-1)?.phase, "requesting"); // no update after disposal
  checks++;
}
{
  const states: PreviewState[] = [];
  const track = new FakeTrack();
  const controller = createPreviewController({ getUserMedia: async () => { throw new Error("wrong source"); },
    getDisplayMedia: async (options) => { assert.deepEqual(options, { video: true, audio: false }); return mockStream([track]); } }, state => states.push(state));
  await controller.start("screen");
  assert.equal(states.at(-1)?.phase, "active");
  track.revoke();
  assert.equal(states.at(-1)?.phase, "idle");
  assert.match(states.at(-1)?.message ?? "", /Sharing stopped/);
  checks++;
}
{
  const states: PreviewState[] = [];
  let deny = true;
  const controller = createPreviewController({ getUserMedia: async () => {
    if (deny) throw new DOMException("denied", "NotAllowedError");
    return mockStream([new FakeTrack()]);
  } }, state => states.push(state));
  await controller.start("camera");
  assert.equal(states.at(-1)?.phase, "error");
  assert.match(states.at(-1)?.message ?? "", /site permissions/);
  deny = false;
  await controller.start("camera");
  assert.equal(states.at(-1)?.phase, "active");
  controller.dispose();
  assert.match(wakeBlockMessage("mic-denied"), /site permissions/);
  checks++;
}
{
  const states: PreviewState[] = [];
  const controller = createPreviewController({ getUserMedia: async () => { throw new DOMException("unavailable", "NotFoundError"); } }, state => states.push(state));
  await controller.start("camera");
  assert.match(states.at(-1)?.message ?? "", /No camera/);
  await controller.start("screen");
  assert.match(states.at(-1)?.message ?? "", /does not support/);
  checks++;
}
{
  const states: PreviewState[] = [];
  const controller = createPreviewController({ getUserMedia: async () => mockStream([]) }, state => states.push(state));
  await controller.start("camera");
  assert.equal(states.at(-1)?.phase, "error");
  assert.match(states.at(-1)?.message ?? "", /no live video/);
  checks++;
}

function wakeFixture(initialError?: Error) {
  const events: string[] = [];
  const callbacks: (() => void)[] = [];
  let starts = 0, aborts = 0;
  let now = 0;
  const rec = {
    continuous: false, interimResults: false, lang: "", onstart: null, onresult: null, onerror: null, onend: null,
    start() { starts++; if (initialError) throw initialError; },
    stop() {}, abort() { aborts++; },
  } as InstanceType<RecognitionCtor>;
  const stop = listenForWake(rec, text => text === "hey friday", {
    wake: () => events.push("wake"), blocked: reason => events.push(reason), ready: () => events.push("ready"),
  }, (fn) => { callbacks.push(fn); return callbacks.length as unknown as ReturnType<typeof setTimeout>; },
  () => { callbacks.length = 0; }, () => now);
  return { rec, events, callbacks, stop, counts: () => [starts, aborts], advance: (ms: number) => { now += ms; } };
}
{
  const w = wakeFixture();
  assert.deepEqual(w.events, []);
  w.rec.onstart?.(); assert.deepEqual(w.events, ["ready"]);
  const event = { resultIndex: 0, results: [{ 0: { transcript: "hey friday" }, isFinal: true }] };
  const handler = w.rec.onresult!;
  handler(event); handler(event);
  assert.deepEqual(w.events, ["ready", "wake"]);
  assert.deepEqual(w.counts(), [1, 1]);
  checks++;
}
for (const [error, expected] of [["not-allowed", "mic-denied"], ["audio-capture", "no-mic"]]) {
  const w = wakeFixture();
  const end = w.rec.onend!;
  w.rec.onerror?.({ error }); end();
  assert.deepEqual(w.events, [expected]);
  assert.equal(w.callbacks.length, 0);
  checks++;
}
{
  const w = wakeFixture(new DOMException("denied", "NotAllowedError"));
  assert.deepEqual(w.events, ["mic-denied"]);
  assert.deepEqual(w.counts(), [1, 1]);
  checks++;
}
{
  const w = wakeFixture();
  for (let attempt = 0; attempt < 3; attempt++) { w.rec.onend?.(); w.callbacks.shift()?.(); }
  w.rec.onend?.();
  assert.deepEqual(w.counts(), [4, 1]);
  assert.deepEqual(w.events, ["unavailable"]);
  checks++;
}
{
  const w = wakeFixture();
  for (let attempt = 0; attempt < 5; attempt++) {
    w.rec.onstart?.(); w.advance(10_001); w.rec.onend?.(); w.callbacks.shift()?.();
  }
  assert.equal(w.events.includes("unavailable"), false);
  w.rec.onend?.(); w.stop();
  assert.equal(w.callbacks.length, 0);
  checks++;
}
console.log(`media and wake controller: ${checks} checks passed`);
