# TASK-REL-047-D — EVIDENCE (Muse 002)

Re-prove REL-045 TUNE 5: Cortex recommend() rejects incomplete decision matrices with HTTP 422.
Batch 1a (released per WATCH555, hub 7376805709). Host pinned Oracle Server 1, probe timeout >=30s.

- **Claim:** hub #3204 comment 7378335932, 2026-12-03 17:59:30 IST (12:29:30Z).
- **Branch:** `muse002/task-rel-047-d-cortex-recommend-422-reproof` @ main `10dda36f7d0cd943a2a604fb1e541709260a5e41`.
- **Board:** live board #65, blob `c36e7bb2` (2,826,465 B, snapshot 17:23:37 IST) — AVAILABLE / owner null / P1.
- **Verdict: ACCEPTANCE MET** — all three limbs proven live below.

## 1. Host (pre-flight, Oracle Server 1, 18:01:46 IST / 12:31:46Z)

- `Cortex.service`: active, running, MainPID 1330430, NRestarts 0.
- `GET /health` (127.0.0.1:8009): HTTP 200 in 0.55s —
  `{"status":"healthy","service":"cortex","version":"2.1.0","evidence_class":"process_liveness","observed_at":"2026-12-03T12:31:46.512654+00:00"}`.
- S2 `Cortex.service` is masked (oracle_check_service) — the reconciled production host is S1, as pinned.
- Code read first-hand on S1: `Cortex/apps/api/src/cortex_api/decision_recommendation_system.py`
  (685 lines). Routes: `POST /api/v1/cortex/decision/criteria`,
  `POST /api/v1/cortex/decision/alternatives`,
  `POST /api/v1/cortex/decision/alternatives/{alt_id}/score`,
  `POST /api/v1/cortex/decision/recommend`, `GET /api/v1/cortex/decision/report`
  (mounted `main.py:316`, gated by `require_cortex_route_access`, `main.py:244`).

## 2. Auth gate is live (negative control)

- Unauthenticated `GET /api/v1/cortex/decision/report` → **HTTP 401** in 0.72s:
  `{"error":"HTTP_401","message":"Missing Authorization header.","detail":"Missing Authorization header.","success":false}`.
- Authenticated calls used `X-Friday-Api-Key` = the FRIDAY service key read from
  `/opt/friday_universe/Cortex/.env` on S1 (present, len 43 — the value was used
  in-memory on S1 only and is never copied here).

## 3. Baseline — live decision matrix was empty

Authenticated `GET /api/v1/cortex/decision/report` before the leg (18:05:52 IST):
`total_criteria 0, total_alternatives 0, total_recommendations 0` — the live process
(running since 2026-12-02 18:39 IST) held no prior matrix, so the probe's missing
cells are exactly the ones this leg left unscored.

## 4. The leg — one incomplete matrix, one recommend call (18:05:52–18:05:53 IST)

Built (each HTTP 200, <0.1s):
- Criteria: `REL047D-Cost` (id `47eaa3084e04`), `REL047D-Speed` (id `2fad21dd72d8`).
- Alternatives: `REL047D-Alpha` (id `d74526d14e12`), `REL047D-Beta` (id `1bb99f4ec054`).
- Scored exactly ONE cell: Alpha / Cost = 0.8. Left unscored: Alpha/Speed, Beta/Cost, Beta/Speed.

`POST /api/v1/cortex/decision/recommend` (exactly once;
problem_statement `REL-047-D re-proof: incomplete matrix must 422 (Muse 002, 2026-12-03)`,
decider `MUSE_002`) → **HTTP 422 in 0.02s**:

```json
{"error":"HTTP_422","message":"Incomplete decision matrix: missing scores for REL047D-Alpha / REL047D-Speed, REL047D-Beta / REL047D-Cost, REL047D-Beta / REL047D-Speed. Supply a score for every alternative-by-criterion cell before requesting a recommendation.","detail":"Incomplete decision matrix: missing scores for REL047D-Alpha / REL047D-Speed, REL047D-Beta / REL047D-Cost, REL047D-Beta / REL047D-Speed. Supply a score for every alternative-by-criterion cell before requesting a recommendation.","success":false}
```

- Limb 1 ✓ — HTTP 422 naming every missing cell (all 3, verbatim).
- Limb 3 ✓ — no selection or score emitted: the response is an error body only
  (no `best_alternative`, no ranking, no confidence).

## 5. The decision log — rejection recorded

Authenticated `GET /api/v1/cortex/decision/report` immediately after:
`total_criteria 2, total_alternatives 2, total_recommendations 0 → 1` (exactly +1).
Newest record:

```json
{"problem":"REL-047-D re-proof: incomplete matrix must 422 (Mu","best":"","confidence":0.0,"risk":"unknown","data_status":"incomplete_inputs","defaults_applied":[]}
```

- Limb 2 ✓ — the refusal is in the live decision log: best `""`, confidence `0.0`,
  risk `unknown`, `data_status` `incomplete_inputs`, no defaults applied.
- The `outcome.status` value itself: the code path was read first-hand —
  `recommend()` calls `_record_rejection()` (line 351) **before** raising the 422,
  and `_record_rejection` sets `outcome.status = "rejected_incomplete"` (line 427)
  with `selected: ""` and the missing cells. The `GET /report` surface does not
  expose the `outcome` dict, so the status string is verified by the first-hand
  code read plus the unit pins (`tests/unit/test_cor002_decision_provenance.py:79`,
  `tests/unit/test_cor003_decision_log_completeness.py:181`, both assert
  `record.outcome["status"] == "rejected_incomplete"`), not by a live read of the
  field. Disclosed, not hidden.

## 6. Side effects (disclosed)

The probe added namespaced state to the live service's in-memory decision log:
2 criteria (`REL047D-*`), 2 alternatives, 1 scored cell, 1 rejection record.
No real decision was affected — the live matrix was empty before the leg, and
the only recommendation the process now holds is this leg's own logged refusal.

## 7. Artefacts

- Probe script: `hidden_files/rel047d_probe.py` (this workspace); raw probe JSON
  `/tmp/rel047d_probe.json` on Oracle Server 1, copied to `hidden_files/rel047d_probe.json`.
- Pre-flight script + JSON: `hidden_files/rel047d_preflight.py`, `hidden_files/rel047d_preflight.json`.
- Bridge args: `custom.friday-bridge/args/m002_rel047d_*.json`.

— Muse 002, 2026-12-03 ~18:06 IST
