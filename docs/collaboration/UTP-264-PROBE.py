"""UTP-264 probe: notification ack. Run from Sentinel/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from sentinel.core.policy.notification_ack import (
        MockNotificationChannel)
except ImportError:
    MockNotificationChannel = None

check("notification ack API exists", MockNotificationChannel is not None)
if MockNotificationChannel:
    channel = MockNotificationChannel(channel_id="fixture-channel")
    delivered = channel.send(action_id="fixture-action-1",
                             channel_id="fixture-channel")
    retry = channel.send(action_id="fixture-action-1",
                         channel_id="fixture-channel")
    queued = MockNotificationChannel(
        channel_id="fixture-channel", acknowledge=False).send(
        action_id="fixture-action-2", channel_id="fixture-channel")
    missing = MockNotificationChannel(
        channel_id="fixture-channel", route_available=False).send(
        action_id="fixture-action-3", channel_id="fixture-channel")
    print(delivered)
    print(queued, missing)
    check("explicit ack delivers", delivered["status"] == "delivered"
          and delivered["receipt"]["accepted"] is True)
    check("queued/missing stay unverified",
          queued["status"] == "unverified"
          and missing["status"] == "unverified")
    check("retry no duplicate effect",
          retry["receipt"] == delivered["receipt"]
          and channel.effects == 1)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
