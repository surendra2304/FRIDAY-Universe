# UTP owner demo snapshot release gate — offline plan only

Source reviewed: `ebb9545a40f190896d2ae29924c8c19b6a439e55` (main `cb3c987c2d3e51f6c6b109ef003818998eefe582`).
CI: https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51131938388 (success, isolated tests).
Live read-only patch dry-run was successful previously, but **not** a current deploy authorization, not production test, and not evidence that the same preimages still exist.

## Fixed scoped inventory and previous read-only preimages

| path (relative to checkout) | last inspected live Git blob SHA-1 | exact reviewed Git blob SHA-1 |
|---|---|---|
| Stratex/api/friday_supervision.py | e685784032150a8689f0dfc07e6420b584750c6b | ebcbbc7860b7a3709754e609637f37c6ce043060 |
| Stratex/owner_demo_snapshot.py | ABSENT | 57717ea0e5a01fc324148678554ed8ad23918e23 |
| Stratex/autonomy/multi_venue_engine.py | a8056cfd9b2aeb20ab73c14b380f3f810c3f67e6 | c401b575d38b0114611b7bb3b26d2638f4fde1be |
| Stratex/autonomy/run_daemon.py | b77a8dac0266df3030e1a5151cc8daee6d1c1bed | 8116642a214eb4f868fb33c8e6203edfb75eb4cd |
| Stratex/exchanges/binance_futures_adapter.py | ba6db76adc974179f7255605a08f6e80f6f5b22f | 519b3d67a904dbc14f1ccf876de8b3b52af05e83 |

The daemon, multi-venue engine and adapter live files have uncommitted collaborator edits. **Never replace these with the reviewed Git blobs, checkout/reset, deploy main, or overwrite collaborator changes.** The reviewed hashes identify the candidate bytes, *not* the expected producer postimages on dirty live files. A verbatim reconciled diff adjunct is provided beside this document, previously passing live read-only git apply --check; revalidate against a fresh snapshot before any authorized change. No state/data, config, credential, order, risk or unrelated service path belongs in this bundle.

## Phase A: read-only API registration (optional, not sufficient acceptance)

The clean API preimage equals the reviewed source base. The exact two files are already in the pinned source revision: the API registration (six lines) and new root-level module. This phase can be released independently provided service imports and file access are proven first, and a brief **Stratex API-only** restart separately authorized. Current unit was Stratex.service, daemon Stratex-Daemon.service; do not assume service layout unchanged. Do not restart daemon.

In an isolated scratch directory retrieve only the two named pinned files, verify Git blob hashes, compile and execute actual auth-scoped Flask fixture tests. On future authorized rollout:

1. Re-read canonical two-file preimage with hash-object, require API exact preimage and module absent; reject symlinks and changes. Verify API service actually uses this tree; check auto-reload disabled and daemon PID/start timestamp is stable. Do not read credentials or touch service state.
2. Keep previous API file (exact bytes/owner/mode) and record module absence in root-owned read-only rollback package outside working tree. A safe deploy should stage immutable files and use the service's supported isolated source mechanism, **only if** the root module import and existing runtime paths stay unchanged. In particular the module's fallback ledger path uses `Path(__file__).resolve().parent / 'state'`, so an alternate module directory without an explicitly verified existing state override would read the wrong ledger. Do not bind the full Stratex directory read-only (state/data may be written by the daemon), modify a shared runtime import path, or create mountpoints on canonical via guesswork. If no proven API-only package/bind mechanism is available, stop for explicit reviewed maintenance rather than improvised live copy.
3. If an operator-approved two-file install is used instead, re-check both preimages, place the verified new module by same-filesystem no-clobber publication, then atomically replace only the API file with matching permissions; verify exact hashes. Restart only Stratex.service, not daemon, only after separately authorized maintenance. On failure, restore exact previous API bytes and remove the new module **only if its candidate hash is unchanged**, then restore API service. If any foreign change appears, stop and preserve it. No automatic retry or second service restart.
4. Check fresh authenticated GET and existing API health plus unchanged daemon PID/start timestamp. Unauthorized requests fail scope check. Existing legacy heartbeat has no explicit verified owner evidence: proper return is HTTP 503 UNAVAILABLE (not HTTP 200 or guessed balance). Never call the legacy supervision POST, retired engine or provider to fill this gap.

## Phase B: producer — HOLD while active demo exits/positions are supervised

Additional three files are necessary to produce verified heartbeat evidence; they are not an API-only change. Prior actual live preimages were dirty. To prepare (offline), copy only these three source files from an authorized sanitized read-only snapshot, compare hashes to the above checked preimages (mismatch means new review), apply exact reconciled diff using `git apply --check` then `git apply` **in scratch**, not canonical. Include new snapshot module from the exact reviewed source. Compare before/after diff: only the intended owner telemetry additions, no changed risk, sizing, strategy rules, order or exit logic; re-evaluate collaborator differences. Compute exact postimage SHA-256 and Git blob hashes, compile; rerun the actual producer and owner-snapshot fixture suite against **this reconciled source** and document results. Until this is done, producer release remains blocked (CI on the clean reviewed source does not establish dirty-runtime compatibility).

No producer activation without a separately approved safe maintenance procedure: daemon restart interrupts exit/position supervision and monitoring, including active demo positions. Do not pause trading, alter risk, place or close orders, invoke broker APIs or credentials, or restart any service as part of this gate. No automatic restart to make the route green. When an authorized maintenance window exists, preserve root-owned immutable rollback preimages/metadata and exact scoped package; re-check fresh hashes and process identities; require current confirmed continuity plan for supervision. Verify read-only authenticated route after producer restart without changing positions or making an order. If heartbeat evidence does not pass strict checks, return unavailable and follow the pre-approved recovery plan; do not restart blindly again.

## Contract/acceptance

GET /v1/friday/supervision/demo-snapshot, existing FRIDAY read scope, 200 only for fresh demo/guard evidence from the verified read cycle (not a cryptographic heartbeat signature), otherwise 503 with reason and null data. Separate observed_at and published_at must both be ordered and within 60 seconds. Actual owner balance is validated USDT explicit wallet value, open count only from successful strict position read. Conflicting legacy/scorecard counts are reported separately. No private trade rows. GET does not initiate venue reads, retired engine or order logic. This is not a profitability claim and does not authorize financial transactions.

Prior sample on old daemon (18:02:17 UTC) was balance 10090.2525375 USDT and headline count 22, with no runtime demo attestation. Not current and cannot legitimately become 200 by copying or synthesizing proof. API-only deployment intentionally cannot establish live demo acceptance.
