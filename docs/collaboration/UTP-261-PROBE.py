"""UTP-261 probe: migration diagnostics. Run from Memora/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from memora_upgrade.migration_diagnostics import inspect_migration
except ImportError:
    inspect_migration = None

check("migration diagnostics API exists", inspect_migration is not None)
if inspect_migration:
    rows = [{"event_id": "fixture-event-1", "cloud_synced": "pending"},
            {"event_id": "fixture-event-2", "cloud_synced": "confirmed"}]
    log = ["diagnostic:fixture-issue-alpha"]
    ok = inspect_migration(rows, diagnostic_log=log)
    failed = inspect_migration(rows, diagnostic_log=log,
                               fail_with="fixture_typed_failure")
    blocked = inspect_migration([{"event_id": "fixture-event-3"}],
                                diagnostic_log=log)
    print(ok)
    print(failed, blocked)
    check("log preserved, sync states retained",
          ok["diagnostic_log"] == log
          and ok["rows"][0]["cloud_synced"] == "pending"
          and ok["cloud_sync_claimed"] is False)
    check("failure log kept",
          failed["diagnostic_log"][-1]
          == "migration_failed:fixture_typed_failure")
    check("missing lifecycle blocks",
          blocked["accepted"] is False
          and blocked["status"] == "blocked_missing_lifecycle")

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
