import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import test from "node:test";

// Real component code, with the React effect scheduler and speech recognizer
// replaced locally. There is no DOM, audio capture, or provider connection.
let fixtureId = 0;
async function mount() {
  const file = new URL("./WakeListener.tsx", import.meta.url);
  const fixture = await import("../../lib/wakeWord.ts");
  const effects = [];
  let recognizer;
  let wakes = 0;
  let blocks = 0;
  const effectsStub = globalThis.__fridayWakeFixture = {
    useEffect(fn) { effects.push(fn); },
    useRef(current) { return { current }; },
    ...fixture,
  };
  globalThis.window = {
    SpeechRecognition: class {
      constructor() { recognizer = this; this.starts = 0; this.stops = 0; }
      start() { this.starts++; }
      stop() { this.stops++; }
      abort() {}
    },
  };
  try {
    const source = readFileSync(file, "utf8")
      .replace(/import .* from "react";/, "const {useEffect, useRef} = globalThis.__fridayWakeFixture;")
      .replace(/import .* from "@\/lib\/wakeWord";/, "const {matchWakePhrase} = globalThis.__fridayWakeFixture;");
    const js = stripTypeScriptTypes(source) + "\n// fixture " + ++fixtureId;
    const { WakeListener } = await import("data:text/javascript;base64," + Buffer.from(js).toString("base64"));
    WakeListener({ enabled: true, onWake() { wakes++; }, onBlocked() { blocks++; } });
    const cleanups = effects.map(fn => fn()).filter(Boolean);
    assert.equal(recognizer.starts, 1);
    return { recognizer, counts: () => ({ wakes, blocks }), unmount: () => cleanups.forEach(fn => fn()) };
  } finally {
    delete globalThis.window;
    assert.equal(globalThis.__fridayWakeFixture, effectsStub);
    delete globalThis.__fridayWakeFixture;
  }
}

const speech = { resultIndex: 0, results: [{ 0: { transcript: "Hey Friday" }, isFinal: false }] };

test("late final result and end after first wake cannot open another voice session", async () => {
  const { recognizer: rec, counts, unmount } = await mount();
  const late = rec.onresult;
  late(speech);
  late({ ...speech, results: [{ ...speech.results[0], isFinal: true }] });
  rec.onend();
  assert.deepEqual(counts(), { wakes: 1, blocks: 0 });
  assert.equal(rec.stops, 1);
  assert.equal(rec.starts, 1);
  unmount();
});

test("queued notifications after permission denial cannot wake or report denial twice", async () => {
  const { recognizer: rec, counts, unmount } = await mount();
  rec.onerror({ error: "not-allowed" });
  rec.onerror({ error: "service-not-allowed" });
  rec.onresult(speech);
  rec.onend();
  assert.deepEqual(counts(), { wakes: 0, blocks: 1 });
  assert.equal(rec.starts, 1);
  unmount();
});

test("ordinary no-speech end still restarts, but callbacks queued before cleanup do not", async () => {
  const { recognizer: rec, counts, unmount } = await mount();
  rec.onerror({ error: "no-speech" });
  rec.onend();
  assert.equal(rec.starts, 2);
  const { onresult, onend } = rec;
  unmount();
  onresult(speech);
  onend();
  assert.deepEqual(counts(), { wakes: 0, blocks: 0 });
  assert.equal(rec.starts, 2);
});
