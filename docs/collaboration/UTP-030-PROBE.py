"""UTP-030 probe: approval recovery without duplicating notification/action.

Disposable queue file, mock notification sink, counted no-op executor.
No real notification, external message, or high-risk operation.
Run from Sentinel/ with PYTHONPATH=.
"""
import os, sys, tempfile
os.environ["TELEGRAM_BOT_TOKEN"] = "utp030-fake-token"
os.environ["TELEGRAM_CHAT_ID"] = "utp030-fake-chat"
os.environ.pop("DISCORD_WEBHOOK_URL", None)
os.environ.pop("SENTINEL_DISCORD_WEBHOOK_URL", None)
tmp = tempfile.mkdtemp(prefix="utp030-")
os.environ["SENTINEL_PENDING_APPROVALS_PATH"] = os.path.join(tmp, "queue.json")
os.environ["SENTINEL_ENV_FILE"] = os.path.join(tmp, "nope.env")

import sentinel.gatekeeper.approval_dispatcher as dm
from sentinel.gatekeeper.approval_dispatcher import ApprovalDispatcher

RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))

sink = {"up": False, "sent": 0}
def mock_send(self, text):
    if not sink["up"]:
        return False
    sink["sent"] += 1
    return True
ApprovalDispatcher._send_telegram = mock_send

def fresh():
    ApprovalDispatcher._instance = None
    return ApprovalDispatcher()

executed = []
def execute_if_approved(record):
    if record is not None and record.status.value == "APPROVED":
        executed.append(record.request_id)

# 1. Submit during notification outage, restart, sink recovers.
d1 = fresh()
p = d1.submit_approval("UTP030", "guarded_noop", {"probe": True},
                       risk_level="HIGH", timeout_sec=3600)
check("outage: no notification delivered while sink down", sink["sent"] == 0, f"sent={sink['sent']}")
check("pending persisted", os.path.exists(os.environ["SENTINEL_PENDING_APPROVALS_PATH"]))

sink["up"] = True
d2 = fresh()  # restart
pending_list = d2.get_pending_list()  # first use triggers restore/recovery
check("restart: pending approval restored", any(x["request_id"] == p.request_id for x in pending_list))
check("recovery: exactly one logical notification after outage+restart",
      sink["sent"] == 1, f"sent={sink['sent']}")

d2b = fresh()  # second restart must not re-notify
d2b.get_pending_list()
check("second restart: no duplicate notification", sink["sent"] == 1, f"sent={sink['sent']}")

# 2. Valid approval executes no-op exactly once, receipt replay included.
decided = d2b.decide(p.token, approve=True, reason="utp030")
execute_if_approved(decided)
check("valid approval APPROVED", decided is not None and decided.status.value == "APPROVED")
replay = d2b.decide(p.token, approve=True, reason="replay")
# A caller executing on an APPROVED receipt must not run twice: the
# replayed receipt must be recognisably the same single decision.
check("receipt replay does not create a second decision",
      replay is not None and replay.decided_at == decided.decided_at,
      f"decided_at {decided.decided_at} vs replay {getattr(replay,'decided_at',None)}")
flip = d2b.decide(p.token, approve=False, reason="flip attempt")
check("decided approval cannot be flipped by replay",
      flip is not None and flip.status.value == "APPROVED",
      f"status={getattr(flip,'status',None)}")
check("no-op executed exactly once", executed == [p.request_id], f"executed={executed}")

# 3. Restart after decision: state persists, still not executable twice.
d3 = fresh()
again = d3.decide(p.token, approve=True, reason="post-restart replay")
check("post-restart replay keeps APPROVED single decision",
      again is not None and again.status.value == "APPROVED" and again.decided_at == decided.decided_at)
check("no duplicate notification across decision restarts", sink["sent"] == 1, f"sent={sink['sent']}")

# 4. Expired approval executes zero times.
p2 = d3.submit_approval("UTP030", "guarded_noop_expired", {}, risk_level="HIGH", timeout_sec=3600)
sent_before = sink["sent"]
check("second approval notified once", sent_before == 2, f"sent={sent_before}")
p2.expires_at -= 7200  # fake-clock advance beyond expiry
d3._persist_pending()
expired = d3.decide(p2.token, approve=True)
execute_if_approved(expired)
check("expired approval EXPIRED, not executable",
      expired is not None and expired.status.value == "EXPIRED")
check("expired executed zero times", p2.request_id not in executed)

# 5. Unknown approval non-executable.
unknown = d3.decide("utp030-unknown-token", approve=True)
execute_if_approved(unknown)
check("unknown approval returns None / non-executable", unknown is None)
check("executor total still exactly one", len(executed) == 1, f"executed={executed}")

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
