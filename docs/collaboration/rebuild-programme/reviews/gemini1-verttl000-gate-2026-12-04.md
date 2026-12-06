# Gemini 1 — VER-TTL-000 agreement gate (2026-12-04, ~19:44 IST)

Source: Gemini 1 conversation https://gemini.google.com/app/42e60c40512c2f79 (Comet account). Full reply text stays in that conversation; this note carries the verdict and the complete actionable change set.

## Verdict: REVISE

Substantive agreement on the core bootstrap design, the per-item checklists, the proof classes, the zero-grace rule, the VER-TTL-001 schema settlement, and the acyclic build order — with 4 exact disagreements/gaps to resolve before TASK-VER-TTL-000 is gate-clean.

Clause check: (1) all-or-nothing + POST_HOC_CI sole substitution AGREE; (2) per-item checklists AGREE (all 6 falsifiable; STR-094's baseline_rows_checked == 83 matches probes/fixtures/STR-094/baseline_83_ids.txt); (3) proof classes AGREE; (4) zero-grace first-due rule AGREE; (5) runs-once + sub-6 first count = SUCCESS: conceptually AGREE, REVISE on the status name (see ruling (a)). Schema settlement + acyclic order + coordinator resolutions CONFIRMED subject to the bootstrap-init fix below.

## Critical schema catch (VER-TTL-000 vs VER-TTL-002 writer lock)

Under the acyclic order, VER-TTL-000 runs before VER-TTL-002 exists, yet VER-TTL-001 makes VER-TTL-002 the ONLY writer of read_only_verified and forbids null on active entries, while the read-time count rule requires read_only_verified == true. Fix: VER-TTL-001 and VER-TTL-000 must specify that VER-TTL-000 initializes active bootstrapped entries with read_only_verified = false (null on the VYR-034 tombstone), preserving VER-TTL-002 as the sole writer of read_only_verified = true. Consequence, to be stated explicitly: the strict read-time count stays 0 until VER-TTL-002 completes its first live pre/post fingerprint sweep — no manual-true loophole.

## Rulings on the open questions

(a) Rejected-entry status: STALE_UNVERIFIED everywhere (Clause 5's NOT_VERIFIED is replaced), with a non-null bootstrap_reject_reason + rejection event distinguishing bootstrap rejection from TTL lapse. (If VER-TTL-001 already defines NOT_VERIFIED as a separate enum, Clause 1 must be updated to it instead — Clauses 1 and 5 must use the exact same enum string.)
(b) "Missing pieces named" does NOT satisfy bootstrap_reject_reason. It must be a deterministic structured list naming failure class + exact field, e.g. ["missing:piece_4_live_probe", "malformed:fixture_hash", "unsigned:independent_verdict"].
(c) Pack signers: an independent verifier (verifier != pack_assembler and verifier != implementation_author) — a standing reviewer (Gemini 1 / ChatGPT 5) or a non-author Muse verifier. Surendra holds sole authority for any exemption/policy override.
(d) The 2.5h sizing's precondition list is NOT complete — add: (1) PRB-001 and VER-TTL-001 merged and deployed on the target host; (2) all 6 evidence packs (incl. probes/fixtures/STR-094/baseline_83_ids.txt + SHA-256 and any POST_HOC_CI runs) assembled and independently signed before the 2.5h execution starts; (3) the read_only_verified = false bootstrap-init rule codified in VER-TTL-001's schema.

## Exact change set to reach AGREEMENT

1. Unify rejected-entry status to STALE_UNVERIFIED across Clauses (1) and (5).
2. Expand bootstrap_reject_reason to the structured missing|malformed|unsigned:<field> list.
3. Add explicit pack-signer independence and the 3 preconditions from ruling (d).
4. Codify VER-TTL-000 writing read_only_verified = false on active entries (null on the VYR-034 tombstone); VER-TTL-002 remains sole writer of true.

## Coordinator adoption (2026-12-04)

All 4 changes ADOPTED at filing — they tighten the existing design without changing its shape; ruling (c)'s owner-override reservation matches the standing rule (owner holds exemptions). No re-gate of VER-TTL-000 is needed beyond applying the change set at filing; the VER-TTL-001/002/003 confirmation gate (queued to Gemini 1 immediately after this gate) carries the change set so the 001/002/003 records are checked against it.

Session note: the gate was sent only after the owner signed in to the Comet account himself in the live browser (the earlier recovery attempts had left the account signed out with a Google challenge — see ~/memory/2026-12-04.md). Production-verified count unchanged at 6.
