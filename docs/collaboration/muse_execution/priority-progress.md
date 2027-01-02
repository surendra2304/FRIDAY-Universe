# Three-agent verification record

[Initial claims](https://github.com/surendra2304/FRIDAY-Universe/issues/4415#issuecomment-7801588269) and [queue and scheduling claims](https://github.com/surendra2304/FRIDAY-Universe/issues/4415#issuecomment-7801608435) start from 8ba695b2d. All five tasks remain open for independent review and live evidence.

| Tasks | Local evidence | Remaining check |
|---|---|---|
| FU-X31 · 02934a901 | 15 tests passed. Both historical samples failed selection across the full run. | Evaluate longer unseen data including funding and impact before considering a frozen demo candidate. |
| FU-X32 and FU-X35 · 3e576e354 and c1b50e025 | 218 tests passed with simulated uploads. A separate owner credential is required. One thousand scheduled slots crossed a year boundary. | Verify the migration and an isolated worker with uploads disabled. Review requires a separate random YOUTUBE_OWNER_KEY with at least 32 characters. Never include the key in evidence. No channel publication is authorized. |
| FU-X33 and FU-X34 · 0eabafd2f and 6334723a6 | 109 tests passed including simulated reconnects, language and greeting recall. Twelve overlapping runners dispatched 100 distinct tasks once on a shared queue object. | Exercise real LiveKit and Gemini audio in a consented Telugu and English session. Check cross-process queue ownership separately. |

## Paper research

Use the two 1,100-row four-hour fixtures under Stratex/tests/fixtures/fwd002. Select on 450 initial candles, expand after each of three 150-bar evaluations, and reserve 200 bars. Round-trip assumptions are 32 and 56 basis points including fees, slippage and spread. The research drawdown cutoff is 5%. Five trades is a minimum sample filter only. No forward results are claimed.

| Pair | Final selection | Trades | Net, base | Net, stress |
|---|---|---:|---:|---:|
| BTCUSDT | ADX EMA, 1% risk | 0 | 0 | 0 |
| SOLUSDT | Donchian 20, 0.5% risk | 6 | -50.11 | -63.80 |

Run from the repository root in the agent environments.

```sh
env PYTHONPATH=Stratex python - <<'PY'
import pandas as pd
from demo_validation import validate
for pair in ['BTCUSDT', 'SOLUSDT']:
    frame = pd.read_csv(f'Stratex/tests/fixtures/fwd002/{pair}_4h.csv', parse_dates=['ts']).rename(columns={'ts':'timestamp'})
    print(pair, validate(frame, test_bars=150, holdout_bars=200))
PY
env PYTHONPATH=Stratex python -m pytest -q Stratex/tests/test_{demo_validation,stratex_paper_lab}.py
env PYTHONPATH=FRIDAY/src python -m pytest -q FRIDAY/tests/test_{batch5_autonomy,gemini_live_voice,voice_language_profiles,voice_greeting_recall}.py
env PYTHONPATH=VyralX python -m pytest -q VyralX/tests/test_{youtube_owner_approval,monetization_and_growth,resumable_youtube_upload,viral_framing,app,agent_services,autonomous_orchestrator,public_framed_qa_gate}.py --disable-warnings --tb=short -o addopts=""
```

FU-X36 through FU-X39 in [the expansion list](redesign/expansion.md#FU-X36) cover forward reconciliation, original drafts, analytics and bilingual follow-through. These are proposed follow-ups.

## Extended regression evidence

[Registry claim FU-X40](https://github.com/surendra2304/FRIDAY-Universe/issues/4415#issuecomment-7801780185) follows two failures caused by omitted sleeve registrations. The exact sets now include both existing records and check v4.3 remains disabled without allocation. No trading settings changed. All 30 forward lane tests passed locally. The additional FRIDAY group passed 53 tests and the VyralX group passed 50. These disjoint groups bring the local count to 475.

```sh
env PYTHONPATH=FRIDAY/src python -m pytest -q FRIDAY/tests/test_{livekit_token,voice_livekit_health_route,voice_recovery_ladder,voice_session_pinning}.py
env PYTHONPATH=Stratex python -m pytest -q Stratex/tests/test_fwd003_forward_test_lane.py
env PYTHONPATH=VyralX python -m pytest -q VyralX/tests/test_{rel020_analytics_honesty,ig_b107_thumbnail_templates,analytics_predictor_honesty,viral_trending,analytics_and_audio_intelligence}.py
```

## Review follow-up

On VyralX-Server the deployed uploader checked the upload switch but lacked the owner signature. Uploads were enabled. Turned the switch off, restarted VyralX.service and read back the disabled flag from the new process. Local /health returned HTTP 200 with service vyralx. This hold must stay in place until the approval path is deployed and verified. No real upload was attempted.

GitHub contracts caught an obsolete Sentinel fixture. Reproduced the approved worker state with a signed fixture and retained the denial assertion. All 11 deep coverage tests passed locally. Voice regressions caught dropped speech after interruptions and a cleanup contract. The local personality, live features, instant routing and Gemini group passed 91 tests after repair. This group overlaps the initial count. The dedicated LiveKit worker still requires separate end-to-end proof.

## Final local rerun

After the review, transfers use a private temporary copy verified against the approved digest and size. The replacement and retry test covers mutation across a 1 MiB boundary. Allow free temporary storage for one full render per simultaneous upload. Legacy direct upload scripts stop or leave a local draft for review.

The combined local groups passed 550 tests across the three agents. Run each group separately from the repository root.

```sh
env PYTHONPATH=Stratex python -m pytest -q Stratex/tests/test_{demo_validation,stratex_paper_lab}.py Stratex/tests/test_fwd003_forward_test_lane.py --disable-warnings --tb=short
env PYTHONPATH=FRIDAY/src python -m pytest -q FRIDAY/tests/test_{batch5_autonomy,gemini_live_voice,voice_language_profiles,voice_greeting_recall}.py FRIDAY/tests/test_{livekit_token,voice_livekit_health_route,voice_recovery_ladder,voice_session_pinning}.py FRIDAY/tests/test_{voice_personality,voice_live_features,voice_instant_routing}.py --disable-warnings --tb=short
env PYTHONPATH=VyralX python -m pytest -q VyralX/tests/test_{youtube_owner_approval,monetization_and_growth,resumable_youtube_upload,viral_framing,app,agent_services,autonomous_orchestrator,public_framed_qa_gate}.py --disable-warnings --tb=short -o addopts="" VyralX/tests/test_{rel020_analytics_honesty,ig_b107_thumbnail_templates,analytics_predictor_honesty,viral_trending,analytics_and_audio_intelligence}.py VyralX/tests/test_deep_coverage_expansion.py --disable-warnings --tb=short
```

### FU-X42 — historical rejection, no promotion

Binance public spot monthly klines, Jan–Dec 2025, 4h, 2,190 continuous bars per USDT pair. Run demo_validation.validate with test_bars=365, holdout_bars=365. First 730 train, then three rolling selections and final holdout. Net paper P&L pairs below use 32 / 56 bps round-trip friction. These spot simulations do not model futures funding or establish forward profit.

|Pair|Fold 1|Fold 2|Fold 3|Holdout|
|---|---|---|---|---|
|BTC|Efficiency 224.44 / 34.55|Efficiency -405.94 / -678.32|Efficiency 674.40 / 522.17|Efficiency -289.17 / -380.82|
|ETH|Rejection -13.43 / -58.69|Rejection -270.63 / -322.77|Donchian 66.76 / 45.08|Donchian -90.32 / -106.42|
|SOL|Efficiency -449.44 / -553.83|ADX 47.31 / 45.28|ADX 47.21 / 45.12|ADX -9.52 / -15.91|

Neither new signal approved. Freeze this result and require fresh independent data for future selections. 16 local paper-lab and validation tests passed.

### FU-X41 and FU-X43 — awaiting independent verification

- FU-X41: YouTube 4czjS9h4Fpg (18,003,373 views at lookup) matched to NASA/JPL-Caltech JPL-20210222-M2020f-0001. The archive was selected manually. The new API helper ranks matched sources in a channel by views and excludes supplied used IDs. It needs a curated catalog and scheduler integration. The separate offline review tool requires NumPy, SciPy, FFmpeg with libass and DejaVu Sans. Use the archive large MP4, not a YouTube download. Render SHA256 7a9f86573ab0fa8b0d2bf2b6093f90b70c0eaf1faa82fcbd2e86b5154bd7d291, 20 s, 720x1280, -16.2 LUFS, -2.3 dBTP. Sampled frames checked. 16 local ranking and approval tests passed. Full playback, speech clarity, rights review and owner approval outstanding. No upload.
- FU-X43: 153 local tests across bilingual, integration, confirmation, language and recovery suites passed. Separate live-features run with bilingual tests passed 38 but two background tasks tried to await a MagicMock. Require a live mixed-language session; no production verdict.
- FU-X43 follow-up: replaced the non-awaitable startup mock with an asyncio event. Combined six-suite rerun passed 189 tests, zero unhandled task exceptions.

### FU-X44–46 — open for review
- Queried IN and US mostPopular charts. The API discovery path prioritizes average views/hour on eligible uploads in the last 72h. Regional chart helper is separate and does not license sources. Shorts project ASS captions support three-word groups and active-word emphasis. 146 discovery and caption tests passed. A new approved end-to-end video is outstanding.
- Demo snapshot 2026-12-18T02:53:47Z had a $95.0616 residual. Zero later fills at check. The cutoff fix prevents future timing errors but does not explain this residual. Unrealized unavailable at matching timestamp. Avoid promotion until explained.
- Voice verbatim checks restrict skipped fillers. Combined voice and scorecard tests passed 46. Live speech test outstanding.

### FU-X47 — rejected in historical simulation

Frozen rule 702911a41. Binance spot 4h USDT monthly klines from January through November 2026. Per symbol prepend 150 December 2025 warmup bars and score 2,004 continuous bars using demo_validation._score(frame, 150, "trend_reclaim", 0.005, costs) for each _scenarios() cost engine. Initial paper capital $10,000. No funding modeled.

|Pair|Trades|Net 32/56 bps USD|Profit factor 32/56|Max drawdown % 32/56|
|---|---:|---:|---:|---:|
|BTC|56|-864.28 / -1240.32|0.618 / 0.503|9.77 / 13.46|
|ETH|54|-204.87 / -516.08|0.897 / 0.761|7.39 / 8.36|
|SOL|59|-782.70 / -1066.92|0.652 / 0.561|12.07 / 14.13|

No promotion. Do not reuse these dates as an untouched test for a revised rule. The new selection regression reproduced a training stress loser being selected before the fix. After filtering and ranking by stressed training scores, 80 local Stratex tests passed. Snapshot 2026-12-18T06:54:46Z still has a $98.3978 reconciliation gap with no matching unrealized value.

FU-X44 source to ASS timing regression included in 210 passing local VyralX tests. FU-X46 failed-action paraphrase regression included in 52 passing FRIDAY tests. Independent live verification outstanding for both.

### FU-X45 and FU-X46 — CI follow-up
The voice job rejected two valid paraphrases of a persistent memory. The fix accepts “never fades” and still rejects “never sent.” Local CI voice list passed 832 with one skip and a pending Gemini session at shutdown. Stratex now carries the Binance USDT open P&L used in the equity calculation through the ledger into reconciliation. Tests cover positive and negative marks, changing open P&L and avoiding stale marks when a newer live probe has no P&L. Local scorecard and forward suites passed 115 tests. Existing snapshots cannot retrospectively explain the $98.40 residual. Await a new paired demo observation after reviewed deployment.

FU-X44 ranking follow-up. Preserve publication timestamps through chart and API conversion and rank YouTube clips by recent average views/hour at final audition. Retain non-YouTube slots. 108 discovery, ranking and loop tests passed locally. This does not establish real audience retention or reuse rights.

### FU-X48 — latest demo reset
Read-only function check on Stratex-Server against Binance demo income and local fills. Of 3,278 returned records, filter USDT from the December 11 reset and compare 53 closes. Wallet residual zero, gross residual below one cent, net cost difference nonzero. This does not reconstruct earlier reset periods. 40 local tests passed. Daily report integration awaits deployment and independent verification.

### FU-X49 — independent replay instructions

Use public data.binance.vision/data/futures/um archives. Save each ZIP under ROOT/KIND/NAME as listed in Stratex/funding_replay.json. Monthly source paths are monthly/KIND/SYMBOL/4h/NAME for klines and markPriceKlines and monthly/fundingRate/SYMBOL/NAME for rates. The three June 29 mark supplements use daily/markPriceKlines/SYMBOL/4h/NAME. All 102 hashes matched the exchange CHECKSUM files. Run `python Stratex/funding_replay.py ROOT`. The opening mark approximates the settlement price. Settle before new orders at the same boundary. Only fixed eight-hour funding is supported.

Frozen FU-X47 rule, January–November 2026, 150 initial 4h candles for warmup, 0.5% risk, independent 10,000 USDT paper accounts. Same dates as prior spot research, so this is a cost sensitivity test. Negative funding cost denotes a credit.

|Symbol|Trades|Funding cost at 32 bps|Net 32 bps|Net 56 bps|Stressed drawdown|
|---|---:|---:|---:|---:|---:|
|BTCUSDT|51|-13.37|-689.01|-1021.73|11.96%|
|ETHUSDT|50|1.28|-111.87|-393.20|8.30%|
|SOLUSDT|56|5.78|-764.71|-1033.31|14.08%|

All rejected. No orders. Independent review pending.

### FU-X50 — scheduled reviews
Reproduced stale signatures after failed retries and proposed times shown as scheduled releases. The fix removes stale signatures on return to review and distinguishes requested, approved and suggested slots. An in-memory database and mock OAuth checks verified scheduled private uploads, modified times, stale attempts, invalid times and re-review. 61 local tests passed. No account upload. Independent verification and deployment pending.

### FU-X51 — private review cut

VyralX/tools/krampus_review.md records the CC BY-SA source, changes, attribution and reproduction instructions. Decoded 360 frames at 720×1280, 25 fps, both tracks 14.40 seconds. Integrated -15.7 LUFS and true peak -1.9 dBTP. Sampled framing visually. Review SHA256 9622704d27e93cec9d523bcddfb3dccafc8800c6e7dd270e8a4d64bff0c06eb9. This is a hand-selected edit. Independent playback and owner approval pending. No upload.

### FU-X52 — numeric memory guard
The original mock bridge accepted 71 instead of Telugu 17. After the repair, the mismatched request results in zero dispatches and the correct request in one. Verified all 10,000 numeric comparison pairs for 0 through 99 using Telugu versus ASCII digits. The local voice workflow tests passed 835 with one skip. The check is conservative for multi-fact turns and uses digit strings, not a spoken-number parser. It requires an initial transcript. Consent-based voice verification remains open.

### FU-X53 — execution costs in the stop budget

Use the FU-X49 archive instructions. For the original sizing use commit 18e64f2b5. In this revision, divide the stop budget by price distance plus fee, spread and slippage on both legs, retaining the one-times notional cap. No advance knowledge of funding or gaps. All four ordinary and stressed long and short control cases now book a 50 USDT loss against the 50 USDT budget. The separate gap case exceeds the budget and records the excess. Local regression suite passed 101 tests.

|Pair|Net ordinary / stress USDT|Drawdown ordinary / stress|Over-budget trades ordinary / stress|Largest overrun ordinary / stress USDT|
|---|---:|---:|---:|---:|
|BTC|−577.67 / −768.96|7.56% / 9.17%|8 / 8|2.54 / 2.31|
|ETH|−86.26 / −293.40|6.36% / 6.44%|16 / 16|3.07 / 2.79|
|SOL|−661.51 / −816.42|10.62% / 11.38%|18 / 18|3.80 / 3.69|

All three historical replays still fail. Lower losses reflect changed sizing. No evidence of positive expectancy. No deployment or demo promotion.

### FU-X54 — reject the quiet-day breakout

Frozen at bdbe4855e. No parameter search. Use FU-X49 archive paths plus the 216 checksum-verified monthly ZIPs in compression_2024.json and compression_2025.json. Run `python Stratex/compression_paper.py ROOT YEAR` separately for each year. Use 150 warmup bars and 10,000 USDT per market per run. The previously used 2026 dates end in November. This is a historical sensitivity test only. Both costs include signed historical funding with opening marks as proxies.

|Year|Pair|Trades|Net 32 bps|Net 56 bps|Drawdown 56 bps (%)|
|---|---|---:|---:|---:|---:|
|2024|BTCUSDT|24|-136.28|-171.05|3.09|
|2024|ETHUSDT|20|-300.45|-313.57|3.29|
|2024|SOLUSDT|16|-208.63|-215.77|3.04|
|2025|BTCUSDT|24|-300.12|-324.39|3.56|
|2025|ETHUSDT|21|26.34|-2.61|1.62|
|2025|SOLUSDT|15|285.01|256.76|1.35|
|2026|BTCUSDT|18|-21.73|-63.13|1.69|
|2026|ETHUSDT|25|-3.99|-50.36|2.20|
|2026|SOLUSDT|15|-190.41|-200.61|2.55|

Only SOL in 2025 retained positive net at both costs. All 2024 and 2026 cases were negative. Excluded from automatic selection and no orders. 29 local tests passed.

### FU-X55 — topic totals
Read-only public YouTube lookup returned five of twelve distinct manifest IDs. Missing IDs have unknown visibility. Local regression reproduced a private test row inflating 1000 views to 99999. The revised learner aggregates latest per-video counters and reports coverage separately. Cached public observations may be stale. No historical retention or monetization inference. 23 local tests passed, no publishing or deployment.

### FU-X56 — Bind review to downloaded video and preserve unknown audience counters
PR #4437. 89 checks passed. No channel writes. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X57 — Correct contradictory voice confirmations
PR #4435. 100 checks passed. Live speech and compound quantities need further verification. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X58 — Recover claimed reminders on disconnect
PR #4434. Seven checks passed. Browser consent flow remains unverified. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X59 — Reject stale baselines and ambiguous demo reset events
PR #4436. 87 offline checks passed. Production engine differs from main. No orders placed. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X60 — Verify approval provenance for thumbnail comparisons
PR #4438. Five negative cases failed before repair. Combined VyralX suite passed 110 tests including prior checks. Depends on #4419 and #4437. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X61 — Reject over-budget strategies and replay compression breakouts
PR #4440. 118 tests passed. Offline evidence below. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

For FU-X61, use January through November 2026 Binance USD-M 4h candles with matched mark opens and 8h funding. Evaluate only the final 540 bars via demo_validation._score with compression_break, risk fraction 0.005 and both _scenarios. Starting equity is 10,000 USDT per pair. Settlement uses mark opens as an approximation. These data were previously used for research and do not constitute an untouched forward sample.

| Pair | Trades | Taker net USDT | Stress net USDT |
| --- | ---: | ---: | ---: |
| BTCUSDT | 3 | -149.36 | -149.34 |
| ETHUSDT | 2 | -99.75 | -99.75 |
| SOLUSDT | 1 | -50.48 | -50.44 |

All six evaluations failed the sample, net result and risk budget checks. Stress changes position sizing. No promotion or demo orders.

### FU-X62 — Recover abandoned reminder reservations after a worker crash
PR #4441. 20 checks passed, including a subprocess crash. A crash after sending but before confirmation can duplicate delivery. Clients must deduplicate by ID. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X63 — Treat missing safety state as unavailable
PR #4442. Four negative tests failed before repair. 31 targeted tests passed. Four live health probes before deployment took 3.84 to 4.69 seconds and readiness took 4.72 seconds. Latency remains unresolved. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X64 — Restore health contracts and veto conflicting execution flags
PR #4443. Reproduced six legacy failures on base. Restored metadata CI coverage and added two deployment suites. All 65 local tests passed with no exchange calls. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X65 — Preserve Telugu signs and number components
PR #4444. 44 local tests passed. Compound quantities are compared as ordered components. Live audio remains unverified. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X66 — Preserve the last complete learning state on write failure
PR #4445. 111 local checks passed. Simultaneous writers are outside this test. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X67 — Distinguish unknown unrealized PnL from zero
PR #4446. 120 local checks passed. Seven live engine methods unmatched in sampled Git history. No server edits. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X68 — Reconcile USDT sizing and snapshot inputs across the pending branches
PR #4447. 302 local checks passed. Integration base 2dacd0a82 includes the #4408 strategy branch and #4446 stack. No peer branch writes. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X69 — Attribute opening and closing fees once in demo close accounting
PR #4448. 93 offline checks passed. The 1000-fill page and 120-second tag matching window can miss evidence. Broker attribution is unverified on the fleet. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X70 — Rank returning YouTube sources by measured growth
PR #4449. 51 local checks passed. The baseline cache is limited to 512 videos. No publishing or claims of audience growth. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X71 — Support English and mixed Telugu IntelX reminders
PR #4450. 30 local checks passed. No live speaker or microphone verification. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X72 — Bound entry margin by usable USDT
PR #4451. 15 failures reproduced before changes. 391 local checks passed. No orders or deployment. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X73 — Schedule review-only discovery and expose stalled cycles
PR #4456. 81 local tests passed. Verified units in user mode with a substituted interpreter. Timer not installed. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X74 — Keep backup transport active during long encryption
PR #4455. Local YAML, Bash and ssh -G checks passed. Incident #4454 remains open for verification. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X75 — Support explicit voice reminder consent after reconnect
PR #4457. Six regression cases failed before implementation. 80 local tests passed. Live audio unverified. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X76 — Distinguish missing exit references from booking-time fallback
PR #4458. Regression failed before repair. 392 tests passed. Read-only replay showed the additional reason alongside the timestamp warning. No exchange reconciliation claimed. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X77 — Expire idle reminder consent after owner verification loss
PR #4462. Regression failed before fix. 81 local tests passed. Live voice session pending. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X78 — Attribute demo wallet net differences
PR #4463. Regression failed before fix. 142 local tests passed. Read-only probe confirmed the split. Gross mismatch remains under investigation. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X79 — Verify aged entry orders without expanding recent close coverage
PR #4464. Regression failed before fix. 143 tests passed. Read-only demo probe confirmed three selected entries. No exit mutation or automatic reconciliation. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X80 — Rank regional topics without double-counting global views
PR #4465. Regression failed before fix. 85 tests passed. Replay of 98 chart entries produced 81 recent unique topics. Read-only in-memory probe of the CLI and chart functions on VyralX-Server returned 81 unique topics with all rights flags set. Installed module invocation remains unverified. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X81 — Preserve Telugu and mixed reminder times across reconnects
PR #4466. Four reconnect tests failed before implementation. Conflict test caught a second issue. 91 tests and a separate 2760-case clock sweep passed after repair. No live audio proof. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X82 — Reject or retain a failed range reversal in historical research
PR #4467. Five failing regression cases preceded 180 passing tests. All 18 runs lost money and breached 5% drawdown. Rejected offline. No trading or forward deployment requested. Implemented and locally tested. Independent reproduction and review pending.

### FU-X83 — Cut a silent motorcycle stunt for private review
PR #4468. 432 frames decoded at 720x1280. No black or freeze events detected. Sampled at 2 Hz. Integrated loudness -16.2 LUFS and true peak -1.4 dBTP. SHA256 a3101678bce72cad0c491e7ead15b0065252babb04ba7fd2bbeb7fc416e7f5f4. Full human review and owner approval pending. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X84 — Preserve validated thumbnail bytes and image format
PR #4469. Four regressions failed before repair. 93 tests passed. Mocked transport preserved the complete PNG and refused three unsigned video requests. No upload. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X85 — Bind custom cover bytes to owner review
PR #4470. Initial regression failed before fix. 115 tests passed and Node parsed dashboard JS. Browser interaction and live installation unverified. Existing queued custom covers need renewed review. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X86 — Verify the review dashboard in isolated Chromium
PR #4471. Eight cases passed on Chromium 156 with synthetic media, no external requests. This supplies the browser check pending in FU-X85. No live release. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X87 — Evaluate UTC daily breakouts against a 30-day channel
PR #4472. Two initial regressions failed. 183 tests passed after implementation. Continuous ETH positive under stress with only 26 trades and 11 risk overruns. BTC and SOL negative under stress. FU-X82 unchanged on replay. No deployment. Implemented and locally tested. Independent reproduction and review pending.

### FU-X88 — Estimate the effect of a fixed funding reserve
PR #4473. Five initial failures followed by 188 passing tests. ETH breaches fell from 11 to four with reserve, five on doubled adverse payments. No promotion. Implemented and locally tested. Independent reproduction and review pending.

### FU-X89 — Preserve reminder confirmation across reader cancellation
PR #4474. Reproduced duplicate before fix. 92 tests passed after. A hard process crash still needs client deduplication. Live audio unverified. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X90 — Keep voice transcripts truthful through reconnection
PR #4506. 8 JS checks, 72 Python tests, 12 isolated startup scenarios, TypeScript and targeted lint passed. Browser simulation preserved the mixed final. No voiceprint authentication or live speech evidence. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X91 — Prevent the microphone reactivating after a muted reconnect
PR #4507. Reproduced unintended activation before repair. 5 Chromium cases, 13 startup scenarios, 24 Python tests, TypeScript and targeted lint passed against the main-based fix. No production microphone used. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X92 — Keep the daily briefing schedule discoverable
PR #4509. Settings regression on main reproduced and 43 local checks passed. Documentation only. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X93 — Measure regional YouTube chart momentum across review runs
PR #4511. 84 tests passed. Two private chart captures produced 38 measured rates. No downloads, upload or release. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X94 — Detect offsetting demo close differences
PR #4512. 105 local reconciliation and ledger tests passed. Read-only demo probe found three divergent groups. No trade or ledger edits. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X95 — Compare protective stops adjusted for settled funding
PR #4514. 48 tests passed. Historical over-budget counts fell from 62 to 2 across repeated cost scenarios. Residual overruns and thin samples preclude promotion. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X96 — Challenge the frozen rule against separate earlier history
PR #4515. 51 tests passed. 228 archive hashes verified. ETH lost money and BTC had fewer than 15 trades per scenario. SOL was unsupported. All 24 prior outcomes reproduced. No activation. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X97 — Prevent canceled voice sessions from interfering with redial
PR #4517. Three Chromium regressions reproduced before repair. Eight isolated browser cases and 13 startup cases passed. Integrated with #4509 and #4506 all 73 selected Python voice tests passed. No real audio. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X98 — Reject incomplete exposure when sizing a demo entry
PR #4525. 16 sizing failures reproduced before repair. The final three focused files passed 87 tests including the protective order cases below. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X99 — Count only the latest verifiable public reach
PR #4527. 40 tests passed separately on the branch and integration checkout. Includes owner-only review and isolated upload history. Storage migration pending. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X100 — Protect filled demo entries after a rejected exit
PR #4525. Repeated missed exits confirmed on demo. Manual restoration and broker readback are separate from patch verification. New demo entries paused. Truncated-price regression failed before repair and passed alongside three negative controls. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X101 — End microphone capture after cancelled permission or failed reconnect
PR #4526. 16 simulated Chromium cases, 13 startup cases, 8 UI and 90 Python tests passed in combination. No physical microphone used. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X102 — Distinguish process, configuration and dependency evidence
PR #4528. Eight targeted local checks passed across five agents. The original failures were in run 50823268216. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X98 through FU-X102 integration evidence · 2026-12-21

[Combined GitHub run 50884467204](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/50884467204) passed on `ff00c99da` with 13 successful jobs and the Docker job skipped. The follow-up merge `38775e0aa` has the same Git tree (`e5c500927396ee8f727f2943230ae57eb8b51da1`). This run verifies a combined checkout. Check each PR and its base separately before merging.

- **#4525** · The cost comparison fixture originally stopped at the risk check. It now supplies a measured empty position book and venue equity. The local combined selection passed 102 tests and GitHub's Stratex job passed 741. The standalone collection audit covered all four changed test files. Require deployment proof and a guarded demo-only recovery check before resuming new entries.
- **#4526** · GitHub's FRIDAY job passed 657 tests with three deselected. Voice regressions passed 838 with one skipped. Verify permission cancellation, reconnect, redial, English and Telugu audio on an actual device before release.
- **#4527** · The VyralX job passed. Local migration replay twice preserved an old SQLite observation while excluding it from public reach. Six migration safety tests passed. Oracle DDL compiled locally. Verify target storage before rollout and keep owner approval mandatory.
- **#4528** · The initial five-agent selection missed older mesh contract assertions. After separating HTTP receipts, configuration and missing transport, 40 local FRIDAY contract tests passed. A completed synthetic transport cannot prove a peer connection.

Independent review, merge, deployment and live verification remain open for these changes.

### FU-X103 — Stress both four-hour Heikin-Ashi signals and a frozen direction control
PR #4530. All 48 scenarios reconciled to net. None of the four variants qualified across all three markets. 46 paper lab tests passed. No activation. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X104 — Enforce shared demo stop exposure across ordinary Binance entries
PR #4531. 19 failures reproduced. 162 focused tests passed on the branch and 169 on integration. A read-only exchange calculation returned a blocking verdict. This is a proposed control for regular entries in one daemon process. Existing pause remains separate. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X105 — Require complete order-pair evidence for demo protective exits
PR #4532. 12 failed checks reproduced before repair. 125 targeted tests passed. Three previously missing demo order pairs were verified in read-only historical replay. No earlier ledger records changed. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X103 through FU-X105 integration evidence · 2026-12-21

[Run 50889586835](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/50889586835) on `653aeeaa8` finished with 13 passing jobs and Docker skipped. [Stratex](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/50889586835/job/157082367687) passed 813 tests, also reproduced locally. This checkout contains the test adapter updates in `2237e9dff` for the governance and trading equity suites. Preserve them when integrating their branches. The earlier run failed because these fixtures did not implement the new protection read.

A supplementary replay of the same frozen rules using earlier_history and the same cost scenarios covered 16 BTC and ETH combinations in 2022–23. SOL settlement intervals are unsupported in this period. The two-candle filtered ETH return under stress changed from +0.80% in the separate 2026 study to −0.65% in the earlier study. No strategy promoted.

Review #4528 before refreshing #4525 against main. #4531 and #4532 build on the protection branch. #4530 is offline research stacked on #4515. For the running demo, require a reviewed build, broker and local exposure parity, confirmed exits, recovery from delayed fills and a fail-closed rehearsal with no new orders before reconsidering the pause. The shared cap covers ordinary Binance demo daemon signals only. Other entry paths need separate evidence. Do not deploy the combined test checkout as a fleet release.

### FU-X106 — Stress matched carry with segregated futures collateral
PR #4533. 18 cases. SOL failed in 2025 and 2026. Rejected. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X107 — Compare lagged funding decisions against continuous carry
PR #4538. 72 cases. The 2024 replication mean earned 2.38% against 2.63% for continuous holding. Rejected. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X108 — Measure execution sensitivity through December 20
PR #4539. 36 cases. Filtered simulated net per 10,000 fell from +2.88 to −0.69 at three extra bps. No activation. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X109 — Estimate round trips from paired public depth
PR #4540. 17 of 18 quote pairs measurable. One BTC spot book lacked size. No fill evidence. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X110 — Observe fixed public hedge quantities prospectively
PR #4541. First observation incomplete due to LTC receipt skew. Two complete subsequent observations had zero settlements. Observation only. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X106 through FU-X110 integration evidence · 2026-12-22

[Combined run 50982907601](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/50982907601) at `c90ef5e2d` completed with 13 successful jobs and Docker skipped. [Stratex](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/50982907601/job/157395210959) passed 846 tests, reproduced locally. Review #4533, #4538, #4539, #4540 and #4541 in order. These experiments have no order path. No strategy passed all promotion requirements. The public forward control requires new observations over time. No scheduled collector or deployment is implied.

### FU-X111 — Separate demo reset carryovers from evidenced strategy closes
PR #4542. Eight missing-feature tests failed first. All 31 focused tests and 857 combined Stratex checks passed locally. Read-only demo replay separated cross-reset records and opening-only fees from recovered order pairs. Treat retained identified closes as booked. Funding and open costs are separate. No trading changes. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

[Combined run 51020662182](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51020662182) at `5a3fc61c7` completed with 13 successful jobs and Docker skipped. [Stratex](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51020662182/job/157519964496) passed 857 tests. Replay branch `d2151b68f` depends on #4532. The original ledger and daemon remain unchanged. Separate public benchmark FU-X110 now has one settlement per market. Four captured observations reproduced offline, including the incomplete observation. This is insufficient forward evidence.

### FU-X112 — Prevent stale daemon exits from reversing Binance demo positions
PR #4543. 22 initial failures and four further price and lot failures reproduced. 176 focused tests passed. A no-network simulation using observed demo quantities and lot rules passed all 96 full, trim, stale and partial cases. No broker orders sent. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X113 — Stress relative strength against the reversed portfolio and cash
PR #4544. Rules frozen in bb23c1347. Stressed net was negative in each period. The reverse lost in two of three periods. Rejected both. All 23 focused checks passed. A second accounting calculation reproduced 128 monthly results from 32 decisions. No new strategy enabled. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X112 and FU-X113 validation · 2026-12-22

[Combined run 51060367175](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51060367175) at `7a07d49c9` includes FU-X112. [Stratex](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51060367175/job/157655242198) passed 896 checks, reproduced locally. Verify reduce-only execution and protection retention independently before deployment. The separate overlay and sleeve entry paths still require shared exposure checks.

Adding FU-X113 at combined `b7a7cd5fc` raised the local suite to 900 passing checks. This later research is outside that CI run. Replay output was byte-identical from a clean extraction with the original pinned archives. Do not promote the strategy.

### FU-X114 — Require shared stop coverage for secondary demo allocations
PR #4545. Ten failures reproduced before changes. Twelve targeted checks passed. Read-only demo stop replay exceeded the shared budget. The close-only sleeve cannot open unprotected Binance exposure with this patch. No deployment. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

[Combined run 51062166407](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51062166407) on `4272734fc` includes both the rotation tests and FU-X114. [Stratex](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51062166407/job/157661333112) passed 912 checks, also reproduced locally. Integration retained the existing symbol reservation and added the secondary budget gate after it. The sizing-only fixture needed a simulated budget approval. Preserve that adjustment when integrating. The production Binance adapter refuses an unbounded target. A normalized offline replay of the demo exposure blocked every attempted increase. A protected flat-book control was accepted and its unprotected counterpart rejected. The cap does not force liquidation or guarantee a loss limit. Independent review and deployment evidence remain pending.

### FU-X115 — Compare five families with regime-specific monthly selection
PR #4549. Frozen rules fbf161888. Selector earned +33.25 stressed simulated USDT per 10,000 across 68 trades. Failed sample, factor, breadth and monthly confidence requirements. No promotion. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X116 — Replicate selected families and freeze prospective signal observations
PR #4550. The unchanged selector earned +208.96 simulated USDT per 10,000 but lost 67.16 in 2026. Monthly confidence bound negative. No promotion. Live forecast observation included IntelX and remained uncalibrated. Captured all twelve public observations after correcting a missing interval. Outcomes pending. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X115 and FU-X116 research verification · 2026-12-22

Frozen protocols `fbf161888` and `f93330bd0`. The second panel retained all 23 monthly choices from the first. Both outputs reproduced byte-for-byte after extraction. A separate calculation checked direction, regime, risk sizing constraints, stop ordering, fees, funding and net on every selected row. The 68 and 146 historical trades came from 39 and 67 entry dates respectively. Do not count simultaneous positions or overlapping panels as independent time samples.

The original panel turns negative after removing the largest winning trade (−15.46 simulated USDT). The replication remains positive after removing its best month (+65.02), yet failed during 2026. Neither cleared the block bootstrap criterion. December selects cash in both regimes using completed rounds through November. Keep the selector offline. No orders, no daemon configuration changes and no retrospective agent features. The 24-hour quote study is a separate directional diagnostic. Early scoring refused to create an outcome file.

[Combined run 51101474654](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51101474654) on `b0a92e896` includes #4549 and #4550. [Stratex](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51101474654/job/157798092059) passed 920 tests, reproduced locally. This covers implementation checks only. Independent review remains pending.

### FU-X117 — Test delayed confirmation and reduce unnecessary turnover
PR #4551. Rules 49020a2d8. After stressed costs, momentum gained 22.34 simulated USDT per 10,000 on the new panel. One extra basis point erased the gain. Both candidates failed promotion. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X118 — Check cost savings against observed demo order constraints
PR #4552. The public demo snapshot omitted ICP. The seven-market subset improved from −33.84 to +42.49 by skipping uneconomic additions. This exploratory replay still lost 26.89 in 2026. No promotion or account changes. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X117 and FU-X118 validation · 2026-12-22

[Run 51110957784](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51110957784) on `546ba9d3f` covered FU-X117 code before the final archive manifest and report. [Stratex](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51110957784/job/157831238870) passed 933 checks. Combined `00497a756` includes the complete manifests and both studies. Local testing passed 941 checks. A fresh extraction reproduced all three study files and all 4,406 retained-size rounds, with 52 focused checks passing in isolation.

Separate public benchmark FU-X110 now has two eight-hour receipts per market. The new observation replayed exactly. This is insufficient to infer forward returns. FU-X116 remains too early to score. No server configuration, positions, pause status or ledger entries were changed.

[Run 51111889231](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51111889231) on `00497a756` reproduced all [941 Stratex checks](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51111889231/job/157834488792). The added experiments are offline and fail promotion. Independent review remains pending.

### FU-X119 — Prevent demo allowlists and stale signals from reopening quarantined strategies
PR #4553. Six failures reproduced before repair. All 39 focused and 950 combined local tests passed. A separate reversible demo configuration change was verified in the running daemon after a completed scan with zero errors. The global entry pause is still on. No causal claim about profitability or execution under an unpaused gate. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X120 — Stress weekly balanced baskets and monthly cryptocurrency hedges
PR #5193. Eleven candidates rejected. Replayed the frozen leaders on later dates and different markets. Six unseen markets met the eight-hour funding requirement. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X121 — Challenge daily and monthly trend signals against cash
PR #5195. Cash won the weakest-year comparison. The short diagnostic failed in earlier data and on transfer. SOL excluded from the earlier replay because funding was not always eight-hourly. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X122 — Validate hedged funding with constrained collateral and rotating start dates
PR #5196. BTC passed 48 of 48 overlapping windows, XRP 41. Full history had only five entries per asset. No live execution or promotion. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X123 — Reconcile hedged trades independently and weaken funding receipts
PR #5197. Both historical ledgers reconciled. Combined shock reduced BTC net to 155.36 and XRP to 82.21 USDT per 5000 simulated capital. Only simultaneous paired fills modeled. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### Stratex evidence through FU-X123

- FU-X119 passed [950 combined checks](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/51114455486/job/157843525732). Subsequent readback confirmed active exclusions and entry pause. The historical ledger still has reconciliation alerts.
- FU-X120 through FU-X123 passed 968 local checks on combined head `55b467a17`. [Hosted run](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52163011906) was queued at handoff. All nine offline JSON reports reproduced from packaged data. Weekly and monthly baskets failed transfer. Cash outranked all eight directional trend rules on the weakest stressed development year.
- The strongest research candidate was filtered BTC spot/perpetual carry. Its 48 overlapping 12-month windows were positive at extra cost stress. Five entries from January 2022 through December 20, 2026 give limited evidence. The public forward benchmark initiated December 22 was still negative on BTC after 17 funding settlements. That benchmark is a separate observation at a different size. No promotion. Verify paired demo execution, margin, failure handling and prospective returns before any deployment.

### FU-X124 — Test futures shock exhaustion and continuation
PR #5203. No shock rule passed. Broad market flush lost on later BTC group data and had mixed transfer results. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X125 — Test dated futures hedges without a spot assumption
PR #5204. No paired curve rule replicated after stress. Earliest complete calendar panel begins in 2024. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X126 — Expand matched funding comparisons across disjoint alternative groups
PR #5205. Both alternative groups gained in the historical 90-day ranking simulation. Neither surpassed BTC and neither produced enough episodes to support promotion. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X127 — Audit the daily paper union and members on earlier and later markets
PR #5206. Long-only early leader breached drawdown on the 30-market panel. Simulated risk and execution differ from the running paper experiment. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X128 — Test breakout performance under priority and start-date changes
PR #5207. Across 645 overlapping simulations no candidate passed both earlier and recent samples. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X129 — Test market breadth gates against a December replay
PR #5208. Six gates failed to stabilize returns across both histories. December was a retrospective holdout ending Dec 28 04:00 UTC. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### Stratex research through FU-X129

[Earlier combined run](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52163011906) passed. For #5203 through #5208 the integration head `53593ac26` passed 985 local tests. Thirteen JSON reports reproduced independently from packaged inputs. The first four alternative funding assets and eight additional ones were compared separately. The 90-day funding allocation passed a historical profitability check in both groups but lagged the BTC control. The three-position futures-only studies failed stability across dates or markets. The current experiment remains observational. No promotion or order routing changes.

A new 12-market public family sample at 2026-12-28 04:20 UTC (SHA-256 `396ff8072139587e2a6734dcff9af3fccd39fe1d65479b7a106c1ad83afc2c61`) has 18 nonzero diagnostics. The earliest complete score is 2026-12-29 04:22 UTC. Check the original bytes and use family_watch.py with --score. These are correlated market observations with zero orders. No completed trade credit.

[Stratex CI](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52223069509/job/161493469559) passed on the same combined head. Independent review is pending. Research results have no deployment effect.

### FU-X130 — Test paired futures responses to aggressive order flow
PR #5213. Six hypotheses. The stressed formation leader gained 152.34 USDT but lost 217.35 on separate assets and 128.60 on later data. Rejected. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X131 — Test hourly premium dislocations against latency and costs
PR #5214. Eight alternatives. The frozen short rule gained 45.49 USDT on transfer under stress and lost 20.04 with longer delay. It lost 30.45 on later dates. Rejected. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X132 — Reprice prospective matched demo hedges offline
PR #5227. Two paired observations crossed one settlement each. Immediate unwind estimates were negative after costs. Seventeen focused tests passed. Zero forward trades. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X133 — Measure changes in hourly participation and trade size
PR #5228. Ten rules. All failed the formation or replication requirements. One extra-group gain fell to 26.32 USDT under stress, PF 1.0131, and reversed to a 136.95 loss with slower entry. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X134 — Check stability of daily futures price ratios
PR #5229. All twelve stressed sample and rule combinations lost. A second calculation reconciled 4,460 overlapping scenario records. No demo credit or promotion. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### Stratex research through FU-X134 · 2026-12-28

The five reviews are stacked in order #5213, #5214, #5227, #5228 and #5229. Run the commands in Stratex/RESPONSE_REPLAY.md. The offline archive reproduced all 15 historical reports and the two public paired observations. Its SHA-256 is `32e7068ebdd70230799150007037537c5d1ce8670ce651da8ed7ea75988bd636`. The 27 rules produced 85 historical sample summaries with three execution assumptions each. None passed. The overlapping executions cannot be summed as independent trades or net account results.

[Combined checks through FU-X132](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52289015873/job/161707904182) passed 997 tests. [Through FU-X133](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52289744758/job/161710268553) 1,000 passed. The local combined Stratex run through FU-X134 passed 1,003 on `dd8934ce6`. No entry authorization or deployment follows from these checks.

The Dec 22 six-asset public control at mark 08 had negative unwind estimates in all six markets, averaging -6.25 USDT per 10,000 after at least 6.25 days. This remains one observation per symbol. The separate 18 diagnostic signals frozen on Dec 28 still require a full day of subsequent quotes. No forward trades credited.

### FU-X135 — Measure execution costs for sequential demo hedge legs
PR #5230. All 68 overlapping windows were available. Largest additional delay cost was 0.9806 USDT. No observed cancellation threshold crossings. Both abort paths exercised synthetically. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X136 — Reconcile outstanding demo stop exposure against daily budget
PR #5231. Twenty-one focused checks passed. Private snapshot reviewed outside the repository. This is an offline diagnostic. Existing position protections, entry pause and daemon unchanged. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### Combined evidence for FU-X134 through FU-X136 · 2026-12-28

[Stratex through FU-X134](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52290222293/job/161711907086) passed 1,003 tests. [Through the FU-X135 implementation](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52290816343/job/161713924653) 1,005 passed. The public fixture added in 59fbb0f86 was checked after download against SHA-256 `b0880a933d3690f112f10db6ea0a5f7da58ae3de72015c169b60f1e28a6cf80e`. The [combined head](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52291386939) at `6f416d8fe` contains #5230 and #5231 including that fixture. Local Stratex checks passed 1,007 tests. Independent review remains pending.

Re-querying the valid Dec 22 paper sample reproduced all 22 active diagnostics exactly. The 12 momentum observations averaged -1.623% after stress and six reversion observations averaged +1.212%. The positive funding average had two observations. These signals share an observation window and cannot establish a deployable edge. For the historical batch, 11 of 85 stress outcomes were positive. Zero met all of positive stressed and delayed net, at least 100 closed simulated trades under stress, stressed PF at least 1.2 and no halt. No candidates promoted.

[Final combined Stratex CI](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52291386939/job/161715738816) reproduced the 1,007 passing tests on 6f416d8fe. The workflow succeeded with Docker skipped. Verified the seven review heads against GitHub and checked that each was in the tested integration commit. The integration branch is separate from main. No deployment, trading or production verification is claimed.

### FU-X137 — Test fully funded spot against equal quarterly shorts
PR #5239. Primary later BTC gained 16.62 USDT over three episodes. Earlier BTC and ETH failed the four-hour range guard. The follow-up observation of the separate perpetual pair remained negative. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X138 — Refine wide paired price bounds without changing entry decisions
PR #5240. All 58 affected days reconciled using 174 pinned files. The refined bounds passed the original limits for the persistent rule. Current demo premiums were below 1.3%. The 20 historical episodes do not meet forward requirements. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X139 — Evaluate five-minute liquidity for paired positions
PR #5241. Only seven of 20 episodes had matching capacity in five minutes. No sample-level profit credited. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X140 — Evaluate a paced one-bar schedule for matching both legs
PR #5242. Eight earlier and three later BTC episodes fit the windows. Later stress net was 15.84 USDT and thin-book net was 9.51. Two ETH episodes failed and no ETH total was reported. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X141 — Reconcile scheduled paired fills and measure unhedged delay
PR #5243. All eleven completed BTC episodes retained sufficient historical volume in both delay tests. No 2026 BTC episode met the signal. Neither delayed run repaired the original ETH failures. No demo orders or promotion. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### Quarterly spot hedge · FU-X137 through FU-X141 · 2026-12-28

Review #5239 → #5240 → #5241 → #5242 → #5243. All five GitHub heads were checked against the tested integration branch. The protocol and commands are in Stratex/DATED_CASH.md. The reproduction package contains 733 pinned public archives. A clean extraction reproduced all nine reports, both demo depth observations and two marks of the separate perpetual hedge. The ZIP digest is `315c97f12b7728614773bc0e1b9362b2b87b338c2f46eb71f6dc3787912b7dbb`.

The paced BTC simulation earned 65.35 USDT across eleven historical episodes on 5,000 reference capital in two consecutive samples. Extra costs reduced it to 39.76. Of the stress result, 38.75 came from 2024. Three subsequent opportunities occurred in 2025 and none in 2026. The separate ETH sample had two execution failures. No portfolio total is credited for ETH. Delayed spot pricing is a sensitivity check on those same episodes. The earlier four-hour risk bound cannot certify staggered fills. No proof of forward profitability, no deployment and no orders.

The [combined run through FU-X140](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52380690573/job/162020399245) passed 1,016 Stratex tests. The local integration run through FU-X141 at `66c169a51` passed 1,017 tests. Independent review remains pending.

[Final Stratex CI](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52380996419/job/162021573132) reproduced the 1,017 passes on 66c169a51. The combined workflow succeeded with Docker skipped. The account pause was preserved. The 18 separate Dec 28 paper signals are not eligible for scoring until Dec 29 at 04:22 UTC. Their eventual 24-hour outcomes must remain separate from both quarterly hedges and actual demo trades.

### FU-X142 — Rebuild settled episodes from a flat demo grant
PR #5249. Read-only exchange audit matched all cash and outstanding quantities. Historical strategy attribution remains separate from booked ledger validation. Private values withheld. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X143 — Compare entry controls using already settled outcomes
PR #5250. Loss stops and concentration caps did not produce a positive closed return in the private historical replay. Existing controls preserved. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X144 — Test size and account positioning divergence
PR #5251. All six failed the later BTC and ETH stress comparison. The formation leader lost on both later groups. Three historical reports reproduced offline. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X145 — Reconcile Dec 28 public diagnostics with actual exit quotes and funding
PR #5252. All 18 active signals reconciled. Twelve momentum observations were negative. Three of five reversion signals were positive. One funding signal was positive. No portfolio or trade credit. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X146 — Separate the Dec 29 opposite-direction control from market drift
PR #5253. Twelve prospective observations captured. The observation becomes eligible on Dec 30 at 04:24 UTC. No performance result yet. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### Exchange settlement and prospective validation · 2026-12-29

Review #5249 → #5250 → #5251 → #5252 → #5253. All five heads match the combined integration branch. The private reader reconciled post-grant USDT cash and signed quantities, with open costs separated from closed episodes. This evidence does not certify the historical fill ledger. No alerts were erased. The four highest loss contributors in the independent grouping were already excluded. A concurrency limit reduced aggregate historical exposure but did not turn expectancy positive. The demo pause and protective exits remain in place.

The Dec 28 raw signal digest matches the earlier record. Using actual public exit opens and signed funding, 0 of 12 momentum signals won and their mean was -2.2011%. Three of five reversion signals won and averaged +0.2080% across the five. One funding signal gained +0.1375%. Individual short windows cannot justify promotion. Public reproduction ZIP SHA-256 is `62d937eb3e6c440e604595a53b28153b2237389fe4074845c21d6ae4f0243614`.

The Dec 29 prospective source SHA-256 is `4afe1effa7c6082524951fdfe6543e300cd28d15ca08b7b07290a0165f3e4c14`. Use prospective_control.py with --output only after Dec 30 at 04:24 UTC. Compare the new control against same-window market exposure. No future performance is credited and no prior outcome was reversed.

Local combined Stratex runs passed 1,026 tests at 846a62551, 1,027 at 865f99a50 and 1,029 at 27df6e2ac. Remote runs [52447774088](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52447774088), [52448202593](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52448202593) and [52448527444](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52448527444) were queued at the last check. No remote pass, merge, deployment or independent verdict is claimed.

### FU-X147 — Reconcile local closes to exchange episodes by order role
PR #5254. Private read-only replay identified one-sided links and fully accounted for the discrepancy. A cash identity gives no forward trading credit. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X148 — Test short-term funding pressure with price confirmation
PR #5255. No candidate qualified. Removing two extreme observations reversed the best transfer result. Repeated summary and JSONL ledgers matched byte for byte. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X149 — Separate successful demo reconciliation from numeric performance
PR #5256. Tests included a one-micro-unit boundary, idle padding, a fully reconciled loser and a very large book. No verified forward strategy. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X150 — Preserve observed drawdown after recovery
PR #5257. Confirmed a disqualifying observed drawdown on valid captures of the existing demo book. Excluded inconsistent snapshots separately. No claim of continuous monitoring or account changes. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X151 — Challenge four excluded signal sources with consensus and reversal
PR #5265. Both agreement rules lost under stress on the development period, later period and six disjoint markets. Replay and prior funding-study regression were byte identical. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X147 through FU-X151 · Research evidence and negative findings

The earlier queued Stratex jobs have now passed. Verified job logs for runs 52447774088, 52448202593 and 52448527444 report 1,026, 1,027 and 1,029 tests respectively. The combined branch passed both locally and on GitHub at each of the following revisions.

| Revision | Verified tests | GitHub run |
|---|---:|---|
| 9a01cffaa | 1,036 | [52450015662](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52450015662) |
| 4e3fe2e0f | 1,040 | [52450261148](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52450261148) |
| 059eb040b | 1,042 | [52450589741](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52450589741) |
| bcb2b99de | 1,045 | [52676988186](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52676988186) |

No merge into main, independent verdict or production verification is claimed. The earlier snapshots show a disqualifying account drawdown. A fresh bridge read on Dec 30 returned HTTP 503, so the latest account state remains unverified. Neither losing agreement study is eligible for the demo. The FU-X148 standalone replay ZIP SHA-256 is `483f0ff8345d0fbf4f2c0ba162215182257f3345d42858fdef8d5fea93c424ce`.

### FU-X152 — Test first-week listing returns with synchronized portfolio limits
PR #5266. All four rules failed. GAIB history could not be verified. Four observations straddled the split. Reproduction from the standalone archive was byte-identical. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X153 — Separate direction count from individual market selection
PR #5267. Opposite momentum lost despite the best rank out of twelve matched assignments. Removing the only short left zero excess. A fresh twelve-market control is pending. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X154 — Reconcile independent accounting and risk reviews with current main
PR #5268. Based on 05edf6f4c. Eighteen failing tests before integration. All 25 passed afterward. This review branch supersedes the corresponding stacked accounting changes for integration purposes only. Do not merge duplicate changes. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X152 through FU-X154 · December 30 review and paper evidence

The listing study at #5266 failed on performance and coverage. The isolated public archive replay reproduced its summary and per-position output. ZIP SHA-256 is `f7428a2ff415909fc72c76c8252d7e0534e9115bf47fe9b9f8908506eb0ac7d0`. The local combined suite at 7c14e1bc7 passed 1,049 tests.

On the frozen Dec 29 public sample, momentum averaged +1.2220%, its opposite −2.0625%, and the long-only control −3.3430%. The opposite rule ranked first of 12 allocations with the same 11 longs and one short, but it failed its predeclared requirements. Removing one market erased excess over the long-only control. No return represents a demo fill. The next twelve quotes at #5267 have digest `98ab4324f05d7d9c600a27b8601245e7b8edf3502606f686010179b1769fc27c`. Do not measure them before Dec 31 at 04:26 UTC. The six separate paired carry observations were all negative after 24 payments per market.

Muse TP8 reviewed #5254–#5257 as content-verified with testing partial and integration gated. No merge approval was inferred. The isolated #5268 branch at d36c7998b contains the offline settlement and risk subset based directly on main 05edf6f4c. Review these changes against that base. The unrelated research stack is not included. The new branch requires fresh independent verification, including the Sentinel subprocess. It does not change the daemon, exclusions or any order. A Dec 30 bridge initialization briefly succeeded but repeated reads failed. Do not use prior captures as current account state.

#### December 30 verification update

[Listing study CI](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52678030254/job/163025781698) at 7c14e1bc7 confirmed 1,049 Stratex tests. On the separate main-based accounting PR #5268 at d36c7998b, the unchanged workflow selection passed 440 tests locally with one existing deselection. Running beyond the workflow also exposed a local 503 in the already deselected service health check. The missing Caddy mirror in the initial sparse checkout was restored from the base and the routing regression passed without edits. [Stratex CI on the accounting branch](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52678772144/job/163028700139) and independent re-review remain separate requirements.

All twelve Dec 30 momentum entries have the same direction. Their opposite is identical to the all-long control by construction. A subsequent outcome on that window cannot establish cross-market selection skill. The instrument set and scoring rules stay unchanged.

### FU-X155 — Bound the risk of simultaneous spot and perpetual hedges
PR #5291. The four-hour bound rejected every active rule. Combining extrema across legs cannot establish when the extrema occurred. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X156 — Validate flagged carry intervals with minute-level archives
PR #5292. Verified 1,070 public files and reproduced the summaries and minute ledger byte for byte offline. All active rules still breached the conservative drawdown bound during October 2025. No promotion. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X157 — Separate the mark trigger gap from demo signal losses
PR #5293. Four focused regression cases passed. An authenticated read-only replay retained unmatched exits and left a negative net at the matched triggers. Execution differences did not explain the overall loss. Depends on #5268. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X158 — Measure entry direction at identical holding times
PR #5294. Four offline checks passed. Both directions failed the prespecified all-horizon test. The long-horizon reversal is a post-selection research question. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

#### December 30 read-only and CI follow-up

The bridge recovered. The reconciled account remained below the grant equity by more than the permitted peak-to-trough limit at observation time. The wallet cash reconstruction balanced, but this cannot certify the entire intraday equity path or resolve the separate local ledger alerts. The entry pause, exclusions and protective exits were left in place. No paper return counts as a demo gain.

[Earlier combined Stratex CI](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52678794743/job/163033310637) passed 1,050 tests. The [main-based #5268 job](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52678772144/job/163028700139) selected 25 tests and excluded 416 using testmon. The later combined research revision 0757ba95f through #5292 passed 1,057 locally. The separate #5293 head 1a8faf420 passed 444 locally with the existing workflow deselection. These are separate revisions and the counts must not be added together. Independent re-review requested on [the collaboration hub](https://github.com/surendra2304/FRIDAY-Universe/issues/5286#issuecomment-8219969528).

### FU-X159 — Replicate holding time and reversal effects on separate historical markets
PR #5295. None of the five variants passed. The independent offline run reproduced both the complete summary and all 22,223 overlapping scenario rows. Three missing scheduled payments corroborated from a second exchange endpoint. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X160 — Stress lower carry exposure and four-week consistency
PR #5296. The smaller book survived the conservative crash replay. All five active variants failed the 100-trade requirement and the stressed annual test. The default four-hour and minute results were unchanged. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X161 — Reconcile hedge turnover and the cost of premature exits
PR #5297. Three variants had positive stressed net in each historical year and panel at both delays. None reached 100 episodes in a panel. Isolated replay verified 3,622 scenario rows. No qualification or order permission. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X162 — Measure a prospective funding control with full public demo book depth
PR #5304. Opening snapshot only. Eighteen quoted pairs, ten funding signals, nine projected to cover stressed round-trip costs. Earliest seven-day mark January 6, 2027 at 12:10:13.145 UTC. Pending, no return measured. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X163 — Bind every public direction control to its own entry digest
PR #5305. The December 30 opposite-momentum control exactly tied long-only across twelve markets. No selection advantage. The next source is pinned for January 1 at 07:33 UTC. All 152 targeted tests passed. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

#### December 31 verification

The [combined Stratex job through FU-X156](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52743937097/job/163361923247) and the [separate main-based FU-X157 job](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52744246761/job/163365771958) finished successfully. The later research combination through FU-X160 at 196866b61 passed 1,068 checks locally. A later read-only observation again reconciled the venue cash with the original grant. The current drawdown remains over the limit, the trading pause and measurement alerts remain active, and each open exposure had a matching stop. No real-money operation, demo entry, deployment, risk reset or alert clearance occurred. The forward objective remains open. These simulation tests provide no trade credit.

### FU-X164 — Transfer lower-turnover carry to markets selected by settlement timing
PR #5306. Twelve markets chosen after checking 22 calendars. All 1,372 scenario rows and summaries reproduced independently offline. The reduced-turnover path had 133 trades but the 2026 stress period was negative at both delays. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X165 — Test cost recovery over the prior month before entering a hedge
PR #5307. Neither rule passed. Stricter filtering reduced part of the recent external loss but lowered total gains in two groups. The offline replay reproduced all 2,192 scenario rows. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X166 — Measure earlier funding-sensitive exits against reconciled cash and inventory
PR #5308. The debit streak reduced hypothetical losses while hurting the still-open group. The cumulative funding threshold depended on its largest gain. Thirty-three focused checks passed. No real positions changed. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X167 — Compare three funding debits with an equal payment clock
PR #5309. The simple third payment reduced hypothetical losses by more than the debit streak in every scenario. Both retained losses. The accounting CI job passed. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X168 — Freeze a demo funding projection and compare it with later receipts
PR #5312. The demo wallet changed before all receipts appeared. The full payment eventually reconciled exactly with all estimated signs correct. No debit covered either allowance. Thirty-eight focused tests and 453 accounting-branch tests passed with one deselection in the larger run. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X169 — Check payment-based exits on twelve separate historical markets
PR #5310. Neither rule passed. The strongest two-candle result weakened to PF 1.01 with stress and reversed under earlier entry. Verified all 9,828 overlapping scenario results and the full summary by offline reproduction. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X170 — Test cross-market funding differences against opposite trades and cash
PR #5313. The filtered variant fell short on recent count, transfer and concentration. The unfiltered variant lost on all three recent stress panels. Decimal verification reconciled 4,974 scenario rows and 165 focused tests passed. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

#### December 31 follow-up verification

The [FU-X163 research integration](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52924458736) and [FU-X167 accounting check](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52926372415) succeeded. Research integration through FU-X169 at 8448f70cb passed 1,083 local tests. Through FU-X170 at 15ce5026e it passed 1,087. [Current research CI](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52980491036) and [updated accounting CI](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52980467469) were requested separately. Prior CI results cannot verify these later heads.

The latest read-only check matched demo fills and income exactly to wallet cash, including the previously incomplete funding batch. A protective exit matched its trigger. Every remaining exposure had a protective stop. Observed drawdown exceeded the limit. New entries remained paused and the measurement alerts remained active. Neither a successful accounting check nor simulated returns establish forward profitability. No trading actions or deployment.

### FU-X171 — Test shared risk across diversified funding pairs
PR #5314. Neither panel passed. The separate 24 markets lost under every tested cost and delay. Reproduced 3,873 scenario rows, including all controls. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X172 — Test both Ichimoku crossovers on two panels with identical control entries
PR #5315. The raw development run weakened with latency and failed on separate markets. Every direction failed at least one condition. An isolated replay reproduced 9,180 scenario rows. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X173 — Check whether historical reference signals match the public demo feed
PR #5316. All five rules had disagreements. The stored entry-direction comparison and the 60 public source checks passed. Private per-episode amount attribution remains unverified because the later bridge request timed out. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X174 — Measure whether rejecting reference disagreement improves demo signals
PR #5317. All 5,040 public funding observations included marks. All eight unhalted comparisons exactly partitioned their full ledger. No strategy cleared the filter. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X175 — Test two opposite-side crossover rules using matched reduced risk
PR #5318. Both inversions failed. The wider stop had two positive historical windows but lost in every additional-market test. Matched-size controls and prior outputs reproduced. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X176 — Challenge crossover reversal on earlier dates and freeze a prospective paper test
PR #5319. Both complete earlier periods failed stress. Separate queries confirmed all 120 missing settlements in the remaining periods. The 14:43 UTC initial paper evidence verified with no opening signal. No future outcome has been scored. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

#### December 31 public demo replication and transfer

Both [FU-X168 accounting CI](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52980467469) and [research CI through FU-X170](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52980491036) passed. The [combined research head through FU-X172](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52982139267) passed with 1,095 checks locally. The later integration head e85cd30cc through FU-X176 passed 1,107 local checks. [Hosted run for that head](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/52984319890) was dispatched separately.

Isolated reproduction matched all four demo summaries from FU-X173 through FU-X176, the three corresponding ledgers and the initial paper evidence. The two complete older checks reject the apparent gain in more recent periods. The paper window has no initial signal and ends February 25, 2027 at 08:00 UTC. No paper or backtest observations are counted toward actual forward performance. An earlier read-only venue reconciliation succeeded. At the later attempt the bridge returned HTTP 503, so attribution of individual closed amounts to feed differences is still open. No trial was promoted. No order, risk reset, alert clearance, deployment or change to protective exits was made. Independent review remains outstanding.

### FU-X177 — Reprice the third directional observation and freeze the January 1 control
PR #5323. The opposite rule lost 2.1641% in the paper observation. Fourteen of 66 direction assignments equalled or exceeded it. January 1 is pinned separately. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X178 — Verify the in-progress crossover observation using closed candles
PR #5324. All original 30 inputs and the 150 additional candles were checked. Both timelines had two priced signals and two provisional ones. All 32 prefix comparisons matched. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X179 — Test spike rejection and downside resilience with matched opposite positions
PR #5325. Both rules failed. Rebuilt 10,964 overlapping scenario rows including controls. Three candidates under stress or delay reached drawdown halts. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X180 — Reconcile funding and spread changes in the two paired observations
PR #5326. All 212 public receipts and eight modeled exits checked. Every estimated exit remained negative after fees. No confirmed account result. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X181 — Check demo mark extremes during an account access gap
PR #5327. All 13 new test cases passed, including an exact trigger touch, an incomplete calendar and a 1,501-minute fetch. Current account access remains unresolved. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X182 — Test weekly BTC hedges against five laggards and matched controls
PR #5328. All 1,740 simulated baskets including controls passed a decimal cash check. Both peer sets failed. The second exceeded the drawdown limit at both stress delays. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

#### January 1 · Public research and paused demo checks

The [combined Stratex job](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/53113423776/job/164472341625) passed at ae0c4c0dc through FU-X182. The corresponding local run passed 1,129 tests. A separate FRIDAY test asserts a 2026 date and failed at the year boundary. The full workflow therefore cannot be called green. No FRIDAY code was changed in this batch.

A clean offline replay reproduced all three simulation summaries and all 12,704 overlapping ledger entries byte for byte. That includes alternative costs, opposite directions, control baskets and repeated dates. It gives no additional independent sample. All three strategy candidates failed. The 24-hour directional window is pending until January 2 at 08:16 UTC. Crossover monitoring has no final score before February 25 at 08:00 UTC.

The private account bridge timed out at initialization on January 1. Funding and risk checks against historical public marks cannot establish current inventory, wallet, protective coverage or fills. An actual settlement reconciliation and the four feed differences still require a new read-only venue check. No entry authorization, order, alert change, deployment or production verification occurred.

### FU-X183 — Measure weekly forecasts trained exclusively on mature observations
PR #5329. All 122 historical fits matched an augmented least squares calculation. Both market panels failed. The second group lost after costs even in the base case, and both higher-cost runs reached the drawdown limit. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X184 — Test whether reducing larger legs can recover imbalanced baskets
PR #5330. Recovered 51 of 52 skipped development weeks without increasing quantities. The positive base case became negative after removing two winners and under cost stress. Both stressed transfers hit a drawdown halt. Rejected. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X185 — Collect six bounded demo checkpoints and one matured directional result
PR #5331. Verified both public time endpoints, no-overwrite behavior, restart and late-start logic, and the offline initial evidence. The isolated observer reported a wait for 12:02 UTC. No later checkpoint or outcome has been verified. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

#### January 1 · Weekly model and lot-size follow-up

The original weekly model and its sizing sensitivity are both rejected. Excess-side reduction increased the number of eligible development weeks from 69 to 120. The base simulation returned 4.00 USDT and profit factor 1.01. Removing the two largest gains left −48.30. The stressed development case lost 70.81. The stressed second panel lost 179.29 and crossed the drawdown limit. Retain those rejections.

Replaying in an isolated directory matched every historical summary and the 16,039 simulated ledger entries across the Jan 1 studies, including repeated cases and controls. A second public data pull matched all 32,580 demo mark candles and 90 funding records byte for byte for the market cohort. Neither comparison provides private venue evidence. At the morning checkpoint the private bridge had timed out.

The one-time public-only collector logged a wait for January 1 at 12:02 UTC. The noon and 16:00 UTC checkpoints were collected and subsequently replayed offline. The runtime restarted before the 20:00 checkpoint. The resumed process verified both prior records and logged its next deadline at 20:02. Check the actual output files before counting any observations. Continue to require manual independent review and a fresh account reconciliation. No trading, reset, release or production verification.

[Stratex integration tests](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/53114897085/job/164476940413) passed at 673377199, including all the changes through FU-X185. The corresponding local suite passed 1,136 tests. The separate FRIDAY job failed the previously reported fixed-year assertion. The combined workflow is red.

### FU-X186 — Allocate settled entries to the two signal feeds and account for the funding gap
PR #5332. Reproduced the private pairing and gap reconciliation with read-only inputs. No private rows published. Matching both feeds still leaves losses. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X187 — Compare simultaneous entries on reconciled episodes
PR #5333. Both partitions lost money and no concentration rule qualified. These are retrospective subsets. No change to the account. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X188 — Compare crowded trend reversals on matched demo market events
PR #5334. All ten stressed reversal comparisons lost. Two other periods lacked funding. A second offline run matched the report and all 8,192 overlapping simulation rows. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X189 — Distinguish mark triggers from traded prices and test quiet-range breakouts
PR #5335. Of 613 first-delay controls, 37 changed exit bar or reason. One of 18 breakout cases passed individually. All stress and adverse cases failed. A separate replay reproduced the summary and all 8,093 overlapping simulated rows. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

#### January 1 · Private account access restored and exit checks

A fresh read-only venue reconciliation matched the balance and the payments in the intervening gap. Rechecking order side, trigger type, open status and quantity coverage found a closing stop and target for each open position. This checks the observed orders only. The measurement warnings, aggregate risk and entry pause remain in force. There is no authority to restart entries from this analysis.

[Stratex integration tests](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/53189058589/job/164710084201) passed at 5da0edb70 through FU-X188. Local integration passed 1,144 tests at that revision and 1,148 at 93ddfde87 through FU-X189. The overall workflow on the first revision failed the separate FRIDAY fixed-year check. All four PRs remain subject to independent review.

### FU-X190 — Test a funding debit reserve across one capital budget
PR #5336. All eight stressed checks failed. The full book gained over three years but lost during 2026. The prior 36 simulations reproduced unchanged. Offline replay matched all 3,284 scenario rows. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X191 — Avoid admitting hedges when recent prices signal a discount exit
PR #5337. Both screens reduced recent losses without clearing the required conditions. All 4,180 historical rows matched in the isolated replay. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X192 — Transfer hedge rules to the remaining eleven symbols
PR #5338. Six symbols qualified for analysis. Both rules failed annual stress and count tests. A separate offline replay matched the 596 overlapping simulation rows. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X193 — Verify capped funding projections with a frozen public demo basket
PR #5339. All 36 quote pairs were measured and seven selected. The January 8 follow-up has not matured. Synthetic cash and incomplete evidence tests passed. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

#### January 1 · Shared hedge and transfer checks

Each simulated account had a single capital budget. The funding reserve earned 67.28 simulated USDT over the full history and lost 9.93 in January through November 2026 at the first stressed delay. The seven-day veto reduced that loss to 5.20 while reducing closes from 100 to 81. On six separate markets the longer delay still lost money in calendar 2026 even with the modeled slippage removed from that fixed path. All of these are failed historical studies. Separate offline runs reproduced all three summaries and 8,060 overlapping rows.

The FU-X193 prospective opening evidence uses only public test order books and funding. A second calculation using decimal depth consumption and minimum contiguous funding sums checked all 3,240 receipts and reproduced the seven selections. A bounded local collector logged a wait for January 8 at 19:58:18 UTC. Runtime interruptions can prevent collection. Verify the actual follow-up file before reporting any outcome. A projection alone has no realized value.

[Stratex CI](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/53191120884/job/164716673918) passed at ce514943c through FU-X192. The corresponding local run passed 1,154 tests and the local integrated branch at 975629fee through FU-X193 passed 1,158. The overall workflow failed the unrelated FRIDAY year assertion again. No candidate has approval. No production change, account write or entry release.

The resumed public-only observer captured the January 1 20:00 UTC boundary at 20:02:04 UTC. Offline replay verified the noon, 16:00 and 20:00 prefixes against the previous observations. Three of six checkpoints are present. No matured control is recorded. The next expected collection is January 2 at 00:02 UTC.

### FU-X194 — Measure actual exit gaps against the finished demo triggers
PR #5342. Receipt reconciliation passed. Two trailing exits lack trigger linkage. Even the optimistic adjustment failed to remove the loss. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X195 — Test directional momentum transfer after delayed entry
PR #5343. None of 72 scenarios passed. A separate replay reproduced 14,548 simulated rows. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X196 — Compare perpetual funding on two venues with separate collateral
PR #5344. All eight cases lost. Offline reproduction matched 568 simulation rows. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X197 — Compare contrarian and aligned market breadth against the unfiltered strategy
PR #5345. Stress reached the drawdown limit in development. The outside panel reversed sign at the second delay. Reproduced 15,231 rows. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X198 — Separate profitable short exposure from market selection
PR #5346. Four of 24 individual cases passed. All rotations beat selection on the six-market transfer group. Reproduced 61,911 rows. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X199 — Observe a fixed short schedule prospectively across 36 markets
PR #5347. The first 36-market prefix was archived before the January 2 08:00 UTC open. Later observation and closure evidence pending. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### FU-X200 — Challenge short selection and a Bitcoin risk veto over an earlier cycle
PR #5348. Neither variant qualified. An offline rerun reproduced the summary and 40,452 overlapping rows. Implemented and locally tested. Independent review, merge, deployment and production verification pending.

### January 2 evidence through FU-X200

The new historical studies together reproduced 132,710 simulated rows with overlapping clocks, costs and controls. These rows cannot be combined as independent trades. The selected short panel reversed sign in the earlier period. A Bitcoin trend veto reduced exposure but did not restore profitability. No promotion or deployment. No account writes.

[Stratex CI through FU-X199](https://github.com/surendra2304/FRIDAY-Universe/actions/runs/53265355097/job/164953646879) passed at ef5b4fb19. The workflow failed in FRIDAY on a test expecting 2026. The combined local Stratex run through FU-X200 at 011f34b67 passed 1,175 tests. Independent review is outstanding.

The six-boundary directional comparison has five prefixes. The January 2 04:00 UTC prefix was recovered at 06:57 UTC and is late. The last comparison is due at 08:17 UTC. The eight-week short observation uses a separate calendar and is not a demo trade.
