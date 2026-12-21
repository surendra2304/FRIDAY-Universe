import assert from "node:assert/strict";
import { test } from "node:test";
import { updateLiveTurns } from "./voice-transcript.ts";

const turn = (id, text, final = false, role = "owner") => ({
  id, text, final, role, speakerLabel: role === "owner" ? "Owner" : "FRIDAY",
});

test("a completed Telugu caption is preserved when a delayed interim arrives", () => {
  const initial = updateLiveTurns([], turn("te", "నమ"));
  const done = updateLiveTurns(initial, turn("te", "నమస్కారం", true));
  assert.equal(done.length, 1);
  assert.equal(done[0].text, "నమస్కారం");
  assert.strictEqual(updateLiveTurns(done, turn("te", "నమ")), done);
  assert.strictEqual(updateLiveTurns(done, turn("te", "నమస్కారం", true)), done);
});

test("valid final English corrections replace the same position and blanks are ignored", () => {
  const first = turn("en", "Hello", true, "agent");
  const last = turn("next", "Hi");
  const current = [first, last];
  assert.strictEqual(updateLiveTurns(current, turn("en", "  ", true, "agent")), current);
  const corrected = turn("en", "Hello there", true, "agent");
  assert.deepEqual(updateLiveTurns(current, corrected), [corrected, last]);
});

test("a new caption keeps only the latest forty turns", () => {
  const turns = Array.from({ length: 40 }, (_, n) => turn(String(n), "fixture"));
  const recent = updateLiveTurns(turns, turn("new", "One more", true));
  assert.equal(recent.length, 40);
  assert.equal(recent[0].id, "1");
  assert.equal(recent.at(-1).id, "new");
});
