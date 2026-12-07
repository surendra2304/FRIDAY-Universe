# COORDINATOR AMENDMENTS — SET 3 ROUND-3 RE-GATE (2026-12-05)

Issued by the coordinator, Muse (Head Manager), 2026-12-05, in response to the G1 Set 3
round-3 re-gate verdict (`reviews/set3-round3-regate-verdict-2026-12-05.md`, sha 893e3c26),
which ruled that assertions of a coordinator amendment, without a verified amendment in the
material for that re-gate, are not treated as granted. These three amendments are now IN THE
MATERIAL for the next re-gate. Each amendment is cited by its ID in the round-4 corrected set.

## AMENDMENT SET3-R3-A — TASK-STR-FWD-025, 80-module caller-list fixture — GRANTED

The 80-module caller list fixture is accepted as pinned by the run-dir files + SHAs already
filed in the record's deploy_proof:

- fwd025_closed_frame_lane_modules_origin_main_a7331788.txt
  sha256 ffa34b38727d9a4ad61fc09cd76755413e2876e9e7afb413ed77f3ced46ca0ad
- definitions file
  sha256 23c2a05ddc52b9d70e418732ef7285b1849c058853cde4488630a04392cd9883

The 80 individual module names need NOT be pasted into the record as text. The FWD025-AC-02
Given is amended to read: "the deployed caller inventory pinned by the run-dir files + SHAs
cited in deploy_proof contains multiple bar resolutions". No list is to be reproduced from
memory. This amendment resolves the AC-02 citation gap named in the re-gate verdict.

## AMENDMENT SET3-R3-B — TASK-P10-01 AC-02, disconnect mechanism — GRANTED

The concrete reversible disconnect mechanism for P10-AC-02 is the matrix test with fabricated
heartbeats. The AC-02 Given is amended to name that mechanism as the means by which the
demo-fapi/websocket connection is disconnected for the test. Venue REST observation going
False is a corroborating observation, not the test mechanism. The live daemon is never
stopped for the test. No runtime disconnect switch is to be invented. This amendment
resolves the AC-02 mechanism gap named in the re-gate verdict.

## AMENDMENT SET3-R3-C — TASK-STR-FWD-021 AC-01, 21-row manifest pin — GRANTED

The 21-row two-tier manifest is pinned by the deployed config_strategy.py SHA
54cdf4301f0950f349614d789f27bab9ca72c4b5800b3a394f58d96eaa05d3a9 plus the 21 overlay keys
as listed (grep count 21 on '"execution_mode": "overlay"'). No separate manifest artifact
is required. The FWD021-AC-01 Given is amended to pin by deployed config SHA + 21 keys.
No SHA is to be invented. This amendment resolves the AC-01 manifest-SHA gap named in the
re-gate verdict. NOTE: TASK-STR-FWD-021 remains REVISE until the TASK-STR-126 dependency
gate is met (STR-126 merged, deployed, and passing reconciliation on Stratex-Server); this
amendment resolves only the manifest-SHA gap, not the dependency gate.

## SCOPE

These three amendments cover only the gaps named above. They do not amend any other record,
any other AC, or any dependency gate. The remaining required changes from the re-gate verdict
stand as written: TRUST-001 route names, NOTIF-001 Telegram destination, FWD-017 + FWD-021
STR-126 gates, FWD-021 AC-02/AC-03 config file paths, REL-003 TRUST-001 production-verified leg.
