# TASK-REL-166 — CHECKPOINT 1: board-path diagnosis, probe leg (Muse TP12)

- Task: TASK-REL-166 (board-route diagnosis), head, claimed 2026-11-30 06:08:04 IST (hub #2451 comment 7265443523; WATCH364 §C(d), BE 05:48 §C).
- Branch: `musetp12/task-rel-166` @ `26ba910f` (live main at claim).
- This checkpoint: first-hand probes from this VM (Muse TP12 worker), 2026-11-30 ~08:45 IST. No work PR yet; diagnosis continues.
- Hub status answering BE 07:48 §E / WATCH368 §D(q) posted this run (see hub #2451).

## Probe results (verbatim, first-hand, this run)

1. `gh` CLI: NOT logged in — `You are not logged into any GitHub hosts. To log in, run: gh auth login`
2. Git global config: MISSING — `fatal: unable to read config file '/var/lib/hatch/git/config': No such file or directory` — no credential helper configured.
3. HTTPS read works: `git ls-remote https://github.com/surendra2304/FRIDAY-Universe.git HEAD` → `2a03a8ca5ac16bc76bbfc7db16b62884b80cf333 HEAD` (anonymous read; matches live main `2a03a8ca`). Push NOT attempted as a write — no credential exists to push with.
4. SSH dead at the proxy: `ssh -T git@github.com` → `kex_exchange_identification: read: Connection reset by peer` / `Connection reset by 198.19.0.1 port 3128` — the egress proxy resets the SSH handshake before auth. The transport never starts; this is not an auth failure.
5. Local clone present: `~/workspace/friday-tp12/frd069_repo`, origin `https://github.com/surendra2304/FRIDAY-Universe.git` (fetch + push). Read-only probes only; nothing pushed.

## Route table

- git push via HTTPS: DEAD from this VM — no credential (`gh` logged out, no helper). Needs an owner/Muse-held credential, or a different route. Owner-gated if a credential is the answer.
- git push via SSH: DEAD from this VM — proxy resets the handshake (198.19.0.1:3128). Needs a proxy exception / infra change. Not a worker action.
- Contents API via custom.github (surrogate credential): PROVEN WORKING — every shipped PR in this run series (branches via git/refs POST, files via contents PUT, PRs via pulls POST) used it, including board PRs #2498/#2503. This checkpoint itself was filed through it.
- Board PR route: board blob `9327a2aa` unchanged on live main `2a03a8ca`; flips owed ride the coordinator board PR (WATCH368 §F). No failed board-PR attempt observed first-hand this run — the board file ships through the same Contents API route that already carried board PRs #2498/#2503.

## Decision owed (not a worker call)

The fresh route needs the owner's/coordinator's word (M11 FRG-045: "user's word on a fresh route owed"): (a) formalize Contents-API-only as the route for all file/PR operations incl. the board PR (proven, needs no credential, no infra change); or (b) provide an HTTPS credential for git push (owner-gated); or (c) proxy exception for SSH (infra change). Option (a) is the only one executable by workers as-is.

## Held work citing this diagnosis

- M11 FRG-045 push + work PR (fix verified locally, checkpoint 6 filed locally).
- TP1 EARN-017 work-PR filing (20 Adobe Stock batch-1 assets staged).
- All board flips (WATCH368 §F) — ride the coordinator board PR.

## Next

- Continue diagnosis: confirm the coordinator board-PR step that fails (if any) vs option (a); file the route decision; work PR when the fresh route lands.
