# Deploy Hygiene: Keeping Live Hosts on `main`

## Background

On 2026-12-22 both FRIDAY hosts (Server 1 and AWS) were found pinned at
`387a0c640` while `origin/main` had advanced to `6f2a652`. The hosts had
accumulated 40+ live-only changes that were never committed. The
**DIRTY-TREE GUARD** (`TASK-REL-102`) in `.github/workflows/deploy-monorepo.yml`
correctly refused to fast-forward over those tracked changes, so every
deploy failed and the hosts fell behind. Nine repair-proposals routes added
in PRs #4518/#4519 were wiped by a `git fetch/merge` that discarded local
changes, and the DIRTY-TREE GUARD then blocked all future deploys.

## Root Cause

- Live-only changes were never committed to a branch.
- The dirty-tree guard refuses to deploy on a dirty tree (by design — it
  prevents data loss).
- `scripts/rollback_deploy.sh` uses `git reset --hard`, which also wipes
  uncommitted local patches.
- No process existed to reconcile live-only lines before a deploy.

## Rules (not optional)

1. **Never use `git reset --hard` or a bare `--ff-only` merge** that throws
   uncommitted lines away. If the tree is dirty, commit the live-only
   changes to a local branch first.
2. **Back up before touching anything.** Copy the live directory and its
   `.env` to a timestamped backup outside the repo (e.g.
   `/opt/friday_backup_YYYYMMDD/`). Save `git status --porcelain` and
   `git diff` into that backup.
3. **Reconcile live-only lines into a commit** on a local branch (e.g.
   `live-patches-YYYYMMDD`) so the tree is clean. Use `git commit -am` for
   tracked changes and `git add` for new files.
4. **Fast-forward main to origin/main** only after the tree is clean. Verify
   `ast.parse` on `FRIDAY/src/friday/api/server.py` before restarting.
5. **Restart only if code changed**, with `sudo -n systemctl restart FRIDAY`.
6. **Watch for 5 minutes** after restart: consumer cursor must keep moving,
   no tracebacks in journal, Memora poller clean. If any check fails, roll
   back from the backup, restart, and confirm health 200.

## What the dirty-tree guard does (and why it stays)

The guard in `deploy-monorepo.yml` (`TASK-REL-102`) checks
`git diff --quiet && git diff --cached --quiet` and refuses to deploy if
either fails. This is correct: it prevents a deploy from silently
overwriting collaborator work. The guard is not the bug — the bug was that
no one committed the live-only changes before deploying.

## Recovery from a dirty tree

```bash
# 1. Back up
mkdir -p /opt/friday_backup_$(date +%Y%m%d)
cp -a /opt/friday_universe/FRIDAY /opt/friday_backup_$(date +%Y%m%d)/FRIDAY
cd /opt/friday_universe/FRIDAY
git status --porcelain > /opt/friday_backup_$(date +%Y%m%d)/git-status.txt
git diff > /opt/friday_backup_$(date +%Y%m%d)/git-diff.txt

# 2. Commit live-only changes to a branch
git checkout -b live-patches-$(date +%Y%m%d)
git commit -am "chore: preserve live-only patches before deploy"
# Add any new (untracked) files that matter:
git add <path/to/new/file>
git commit --amend --no-edit

# 3. Fast-forward main
git checkout main
git merge --ff-only origin/main

# 4. Verify syntax
python3 -c "import ast; ast.parse(open('FRIDAY/src/friday/api/server.py').read())"

# 5. Restart and verify
sudo -n systemctl restart FRIDAY
```

## Related

- `scripts/rollback_deploy.sh` — uses `git reset --hard`; do NOT use it
  when live-only patches exist. Roll back from the backup directory instead.
- `.github/workflows/deploy-monorepo.yml` — DIRTY-TREE GUARD (TASK-REL-102).
- `docs/STATUS-2026-12-22.md` — incident report for the 2026-12-22 event.


## Inference venv312 drop-in (do not restore)

The Inference service on AWS runs from  (Python 3.10).
A stale systemd drop-in at 
previously pointed  at 
(Python 3.12), a venv that had been deleted from disk. The process kept
running from memory, so the service looked up while 
silently failed. The drop-in was removed during recovery.

**Rules for Inference deploys:**

1. Do **not** restore or recreate  or any drop-in that redirects
    to a venv path that does not exist on disk.
2. Before restarting Inference, verify the target of every  in
    exists: .
3. The Inference  endpoint now reports ,
   , , , and
   . A non-existent path or broken drop-in makes
    report  with the path and cause.
4. The  import in  uses a try/except
   fallback for Python 3.10 compatibility. Do not change it back to a bare
   .


## Inference venv312 drop-in (AWS)

The Inference service on AWS was found running from a **deleted** venv
(, Python 3.12). The drop-in override
 pointed 
at , which no longer existed.
When Inference was restarted it failed with .

**This drop-in is host configuration, not repo content. It must NOT be
restored.** The canonical service unit uses 
(Python 3.10). If a future deploy script or systemd unit change re-adds
the drop-in,  will report the broken runtime (interpreter/venv
path missing) and the provider-readiness probe will fail.

The  endpoint now reports the interpreter and venv it runs under
(, ) and whether those paths exist
(, ). It also scans
systemd drop-ins for  targets that do not exist on disk
(). A missing path or broken drop-in makes
 report  with the path and cause.
