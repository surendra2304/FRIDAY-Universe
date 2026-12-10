# Isolated execution results 01

Checked on 2026-12-10 against source snapshot `5b2a4b7a9e57716e69e03e74e2cf933ce83b4b17`, except the explicitly named fix revision. Local fixtures used disposable input and no live agent, exchange, owner account, or publisher. The [combined review revision](https://github.com/surendra2304/FRIDAY-Universe/commit/0fc48405916c193a717f91973faad156fc165e08) contains the isolated fixes and Sentinel's local audit check. All 58 focused checks ran successfully, plus the separate earlier component checks.

## Implemented: UTP-094 (Stratex)

[Fix revision c186a113](https://github.com/surendra2304/FRIDAY-Universe/commit/c186a113359a4fbca0daf882757f37ab5b10a5f6) is on branch `dot/fix-demo-archive-close-20261210`. The read-only archive close guard accepts equivalent known historical side spellings without broadening matching to other positions or times. The same 10 synthetic archive regressions had four failures against the parent revision and passed 10/10 against the fix. The fixture ledger was unchanged. Scope: offline component only. No broker request, order, production data, or deploy. Re-run with `PYTHONPATH=Stratex python3 -m unittest discover -s Stratex/tests -p test_fill_ledger_archived_side.py` from the fix checkout.

## Fixed the FRIDAY voice evidence gate (partial UTP-023)

[Scorer revision ca9e4c6](https://github.com/surendra2304/FRIDAY-Universe/commit/ca9e4c645b3b75c4fd738baca13a22dfea5292ba) is on `dot/fix-voice-evidence-20261210`. The previous scorer falsely passed a transcript with one missing final and a separate fixture with journal text and timing but no measured speech. It now leaves unattributed content unverified, reports audio evidence separately, and still fails on known excessive delay. All 12 scripted scorer cases passed; two of the new cases independently exposed false positives on the original. Re-run from the fix checkout with `python3 FRIDAY/voice_acceptance/score_check.py`. UTP-023 stays proposed pending a staged room, independent input/output capture, and actual language fixtures. This is a fixed measurement tool, not a fix for speech quality.

## Fixed Futuris invalid calibration evidence (partial UTP-019)

[Calibration revision 5e60ebf](https://github.com/surendra2304/FRIDAY-Universe/commit/5e60ebffab9d02b6febc986f439ad85fd1c0c588) is on `dot/fix-futuris-calibration-pairs-20261210`. The metrics wrapper no longer reports measured scores from mismatched, nonfinite, out-of-range, or nonbinary input. Valid cohorts retain the original calculation; invalid cohorts have an explicit uncalibrated result and no fabricated scores. Five deterministic tests passed, including parameterized invalid cases. Re-run with the Futuris dependencies present: `PYTHONPATH=Futuris python3 -m unittest discover -s Futuris/tests/evaluation -p test_calibration_input_integrity.py`. This does not verify a holdout forecast, greenlight providers, or repair the separate service degradation.

## Fixed false completion in FRIDAY dispatch (partial UTP-033 / UTP-047)

[Dispatch revision 158d434](https://github.com/surendra2304/FRIDAY-Universe/commit/158d4342b7783b52626cb7591b78ffbbca3a5ecf) is on `dot/fix-dispatch-outcome-20261210`. Two tests found that a peer's HTTP 200 body explicitly saying `failed` was recorded as completed; sync and async now record the failure without retrying it as a network outage. A third test confirms that repeated HTTP 503 still opens only that peer's circuit. The actual dispatch bus and in-memory task-record store passed all three using local HTTP stubs, including a completed IntelX fixture and pending VyralX fixture when Futuris failed. Re-run with FRIDAY core dependencies: `FRIDAY_ENV=testing PYTHONPATH=FRIDAY/apps/core/src python3 -m unittest discover -s FRIDAY/tests -p test_dispatch_outcome_evidence.py`. No Oracle-backed persistence or production calls were exercised. The [follow-up revision](https://github.com/surendra2304/FRIDAY-Universe/commit/6e469daa1a3a4a1abadd1851c8550b2dd76024cb) keeps the original receipt and timestamp when an identical completion is delivered twice in one process. It also runs the actual router and dispatcher through all nine stub peers twice, with Futuris and then VyralX unavailable: each time eight independent receipts completed and one failed, with one transport call per ID. This takes the dispatch suite to five passing tests. It does not certify full request replay, dependent scheduling, production restarts, or real peer responses.

## Fixed stale or failed VyralX QA evidence (partial UTP-021)

[Candidate QA revision 7581ee0](https://github.com/surendra2304/FRIDAY-Universe/commit/7581ee0bb96d43149c3ad487d307dfffcc2c477b) is on `dot/fix-vyralx-qa-evidence-20261210`. A failed download no longer passes an old candidate file to the gates, and nonzero FFmpeg exits cannot yield passing loudness from partial metrics. Two regressions reproduced the original defects; all three new checks pass. The third uses real FFmpeg/FFprobe on locally generated audio and confirms measurable loudness and marker detection, while BGM remains unmeasured without dialogue timings. Re-run with `python3 -m unittest discover -s VyralX/tests -p test_candidate_qa_evidence.py`. No external download, account, finished video, or publication was involved.

## Implemented: UTP-156 (Inference rolling quota replay)

[Quota revision 8021eb6](https://github.com/surendra2304/FRIDAY-Universe/commit/8021eb6c33dc4462c382e5065aec6458bdc46afa) restores the recent rolling-minute attempts when the ledger reopens after Pacific midnight, without adding yesterday's events to current-day totals. A synthetic restart case reproduced the missing count, then passed along with the current-day control. No provider calls or quota were used. Re-run with `PYTHONPATH=Inference python3 -m unittest discover -s Inference/tests -p test_quota_rolling_restart.py`. This does not prove the quota API's authorization, hard caps, or live usage.

## Implemented: UTP-157 (Cortex decision sensitivity)

[Decision revision 16dba82](https://github.com/surendra2304/FRIDAY-Universe/commit/16dba828508178caf6f0aa8e39733b79be26429b) tests both directions of a weight perturbation with the other criteria present and normalized. Three fixtures failed on the pinned implementation and all three pass with the fix: one-criterion scale invariance, a stable ranking, and a ranking that changes only when a weight is decreased. Re-run with the Cortex dependencies: `PYTHONPATH=Cortex/apps/api/src python3 -m unittest discover -s Cortex/tests/unit -p test_sensitivity_weight_evidence.py`. This is synthetic in-memory scoring, not validation of a real recommendation or historical deployment.

## Fixed Forge false-green manifests (partial UTP-041 / UTP-087)

[Manifest revision b6b6feb](https://github.com/surendra2304/FRIDAY-Universe/commit/b6b6febdf1a74776096cf2ed0807a57221dc9548) preserves each observed stage separately, including a failed stage whose label repeats, and refuses to present missing or negative source evidence as passing. The pinned manifest builder registered false passes with zero checks and with an overwritten failure. Four deterministic manifest checks pass. Re-run with the Forge dependencies: `PYTHONPATH=Forge python3 -m unittest discover -s Forge/tests/unit -p test_manifest_evidence_coverage.py`. No generated code, scanners, or build service ran.

## Fixed duplicate IntelX watch candidates (partial UTP-040)

[Watch revision fb1c875](https://github.com/surendra2304/FRIDAY-Universe/commit/fb1c8756273970c79e36b56250a7c082de219162) dedupes same-poll cross-posts and tracking aliases before they can consume a second alert slot. Both new synthetic-feed tests originally failed and now pass, alongside 19 existing watch cases; the local outbox still held exactly two distinct envelopes after reopening and replaying. This proves local queueing, not notification delivery. Re-run with IntelX dependencies: `PYTHONPATH=IntelX python3 -m unittest discover -s IntelX/tests -p test_watch_same_poll_dedupe.py`.

## Implemented: UTP-158 (Memora retention input)

[Retention revision 255f457](https://github.com/surendra2304/FRIDAY-Universe/commit/255f45732e666dc9264ebb0d13548ac347ac7407) rejects malformed numeric expiry hints and overrides without changing valid precedence. Four policy fixtures passed: no accidental expiry for a durable type, normal defaults on bad configuration, valid override fall-through, and unchanged finite clamping. This used the exact policy and memory type definitions, with a stand-in for the ORM import. No persisted owner memory or sweep was accessed. Re-run with Memora dependencies: `PYTHONPATH=Memora python3 -m unittest discover -s Memora/tests -p test_retention_invalid_ttl.py`.

## Verified one Sentinel audit roundtrip (partial UTP-126 / UTP-152)

[Sentinel fixture d11291e](https://github.com/surendra2304/FRIDAY-Universe/commit/d11291e20cbe35bb122d91c3cb7f3d8c18c96f44) checks the real local policy and audit logger with dummy records and an explicit synthetic signing value. A new file had zero entries; two normal events preserved their sequence, scope labels and hash linkage across reopen. The secret-like fixture marker was redacted. This did not dispatch an action, contact a person, validate authorization, or use the deployed ledger.

## Implemented: UTP-037 (Cortex recommendation refusal receipt)

[Route revision 94e0d35](https://github.com/surendra2304/FRIDAY-Universe/commit/94e0d3557243e03c088f7f6c648ced56dd0c120e) keeps the typed HTTP 422 and now exposes the rejected decision's receipt ID. The actual router ran locally over ASGI: before the repair the refused request lacked that correlation; after it, the response identifies the single rejected receipt without a score, and a complete matrix returns a different successful receipt with its expected choice. Re-run with Cortex dependencies: `PYTHONPATH=Cortex/apps/api/src python3 -m unittest discover -s Cortex/tests/unit -p test_recommendation_route_receipts.py`. This used an in-memory log, not the deployed Cortex application.

## Implemented: UTP-078 (Stratex Binance futures demo boundary)

[Demo-only revision 0fc4840](https://github.com/surendra2304/FRIDAY-Universe/commit/0fc48405916c193a717f91973faad156fc165e08) removes the legacy live construction branch on this adapter. Explicit demo reaches a counted mock transport. Unknown, retired, unset and non-demo choices fail before a transport is constructed. Requests and order/cancel entry points also reject non-demo state before I/O. Six deterministic tests passed against the exact adapter source, with no account, keys, exchange calls or real orders. Re-run with Stratex dependencies: `PYTHONPATH=Stratex python3 -m unittest discover -s Stratex/tests -p test_binance_futures_live_gate.py`. This does not certify other venue adapters or production configuration.

## Other components assessed, not implemented or accepted on this evidence

| Agent | Passing cases | Actual scope | Not proved |
|---|---:|---|---|
| FRIDAY | 3 | Voice metric scorer, including absent and slow results | Microphone, playback, speech accuracy, interruption or room latency |
| Forge | 4 | Local verdict derivation | Running, delivering or rolling back tools |
| Futuris | 4 | Synthetic calibration and scoring math | Forecast freshness, providers or real holdout accuracy |
| Sentinel | 4 | Local policy classification | Approval and dispatch paths |
| Inference | 4 | Capability contract parsing | Real routing or fallback through models |
| Memora | 6 | Python visibility and mutation decisions with fake loaded records | Database filtering, persistence or restart behavior |
| Cortex | 3 | Local decision function with an in-memory log | HTTP app, CRM or durable state |
| IntelX | 19 | Watch engine with a fake provider, including local deduplication and outbox behavior | Live sources or delivered notifications |
| VyralX | 9 | QA controls with a fake command runner | Rendering or publication; one app-configuration check was deliberately not run |

The next evidence threshold is a full staged workflow via the normal entry point. Check both result and safe failure (for example, reconnect/retry without a duplicate action), then record the revision, receipt and observable output. A component pass does not close an owner workflow or clear a source/authority hold.


## Read-only live health, 2026-12-10 at about 09:32 IST

Nine of ten health routes returned HTTP 200. Futuris returned HTTP 503, forecasting degraded, `SYNTHETIC_SOURCE_DISABLED`. FRIDAY, Stratex, IntelX and Memora returned capability reports; Inference, Forge, Sentinel, Cortex and VyralX returned liveness only. FRIDAY's own report still said peer mesh configured but unverified. Both host resource endpoints answered. These observations neither verify any end-to-end workflow nor show a fix deployed.
