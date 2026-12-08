import assert from "node:assert/strict";
import test from "node:test";

import { resolveTranscriptSpeaker } from "./voice-speaker.mjs";

test("owner participant is labeled Surendra", () => {
  assert.deepEqual(resolveTranscriptSpeaker("owner-call-1", ""), {
    role: "owner",
    label: "Surendra",
  });
});

test("LiveKit agent participant is labeled FRIDAY", () => {
  assert.deepEqual(resolveTranscriptSpeaker("agent-abc123", ""), {
    role: "friday",
    label: "FRIDAY",
  });
});

test("other identified participants retain a guest label", () => {
  assert.deepEqual(resolveTranscriptSpeaker("guest-2", "Guest Two"), {
    role: "guest",
    label: "Guest Two",
  });
});

test("guest labels are sanitized and bounded", () => {
  const { label } = resolveTranscriptSpeaker("guest-2", `${"A".repeat(60)}\n`);
  assert.equal(label.length, 48);
  assert.equal(label.includes("\n"), false);
});

test("missing identity remains an honest unknown speaker", () => {
  assert.deepEqual(resolveTranscriptSpeaker(undefined, ""), {
    role: "speaker",
    label: "Speaker",
  });
});
