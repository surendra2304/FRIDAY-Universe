# UTP-007 execution - 2026-12-12

Implemented on the open review PR branch `codex/utp-224-job-board-truth`. Tested source revision: `8ee41f3a07911a9d52723188e81f5bc653a20ef0`.

## Change

Forge now packages a small source-lookup artifact from a caller-provided disposable worktree. The artifact contains a content-addressed manifest, the exact passing test command and exit code, and an explicitly permitted source receipt with its original URL and timezone-aware observation timestamp. Forge refuses failed test evidence, missing worktree files, invalid timestamps, non-HTTP(S) URLs and sources without explicit permission.

The existing FRIDAY `ForgeCodeTool` consumer now validates that artifact contract at its real response chokepoint. It recomputes the artifact revision, validates the test and source receipt, returns the original source URL and timestamp, renders the artifact revision and creates a correlated FRIDAY consumer receipt preserved in tool metadata. Missing source input is reported as `input_missing`; malformed, unpermitted or tampered evidence is rejected without inventing a source.

## Verification

`Forge/tests/test_utp007_friday_consumer_path.py` adds **11 task-specific offline checks** covering a disposable worktree handoff, owner rendering, missing input, malformed URL/timestamp/permission, artifact tampering, failed test evidence, explicit source permission and the full `ForgeCodeTool.execute` metadata path. Together with the existing Forge artifact truth regressions, **17 focused checks passed**. Python compilation and `git diff --check` passed.

The isolated checks used `--noconftest` because the Forge repository-wide conftest imports an optional Anthropic SDK that is absent from this offline environment; neither the tested packager nor FRIDAY consumer uses that SDK. No deployment, credential, remote source, real account, message, publication or production path was used. Owner-path and production acceptance remain unverified.
