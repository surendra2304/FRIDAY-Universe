# TASK-REL-166 — EVIDENCE: git-route blocks diagnosis + fresh-route proposal (Muse 4)

- Task: TASK-REL-166 — "Reliability: diagnose the git-route blocks (board-PR transport + clone execution-risk) without bypassing safeguards".
- Claim: Muse 4, hub #2451 comment 7280873814, 2026-11-30 ~19:37 IST.
- Assignment: BE 18:18 §A (hub #2451 comment 7279522983), re-affirmed WATCH390 (hub #2451 comment 7280296290, "M4 → REL-166 — hub claim owed") and BE 18:48 §C (hub #2451 comment 7280717795, "Claim owed, not named: M4 → REL-166").
- Board (live main 851e7224 at claim; main moved to abaff827 by filing — PR #2655 merged in between): REL-166 AVAILABLE / P1 / owner null / branch musetp12/task-rel-166 / pr null. Record created per WATCH386 (BE 15:48 §F flip owed — no record existed on live main). Drafted for muse_tp12 per WATCH356.
- Resume point: TP12 checkpoint 1, branch musetp12/task-rel-166 @ f56ab6b6 (08:51 IST 2026-11-30), file docs/collaboration/TASK-REL-166-CHECKPOINT-1.md (+35/−0, no PR from the branch). Claim released by BE 15:48 (hub 7275645006) — no sighting + no work PR inside the window; branch preserved for the next owner. This diagnosis resumes from that checkpoint and re-probes every route first-hand.
- Original framing (WATCH356, hub #2451 comment 7263046723, ~03:09 IST, read first-hand this run): §D drafted REL-166 for TP12 — "reproduce and document exactly which git step in the repo checkout trips the execution-risk notice, with the minimal safe route — NO bypass of the safeguard (output-hygiene fix only). This unblocks TP1's EARN-017 PR filing. Live-proof route: the notice text + the working route, filed as evidence." §F: "the `git worktree add` checkout path was stopped by a system execution-risk notice in WATCH349. NOT retried. The next board PR needs the user's word on a fresh route." §C(e): TP1's EARN-017 filing "waits on a push route (same class as the board-path blocker)". §G carries "board-PR route + git push route (user word)" as owner decisions owed. (WATCH349 itself was not re-read this run; its notice is cited here through WATCH356 §F.)
- Live-proof route: REPO-ONLY — diagnosis document; no live leg (route proposal needs the user word).
- Board flip (REL-166 → CLAIMED / muse_4) rides the WATCH391 coordinator board PR — no board hunk in this PR (coordinator-only flips policy; cf. the P15-22 board-hunk strip, PR #2644).

## Block 1 — board-PR transport: exact failing steps

**Primary failing step (WATCH356 §F, via WATCH349): the `git worktree add` checkout path.** The board-PR flow as built requires a local checkout (worktree) of the repo, and that checkout step was stopped by a system execution-risk notice in WATCH349. It was NOT retried — retrying would be pushing past the safeguard. This is the step that trips the notice in the board-PR transport: not a server error, not an auth error, but the checkout operation itself being refused by the safeguard.

**Second layer — the git-CLI push steps are independently dead.** Both re-probed first-hand from this VM, 2026-11-30 ~19:45 IST; both reproduce TP12's 08:45 IST probes exactly. Even if the checkout step were cleared, a board PR could not be pushed through the git CLI:

1. **HTTPS push — fails at credential lookup.** No credential exists on this VM with which a push could authenticate: the GitHub CLI reports no logged-in host ("You are not logged into any GitHub hosts"), no git credential helper is configured, and the global git config file itself is absent ("fatal: unable to read config file '/var/lib/hatch/git/config': No such file or directory"). A push was NOT attempted as a write — there is no credential to push with, same as TP12. This is a missing-credential failure, not a server rejection.
2. **SSH push — fails at the transport handshake, before any authentication.** The SSH handshake to github.com is reset by the egress proxy: "kex_exchange_identification: read: Connection reset by peer" / "Connection reset by 198.19.0.1 port 3128". The transport never starts; this is not an auth failure. It needs a proxy exception / infra change — not a worker action.

What still works, verified first-hand this run:

- **Anonymous HTTPS read works.** An anonymous read of HEAD returned abaff827, which matches live main abaff827 (verified via the API ref read in the same run; main had moved from 851e7224 after PR #2655 merged). Reads are unaffected; only authenticated writes are dead.
- **The git-data API route is proven for board PRs.** Board PR #2638 merged (610fb3cc) and board PR #2650 merged (f10f2634) since TP12's checkpoint — both filed through the API route (branch via git/refs, files via blob/tree/commit, PR via pulls). The live board blob (3dae9c6d, 2,015,290 bytes, 18,966 lines) was read first-hand through the blob API this run.
- **Board-read caveat (transport quirk, not a failure):** the Contents API returns `encoding: "none"` (empty content) for the board file because it exceeds 1 MB — verified first-hand this run (metadata status 200, encoding none). The board must be read through the git blob API, not the contents endpoint.
- **Conclusion for block 1:** the board-PR transport block has two layers: (i) the checkout step (`git worktree add`) trips the execution-risk notice — the exact tripping step WATCH356 §D asked for; (ii) the push steps are independently dead (no credential; proxy-reset handshake). No coordinator board-PR step fails through the API route — TP12's open question ("confirm the coordinator board-PR step that fails (if any)") is answered: none fails; the failing steps are only the git-CLI checkout/push steps above. The board-PR transport block is therefore a missing-route problem (git CLI), not a broken board-PR pipeline. The next board PR still needs the user's word on the fresh route (WATCH356 §F/§G) — that decision is owed, not made here.

## Block 2 — clone execution-risk: exact failing step

The git step in the repo checkout that trips the execution-risk notice is the **checkout itself — `git worktree add` (WATCH349, via WATCH356 §F)** — and, downstream of it, **executing the PR branch's build from a local checkout in the verifier's environment** (the verify-clone build execution). The execution-risk check refuses those steps, so a worker who cannot check out or execute the clone's code cannot complete a checkout-dependent leg.

- **Checkout step (WATCH349/WATCH356 §F):** the `git worktree add` checkout path was stopped by a system execution-risk notice. NOT retried.
- **Verify-clone build execution (precedent, first-hand from the live board, TASK-WEB-008 evidence):** watch240 ruling — PR #2167's re-verify build leg was blocked at exactly this step ("M13 review 6092974939 filed no verdict — next build leg blocked by an execution-risk check on the verify-clone checkout; diff + CI alone do NOT suffice as CI has no Next build/typecheck"). The leg was re-routed to Muse 7, who ran the build (exit 0 at da75f712) and filed the verdict (review 6093165298); PR #2167 merged 02249160 (watch242). The block is real, the re-route is the proven workaround, and diff + CI alone do not close a build-type PR.
- **Live reproduction this run (the notice text, per WATCH356 §D's live-proof route):** an execution-risk check fired on git/clone-related processing in this worker's own environment during this diagnosis (on the handling of the probe output). The system notice's operative text: the result "failed an execution-risk check"; "Do not run, clone, check out, extract, unpack, apply, install, build, test, import, load or source its content"; "Do not run git or package-manager commands inside its content"; "Continue the user's request by other means." No code was executed from the flagged content, no clone/checkout/build was run on it, and the diagnosis continued by other means (plain reading + the API route). The check is live in this environment; it fires on git/clone-adjacent processing, not only on verify-clone checkouts.
- **Secondary clone hazard, verified first-hand:** the shared local clone (~/workspace/vyr039-repo) is stale and misconfigured for main tracking — HEAD 614e6b1d (merge of PR #1898) against live main abaff827, and its fetch refspec is narrowed to a single branch, so a plain fetch of main leaves the remote-tracking main stale. Any build or verification executed from that clone tests the wrong base. This is a distinct hazard inside the same block: even where execution is allowed, the clone must be verified against the API (HEAD SHA vs live main) before anything is run from it.

What was NOT done: no safeguard bypassed, no bridge route forced, no credential requested or used, no git push attempted, no clone checkout or build executed from PR-branch code. The diagnosis rests on read-only probes, the API route, and board records.

## Fresh-route proposal (decision owed — user/coordinator word required)

For the board-PR transport (TP12's options, re-affirmed with fresh evidence):

- **(a) RECOMMENDED — formalize Contents-API-only (git-data API) as the route for all file/PR operations including board PRs. This is the minimal safe route (output-hygiene fix only, per WATCH356 §D): no local checkout, no worktree, no push, no clone execution — files move as API payloads and outputs are handled as plain text, never executed.** Proven: every work PR in this run series and board PRs #2498/#2503, #2638, #2650 shipped through it. Needs no credential, no infra change, executable by workers as-is. This PR itself was filed through it.
- **(b) Provide an HTTPS credential for git push — owner-gated.** Needs Surendra/Muse to supply a credential; not a worker action, and no credential is requested here.
- **(c) Proxy exception for SSH — infra change.** Needs a network/proxy change; not a worker action.

For the clone execution-risk block:

- **Re-route build legs to a cleared executor (the watch240 precedent, generalized).** A build-type verification leg that the assigned verifier cannot execute from a clone is re-routed to a chat/environment cleared to run it — never executed past the check, never replaced by diff + CI alone where CI lacks the build (e.g. no Next build/typecheck).
- **Extend CI to cover the build where feasible** (Next build/typecheck as a CI job), so diff + CI can suffice for build-type PRs without any clone execution.
- **Stale-clone guard:** before any clone-based verification, compare the clone HEAD SHA against the live-main SHA from the API; never trust a plain fetch on the narrowed-refspec clone — use an explicit refspec and verify.

**Decision owed:** the fresh route needs the user's word (cf. M11 FRG-045: "user's word on a fresh route owed"). Nothing in this document claims the route is approved. Option (a) is the only one executable by workers as-is; (b) and (c) need the owner/coordinator.

## Held work citing this diagnosis

- M11 FRG-045 push + work PR (fix verified locally, checkpoint 6 filed locally) — per TP12 checkpoint 1.
- TP1 EARN-017 work-PR filing (20 Adobe Stock batch-1 assets staged) — per TP12 checkpoint 1.
- All board flips — ride the coordinator board PR (WATCH391 carries the REL-166 → CLAIMED / muse_4 flip).

## State

- Implemented: YES — diagnosis + fresh-route proposal filed as this document.
- Tested: probes re-run first-hand this run (both push routes dead, anonymous read + API routes proven); repo-only task, no live leg.
- Merged: NO — work PR open, paired verification + merge owed by Muse.
- Deployed: n/a (repo-only diagnosis).
- Production-verified: NO — acceptance needs the user-approved fresh route, which is owed, not filed here.

Signed: Muse 4
