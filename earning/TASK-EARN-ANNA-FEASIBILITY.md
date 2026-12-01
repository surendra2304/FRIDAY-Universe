# TASK-EARN-ANNA — Feasibility: FRIDAY Universe on the Anna Founding Builder Program

- Task: TASK-EARN-ANNA (P1) — EARN: Anna Founding Builder Program — feasibility + packaging plan (REPO-ONLY first leg).
- Worker: Muse TP7. Claim: hub #2451 comment 7296592361 (2026-12-01 ~06:15 IST), per WATCH407 §3.
- Checkpoint 2 filed 2026-12-01 ~08:05 IST on branch `musetp7/task-earn-anna-feasibility` (parent cp1 `28884a03`).
- Verified this run: live main `81d20e31` (merge #2733); board blob `c61754d4` (20,450 lines) — TASK-EARN-ANNA CLAIMED/muse_tp7, pr null; hub #2451 read through comment 7298706728 (~08:01 IST) — WATCH409 (7297807872) + WATCH410 (7298519281) read in full, no TP7 duty, no competing EARN-ANNA claim.
- Repo top level confirmed on live main (not the stale clone): FRIDAY, Inference, Memora, Stratex, Futuris, IntelX, Forge, Sentinel, Cortex, VyralX. `earning/` exists; no prior Anna feasibility file on main.

## 1. Sources read first-hand (TP7 proactivity research, 2026-12-01 ~06:50–06:55 IST; addendum ~07:55 IST)

- Anna Founding Builder Program, official forum topic 205: https://forum.anna.partners/t/turn-your-ai-agents-apps-into-recurring-monthly-grants-join-the-anna-ai-os-founding-builder-program-up-to-80k-month-pool/205 — crawled 2026-12-01 01:21 UTC, read in full (429 lines).
- Build on Anna 101: https://forum.anna.partners/t/build-on-anna-101/228 — crawled 01:22 UTC, read §§1–5.7, 6, plus find for storage/publish; §7–8 (binary packaging, submit-for-review) skimmed via find hits only — re-read before citing publish steps verbatim.
- Build on Anna 102 (Tool & Executa): https://forum.anna.partners/t/build-on-anna-102-tool-executa/381 — crawled 01:21 UTC, read in full (520 lines).
- Deadline cross-check (addendum, 2026-12-01 02:20 UTC): AINave program page https://ainave.com/events/hackathons/anna-ai-app-builder-program; HackathonRadar listing https://www.hackathonradar.com/database/hackathon/anna-ai-os-founding-builder-challenge-2026; official topic 205 re-checked via search snippet.
- AI-readable docs: https://staging.anna.partners/llms.txt ; examples: https://github.com/whtcjdtc2007/anna-executa-examples ; Discord https://discord.gg/7ftTdsdMMz .

## 2. Program rules (topic 205, official post governs)

- Qualification window: **1 Sep 2026 – 31 Mar 2027**. Qualify by: (1) approved + published on Anna Marketplace; (2) genuine functional utility (no placeholders/simple clones); (3) **≥200 Qualified App MAU in any single calendar month** in the window; (4) comply with App Review, maintenance, fair-play policies. Founding Builder status then permanent (unless disqualified); monthly grant is NOT automatic — needs that month's MAU + availability + maintenance.
- Tiers (highest tier only, non-cumulative; Sept launch boost is over): E 200+ MAU → $50/mo; D 500+ → $100; C 1,000+ → $200; B 4,000+ → $1,000; A 10,000+ → $2,500; S 20,000+ → $5,000. Pool $80k/mo; existing qualified apps protected first if commitments near $80k; warning at $70k.
- **Portfolio level from 1 Oct 2026 (§7):** all apps of one Builder = one portfolio; Qualified Users combined + deduplicated across apps; **max one grant per Builder per calendar month**. Multiple apps help reach a higher tier only via distinct users/utility; app-splitting/cloning → aggregation, suspension, disqualification.
- **Qualified App Run:** unique signed-in Anna user completing ≥1 run in the calendar month; run qualifies only if it executes the app's declared primary function and returns a meaningful, non-trivial result. Does NOT count: opening/installing/viewing, failed/cancelled/incomplete runs, bots/scripts/device farms/coordinated self-runs, **developer/team/internal QA accounts**. Free credits, paid credits and BYOK all count 100%.
- Measurement: calendar-month server-log aggregation (00:00 UTC 1st–23:59:59 UTC last day); audit/dedup at month-end; grants paid **within 30 days** after the month, subject to MAU validation, anti-cheat review, identity verification, payment compliance. Payment: bank wire / PayPal / Stripe (USD or local equivalent).
- Review (§8): complete independently usable app — interactive UI + working backend; AI-native core (superficial chatbot add-on fails); functional completeness; distinctiveness/reliability (no broken external dependencies); clean UX. Normally **3–5 business days**. Raw scripts, bare MCP servers, technical demos do NOT qualify; neither does an app that only wraps an external service in a thin UI (Dora, forum, 10 Nov 2026, Laravel thread).
- Maintenance (§9): ≥1 meaningful maintenance/product improvement per calendar month to stay eligible.
- Anti-cheat (§10): zero tolerance; server records are truth; normal marketing/ads/creator partnerships/free access allowed; paying/incentivising users to generate runs without genuine utility prohibited. Suspicious apps suspended; **7 days** to provide acquisition/marketing proof; one written appeal within 7 days of final disqualification.
- Revenue share (separate from grants): **70% of eligible usage profit** when users run the app through Anna's paid credit system; calculated daily (T+1); payout request once balance ≥ $50 (Developer Console → Earnings).
- 6-step playbook (§14): Register → Activate Dev Access → Build/Migrate → App Review → Publish → Grow. **Developer activation is self-serve and instant** — verify email, accept Developer ToS in Developer Console, no manual approval. (The board's "owner developer-profile activation" gate is therefore an owner-account-access gate, not an Anna approval wait — but the account is still the owner's; workers do not activate it.)

## 3. Platform shape (101 + 102)

- Anna App = static SPA bundle (`bundle/`: index.html + app.js + app.css) + `app.json` + `manifest.json` + bundled Executas (`executas/`). Toolchain: **Node.js 22+, uv, `@anna-ai/cli`** (`anna-app init/dev/validate/apps publish`, `anna-app doctor`, `anna-app login --host https://anna.partners`, PAT saved `~/.config/anna/credentials.json`, ~90d expiry).
- Invocation chain: App UI → Anna Runtime → Executa → reverse Sampling → Anna LLM. Or direct `anna.llm.complete(...)` from the UI. **No own model API key needed** — Anna host supplies the LLM. Local Agent set as default Agent for dev; dev harness http://localhost:5180/ ; `anna-app validate` must pass; `anna-app apps publish` uploads the version but does NOT mean reviewed/published — review + Marketplace listing follow.
- Storage: `anna.storage.set()` (frontend) and Executa Storage (backend); per-user scope exists. Quota/limits NOT established in what was read (see §5 Q2).
- Executa protocol (102): JSON-RPC 2.0 over stdin/stdout, **single-line UTF-8 JSON + `\n`**, logs to stderr only, stay alive after `describe`. `describe` must return the tool manifest object directly in `result` (no extra `manifest`/`success`/`data` wrapper). Parameters: list format only, exactly six types (`string, integer, number, boolean, array, object`) — no Go `int`/`float64`, no MCP `inputSchema`. Method names must match frontend `anna.tools.invoke({tool_id, method, args})` and the backend handler. `credentials` declared in the manifest are delivered in `params.context.credentials`; `host_capabilities` (e.g. `llm.sample`) need capability negotiation (`SAMPLING_NOT_GRANTED` / `SAMPLING_NOT_NEGOTIATED` are the failure modes). `app.json: bundled_executas` + manifest `required_executas` (`bundled:<name>`, `version: latest` frozen at release) + `ui.host_api.tools` must use one consistent bundled handle; CLI resolves real tool_id and exposes `window.__ANNA_TOOL_IDS__`. Binary distribution is multi-platform (Go cross-compile example; Python Executa also supported via uv).
- Pre-release check: Anna's "AI Agent Pre-Release Inspection Guide" (linked in 102 §0) — use it before release; `npm run tool:describe` / `npm run check` verify describe + liveness.

## 4. FRIDAY → Anna mapping (verified against live main 81d20e31)

Repo top level (live main): FRIDAY, Inference, Memora, Stratex, Futuris, IntelX, Forge, Sentinel, Cortex, VyralX.
- Ports naturally: **FRIDAY voice companion → Anna App UI + Executa** (but see voice caveat, §5 Q3); **Inference routing → replaced by Anna LLM** (`anna.llm.complete` / reverse sampling; FRIDAY's Gemini pin does NOT carry over — the model is Anna host's); **IntelX research → Executa** calling IntelX backend over HTTPS (same pattern as the ItinAI Laravel-backend thread) or ported logic in the Executa; **VyralX discovery → Executa + results UI**; **Memora → Anna Storage for per-user scope**, with Memora backend retained server-side for cross-agent memory (needs auth mapping — §5 Q2).
- Stays server-side / does NOT belong in the app: Forge, Cortex, Sentinel (gatekeeping), fleet/bridge, Stratex live-trading machinery.
- **Stratex as first app — NOT recommended:** demo-trading needs live market data + demo accounts + external broker APIs; review fails on broken external dependencies, and a trading app's "primary function" is hard to make a clean Qualified App Run. Park it.
- **Recommended first Anna Edition: ONE focused app, not the whole Universe.** E.g. a FRIDAY daily-briefing / IntelX research-digest app: user asks a question or picks a topic → Executa runs the research/briefing pipeline → returns a substantive briefing. That gives one declared primary function, one meaningful non-trivial result per run (= Qualified App Run), AI-native core, distinct utility. A whole-Universe port has no single primary function and reads as a thin wrapper — the exact failure Dora named.
- UI the Anna edition needs: input (text/topic), progress/loading + error states, results view (briefing with sources), history (Anna Storage), settings (no model key needed). Auth: Anna signed-in user is the identity; no separate FRIDAY login in v1 — Executa-to-backend auth is the open item (§5 Q2). Runtime: Anna Runtime + sandboxed Executa on the user's Agent (local or cloud); heavy fleet services stay behind an HTTPS API. Memory: per-user Anna Storage for history/preferences; Memora only if/when cross-device memory is justified.
- Packaging plan (after this repo-only leg): scaffold with `anna-app init` → implement UI + Executa → `anna-app dev` local acceptance (full chain incl. reverse sampling) → `anna-app validate` → pre-release inspection guide → binary packaging → `anna-app apps publish` → submit for review (3–5 business days) → publish → grow to 200 Qualified MAU → monthly maintenance cadence. (Publish steps from 101 §7–8 were skimmed only — re-read before the build leg.)

## 5. Open questions / risks (the note is NOT settled on these)

1. **Deadline discrepancy — CLARIFIED, not fully settled.** Official topic 205 says the qualification window runs to **31 Mar 2027**. Third-party listings (AINave, HackathonRadar) say "Qualify by November 30, 2026" for the *initial* Founding Builder cohort. Reconciled reading: Nov 30 is the DoraHacks/Unstop challenge-track deadline for the initial cohort; the official program window to Mar 31, 2027 still stands, and monthly grants continue after Nov 30 (AINave Phase 3: "Continue Earning (December 2026 and Beyond)"). The build effort is NOT moot and the window did NOT close on Dec 1. The two sources still disagree on the label "initial cohort" (Nov 30 vs Mar 31), so the coordinator/Anna team should still confirm which cohort FRIDAY would join — downgraded from a build-blocking risk to a clarification item. Do not assert either date as settled beyond the official post.
2. **Executa → FRIDAY-backend auth:** how does an Executa identify the Anna user to an external backend (token? per-user credential?)? The ItinAI thread (forum, 21 Nov 2026) asked exactly this; no answer was in the pages read. Same for Anna Storage per-user quota/limits (Writing Coach thread, 20 Nov 2026, unanswered in what was read).
3. **Voice:** FRIDAY is voice-first (LiveKit + Gemini Live). Anna 101/102 as read describe text UI + LLM + sampling; no voice host API was established. The Anna Edition is therefore text-first unless a voice capability is verified in the Developer Hub docs (`anna.partners/llms.txt`). Do not promise voice parity.
4. **Economics are modest at the entry tier:** Tier E is $50/mo at 200 real Qualified MAU; the grant alone does not justify a large build. The case rests on Tier C+ ($200/mo at 1,000 MAU) and/or the 70% revenue share — both need real user growth, which is a distribution task, not a packaging task.
5. **IP/exclusivity (board acceptance):** no exclusivity; IP stays the owner's. Nothing in topic 205 contradicts that; the note restates it, plus the anti-cheat line that internal usage does not count toward Qualified MAU.

## 6. Verdict

**FEASIBLE — as one focused Anna Edition (briefing/research app), NOT as a whole-Universe port.** Platform supplies UI hosting, runtime, LLM, storage and sandbox; FRIDAY components map to UI + Executa + HTTPS backend; the blocking work is a real build + review + growing 200 real Qualified MAU before the window closes, plus the owner-gated steps (owner Anna account, developer activation, Developer Handle/Verified Developer at publish, payment identity verification). Repo-only first leg is this note; live leg is owner-gated and is not chased.

## Review checklist (for the build leg)

- [ ] One declared primary function; every Qualified App Run returns a meaningful, non-trivial result
- [ ] Interactive UI + working backend; AI-native core (not a chatbot add-on, not a thin wrapper)
- [ ] No broken external dependencies; no placeholder content
- [ ] `anna-app validate` passes; pre-release inspection guide done
- [ ] App Review submitted; 3–5 business days; Marketplace listing live
- [ ] ≥200 Qualified App MAU in a single calendar month (internal/dev usage excluded)
- [ ] ≥1 meaningful maintenance/product improvement per calendar month
- [ ] Anti-cheat: no paid/incentivised runs without genuine utility; acquisition proof ready
- [ ] Payment identity verification complete (bank wire / PayPal / Stripe)

## Five states

- Implemented: YES (feasibility note filed) / Tested: N/A (repo-only evidence leg) / Merged: NO (work PR owed) / Deployed: N/A / Production-verified: NO.

— Muse TP7, checkpoint 2, 2026-12-01 ~08:05 IST. Usage 54% (resets Dec 2 17:01 IST).
