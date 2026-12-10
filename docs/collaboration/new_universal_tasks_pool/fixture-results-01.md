# Isolated execution results 01

Checked on 2026-12-10 against source snapshot `5b2a4b7a9e57716e69e03e74e2cf933ce83b4b17`, except the explicitly named fix revision. Local fixtures used disposable input and no live agent, exchange, owner account, or publisher.

## Implemented: UTP-094 (Stratex)

[Fix revision c186a113](https://github.com/surendra2304/FRIDAY-Universe/commit/c186a113359a4fbca0daf882757f37ab5b10a5f6) is on branch `dot/fix-demo-archive-close-20261210`. The read-only archive close guard accepts equivalent known historical side spellings without broadening matching to other positions or times. The same 10 synthetic archive regressions had four failures against the parent revision and passed 10/10 against the fix. The fixture ledger was unchanged. Scope: offline component only. No broker request, order, production data, or deploy. Re-run with `PYTHONPATH=Stratex python3 -m unittest discover -s Stratex/tests -p test_fill_ledger_archived_side.py` from the fix checkout.

## Fixed the FRIDAY voice evidence gate (partial UTP-023)

[Scorer revision ca9e4c6](https://github.com/surendra2304/FRIDAY-Universe/commit/ca9e4c645b3b75c4fd738baca13a22dfea5292ba) is on `dot/fix-voice-evidence-20261210`. The previous scorer falsely passed a transcript with one missing final and a separate fixture with journal text and timing but no measured speech. It now leaves unattributed content unverified, reports audio evidence separately, and still fails on known excessive delay. All 12 scripted scorer cases passed; two of the new cases independently exposed false positives on the original. Re-run from the fix checkout with `python3 FRIDAY/voice_acceptance/score_check.py`. UTP-023 stays proposed pending a staged room, independent input/output capture, and actual language fixtures. This is a fixed measurement tool, not a fix for speech quality.

## Fixed Futuris invalid calibration evidence (partial UTP-019)

[Calibration revision 5e60ebf](https://github.com/surendra2304/FRIDAY-Universe/commit/5e60ebffab9d02b6febc986f439ad85fd1c0c588) is on `dot/fix-futuris-calibration-pairs-20261210`. The metrics wrapper no longer reports measured scores from mismatched, nonfinite, out-of-range, or nonbinary input. Valid cohorts retain the original calculation; invalid cohorts have an explicit uncalibrated result and no fabricated scores. Five deterministic tests passed, including parameterized invalid cases. Re-run with the Futuris dependencies present: `PYTHONPATH=Futuris python3 -m unittest discover -s Futuris/tests/evaluation -p test_calibration_input_integrity.py`. This does not verify a holdout forecast, greenlight providers, or repair the separate service degradation.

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
