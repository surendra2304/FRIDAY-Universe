"""UTP-071 adversarial probe. Run from repo root: python3 docs/collaboration/UTP-071-PROBE.py"""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "IntelX"))
from intelx.upgrade.alert_digest import AlertDigestRouter  # noqa: E402

NOW = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)


def item(**overrides):
    base = {"event_id": "e1", "title": "T",
            "link": "https://example.test/a", "observed_at": NOW,
            "priority": "routine"}
    base.update(overrides)
    return base


def main():
    checks = []
    shaped = "sk-" + "proj-" + "A" * 16
    checks.append(AlertDigestRouter().process(
        item(priority="   "), now=NOW)["reason"] == "invalid_priority")
    out = AlertDigestRouter().process(item(event_id=shaped), now=NOW)
    checks.append(out["reason"] == "invalid_event_id" and shaped not in repr(out))
    out = AlertDigestRouter().process(
        item(title="sec-ret = hunter2value"), now=NOW)
    checks.append(out["reason"] == "invalid_title"
                  and "hunter2value" not in repr(out))
    out = AlertDigestRouter().process(
        item(link="https://example.test/a?api%5fkey=hunter2value"), now=NOW)
    checks.append(out["reason"] == "invalid_source_link")
    out = AlertDigestRouter().process(
        item(event_id="secretary-1", title="Secretary tokenizer report",
             link="https://example.test/secretary"), now=NOW)
    checks.append(out["action"] == "queued_for_digest")
    out = AlertDigestRouter().process(
        item(url="https://example.test/other"), now=NOW)
    checks.append(out["reason"] == "invalid_source_link")
    router = AlertDigestRouter()
    router.process(item(), now=NOW)
    checks.append(router.flush_digest(
        now=datetime(2026, 12, 24, 13)) is None)
    checks.append(router.process(item(), now=NOW)["reason"]
                  == "replay_duplicate")
    print(f"{sum(checks)}/{len(checks)} probe checks passed")
    return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
