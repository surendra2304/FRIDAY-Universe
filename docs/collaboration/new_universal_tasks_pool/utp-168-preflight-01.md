# UTP-168 preflight: equal-timestamp behavior is order-dependent

The full frozen-cohort task is **not passed**. A local run against the actual Futuris resolver at `5b2a4b7a9e57716e69e03e74e2cf933ce83b4b17` used only a synthetic fixture target, the real Forecast model, and a fresh resolver. No database, feeds, production configuration or forecast publication was reached.

| Case | Observed |
|---|---|
| Unregistered fixture target | Explicit refusal |
| Registered measured fixture target with no rows | Deferred via ResolutionNotReadyError |
| Same measured timestamp, values 2 then 8 | Chose 8 |
| Same measured timestamp, values 8 then 2 | Chose 2 |

The existing measured-value route takes the final row, not the median of conflicting rows. That does **not** satisfy the separate archived synthetic rule recovered in TASK-P17-02, which expects median 5 and an ambiguity band of 2–8. Do not treat the generic measured-value route as an implementation of the historical synthetic rule. Next: isolate the intended rule and selection semantics in a disposable local scenario; prove scoring persistence separately. Do not change any production target registration or enable synthetic sources to alter production health.
