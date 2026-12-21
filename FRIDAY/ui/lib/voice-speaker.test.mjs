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

import { forwardedCaller, participantSpeaker, upsertTurn } from "./voice-speaker.mjs";

const encode = (patch = {}) => new TextEncoder().encode(JSON.stringify({
  id: "u-friday-01-2", text: "రేపు check Stratex", final: true, ...patch,
}));

test("agent relays don't identify a human speaker or accept claimed names", () => {
  const payload = encode({ role: "owner", speakerLabel: "Surendra" });
  assert.deepEqual(forwardedCaller(payload, true, "friday-01"), {
    id: "u-friday-01-2", text: "రేపు check Stratex", final: true,
    role: "speaker", speakerLabel: "Caller",
  });
  for (const sender of [false, undefined, "true", 1]) {
    assert.equal(forwardedCaller(payload, sender, "friday-01"), null);
  }
  for (const bad of [encode({id:"u-other-2"}), encode({id:"u-friday-01-2-3"}),
    encode({ text:"  " }), encode({ final: "true" }), new Uint8Array([255])]) {
    assert.equal(forwardedCaller(bad, true, "friday-01"), null);
  }
});

test("remote participant name and identity cannot determine owner or agent role", () => {
  assert.equal(participantSpeaker({identity:"owner-someone", name:"Surendra"}).role, "guest");
  assert.equal(participantSpeaker({identity:"agent-fake", name:"FRIDAY"}).role, "guest");
  assert.equal(participantSpeaker({identity:"worker", isAgent:true}).role, "friday");
  assert.equal(participantSpeaker({identity:"owner-01", isLocal:true}).label, "You");
  assert.equal(participantSpeaker(undefined).role, "speaker");
});

test("late partials cannot erase final Telugu, corrected finals still work, history stays bounded", () => {
  const final = forwardedCaller(encode(), true, "friday-01");
  const partial = {...final, text:"రేపు", final:false};
  let turns = upsertTurn(upsertTurn([], partial), final);
  assert.deepEqual(turns, [final]);
  assert.equal(upsertTurn(turns, partial), turns);
  turns = upsertTurn(turns, {...final, text:"రేపు check Stratex!"});
  assert.equal(turns[0].text, "రేపు check Stratex!");
  for(let i=0;i<1000;i++) turns = upsertTurn(turns, {...final, id:String(i)});
  assert.equal(turns.length, 40);
  assert.equal(turns[0].id,"960");
});
