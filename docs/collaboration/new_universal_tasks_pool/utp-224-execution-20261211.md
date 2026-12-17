# UTP-224 execution — 2026-12-11

Implemented and checked on review branch `codex/utp-224-job-board-truth`. Product revision tested: `f5635e21311cb54e642f45579458bd0ecf45777c`.

## Change

- Job-posting IDs are now stable across scans and URL tracking parameters are ignored for identity.
- Duplicate postings are removed within an HTML page and across pages in one scan, while retaining the first source attribution.
- The local HTML extraction path reports `parse_failed` for malformed JSON-LD, an unterminated JSON-LD script, blank responses, and non-HTML error bodies. A valid page with no postings remains `no_postings_found`.
- Greenhouse API behavior remains separate and unchanged. No application, contact, or real profile path was used.

## Verification

Command from `FRIDAY/`:

```text
PYTHONPATH=src /opt/friday_universe/venv/bin/python -m pytest -q -o addopts='' tests/test_ig_frd_003_job_hunt.py
```

Result: **20 passed**. The added fixtures cover equivalent page versions, tracking-query duplicates, stable IDs, malformed markup versus a valid empty page, and a duplicate role repeated across two page sources. `git diff --check` and `py_compile` passed.

All inputs were generated local HTML; scan state used a temporary directory. No network fetch, job profile, account, or external action was used. This is an offline implementation result, not production verification.
