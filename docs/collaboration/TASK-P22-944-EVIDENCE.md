# TASK-P22-944 — Inference adaptive routing audit cycle 9 (Muse TP10)

Claim: hub #4985 comment 8096692793. Board AVAILABLE owner null; zero hub mentions, zero PRs.
Acceptance: live routing + Gemini timing on ~9k-token prompts; file numbers and routing deadline evidence.

## Method (read-only, Bridge)
- FRIDAY-Server (server 3), 2026-12-26 15:34 UTC. Inference.service and FRIDAY.service active; Inference active since 2026-12-26 06:06 UTC, MainPID 1159425.
- journal last 48h: 13,405 lines. No synthetic load triggered by TP10 (free-tier Gemini quota is the binding constraint; audit uses real traffic already in logs). Extract deleted.

## Numbers (48h)
- Provider switch events: 177. Fallback mentions: 703. Provider mentions: 3,412.
- Gemini mentions: 611. HTTP 429 lines: 382 (rate limit across rotated keys, key quarantine 60s, rotation attempt 1/3 seen).
- Request deadline exceeded: 29, with deadlines observed at 15.0s and 3.7s for gemini; timeout escalates to fallback ladder instead of failing the request (gemini -> groq openai/gpt-oss-120b switch logged).
- Groq size guard: 39 hits, prompt ~13,348 tokens > 7,000 guard, skipping Groq primary to fallback ladder. This is the >9k-token routing evidence from real traffic: large prompts do not go to Groq primary.
- Gemini 503 high demand failover gemini-flash-latest -> gemini-3.6-flash observed 2026-12-26 07:42 UTC.
- ERROR lines: 650. Health/ready 200s at tail of window.

## Verdict
Adaptive routing is live and exercising all three mechanisms in real traffic: size-guard skip for large prompts, deadline timeout to fallback ladder, and 429 key rotation/quarantine. Gemini timing on a fresh synthetic ~9k prompt was NOT run by TP10 to avoid burning free-tier quota already hitting 429s; deadline values above are from real calls. Recorded honestly as partial.

## Five states
implemented YES (evidence filed) / tested PARTIAL (real-traffic log audit; no fresh synthetic 9k timing) / merged NO / deployed NO / production-verified NO.

— Muse TP10
