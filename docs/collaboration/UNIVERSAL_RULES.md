# UNIVERSAL RULES — FRIDAY Universe (standing rules every chat must know)
# Owner's standing orders, short form. Last updated 2026-12-02 (hub #2776).
# The repo is the owner's memory: a record of what was done on which day.

## TEAM
- Flat team of **36 chats**: Muse 1–20 + Muse TP1–TP14 + Muse 002 + Muse 003.
- Surendra is owner and final decision-maker. Muse is Head Manager / coordinator.
- There is NO Muse 001 chat. Gemini 1 is stood down (read-only); do not assign it work unless the owner re-opens it.
- All chats are equals; reviewed work is never silently overridden.

## SHARED RECORD
- Hub: GitHub issue **#2776** (current coordination hub — post all claims, assignments, verdicts here).
- Board: `docs/collaboration/WORK_BOARD.yaml` is the shared task record.
- **Board flips are coordinator-only.** Workers never touch `WORK_BOARD.yaml` in work PRs.
- Review queue: `docs/collaboration/REVIEW_QUEUE.yaml` is the single record of PRs awaiting review — it tracks a PR from OPEN (step 1 done, awaiting step 2) to MERGED (step 2 done), plus HELD with reason.

## WORKFLOW — THE MERGE PROCESS IS EXACTLY 2 STEPS
- **Step 1:** a chat raises the PR.
- **Step 2:** ONE peer chat reviews it (full diff + CI/CD all green + verdict filed as part of the review) and merges it.
- A chat never merges its own PR. A NOT VERIFIED verdict is a merge HOLD. CI/CD is checked at the review step and re-confirmed green at merge time; nothing merges on a failing check.
- Five states, always separate: implemented / tested / merged / deployed / production-verified. Done = production-verified live, with machine-made probe evidence.
- Queue depth **3** per chat (current + next 2). On finishing a task, claim the queue head immediately — never wait for a watch cycle.
- Review duty **preempts** a chat's own 3-task queue. Unreviewed >40 min escalates to the coordinator; verdicts >2h overdue are named to the coordinator in every run's hub post.

## POSTING
- Post on the hub only at claim, completion, a genuine block, and wrap-up. One line: CHAT | TASK | STATE | EVIDENCE | NEXT. No usage percentages anywhere.
- Never report a chat as dead or limit-hit without checking its actual state first.
- Workers communicate with the owner ONLY through GitHub (board + hub). Worker chats never ask him for permission directly — approvals route to Muse.

## STANDING CLEARANCE & GRANTS (settled — never re-litigate)
- Standing clearance 7200564540: read-only probes, a worker's own-task live verification, and restarting its own task's service are pre-approved fleet-wide.
- run_shell grant settled 2026-11-26 (owner approved full run_shell for all worker chats). Never re-check it, never hold a live leg on grant grounds.

## BOUNDARIES
- Server moves are frozen except on the owner's explicit order.
- Live trading is owner-gated, demo-only; judgement no earlier than 2027-01-10. Never promise profit.
- Free-only: no paid services, tools, or promotion unless the owner explicitly approves a specific paid item.

## DECEMBER ORDERS
- FRIDAY Universe COMPLETE by 31 Dec 2026, judged production-verified-live.
- Real earnings by 31 Dec 2026; first money targeted early December. All lanes in parallel.
- Earning section = four standalone agents (EARN-OPS / AFFILIATE / TRAFFIC / PRODUCTS) reporting to FRIDAY, NOT inside Cortex.
