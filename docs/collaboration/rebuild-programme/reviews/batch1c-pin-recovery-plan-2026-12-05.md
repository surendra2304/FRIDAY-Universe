# Batch 1c Part 2 — Pin-Recovery Plan for the 6 WILL-FAIL Split Routes

Coordinator header (filed 2026-12-05 ~05:55 IST from the G4 browser handoff body):
- Source: Gemini 4 ("Proof-Route Audit", gemini.google.com/app/9a2b4508b4754f3d).
  Re-delivered as the task's final output 05:53–05:55 IST (the first delivery arrived
  only as a harness summary — conversation-message text does not arrive; the re-delivery
  in final-output form carried the full plan text, per the handoff transport rule).
- Covers INT-01A, INT-01B, FUT-01A, FUT-01B, VYR-01A, VYR-01B only. Re-audit verdict for
  all six: WILL-FAIL. Claim Header satisfied: NO on all six. MEM-03A/MEM-03B are out of
  scope (designs not on disk — recover from the ChatGPT 1 conversation first).
- NO pin value was invented: every pin value is UNRECOVERED, including merged_commit_sha,
  ci_run_url, deploy_proof, evidence_destination and independent_verdict on all six
  (no source in the conversation; CI reconstructed after the fact is labelled POST_HOC_CI).
- All six routes remain WILL-FAIL until every pin is recovered and frozen. The pin
  recovery itself rides the retrieval pass (bridge) — a coordinator-driver/continuity job,
  not a lane job. FUT-01A runs only at the next eligible natural scheduler boundary
  (no manual kicks). The probe operator cannot self-verify (independent_verdict needs a
  named second reviewer).

BATCH 1C PART 2 REVISE APPLICATION — PIN-RECOVERY PLAN FOR THE 6 WILL-FAIL ROUTES

SCOPE AND STATUS
This plan covers INT-01A, INT-01B, FUT-01A, FUT-01B, VYR-01A and VYR-01B only. Re-audit verdict for all six: WILL-FAIL. Claim Header satisfied: NO on all six. MEM-03A and MEM-03B are out of scope for this plan; their designs are not on disk and must be recovered from the ChatGPT 1 conversation first. No route in this plan is executable now. A route becomes executable only when every pin listed for it in (a) has been recovered, frozen in its Claim Header in (c), and re-verified by the single claim command in (c) immediately before the probe. Until then its verdict stays WILL-FAIL.

RULES FOR ALL SIX ROUTES
1. No pin value is invented in this plan. Every pin whose value is not supplied in this conversation is marked UNRECOVERED. A value guessed, assumed, or copied from a different route is not a recovery.
2. Freeze before probe: resolved path + sha256 + deployed SHA + entrypoint + fixture/config identifiers are recorded in the Claim Header, then the claim command is re-run immediately before the probe. If the re-run returns a different path, SHA, or config sha256, STOP — do not run the probe.
3. A /health response, an HTTP 200, process-up, a dispatch acknowledgement, a queue status, a scheduler status, or a detached QA/PASS status never counts as a behavioural probe.
4. No mocks, no manual kicks, no manual API invocation presented as a scheduled run. FUT-01A runs only at the next eligible natural scheduler boundary.
5. CI reconstructed after the fact is labelled POST_HOC_CI and is not treated as a claim-time CI pass.
6. The probe operator cannot self-verify. independent_verdict requires a named second reviewer who independently re-runs the probe checks.

GLOBAL PINS — UNRECOVERED ON ALL SIX ROUTES
These four pins have no source in this conversation and cannot be recovered from a live host alone. They must be supplied by the owner of the CI system, the deploy system, the evidence store, and the review, respectively, before any of the six routes can run:
- merged_commit_sha: UNRECOVERED on all six. Recoverable on the live host only after the worker/service boundary is resolved (see each route, step R1). Value: UNRECOVERED.
- ci_run_url: UNRECOVERED on all six. No CI host, provider, repository, or run URL is supplied. Source: the CI system that ran the checks for the merged commit. Do not invent a CI host or URL. If the run is reconstructed after the fact, label it POST_HOC_CI.
- deploy_proof / deploy receipt: UNRECOVERED on all six. No deploy log, deploy receipt, or deploy-system path is supplied. Source: the deploy system log/receipt entry matching the frozen SHA and the host. systemctl ActiveEnterTimestamp and journal start time are corroboration only, not a deploy receipt.
- evidence_destination: UNRECOVERED on all six. No evidence store, file path, or filing location is supplied. Source: the owner must name the evidence destination before the probe. Do not file evidence to an assumed path.
- independent_verdict: UNRECOVERED on all six. No reviewer name or review method is supplied. Source: a named second reviewer, independent of the probe operator, re-running the probe checks and signing the verdict.
- cleanup path/command: UNRECOVERED on all six until the boundary is resolved. Source: the deployed service definition and deployed code on the live host once the boundary is known; record the exact cleanup/restoration command and path before the probe, and run it after the probe.

---

## 1. INT-01A — INT01A-LIVE-01 — PRODUCTION_LIVE — IntelX-Server:8005 — IntelX fast-lane live alert delivery
Re-audit verdict: WILL-FAIL. Claim Header: NO. Failing step: entrypoint, trigger, deploy proof, five-piece evidence contract.

(a) Exact missing pins
P1. Fast-lane worker/service boundary on IntelX-Server:8005 — UNRECOVERED. Known only: service IntelX.service on IntelX-Server:8005; the fast-lane worker inside/beside it is not identified.
P2. Live feed ingestion entrypoint and fast-lane route — UNRECOVERED.
P3. Feed/provider and input envelope (source feed, provider, event envelope fields) — UNRECOVERED.
P4. Trigger identity: one independently corroborated real breaking-news event, with its independent corroboration source and event identity — UNRECOVERED.
P5. merged_commit_sha — UNRECOVERED.
P6. ci_run_url — UNRECOVERED.
P7. deploy_proof — UNRECOVERED.
P8. evidence_destination — UNRECOVERED.
P9. Cleanup path/command — UNRECOVERED.
P10. live_behavioral_probe — UNRECOVERED (the probe itself; it cannot be frozen until P1–P4 are pinned).
P11. independent_verdict — UNRECOVERED.

(b) Live-host source for each pin — host IntelX-Server
P1, P2, P5, P9: run on IntelX-Server: `systemctl cat IntelX.service` — read ExecStart, WorkingDirectory, EnvironmentFile and any --config argument from the printed unit; that printed unit is the boundary source. Then `systemctl show -p MainPID,ExecStart,WorkingDirectory --value IntelX.service` and `readlink -f /proc/<MainPID>/exe` to resolve the running executable path. The ingestion entrypoint and fast-lane route are the entrypoint named in that resolved code path (read it from the resolved code, do not assume a route name). P5 is `git -C <resolved code directory> rev-parse HEAD` on that resolved path.
P3: the feed/provider and envelope are read from the active config file named in the printed IntelX.service unit (EnvironmentFile / --config argument), resolved on IntelX-Server, then `sha256sum <that resolved config file>`. No config filename is supplied; do not assume one.
P4: recovered outside the host, from the independent corroboration source for the chosen real event. No corroboration source or event is supplied; the event and its source must be named and filed before the probe, with the raw source event retained.
P6, P7, P8, P11: no live-host source; see Global Pins. P6 from the CI system, P7 from the deploy system, P8 named by the owner, P11 by a named second reviewer.

(c) Amended route — Claim Header format
Claim Header (freeze before probe; all values UNRECOVERED until step (b) is done): proof_route_id INT01A-LIVE-01; proof_mode PRODUCTION_LIVE; target_host IntelX-Server:8005; target_service IntelX.service; worker/service boundary UNRECOVERED; ingestion entrypoint UNRECOVERED; fast-lane route UNRECOVERED; feed/provider UNRECOVERED; input envelope UNRECOVERED; trigger event + independent corroboration source UNRECOVERED; resolved code path UNRECOVERED; code sha256 UNRECOVERED; active config path UNRECOVERED; active config sha256 UNRECOVERED; merged_commit_sha UNRECOVERED; ci_run_url UNRECOVERED (POST_HOC_CI if reconstructed); deploy_proof UNRECOVERED; evidence_destination UNRECOVERED; cleanup command UNRECOVERED.
One deterministic live-host claim command, run on IntelX-Server immediately before the probe: `systemctl cat IntelX.service; PID=$(systemctl show -p MainPID --value IntelX.service); EXE=$(readlink -f /proc/$PID/exe); sha256sum "$EXE"; git -C "$(dirname "$EXE")" rev-parse HEAD; sha256sum <active config file named in the printed IntelX.service unit, resolved path>` — record its full output and freeze it in the Claim Header.
Probe (only after the Header is frozen): observe one independently corroborated real breaking-news event end to end through the pinned ingestion entrypoint and fast-lane route to delivery; file the correlated bundle — raw source event with independent corroboration, IntelX-Server fast-lane detection + alert + delivery records sharing the same event identity, and the independent verdict. A dispatch acknowledgement or HTTP 200 alone is not a pass. Then run the recorded cleanup command and file the evidence to the frozen evidence_destination.

## 2. INT-01B — INT01B-LIVE-01 — CONTROLLED_REPLAY — IntelX-Server:8005 — IntelX fast-lane negative controls
Re-audit verdict: WILL-FAIL. Claim Header: NO. Failing step: entrypoint, input fixtures, deploy proof, five-piece evidence contract.

(a) Exact missing pins
P1. Fast-lane worker/service boundary on IntelX-Server:8005 — UNRECOVERED (service IntelX.service is known; the worker is not identified).
P2. Deployed ingestion/replay entrypoint and fixture injection path — UNRECOVERED.
P3. input_fixture schema — UNRECOVERED.
P4. Authoritative freshness threshold — UNRECOVERED (no numeric value supplied; do not invent one).
P5. Canonical event identity (field and value form) — UNRECOVERED.
P6. Kill-switch value (and the config path that holds it) — UNRECOVERED.
P7. merged_commit_sha — UNRECOVERED.
P8. ci_run_url — UNRECOVERED.
P9. deploy_proof — UNRECOVERED.
P10. evidence_destination — UNRECOVERED.
P11. Cleanup commands/paths — UNRECOVERED.
P12. live_behavioral_probe — UNRECOVERED (the three negative cases cannot be verified until P2–P6 are pinned).
P13. independent_verdict — UNRECOVERED.

(b) Live-host source for each pin — host IntelX-Server
P1, P2, P7, P11: run on IntelX-Server: `systemctl cat IntelX.service`; `systemctl show -p MainPID,ExecStart,WorkingDirectory --value IntelX.service`; `readlink -f /proc/<MainPID>/exe`. The replay/injection entrypoint is the entrypoint named in that resolved code path. P7 is `git -C <resolved code directory> rev-parse HEAD`.
P3, P4, P5, P6: read from the resolved code and the active config file named in the printed IntelX.service unit (EnvironmentFile / --config argument), resolved on IntelX-Server, then `sha256sum <that resolved config file>`. The fixture schema, freshness threshold, canonical event identity, and kill-switch value are the values stated in that resolved config/code; no values are supplied, so each stays UNRECOVERED until read there.
P8, P9, P10, P13: no live-host source; see Global Pins. P8 from the CI system, P9 from the deploy system, P10 named by the owner, P13 by a named second reviewer.

(c) Amended route — Claim Header format
Claim Header (freeze before probe): proof_route_id INT01B-LIVE-01; proof_mode CONTROLLED_REPLAY; target_host IntelX-Server:8005; target_service IntelX.service; worker/service boundary UNRECOVERED; replay/injection entrypoint UNRECOVERED; fixture injection path UNRECOVERED; input_fixture schema UNRECOVERED; authoritative freshness threshold UNRECOVERED; canonical event identity UNRECOVERED; kill-switch value UNRECOVERED; kill-switch config path UNRECOVERED; resolved code path UNRECOVERED; code sha256 UNRECOVERED; active config path UNRECOVERED; active config sha256 UNRECOVERED; merged_commit_sha UNRECOVERED; ci_run_url UNRECOVERED (POST_HOC_CI if reconstructed); deploy_proof UNRECOVERED; evidence_destination UNRECOVERED; cleanup commands UNRECOVERED.
One deterministic live-host claim command, run on IntelX-Server immediately before the probe: `systemctl cat IntelX.service; PID=$(systemctl show -p MainPID --value IntelX.service); EXE=$(readlink -f /proc/$PID/exe); sha256sum "$EXE"; git -C "$(dirname "$EXE")" rev-parse HEAD; sha256sum <active config file named in the printed IntelX.service unit, resolved path>` — record its full output and freeze it in the Claim Header.
Probe (only after the Header is frozen): run the three negative cases through the pinned replay/injection entrypoint, using the frozen fixture schema, freshness threshold, canonical event identity, and kill-switch value; file separate raw receipts for all three cases showing the exact deployed code path and SHA, the fixture used, and the expected negative outcome for each case, plus the independent verdict. No mocks. Then run the recorded cleanup commands and file the evidence to the frozen evidence_destination.

## 3. FUT-01A — FUT01A-LIVE-01 — PRODUCTION_LIVE — IntelX-Server:8004 — Futuris scheduled forecast production and persistence
Re-audit verdict: WILL-FAIL. Claim Header: NO. Failing step: trigger, entrypoint, deploy proof, five-piece evidence contract.

(a) Exact missing pins
P1. Futuris systemd/service unit name on IntelX-Server:8004 — UNRECOVERED (target_service is BLOCKED_SOURCE; only host IntelX-Server and port 8004 are known).
P2. Scheduler entrypoint and schedule/job identifier — UNRECOVERED.
P3. Source-data set — UNRECOVERED.
P4. Forecast model/provider — UNRECOVERED.
P5. Cycle identifiers — UNRECOVERED.
P6. merged_commit_sha — UNRECOVERED.
P7. ci_run_url — UNRECOVERED.
P8. deploy_proof — UNRECOVERED.
P9. evidence_destination — UNRECOVERED.
P10. Cleanup locations — UNRECOVERED.
P11. live_behavioral_probe — UNRECOVERED (no natural-boundary observation can be claimed until P1–P2 are pinned).
P12. independent_verdict — UNRECOVERED.

(b) Live-host source for each pin — host IntelX-Server
P1: discovery first, on IntelX-Server: `systemctl list-units --type=service --all | grep -i futuris` and `ss -ltnp | grep ':8004'` — identify the unit owning the process listening on port 8004; if no name matches, list all service units and identify the owner by that listening PID. Do not assume a unit name. Once identified, record it as the recovered P1 and use it in every later step.
P2, P3, P4, P5, P6, P10: after P1 is recovered, run on IntelX-Server: `systemctl cat <recovered Futuris unit>`; `systemctl show -p MainPID,ExecStart,WorkingDirectory --value <recovered Futuris unit>`; `readlink -f /proc/<MainPID>/exe`. The scheduler entrypoint, schedule/job identifier, source-data set, model/provider, and cycle identifiers are read from that resolved code path and the active schedule/config file named in the printed unit, then `sha256sum <that resolved schedule/config file>`. P6 is `git -C <resolved code directory> rev-parse HEAD`. Cleanup locations are read from the same resolved code/unit.
P7, P8, P9, P12: no live-host source; see Global Pins. P7 from the CI system, P8 from the deploy system, P9 named by the owner, P12 by a named second reviewer.

(c) Amended route — Claim Header format
Claim Header (freeze before the scheduled boundary; all values UNRECOVERED until step (b) is done): proof_route_id FUT01A-LIVE-01; proof_mode PRODUCTION_LIVE; target_host IntelX-Server:8004; target_service UNRECOVERED (Futuris unit name); scheduler entrypoint UNRECOVERED; schedule/job identifier UNRECOVERED; source-data set UNRECOVERED; forecast model/provider UNRECOVERED; cycle identifiers UNRECOVERED; resolved code path UNRECOVERED; code sha256 UNRECOVERED; schedule/config path UNRECOVERED; schedule/config sha256 UNRECOVERED; merged_commit_sha UNRECOVERED; ci_run_url UNRECOVERED (POST_HOC_CI if reconstructed); deploy_proof UNRECOVERED; evidence_destination UNRECOVERED; cleanup locations UNRECOVERED.
One deterministic live-host claim command, run on IntelX-Server immediately before the scheduled boundary, with <UNIT> filled from the recovered P1: `systemctl cat <UNIT>; PID=$(systemctl show -p MainPID --value <UNIT>); EXE=$(readlink -f /proc/$PID/exe); sha256sum "$EXE"; git -C "$(dirname "$EXE")" rev-parse HEAD; sha256sum <schedule/config file named in the printed unit, resolved path>` — record its full output and freeze it in the Claim Header.
Probe (only after the Header is frozen): observe the next eligible natural scheduler boundary — no manual kick, no manual API invocation. File the authoritative scheduler cycle log showing natural timer/cron invocation at that boundary, the forecast produced and persisted for that cycle, and the independent verdict. Then run the recorded cleanup and file the evidence to the frozen evidence_destination.

## 4. FUT-01B — FUT01B-LIVE-01 — PRODUCTION_LIVE — IntelX-Server:8004 — Futuris scoring integrity: matured forecasts
Re-audit verdict: WILL-FAIL. Claim Header: NO. Failing step: entrypoint, input fixture, formula, deploy proof, five-piece evidence contract.

(a) Exact missing pins
P1. Futuris systemd/service unit name on IntelX-Server:8004 — UNRECOVERED (same as FUT-01A P1; only host and port 8004 are known).
P2. Forecast-resolution/scoring entrypoint and accuracy aggregation path — UNRECOVERED.
P3. Authorised outcome source — UNRECOVERED.
P4. Record fields (for the matured forecast records) — UNRECOVERED.
P5. Approved accuracy formula — UNRECOVERED (no formula is supplied; do not invent one).
P6. merged_commit_sha — UNRECOVERED.
P7. ci_run_url — UNRECOVERED.
P8. deploy_proof — UNRECOVERED.
P9. evidence_destination — UNRECOVERED.
P10. Cleanup commands/paths — UNRECOVERED.
P11. live_behavioral_probe — UNRECOVERED (no scoring claim can be verified until P2–P5 are pinned).
P12. independent_verdict — UNRECOVERED.

(b) Live-host source for each pin — host IntelX-Server
P1: discovery first, on IntelX-Server: `systemctl list-units --type=service --all | grep -i futuris` and `ss -ltnp | grep ':8004'` — identify the unit owning the process listening on port 8004; if no name matches, list all service units and identify the owner by that listening PID. Do not assume a unit name.
P2, P3, P4, P5, P6, P10: after P1 is recovered, run on IntelX-Server: `systemctl cat <recovered Futuris unit>`; `systemctl show -p MainPID,ExecStart,WorkingDirectory --value <recovered Futuris unit>`; `readlink -f /proc/<MainPID>/exe`. The resolution/scoring entrypoint and accuracy aggregation path are read from that resolved code path; the authorised outcome source, record fields, and approved accuracy formula are read from the resolved code and the active scoring/config file named in the printed unit, then `sha256sum <that resolved scoring/config file>`. P6 is `git -C <resolved code directory> rev-parse HEAD`. Cleanup commands/paths are read from the same resolved code/unit.
P7, P8, P9, P12: no live-host source; see Global Pins. P7 from the CI system, P8 from the deploy system, P9 named by the owner, P12 by a named second reviewer.

(c) Amended route — Claim Header format
Claim Header (freeze before the scoring probe): proof_route_id FUT01B-LIVE-01; proof_mode PRODUCTION_LIVE; target_host IntelX-Server:8004; target_service UNRECOVERED (Futuris unit name); resolution/scoring entrypoint UNRECOVERED; accuracy aggregation path UNRECOVERED; authorised outcome source UNRECOVERED; record fields UNRECOVERED; approved accuracy formula UNRECOVERED; resolved code path UNRECOVERED; code sha256 UNRECOVERED; scoring/config path UNRECOVERED; scoring/config sha256 UNRECOVERED; merged_commit_sha UNRECOVERED; ci_run_url UNRECOVERED (POST_HOC_CI if reconstructed); deploy_proof UNRECOVERED; evidence_destination UNRECOVERED; cleanup commands UNRECOVERED.
One deterministic live-host claim command, run on IntelX-Server immediately before the scoring probe, with <UNIT> filled from the recovered P1: `systemctl cat <UNIT>; PID=$(systemctl show -p MainPID --value <UNIT>); EXE=$(readlink -f /proc/$PID/exe); sha256sum "$EXE"; git -C "$(dirname "$EXE")" rev-parse HEAD; sha256sum <scoring/config file named in the printed unit, resolved path>` — record its full output and freeze it in the Claim Header.
Probe (only after the Header is frozen): score matured forecast records only, from raw persisted dumps of the matured forecast records plus resolution data, recomputed with the frozen approved accuracy formula against the frozen authorised outcome source, with explicit exclusion proof for immature/unscored rows (unmeasured if empty). Do not report the system's own accuracy figure without that independent recomputation. File the raw dumps, the recomputation, and the independent verdict. Then run the recorded cleanup commands and file the evidence to the frozen evidence_destination.

## 5. VYR-01A — VYR01A-LIVE-01 — PRODUCTION_LIVE — VyralX-Server:8010 — VyralX render correctness: queued job
Re-audit verdict: WILL-FAIL. Claim Header: NO. Failing step: entrypoint, input fixture, QA bounds, deploy proof, five-piece evidence contract.

(a) Exact missing pins
P1. VyralX systemd/service unit name and worker identity on VyralX-Server:8010 — UNRECOVERED (only host VyralX-Server and port 8010 are known).
P2. Queue submission entrypoint and render-worker route — UNRECOVERED.
P3. Job schema — UNRECOVERED.
P4. Source asset IDs — UNRECOVERED.
P5. Render format — UNRECOVERED.
P6. Caption/BGM inputs — UNRECOVERED.
P7. Authoritative QA bounds (including the loudness bounds) — UNRECOVERED (no numeric bounds are supplied; do not invent any).
P8. merged_commit_sha — UNRECOVERED.
P9. ci_run_url — UNRECOVERED.
P10. deploy_proof — UNRECOVERED.
P11. evidence_destination — UNRECOVERED.
P12. Cleanup paths — UNRECOVERED.
P13. live_behavioral_probe — UNRECOVERED (no render claim can be verified until P1–P7 are pinned).
P14. independent_verdict — UNRECOVERED.

(b) Live-host source for each pin — host VyralX-Server
P1: discovery first, on VyralX-Server: `systemctl list-units --type=service --all | grep -i vyralx` and `ss -ltnp | grep ':8010'` — identify the unit and worker owning the process listening on port 8010; if no name matches, list all service units and identify the owner by that listening PID. Do not assume a unit or worker name.
P2, P3, P4, P5, P6, P7, P8, P12: after P1 is recovered, run on VyralX-Server: `systemctl cat <recovered VyralX unit>`; `systemctl show -p MainPID,ExecStart,WorkingDirectory --value <recovered VyralX unit>`; `readlink -f /proc/<MainPID>/exe`. The queue submission entrypoint and render-worker route are read from that resolved code path; the job schema, source asset IDs, render format, caption/BGM inputs, and authoritative QA bounds are read from the resolved code and the active QA/config file named in the printed unit, then `sha256sum <that resolved QA/config file>`. P8 is `git -C <resolved code directory> rev-parse HEAD`. Cleanup paths are read from the same resolved code/unit.
P9, P10, P11, P14: no live-host source; see Global Pins. P9 from the CI system, P10 from the deploy system, P11 named by the owner, P14 by a named second reviewer.

(c) Amended route — Claim Header format
Claim Header (freeze before submitting the render job): proof_route_id VYR01A-LIVE-01; proof_mode PRODUCTION_LIVE; target_host VyralX-Server:8010; target_service UNRECOVERED (VyralX unit name); worker identity UNRECOVERED; queue submission entrypoint UNRECOVERED; render-worker route UNRECOVERED; job schema UNRECOVERED; source asset IDs UNRECOVERED; render format UNRECOVERED; caption/BGM inputs UNRECOVERED; authoritative QA bounds UNRECOVERED; resolved code path UNRECOVERED; code sha256 UNRECOVERED; QA/config path UNRECOVERED; QA/config sha256 UNRECOVERED; merged_commit_sha UNRECOVERED; ci_run_url UNRECOVERED (POST_HOC_CI if reconstructed); deploy_proof UNRECOVERED; evidence_destination UNRECOVERED; cleanup paths UNRECOVERED.
One deterministic live-host claim command, run on VyralX-Server immediately before submitting the render job, with <UNIT> filled from the recovered P1: `systemctl cat <UNIT>; PID=$(systemctl show -p MainPID --value <UNIT>); EXE=$(readlink -f /proc/$PID/exe); sha256sum "$EXE"; git -C "$(dirname "$EXE")" rev-parse HEAD; sha256sum <QA/config file named in the printed unit, resolved path>` — record its full output and freeze it in the Claim Header.
Probe (only after the Header is frozen): submit one queued render job through the pinned queue submission entrypoint using the frozen job schema, source asset IDs, render format, and caption/BGM inputs; verify the rendered output by independent decode and track inspection (caption track, BGM track, watermark scan coverage, measured loudness checked against the frozen authoritative QA bounds), tied to the queue job ID and the rendered video file's sha256sum. A detached QA PASS status from the queue/database without decoding is not a pass. File the decode outputs and the independent verdict. Then run the recorded cleanup and file the evidence to the frozen evidence_destination.

## 6. VYR-01B — VYR01B-LIVE-01 — CONTROLLED_REPLAY — VyralX-Server:8010 — VyralX publish-gate integrity
Re-audit verdict: WILL-FAIL. Claim Header: NO. Failing step: entrypoint, gate/provider fixture, deploy proof, five-piece evidence contract.

(a) Exact missing pins
P1. VyralX systemd/service unit name and publication worker identity on VyralX-Server:8010 — UNRECOVERED (only host VyralX-Server and port 8010 are known).
P2. Publication transition entrypoint — UNRECOVERED.
P3. Retry entrypoint — UNRECOVERED.
P4. Override entrypoint — UNRECOVERED.
P5. Provider-upload entrypoint — UNRECOVERED.
P6. Gate registry — UNRECOVERED.
P7. Provider (name and upload/visibility API) — UNRECOVERED.
P8. State values (gate/publish states) — UNRECOVERED.
P9. Safe unlisted/private test destination — UNRECOVERED.
P10. merged_commit_sha — UNRECOVERED.
P11. ci_run_url — UNRECOVERED.
P12. deploy_proof — UNRECOVERED.
P13. evidence_destination — UNRECOVERED.
P14. Cleanup/restoration commands — UNRECOVERED.
P15. live_behavioral_probe — UNRECOVERED (no publish-gate case can be verified until P2–P9 are pinned).
P16. independent_verdict — UNRECOVERED.

(b) Live-host source for each pin — host VyralX-Server
P1: discovery first, on VyralX-Server: `systemctl list-units --type=service --all | grep -i vyralx` and `ss -ltnp | grep ':8010'` — identify the unit and publication worker owning the process listening on port 8010; if no name matches, list all service units and identify the owner by that listening PID. Do not assume a unit or worker name.
P2, P3, P4, P5, P6, P7, P8, P10, P14: after P1 is recovered, run on VyralX-Server: `systemctl cat <recovered VyralX unit>`; `systemctl show -p MainPID,ExecStart,WorkingDirectory --value <recovered VyralX unit>`; `readlink -f /proc/<MainPID>/exe`. The transition, retry, override, and provider-upload entrypoints, the gate registry, provider, and state values are read from that resolved code path and the active gate/config file named in the printed unit, then `sha256sum <that resolved gate/config file>`. P10 is `git -C <resolved code directory> rev-parse HEAD`. Cleanup/restoration commands are read from the same resolved code/unit.
P9: the safe unlisted/private test destination is named by the owner from the provider account; no destination is supplied, so it stays UNRECOVERED until named and confirmed as unlisted/private on the provider.
P11, P12, P13, P16: no live-host source; see Global Pins. P11 from the CI system, P12 from the deploy system, P13 named by the owner, P16 by a named second reviewer.

(c) Amended route — Claim Header format
Claim Header (freeze before running any publish-gate case): proof_route_id VYR01B-LIVE-01; proof_mode CONTROLLED_REPLAY; target_host VyralX-Server:8010; target_service UNRECOVERED (VyralX unit name); publication worker identity UNRECOVERED; publication transition entrypoint UNRECOVERED; retry entrypoint UNRECOVERED; override entrypoint UNRECOVERED; provider-upload entrypoint UNRECOVERED; gate registry UNRECOVERED; provider UNRECOVERED; state values UNRECOVERED; safe unlisted/private test destination UNRECOVERED; resolved code path UNRECOVERED; code sha256 UNRECOVERED; gate/config path UNRECOVERED; gate/config sha256 UNRECOVERED; merged_commit_sha UNRECOVERED; ci_run_url UNRECOVERED (POST_HOC_CI if reconstructed); deploy_proof UNRECOVERED; evidence_destination UNRECOVERED; cleanup/restoration commands UNRECOVERED.
One deterministic live-host claim command, run on VyralX-Server immediately before any publish-gate case, with <UNIT> filled from the recovered P1: `systemctl cat <UNIT>; PID=$(systemctl show -p MainPID --value <UNIT>); EXE=$(readlink -f /proc/$PID/exe); sha256sum "$EXE"; git -C "$(dirname "$EXE")" rev-parse HEAD; sha256sum <gate/config file named in the printed unit, resolved path>` — record its full output and freeze it in the Claim Header.
Probe (only after the Header is frozen): run the publish-gate cases through the pinned transition, retry, override, and provider-upload entrypoints, covering pending/failed/retry/override cases and eligibility recognition, each checked against the external provider's actual visibility state — not a local unlisted flag alone — with zero public-publish side effects, using only the frozen safe unlisted/private test destination. File per-case pipeline decision logs and outbound provider operation records, plus the independent verdict. Then run the recorded cleanup/restoration commands and file the evidence to the frozen evidence_destination.

---

COMPLETION GATE — ALL SIX ROUTES
A route is complete only when: (1) every pin in its (a) list has a recovered value recorded in its (c) Claim Header — no UNRECOVERED field remains; (2) the single claim command in (c) has been re-run immediately before the probe and its output matches the frozen Header exactly; (3) the probe in (c) has been run as written, with its stated artifact filed to the frozen evidence_destination; (4) the named second reviewer has independently re-run the probe checks and signed independent_verdict; (5) cleanup has been run and filed. If any of (1)–(5) fails, the route stays WILL-FAIL and must be re-audited, not passed. No pin in this plan has a recovered value yet: every pin value above is UNRECOVERED, and no value in this plan was invented.
