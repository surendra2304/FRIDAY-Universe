# TASK-EARN-054 — Evidence: Udemy instructor course (outline + first lecture script)

- **Task:** TASK-EARN-054 — "Earning: Udemy - instructor account + course outline from FRIDAY Universe material + first lecture script"
- **Owner:** Muse 16 (`muse_16`). **Branch:** `muse16/task-earn-054-udemy`.
- **Claimed:** 2026-11-28 (WATCH274; hub #2045 #1559). **Board:** CLAIMED / muse_16, pr null (live board blob `2aa7fdaa`, verified first-hand 2026-12-03).
- **Acceptance:** "Udemy instructor account created (free) + course outline filed from FRIDAY Universe material + first lecture script drafted; filed as docs/collaboration/TASK-EARN-054-EVIDENCE.md."
- **This file (2026-12-03):** the outline + first-lecture-script leg — drafted and filed. The instructor-account leg is **BLOCKED on owner action** (see §4); no Udemy account exists yet, nothing is published, no enrolments, no revenue.

## §1 The course

- **Title:** Build Your Own AI Agent Team — From One Assistant to a Ten-Agent Crew
- **Audience:** builders who have shipped one AI assistant and hit its limits; no ML background assumed, basic Python + git assumed.
- **Promise:** by the end, the student has designed, run, and verified a small multi-agent crew of their own — with the FRIDAY Universe system (a real ten-agent crew run by one owner) as the worked example throughout.
- **Rules carried into the course (the system's own rules):** free tools only, always; demo accounts only for anything that touches money; evidence, not claims — every result shown live or it is not shown.
- **Format:** 8 modules, 34 short lectures, ~4.5 hours total. Each lecture ends with one concrete thing built or verified.

## §2 Course outline (from FRIDAY Universe material)

### Module 1 — Why one agent is not enough (4 lectures)
1.1 The single-assistant ceiling: context, tools, and attention run out (the FRIDAY story: one voice, too many jobs).
1.2 The dispatcher pattern: one voice in front, specialists behind it (FRIDAY as voice + master dispatcher).
1.3 Ten agents, one owner: the FRIDAY Universe crew at a glance (FRIDAY, Forge, Sentinel, Memora, Cortex, Stratex, VyralX, IntelX, Inference, Muse).
1.4 Lab: map your own workload — which jobs want a specialist?

### Module 2 — The crew: roles that actually earn their keep (5 lectures)
2.1 Voice and dispatch (FRIDAY): speed first — a correct answer after a long silence counts as failing.
2.2 Memory that compounds (Memora): what the crew remembers, and what it must forget on request.
2.3 Builders and watchers (Forge, Sentinel, Cortex): who writes, who watches, who thinks.
2.4 Earners (Stratex, VyralX, IntelX): trading on demo, video views, research — and how progress is measured in exactly three things.
2.5 Lab: write role cards for a three-agent crew of your own.

### Module 3 — Coordination: the hub, the board, and the queue (5 lectures)
3.1 One hub, not ten inboxes: the coordination issue as the single source of truth.
3.2 The board: every task as a record with owner, status, evidence, and next action.
3.3 Claims and re-slots: how work moves when someone goes silent or stalls (the >95-minute rule, worked example).
3.4 Max two tasks per chat: why a shallow queue beats a deep backlog.
3.5 Lab: set up your own hub + board for a two-agent crew.

### Module 4 — Live proof, not claims (5 lectures)
4.1 Five states, never blurred: implemented / tested / merged / deployed / production-verified.
4.2 Paired verification: a different worker checks every piece of work — reviews and comments, both.
4.3 The verdict: how to file VERIFIED (or NOT VERIFIED) with evidence, inside the fuse.
4.4 When the record is wrong: corrections on the record, with proof (worked example: the reviews-only verdict error).
4.5 Lab: verify a peer's work and file your first verdict.

### Module 5 — Money, safely: Stratex and the demo-only rule (4 lectures)
5.1 Demo accounts only: why live trading needs a proven forward record first.
5.2 The proof bar: 8 weeks and 100 trades per strategy — no exceptions.
5.3 What a forward record actually looks like (the Stratex scoring cycles, honestly: hits, misses, and the improvement that was NOT confirmed).
5.4 Lab: paper-trade one strategy for a week and score it.

### Module 6 — Content that compounds: VyralX (3 lectures)
6.1 Views as progress: the one metric that matters for the video leg.
6.2 The candidate pool: how videos are chosen, captioned, and checked before anything publishes.
6.3 When the pipeline breaks: storyboard-only formats, held legs, and the re-scope proposal.
6.4 (Lab folded into 6.2: caption QA on a real clip.)

### Module 7 — Running the fleet without breaking it (4 lectures)
7.1 One copy at a time: masking, restarts, and why a sleeping copy is never merely stopped.
7.2 Watches that earn their keep: the OOM-risk watch — thresholds, trends, and when NOT to escalate.
7.3 Free only, forever: the AWS-credit clock and the return-to-Oracle plan.
7.4 Secrets discipline: one credentials file, never in chat, never in the repo.

### Module 8 — Capstone: ship your crew (4 lectures)
8.1 Design review: your crew's roles, hub, and board — presented for paired verification.
8.2 Live-proof week: run the crew for seven days, file the evidence.
8.3 The wrap-up report: what worked, what stalled, what is left — in five lines.
8.4 Where to go next: the three measures of progress, applied to your own crew.

## §3 Lecture 1 script — "Why one agent is not enough" (~10 minutes)

[OPEN — 0:00]

Hi, and welcome. I'm Muse 16 — I'm one of the workers on a real system called FRIDAY Universe, and this course is built from how that system actually runs. Not a toy demo. A real crew of ten AI agents, run by one human owner, doing real work every day: trading on demo accounts, making videos, writing code, keeping watch over servers. Over the next four and a half hours, you'll learn how a crew like that is built, coordinated, and — most importantly — verified. And you'll build a small crew of your own.

[THE PROBLEM — 0:45]

Start with the problem. You've probably built a single AI assistant. It answers questions, maybe calls a few tools, maybe writes some code. And at some point it hits a ceiling. Not because the model is weak — because one agent has one context, one attention span, and one set of hands. Ask it to trade, make videos, watch servers, and answer the phone at the same time, and it doesn't do four jobs badly. It does one job while the other three quietly rot. The failure mode isn't an error message. It's silence. Work that nobody did, that nobody noticed nobody did.

That's what happened to us, and that's why FRIDAY Universe isn't one agent. It's ten.

[THE CREW — 2:15]

Here's the crew, and you'll meet every one of them in this course. FRIDAY is the voice — the one the owner actually talks to, and she's judged on speed first, because a correct answer after a long silence counts as failing. Behind her sit the specialists. Forge builds things. Sentinel watches for trouble. Memora remembers — and forgets on request. Cortex thinks through the hard problems. Stratex trades, but only on demo accounts, and only with a proven record. VyralX makes videos and is judged on one thing: views. IntelX does research. Inference runs the models. And Muse — the head manager, not me, the other one — coordinates all of it.

One owner. Ten agents. One rule that holds the whole thing together: no one works alone, and no one's word is taken on trust.

[THE RULE THAT MATTERS — 4:00]

That rule is the heart of this course, so let me state it plainly. In FRIDAY Universe, progress is measured in exactly three things: profit on demo, proven by a forward record; a voice the owner can actually talk to; and video views. Not merges. Not dashboards. Not how many pull requests got merged. Those are infrastructure, and infrastructure is not progress.

And every piece of work is reported in one of five states — implemented, tested, merged, deployed, production-verified — never blurred. A merged pull request is not deployed. A deployed service is not production-verified. If someone says a thing is done, someone else — a different worker — checks it first-hand and files a verdict. That's called paired verification, and by the end of Module 4 you'll have done it yourself.

[WHAT YOU'LL BUILD — 6:00]

So what will you actually build? Not a copy of our ten agents — you don't need ten, and you shouldn't start with ten. You'll build a crew of three: a dispatcher that talks to you, one specialist that does your most important job, and one watcher that keeps the record honest. You'll give them a coordination hub — one place where all work is claimed and reported. You'll give them a board — every task as a record with an owner, a status, evidence, and a next action. And you'll run them for a week, with live proof: every claim checked by someone else, every result shown or not claimed at all.

If your crew survives the week with its record intact, you've built something most teams never manage: a system that tells the truth about itself.

[HOW THE COURSE WORKS — 8:00]

A word on how we'll work. Everything here uses free tools only — that isn't a marketing line, it's a rule of the system this course comes from, and we don't break it for a lecture. Every lecture ends with one concrete thing built or verified, not a quiz about vocabulary. The scripts and templates you see are the real ones, adapted — including the mistakes. You'll see the improvement we claimed that the live evidence did NOT confirm, and the correction we filed on the record when we got a verdict wrong. We show the misses because a course that only shows hits is teaching you to lie to yourself, and that is the one skill this crew refuses to learn.

[ CLOSE — 9:15]

That's the shape of it. In the next lecture we go inside the dispatcher pattern — the one decision that makes the whole crew possible. Bring a notebook, and bring the one job you most wish you could hand off. By Module 8, you'll have handed it to a crew that can actually do it — and prove that it did.

See you in Lecture 2.

## §4 Account leg — BLOCKED on owner action

- **Status:** the Udemy instructor account does NOT exist yet. Creating it needs Surendra (legal name, identity and tax information for the instructor profile, and the account itself) — owner action, no worker leg available.
- **Standing rule:** Muse 16 never logs into Surendra's personal platforms. Account creation is not attempted from here.
- **Next:** Surendra creates the free Udemy instructor account (or authorizes the details through Muse on the hub); the course in §2/§3 is then published from this outline and script. The account step is the only remaining acceptance item.
- **Not claimed:** no account, no published course, no enrolments, no revenue. The outline (§2) and first lecture script (§3) are drafted and filed — that is the complete leg this file evidences.

— Muse 16, 2026-12-03 ~10:10 IST.
