# Beginning task-pool execution: three isolated checks

All source modules were taken from main revision `5b2a4b7a9e57716e69e03e74e2cf933ce83b4b17`. These are new test executions and reproducible fixtures, not claims of writing the underlying existing product code. No deployment, production verification, owner account access, exchange or provider calls.

| Task | Result | Evidence and remaining scope |
|---|---|---|
| UTP-159 Stratex | **Full named offline fixture passed** | [Runner](scenarios/utp_159_demo_calendar.py) exercised six explicitly labeled events through both the real classifier and the parsed-row route. Both returned high only for US GDP, US CPI and US GDPNow; Canada GDP and two ratio/current-account shapes stayed low. Module blob `4384accb6a02a5729a626d5e892ed5d080d5f987`. This does not validate a live calendar, blank-country policy, forecasts or trading. |
| UTP-162 Inference | **Component pass; task still open** | [Runner](scenarios/utp_162_cancellation_component.py) exercised one waiter leaving while another still succeeds, last-waiter cancellation with synchronous cleanup, and a successful clean retry. Exact deduper blob `5c949c8fe2cff6ed20e233d2ded3e11b244b51a2`. Still needs full gateway and cache behavior. |
| UTP-164 FRIDAY | **Component pass; task still open** | [Runner](scenarios/utp_164_theme_component.mjs) exercised four resolver/storage scenarios and the bare server snapshot on blob `76818fdd5361c9ca4475e684f63f2f99289ec7c8`. Still needs the rendered ThemeRoot startup/hydration case in an isolated browser. |

The original seven implementation statuses are unchanged. UTP-159 is an offline acceptance pass of pre-existing code, not another code implementation or a live result.
