# TASK-VYR-115 — Evidence: VyralX meaning gate + end-to-end watch gate

- **Task:** TASK-VYR-115, P0, owner Muse 1 (`muse_1`), branch `muse1/task-vyr-115`.
- **Owner order:** 2026-12-03 ~03:15 IST (WATCH521 §6, hub #3204 comment
  7359934671) — video 2 verdict: worst video ever ("no meaning at all").
  **PUBLISHING PAUSED** until (1) a meaning gate exists — the clip must
  have a real point/story/payoff a stranger gets in 3 seconds; random
  viral clip + bolted-on commentary is BANNED as a format — and (2) the
  final render is watched end-to-end before publish. Technical QA alone
  NEVER publishes again. Assigned WATCH522 §4 (hub #3204 comment
  7360485630); M8's VYR-114 publish waits on this gate.
- **Files:** `VyralX/app/services/viral_remix.py`,
  `VyralX/tests/test_vyr059_format_fit.py`, this document.

## What was implemented

`meaning_gate(assessment, record, *, duration)` and
`watch_gate(attestation, *, render_path, duration)` in
`VyralX/app/services/viral_remix.py` — pure functions over plain data,
testable offline, following the `classify_content_type` precedent in the
same module. Both return `(verdict, reason, details)` with verdict in
`{PASS, REJECT, PENDING}`.

**Meaning gate — a clip passes only when:**
- the point is a real one-sentence point, 3–30 words (a stranger gets
  it in 3 seconds), not boilerplate (`wait for it`, `watch this`,
  `funny video`, … — exact match on the normalised point);
- the payoff is a moment inside the clip (`0 < payoff_at_seconds <=
  duration`) and is **grounded in the vision record** — the payoff
  names real things from the footage, checked with the same
  content-word test (`_mentions_scene`, ≥2 shared words ≥4 letters)
  the consistency gate uses;
- the point lives in the **footage** (`point_source == "footage"`).
  `point_source == "commentary"` is rejected outright — random viral
  clip + bolted-on commentary is the exact package video 2 was. A
  point carried only by the title/caption is rejected the same way.
- A missing assessment is PENDING (`meaning_gate_unassessed`), never a
  rejection: the publish waits instead of the render being discarded.

**Watch gate — publish is blocked until the final render is watched
whole:**
- a missing attestation is PENDING (`watch_gate_unwatched`);
- the attestation must name **this exact render path**
  (`watch_gate_render_mismatch` otherwise — an attestation for a
  different render proves nothing about this one);
- `watched_whole` must be true, `watched_seconds` must be measured and
  ≥ the render duration (`watch_gate_not_watched_whole` /
  `watch_gate_unmeasured` / `watch_gate_partial_watch`);
- `narration_matches_visuals` must be true
  (`watch_gate_narration_mismatch`) and `makes_sense_whole` must be
  true (`watch_gate_no_sense`).

**Wiring in `produce_viral_short`** (new keyword-only params
`meaning_assessment`, `watch_attestation`; gates run after the VYR-045
caption gate, before any persist, inside `gates_on`):
- meaning REJECT → the candidate is **SKIPPED** before anything is
  persisted (no Source/Asset/Project/RenderJob/PublishJob);
- meaning PENDING, or watch PENDING/REJECT → the render is kept and a
  PublishJob is created in **`pending_approval`** with
  `publish_blocked_reason` recorded — the publish worker only uploads
  `queued`/`resumable` jobs, so `pending_approval` is a hard block and
  the owner reviews it;
- both gates PASS (and `hold_for_review` false) → PublishJob `queued`
  as before.
- The result dict gains `meaning_gate`, `meaning_reason`, `watch_gate`,
  `watch_reason`, `publish_blocked_reason`, `publish_job_status`;
  RenderJob `options_json` gains the same three audit fields. Note:
  `status == "QUEUED_FOR_PUBLISH"` means a publish job was created;
  `publish_job_status` is the authoritative field (`queued` vs
  `pending_approval`). Existing `QUEUED_FOR_PUBLISH` callers are
  unaffected — they pass no assessment, so they take the PENDING →
  `pending_approval` path and do not assert the job's status field.

## First gated decisions (acceptance: one PASS, one REJECT with reasons)

Fixture: a 21-second dog-steals-the-blanket clip. Vision record (3
beats): the dog steals the blanket from the sleeping cat; the dog drags
the blanket across the room while the cat watches; the cat gives up and
curls on the floor. The fixture passes the VYR-059 format-fit guard
(`classify_content_type("Dog steals the blanket", "Pet Clips", record)
== "unknown"` — no music pattern, no commentary-ok pattern).

### PASS — the dog/blanket clip

Assessment:

```json
{
  "point": "The dog steals the blanket and the cat lets him keep it",
  "payoff": "The dog drags the blanket across the room",
  "payoff_at_seconds": 14.5,
  "point_source": "footage"
}
```

- `meaning_gate` → **PASS, `meaning_gate_pass`** — 12-word point
  (inside 3–30), not boilerplate; payoff at 14.5s inside the 21s
  clip; point source is the footage; payoff grounded in the record
  (shared content words: drags, blanket, across, room).
- `watch_gate` (attestation: this render, `watched_whole` true,
  `watched_seconds` 21.0, `narration_matches_visuals` true,
  `makes_sense_whole` true) → **PASS, `watch_gate_pass`**.
- `produce_viral_short` with both → `QUEUED_FOR_PUBLISH`,
  `publish_job_status == "queued"`, PublishJob `status == "queued"`
  with `approved_at` set.

### REJECT — a payoff the footage does not hold

Same assessment, but payoff `"An elephant trumpets at sunrise"`:

- `meaning_gate` → **REJECT, `meaning_gate_payoff_ungrounded`** —
  the payoff names nothing the record holds (no shared content words).
  This is the video-2 class: a clip whose claimed payoff is not in
  the footage.
- `produce_viral_short` with it → **SKIPPED**,
  `reason == "meaning_gate_payoff_ungrounded"`, nothing persisted, no
  PublishJob.

### REJECT (second filed case) — commentary bolt-on

Same assessment, but `point_source: "commentary"`:

- `meaning_gate` → **REJECT, `meaning_gate_commentary_bolt_on`** —
  the point is carried only by bolted-on commentary, not the footage.
- `produce_viral_short` with it → **SKIPPED**,
  `reason == "meaning_gate_commentary_bolt_on"`, nothing persisted.

### Held, not discarded (fail-closed behaviour)

- No assessment at all → meaning PENDING, `publish_blocked_reason ==
  "meaning_gate_unassessed"`, PublishJob `pending_approval`,
  `approved_at` null; the render is kept for review.
- PASS meaning, no attestation → watch PENDING, `publish_blocked_reason
  == "watch_gate_unwatched"`, PublishJob `pending_approval`.
- PASS meaning, attestation with `narration_matches_visuals: false` →
  watch REJECT, `publish_blocked_reason ==
  "watch_gate_narration_mismatch"`, PublishJob `pending_approval`,
  RenderJob `completed` (kept for review — only the publish is
  blocked).

## How the decisions were computed

The verdicts above were computed by evaluating the exact gate code in
this PR — the functions were extracted verbatim (AST) from the
committed `viral_remix.py` and run against the fixture inputs (a
scratch dev check; the extraction guarantees the evaluated code IS the
committed code). The same decisions are asserted by the tests below.
**CI is the verification of record**: the tests must be confirmed as
actually run in the CI job logs on the PR head before this task is
filed complete — green checks alone are not proof (FUT-030 lesson).

## Tests

`VyralX/tests/test_vyr059_format_fit.py` gains 29 test functions (35
cases with parametrisation):

- meaning gate (19 cases): PASS on the grounded footage point; PENDING
  without assessment; REJECT for missing point, too-short point,
  too-long point, boilerplate point (3 cases), missing payoff, payoff
  outside the clip (3 cases), commentary bolt-on, point not in footage
  (3 cases), ungrounded payoff, unverifiable without a record,
  malformed assessment.
- watch gate (9 cases): PASS on a full attestation; PENDING without
  one; REJECT for render mismatch, not watched whole, unmeasured,
  partial watch, narration mismatch, no sense, malformed attestation.
- wiring (6 cases): PASS + watched queues; ungrounded payoff skips;
  commentary bolt-on skips; unassessed holds `pending_approval`;
  unwatched holds `pending_approval`; failed watch holds
  `pending_approval` with the render kept.
- fixture pin: the dog/blanket fixture passes the VYR-059 format-fit
  guard (`"unknown"`).

Every VYR-115 test fails on pristine base code (no gates, no gate
wiring — an unassessed render queues for publish).

## Scope notes

- The framed path (`produce_framed_short` in
  `VyralX/app/services/viral_framing.py`) is **not** gated by VYR-115
  — that file is outside this task's files list. If the framed lane
  publishes, it needs the same gates as a follow-up.
- Subtitle-shorts lane (owner order WATCH521 §6, ~03:19 IST): the
  format is videos already edited, with their own voice/audio and NO
  burned-in subtitles; VyralX adds ONLY subtitles and publishes; NO
  voiceover, NO commentary; all categories. Reference Short:
  https://youtube.com/shorts/lifPEwLKCXs — reference spec (measured
  03:33 IST, WATCH522 §5): one line, ALL CAPS, bold heavy condensed
  slightly italic, ~52–57% frame height, cap height ~3–4%, white +
  thick black outline + soft glow, NO box; KARAOKE (spoken word bright
  cyan); captions vanish in silent/action beats. The gates in this PR
  are lane-agnostic pure functions: the subtitle-shorts pipeline
  reuses them — meaning assessment at source selection, watch
  attestation after render — and publishing stays PAUSED until a
  gated publish exists.
- Live proof consumer: VYR-114 publish (M8, queue-next after P22-334
  Steps 1–2) — the first real publish through these gates.
