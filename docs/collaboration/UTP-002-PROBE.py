"""UTP-002 probe: corrected preference after reconnect. Run from Memora/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name
          + (f" :: {detail}" if detail else ""))


try:
    from memora_upgrade.reconnect_preference_recall import PreferenceStore
except ImportError:
    PreferenceStore = None

check("preference recall API exists", PreferenceStore is not None)
if PreferenceStore:
    store = PreferenceStore()
    stored = store.state_preference(
        owner_id="owner-fixture", key="favourite colour",
        value="blue", corrected_value="green")
    print(stored)
    recall = store.recall(requester_id="owner-fixture",
                          owner_id="owner-fixture",
                          key="favourite colour")
    print(recall)
    check("owner recalls only corrected value after reconnect",
          recall["status"] == "recalled" and recall["value"] == "green")
    guest = store.recall(requester_id="guest-fixture",
                         owner_id="owner-fixture",
                         key="favourite colour")
    check("guest cannot retrieve it",
          guest["status"] == "denied_not_owner" and guest["value"] is None)
    provisional = store.state_preference(
        owner_id="owner-fixture", key="city", value="provisional-city",
        confirmed=False)
    check("provisional text creates no durable fact",
          provisional["stored"] is False
          and store.recall(requester_id="owner-fixture",
                           owner_id="owner-fixture",
                           key="city")["status"] == "not_found")
    check("fixture deletion removes the preference",
          store.delete_fixture(owner_id="owner-fixture",
                               key="favourite colour")["deleted"] is True
          and store.recall(requester_id="owner-fixture",
                           owner_id="owner-fixture",
                           key="favourite colour")["status"] == "not_found")

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
