# Futuris checkout forecast ground truth

Review commit [`4cd89ad2a13b0b3ab0d8436de599eeec7afdc7ca`](https://github.com/surendra2304/FRIDAY-Universe/commit/4cd89ad2a13b0b3ab0d8436de599eeec7afdc7ca), based on `b04275ec47365ed4956ee2a656b57304355a6803`.

Both real scheduler job entry points used to relabel every observation returned by the configured telemetry connector as checkout request throughput. In the two regression runs on the parent, an unrelated VyralX series and mismatched checkout units were enough to write an automatic capacity outcome to disposable SQLite.

The two jobs now share an exact checkout-series and RPM filter, reject negative/non-finite values, and retain the reported series in normalized evidence. In each test, the first sweep received only unrelated/incorrect-unit observations and left no normalized observation or outcome. The next sweep received the same bad inputs alongside 12 checkout measurements and recovered without manual correction: one valid outcome at 2,500 RPM, no exceedance, and 12 persisted checkout observations. Each run executed the real scheduler method, lifecycle/resolution logic and database repositories with a controlled connector response and blocked network.

Verification: 2 regressions failed on the pinned parent and passed on the review revision; 5 scoped checks passed. A broader file run hit two fixture/environment limitations: an unrelated risk-pulse test reaches for live price data when it lacks a fixture, and forecast refresh needs PyArrow in the disposable test environment. No production traffic, rollout, historical data changes, or owner workflow proof; zero task completions credited.

Next steps: qualify a real, permitted checkout feed separately rather than using trend telemetry; do not silently rewrite existing outcomes. Advance Cortex independently by testing the gap between its successful quarantine write and a lost acknowledgment, using a private Redis process and the pinned review revision.
