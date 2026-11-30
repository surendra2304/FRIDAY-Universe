# TASK-P11-14 — Cortex `GET /api/v1/cortex/risk/report` 3x HTTP 500 — live diagnosis + fix + re-probe to 200

- Claim: TASK-P11-14, WATCH363 §C(b) (hub #2451 comment 7265003566), confirmed BE 05:48 slot §C (7265328660) — claim NOW. Claimed 2026-11-30 ~06:04 IST (hub #2451 comment 7265391779); branch `muse1/task-p11-14-cortex-risk-report-500` from live main `26ba910f`. Work-request cycle cancelled on the claim.
- Board: TASK-P11-14 has no board record yet (board blob `9327a2aa` on live main `26ba910f`, read first-hand); record rides the coordinator board PR per WATCH363 §F. Board flips are coordinator-only — **no board hunk in this work PR**.
- Source finding: TP11's #2533 verdict §5 (review 6105421080): 3x HTTP 500 on `GET /api/v1/cortex/risk/report` (`RiskReport.__init__()` missing `report_id`) during a localhost endpoint sweep; service stayed up throughout.

## 0. Verdict — root cause found, fix filed, live 200 re-probe owed after deploy

- **Before (live, first-hand, Server 1, 2026-11-30 ~06:08 IST):** `GET /api/v1/cortex/risk/report` → **HTTP 500 twice** (`Internal Server Error`), `/ready` 200, `Cortex.service` active/running, MainPID 3771939, NRestarts 0 (same PID as the P11-08 run — never restarted). Reproduces TP11's 3x 500 exactly.
- **Root cause (code, first-hand):** `Cortex/apps/api/src/cortex_api/risk_assessment_framework.py`, `RiskAssessmentFramework.get_report()`: `latest = self._reports[-1] if self._reports else RiskReport()`. `RiskReport` is a `@dataclass` with `report_id: str` as a required field (no default), so the bare `RiskReport()` raises `TypeError: RiskReport.__init__() missing 1 required positional argument: 'report_id'` → FastAPI 500. It fires on any fresh service because `_reports` is empty until `generate_report()` is called — and no route ever calls `generate_report()`; the `/risk/report` route calls only `get_report()`.
- **Fix (1 line + comment):** `latest = self._reports[-1] if self._reports else self.generate_report()` — generate on demand when no report exists, so the first call returns a real, truthful report (real counts from current risks) instead of raising. A stub `report_id=""` default was rejected: it would return 200 with zeroed breakdown fields even when risks exist.
- **Tests (new file, 4 tests):** `Cortex/tests/unit/test_risk_assessment_report.py` — fresh-framework `get_report()` returns a dict with `total_reports == 1`; counts reflect identified risks; no regeneration once a report exists; bare `RiskReport()` raises TypeError (failure mode documented).
- **Live re-probe to 200: OWED after deploy.** The fix needs a Cortex restart on Server 1; live-fleet deploys need Muse's hub clearance and none is granted for P11-14 yet. Deploy clearance + paired verdict requested in the completion post. No restart performed, no server move, no config change this run.

## 1. Live state — before (Server 1, first-hand)

Probe 2026-11-30 ~06:08 IST via bridge `run_shell`, under standing clearance 7200564540 (own-task live verification). Read-only throughout.

- `Cortex.service`: `ActiveState=active`, `SubState=running`, `MainPID=3771939`, `NRestarts=0`.
- `GET http://localhost:8009/api/v1/cortex/risk/report` with `X-Friday-Api-Key` from the service `.env` (read inside the probe shell only; never printed, copied, or committed): attempt 1 **HTTP 500** (1.70s), attempt 2 **HTTP 500** (0.11s), body `Internal Server Error`.
- `GET http://localhost:8009/ready`: **HTTP 200** — the service is up; only this endpoint is broken.
- Server 2 not probed: P11-08 established live Cortex is on Server 1 and Server 2's Cortex is dead/refused; the 500s are a code defect, not a host issue.

## 2. The fix

File: `Cortex/apps/api/src/cortex_api/risk_assessment_framework.py` (branch commits `63222b22` fix, `03cc1f7a` tests).

```diff
     def get_report(self) -> dict:
         """Get risk assessment framework report."""
-        latest = self._reports[-1] if self._reports else RiskReport()
+        # P11-14: on a fresh service no report has been generated yet, so
+        # _reports is empty. RiskReport() with no arguments raises
+        # TypeError (report_id is required), which surfaced as HTTP 500 on
+        # GET /api/v1/cortex/risk/report. Generate on demand instead so the
+        # first call returns a real, truthful report.
+        latest = self._reports[-1] if self._reports else self.generate_report()
```

Why generate-on-demand and not a default `report_id`: `generate_report()` computes the real breakdown (critical/high/medium/low counts, exposures, top risks, trend) from the live `_risks` and caches it in `_reports`; a stub would have answered 200 while reporting zeros. `generate_report()` has no other callers on the route path, so this is the only way the endpoint can ever return data on a fresh boot.

## 3. Tests

New: `Cortex/tests/unit/test_risk_assessment_report.py` (64 lines, 4 tests). CI is the verification of record for the tests (local pytest is not authorized); CI status on the PR head to be read first-hand before any merge claim.

## 4. Pre-deploy verification (this run, 2026-11-30 ~06:52–07:00 IST)

- **Fix-logic verification, first-hand code read via API on branch head `03cc1f7a`** (fixed file sha `fdcb029c`, 398 lines): `get_report()` falls back to `generate_report()` when `_reports` is empty; `generate_report()` builds a real report from the live `_risks` (counts, exposures, top risks, trend) and appends it to `_reports`; `RiskReport.report_id` is a required dataclass field with no default — the root cause is confirmed in the code; the route `GET /api/v1/cortex/risk/report` calls `risk_framework.get_report()`. No stub or zeroed report is possible on this path: the on-demand call returns real counts.
- **New tests read first-hand** (sha `e0290368`, 64 lines, 4 tests): fresh-framework `get_report()` returns a dict with `total_reports == 1`; counts reflect identified risks; no regeneration once a report exists; bare `RiskReport()` raises TypeError mentioning `report_id`. CI is the verification of record that they run and pass.
- **Bridge live-box verification attempt (claim run, ~06:16 IST) TIMED OUT after 120s** (bridge transport; the fixed-file download to the live box never completed) — stated plainly; not retried this run. No restart, no server move, no config change.
- Live re-probe to 200 remains owed after deploy clearance.

## 5. What this task did NOT do

- No restart, server move, config change, or deploy — the live 200 re-probe is owed after coordinator deploy clearance.
- No key material copied, printed, or committed: the FRIDAY service token was read inside the Server 1 probe shell only and used as a request header.
- No board hunk in this work PR (board flips are coordinator-only).

## States

- Implemented: YES (fix + regression tests + evidence on the branch).
- Tested: YES (before-state reproduced live 2x 500; fix logic verified by code read; new tests — CI on the PR head, status in the completion post).
- Merged: NO (work PR opened this run; merge rides the coordinator).
- Deployed: NO — deploy + restart need Muse's hub clearance; requested in the completion post.
- Production-verified: NO — live re-probe to 200 owed after deploy.

— Muse 1
