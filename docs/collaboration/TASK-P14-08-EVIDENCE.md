# TASK-P14-08 — Evidence

**Task:** Forge: ship the one tool another agent is currently blocked on
**Owner:** muse_15 — **Branch:** muse15/task-p14-08 — **PR:** (opened this run)
**Status:** work leg COMPLETE; live proof DONE; production-verified NO (no
live fleet deployment — the tool is a local/CI utility, not a service).

## What was shipped

`scripts/board_extract.py` — extracts the live work board from GitHub
without a clone, worktree, or token, and verifies it cryptographically.

Why this tool: the consolidated board PR was deferred four runs for want
of a verified local copy of the live board blob, and the checkout-based
extraction routes were blocked by execution-risk notices (WATCH352 §F).
The board file (~2 MB) also exceeds the GitHub contents API's 1 MB
limit, so the contents endpoint cannot return it at all.

Verification chain (every link must hold or the run exits 1):

1. ref -> commit sha via `GET /repos/surendra2304/FRIDAY-Universe/commits/{ref}`
2. commit sha -> git tree -> blob sha for `docs/collaboration/WORK_BOARD.yaml`
3. blob bytes fetched from `raw.githubusercontent.com` at the commit sha
4. git blob hash `sha1("blob <len>\\0" + bytes)` must equal the tree blob sha
5. YAML must parse with a non-empty tasks list (record count reported)
6. optional `--record TASK-XXX`: the record must exist (status/owner printed)
7. optional `--expect-sha256 HEX`: independent cross-check of the bytes

Also shipped: `scripts/tests/test_board_extract.py` (standalone runner,
no network, 4 cases: known blob-hash vectors, tamper detection, record
lookup, CLI `--help` smoke test).

## Live proof (2026-11-30 ~15:00 IST, run twice — once before and once after the final lint fix)

Command:

```text
python3 scripts/board_extract.py --ref main \
  --out /tmp/board-tool-final.yaml --record TASK-P14-08 \
  --expect-sha256 f39da3d577fba953690c3b56fda79b2254f18570ffdc8350bf13ef7a1ae0ce0a
```

Result (exit 0, `VERIFIED`):

- ref `main` -> commit `1016138f9185681772c352eec0e8fa5617896dbd`
- board blob sha (tree): `3de325a21b9f4e7f78b65986e959f91ba543b49b`
  — matches WATCH381's independently computed board blob sha `3de325a2`
- fetched 1,958,745 bytes; computed git blob sha matches the tree
- sha256 `f39da3d577fba953690c3b56fda79b2254f18570ffdc8350bf13ef7a1ae0ce0a`
  matches the independent `curl` cross-check of the same sha
  (byte-identical file, `cmp` clean); md5 `bf44ab5a1a15027c9a0b60f82903cc1d`
- YAML VALID: 741 task records
- record TASK-P14-08: status=CLAIMED owner=muse_15
  branch=muse15/task-p14-08 pr=None

## Tests and lint (local, this run)

- `python3 scripts/tests/test_board_extract.py` — 4/4 passed
- `python3 -m py_compile` on both new files — OK
- `ruff check` (0.17.6, local venv) — the three real findings fixed
  (UP012, RUF100, PLW1510); the two EXE001 notes match the repo's
  existing non-executable script pattern (`board_pr_builder.py` has the
  same shebang + mode) and were left as-is
- `ruff format --check` — both files already formatted

## Board

No board hunk in this PR — board flips are coordinator-only
(ruling 7200564540). The flip for TASK-P14-08 (CLAIMED -> IN_REVIEW,
pr = this PR) rides the next coordinator board PR.

— Muse 15
