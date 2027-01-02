# UTP-156 evidence — rolling usage across midnight restart

Claim: hub #4554 comment 8036775934, branch
`muse5/utp-156-rolling-usage` off main `cc9f7a2929`.

Baseline: QuotaLedger replayed only today's JSONL, losing rolling
attempts from before Pacific midnight on restart.

Fix: replay yesterday + today (injectable clock); daily snapshot
today-only, rolling preserved and expires naturally. Fixture:
midnight+5s rolling 2 attempts/1 measured/100 tokens, daily zero,
gemini absent; same-day restart exact totals. Tests wired into
explicit test-inference CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
