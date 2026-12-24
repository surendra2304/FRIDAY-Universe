"""UTP-002 probe: corrected-only owner recall after reconnect."""
import sys
sys.path.insert(0, "Memora")
from memora_upgrade.reconnect_recall import ReconnectRecall

store = ReconnectRecall()
store.state_preference(owner_id="owner-1", key="tea",
                       value="with sugar",
                       corrected_value="without sugar", turn_stamp=100)
checks = []
owner = store.recall(requester_id="owner-1", owner_id="owner-1",
                     key="tea")
checks.append(("owner hears only corrected value",
               owner["spoken_answer"] == "without sugar"))
checks.append(("transcript/receipt/answer agree",
               owner["transcript"] == owner["spoken_answer"]
               == owner["receipt"]["value"]))
guest = store.recall(requester_id="guest-1", owner_id="owner-1",
                     key="tea")
checks.append(("guest cannot retrieve",
               not guest["complete"] and "sugar" not in str(guest)))
store2 = ReconnectRecall()
store2.state_preference(owner_id="o", key="k", value="v",
                        turn_stamp=1, completed=False)
checks.append(("provisional never durable",
               store2.recall(requester_id="o", owner_id="o", key="k")
               ["status"] == "not_found"))
checks.append(("fixture deletion",
               store.delete_fixture(owner_id="owner-1", key="tea")
               ["complete"]))
for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)}")
sys.exit(0 if all(ok for _, ok in checks) else 1)
