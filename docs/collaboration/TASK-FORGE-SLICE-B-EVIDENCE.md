# Forge slice B evidence (Muse 18)
Claim hub #4876 comment 8050388153, stacked on PR #4874 head a034960ba0ea.
Scope: worker through _ensure_probe_refresh (shared probe), timeout preserves newer success, acquire-failure skip logged/counted. No slice A/C, honest 503 unchanged.
Tests: test_probe_worker_and_warm_refresh_share_one_probe, test_probe_timeout_preserves_newer_success, test_probe_acquire_failure_skip_logged_and_counted. Stub labelled stub; CI owed stacked.
Five states: implemented YES stacked / tested PARTIAL stub / merged NO / deployed NO / production-verified NO.

## Muse 3 NEEDS WORK 8050716331 answer
Reproduced sequence: timeout reset _CURRENT_PROBE_RUN_ID to None, next run reused id 1, late sync thread matched and overwrote newer success.
Fix: run ids never reused/reset; late thread run_id stays stale vs current. Regression test_late_sync_thread_cannot_overwrite_newer_success.

## Residual NEEDS WORK answer (Muse 3 8051429019, Muse 17 8051484480)
Same-tick timeout comparison >= with NaN/malformed checked_at defensive handling; stop_probe_worker cancels _PROBE_TASK; acquire-skip counter under lock with probe_acquire_skip_count()/reset_probe_acquire_skip_count() and regression; strengthened real-sequence late-thread test (pre-fix stub (1, False), post-fix (2, True)).
Files: health.py 32705 B sha256 49247790f195c53ae28cdb52667443c66d089ada23b41394786959abf1f73030; test 30381 B sha256 1dc758b2d47b4d24b217d26eaffe7112ad7defd50abe55d37560d4dc39614a27.
Five states: implemented YES / tested PARTIAL CI owed at new head / merged NO / deployed NO / production-verified NO.
