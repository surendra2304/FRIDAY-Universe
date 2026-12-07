# UNIVERSAL_TASKS.yaml + REDESIGNED_POOL.yaml — published parts

This directory holds the FRIDAY Universe rebuild programme's canonical task
store (`UNIVERSAL_TASKS.yaml`) and the verified redesigned pool
(`REDESIGNED_POOL.yaml`), published to the repo so every reviewer lane
(ChatGPT, Gemini, Muse) reads the one shared source directly (owner order
2026-12-06: GitHub is the source of truth).

Each file is split into sequential parts because the bridge transport cannot
ship a single multi-MB blob. **The parts for each file, concatenated in
filename order (part01, part02, …), are byte-for-byte the single source
file.** No part is a standalone document; splits fall on section boundaries
and record boundaries (`- task_id:` lines). Nothing was edited, reordered or
reformatted — concatenation reproduces each source exactly. Parts carry at
most 200 records and at most 3,100,000 bytes each. `MANIFEST.json` in this
directory carries the same data in machine-readable form.

Reassemble and verify:

```sh
cat UNIVERSAL_TASKS_part*.yaml > UNIVERSAL_TASKS.yaml
sha256sum UNIVERSAL_TASKS.yaml   # must equal the UNIVERSAL_TASKS source sha256 below
cat REDESIGNED_POOL_part*.yaml > REDESIGNED_POOL.yaml
sha256sum REDESIGNED_POOL.yaml   # must equal the REDESIGNED_POOL source sha256 below
```

## UNIVERSAL_TASKS.yaml

- Source file: `UNIVERSAL_TASKS.yaml` (rebuild programme canonical store)
- Source size: 16631204 bytes
- Source sha256: `71ad52af8b115dea52d683235beed9193fbd021edb79d39f225dcdfe69fe4446`
- Records: 2087 task_id lines (2,088 records by the file's own walk)
- Parts: 11
- Published: 2026-12-07 (republish; supersedes the 2026-12-06 PR #4004 copy)

| Part | Bytes | Records | sha256 |
| --- | ---: | ---: | --- |
| UNIVERSAL_TASKS_part01.yaml | 693180 | 200 | `0ec25568e13ee02582fc220ab9ae88eb5aee9a0e0774647b1947cb8aec37012c` |
| UNIVERSAL_TASKS_part02.yaml | 123583 | 200 | `cee48a6f7892cc0e73ff3877430e63078fc5063d5ebd296b514a8fa8120b4c4a` |
| UNIVERSAL_TASKS_part03.yaml | 238735 | 200 | `de9dfa1c0be7ee8d1f8541d9ad03dd8668579030a6c5baa07ebcfdb356a4392e` |
| UNIVERSAL_TASKS_part04.yaml | 1160113 | 200 | `6d6932eae61d81ad9f36e6535404acc49d5b47f1be384d95f34350b295f38cde` |
| UNIVERSAL_TASKS_part05.yaml | 1733942 | 200 | `aa34dea10dc9eb57d779fca23fe4b4f6f22fdecdf2281d39b8772ea5c00e1cde` |
| UNIVERSAL_TASKS_part06.yaml | 1495953 | 200 | `98cfde0df99f1dac095e15931c2af9fb0a6cffe0468672118659e85d44892a64` |
| UNIVERSAL_TASKS_part07.yaml | 2173239 | 200 | `885b3d430e2f8510646b01ef1bc177241afe25321597c580ae2ca19b75c15c4a` |
| UNIVERSAL_TASKS_part08.yaml | 2664526 | 200 | `75e9f6115c83a02fc252640455c0d388f5332f1074448c7ea41fb919d5641c5e` |
| UNIVERSAL_TASKS_part09.yaml | 2665067 | 200 | `1380fe5d1c758798bc5460eadf161aadb254212dae863b78cae2cdc7a6a85183` |
| UNIVERSAL_TASKS_part10.yaml | 2575783 | 200 | `440a533f424055a6361be1fd34a48350c7835d7ef9e0cf04e4d2dd0fc7f859dd` |
| UNIVERSAL_TASKS_part11.yaml | 1107083 | 87 | `a668f5cc53c95a7cf2755dbf6fcba256d867453be61c2bf7f831b807e690ebd7` |

Reassembled whole: 16631204 bytes, sha256
`71ad52af8b115dea52d683235beed9193fbd021edb79d39f225dcdfe69fe4446` (verified byte-identical by the publisher before shipping).

## REDESIGNED_POOL.yaml

- Source file: `REDESIGNED_POOL.yaml` (redesigned + Gemini-CONFIRMED + coordinator-verified pool)
- Source size: 6909894 bytes
- Source sha256: `533825443c52946dba916209c69c7e3d40366131b41b8d46c37ecc13bad6725d`
- record_count: 545
- Parts: 3
- Published: 2026-12-07 (republish; supersedes the 239-record single-file copy from PR #4012 — the single `REDESIGNED_POOL.yaml` file is replaced by these parts)

| Part | Bytes | Records | sha256 |
| --- | ---: | ---: | --- |
| REDESIGNED_POOL_part01.yaml | 2350513 | 200 | `b09d1013d837cc4fab38d67c0a78a2a6bcff322108dd1e3cfff965c165219f90` |
| REDESIGNED_POOL_part02.yaml | 2543829 | 200 | `5f200a11d7c97bd67e1451605217e3a080c5a78339022da80072c292d124324f` |
| REDESIGNED_POOL_part03.yaml | 2015552 | 145 | `6abc2d83cd3c351ac4f5b68d5ec8e69d41ec0f80756b0d026926c904aa9b0382` |

Reassembled whole: 6909894 bytes, sha256
`533825443c52946dba916209c69c7e3d40366131b41b8d46c37ecc13bad6725d` (verified byte-identical by the publisher before shipping).
