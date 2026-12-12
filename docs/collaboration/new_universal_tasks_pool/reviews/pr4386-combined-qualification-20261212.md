# #4386: combined offline check of 13 proposed patches

Tested Work PR head `3e8325f3265041e6823a8538b1a2eebf7a0913d3` in a disposable checkout. All 13 patches below applied together with `git apply --check` then `git apply`, in table order. No Work-branch change or merge. These are the same separately published review patches, not new PR revisions.

| Slice | Patch | Git blob |
|---|---|---|
| UTP-009 | [Cortex exact follow-up receipt](pr4386-utp009-exact-followup-receipt.patch) | `14369695f5798c9fa2309727c4dec465a82c9197` |
| UTP-035 | [Forge stale graph failure](pr4386-utp035-stale-failure.patch) | `270b1e62917af1ab5ad21dfee847dbad65abe826` |
| UTP-007 | [Forge source handoff](pr4386-utp007-source-handoff-status.patch) | `1d2ac1e5aaaa556008fafc745685cefa1d21343a` |
| UTP-041 | [Forge stopped-poll manifest](pr4386-utp041-stopped-poll-manifest.patch) | `092fcf2660364fb401dd0c86c5805e534470eb57` |
| UTP-224 | [Greenhouse source status](pr4386-utp224-greenhouse-source-status.patch) | `dd762cc1047c5ea6a9d5a3d7effe85c54e7e1ac3` |
| UTP-224 | [FRIDAY posting identity](pr4386-utp224-relative-listing-identity.patch) | `ea41e29ef27931391b5c6e230dfb814775447194` |
| UTP-005 | [Futuris observation integrity](pr4386-utp005-observation-integrity.patch) | `f82cc025ce0feb501f3f4137d2f7fce469b9c979` |
| UTP-039 | [Futuris durable score totals](pr4386-utp039-durable-score-totals.patch) | `28b9ed23d6008e59aeee7f20cea6604c8d0fe576` |
| UTP-040 | [IntelX watch receipts](pr4386-utp040-watch-receipts.patch) | `774d7d80a094ab6f3ddcedc95e09592f486f049f` |
| UTP-004 | [IntelX consumer acknowledgment](pr4386-utp004-consumer-ack.patch) | `30daba9f904de4801453fe3dc75f67aa22ec6f49` |
| UTP-036 | [IntelX original-excerpt fallback](pr4386-utp036-original-excerpt-fallback.patch) | `bfe69aa7c53349d0f8785bbc3b83556db14e0805` |
| UTP-006 | [Stratex demo reconciliation](pr4386-utp006-reconciliation-coverage.patch) | `5bd13a2b5b023a4d32c0d67d1da992626491a237` |
| UTP-249 | [Stratex calculator boundaries](pr4386-utp249-numeric-boundaries.patch) | `479412dbebe65a139d50045417b9da2085479bce` |

## Results: 186 isolated checks passed

| Lane | Selected pytest modules (basename) | Pass |
|---|---|---:|
| Cortex | `test_utp009_friday_lead_follow_up.py` | 7 |
| Forge | `test_frg011_verdict_consistency.py`, `test_delegate_mode_truthfulness.py`, `test_frg012_dag_drain.py`, `test_utp007_friday_consumer_path.py` | 74 |
| FRIDAY | `test_ig_frd_003_job_hunt.py` | 24 |
| Futuris | `test_fut025_scoring_session_isolation.py`, `test_utp005_measured_market_abstention.py` | 15 |
| IntelX | `test_utp004_consumer_delivery.py`, `test_utp036_unsynthesized_research.py`, `test_utp040_watch_delivery_states.py` | 13 |
| Stratex | `test_options_pricing.py`, `test_utp006_demo_reconciliation.py` | 53 |

Tests ran in per-lane processes with disposable/SQLite state as needed, a no-external-network guard and no production credentials. The Forge graph suite was supplied only a temporary directory fixture; IntelX used its SQLAlchemy models on a temporary SQLite database. No network/provider or venue call, order, or deployment was made.

Next: integrate these as a candidate in an authorized review branch, run this matrix and normal CI on the resulting commit, then agree on safe owner-path validation. These are selected suites, not full CI, all-PR or whole-fleet qualification. UTP-003 and UTP-012 review patches were not in this bundle. No backup or Futuris recovery or new owner-path acceptance is claimed.
