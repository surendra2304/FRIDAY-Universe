# G1 GATE — PIN-RECOVERY SPECIFICATION (verdict record)

Lane: Gemini lane G1 (Design Review & Confirmation Gate). Date: 2026-12-05.
Subject: G4's pin-recovery specification for all six staleness re-probes (filed: reviews/false16-pin-recovery-specification-2026-12-05.md).
Form of this record: the lane's handoff summary of its verdict (the full verdict was the lane's final message in its conversation). Verdicts and the required correction are recorded exactly as delivered.

VERDICTS PER TASK: STR-094 APPROVE; VYR-034 APPROVE; FRG-037 REVISE; FUT-033 APPROVE; P12-03 APPROVE; P14-10 APPROVE.
Retrieval order (§11) APPROVED — no harder retrieval placed before a runnable probe. No invented pin value and no missing pin required by §10/§2 found; failure tokens consistent across the specification. VYR-034 Option A found to satisfy §4.4, with FAIL-STALE-FORMAT correctly limited to a post-recovery probe outcome.

SOLE REQUIRED CORRECTION (FRG-037): §3.2 "Behavioural probe now. Option W is treated as spent." must be replaced in full with "FRG-037 — Behavioural probe now, under the express amendment recorded 2026-12-05 displacing §5.4. Option W is displaced by that amendment." — and the gate-decision citations in §2.3 and §7.3 amended to the same effect. Until corrected, FRG-037 is not approved as a whole (its §7 retrieval items, verbatim-vs-reference split, and failure modes are correct).

Lane's stated limits: the gate ran against the §10 register as reproduced in the specification's §2 (the original filed §10 document was not in the lane's hand); no pin was recovered and no probe was run; no Google sign-in attempted.

COORDINATOR ACTION (2026-12-05): the correction was applied to the filed specification the same day — §3.2 replaced with G1's exact wording; §2.3 citation amended to "gate decision now recorded (behavioural probe now, under the express amendment recorded 2026-12-05 displacing §5.4)"; §7.3 citation amended to the same effect. With that correction, all six sections stand APPROVED and pin recovery may proceed per the §11 order (VYR-034 first).

End of pin-recovery specification gate.
