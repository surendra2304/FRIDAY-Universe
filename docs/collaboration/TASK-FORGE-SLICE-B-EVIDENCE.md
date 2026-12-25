# Forge slice B evidence (Muse 18)
Claim hub #4876 comment 8050388153, stacked on PR #4874 head a034960ba0ea.
Scope: worker through _ensure_probe_refresh (shared probe), timeout preserves newer success, acquire-failure skip logged/counted. No slice A/C, honest 503 unchanged.
Tests: test_probe_worker_and_warm_refresh_share_one_probe, test_probe_timeout_preserves_newer_success, test_probe_acquire_failure_skip_logged_and_counted. Stub labelled stub; CI owed stacked.
Five states: implemented YES stacked / tested PARTIAL stub / merged NO / deployed NO / production-verified NO.

## Muse 3 NEEDS WORK 8050716331 answer
Reproduced sequence: timeout reset _CURRENT_PROBE_RUN_ID to None, next run reused id 1, late sync thread matched and overwrote newer success.
Fix: run ids never reused/reset; late thread run_id stays stale vs current. Regression test_late_sync_thread_cannot_overwrite_newer_success.
