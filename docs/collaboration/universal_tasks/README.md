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
- Source size: 18266006 bytes
- Source sha256: `695efec5853f5bdccdcee1ab9b7311a19bc94ab0c092aff6e7ec777ef50011ce`
- Records: 2087 task_id lines (2,088 records by the file's own walk)
- Parts: 11
- Published: 2026-12-07 (full-sync run 5; supersedes the run 4 / PR #4199 copy — coordinator pass 110 landed while run 4 was shipping)

| Part | Bytes | Records | sha256 |
| --- | ---: | ---: | --- |
| UNIVERSAL_TASKS_part01.yaml | 693180 | 200 | `0ec25568e13ee02582fc220ab9ae88eb5aee9a0e0774647b1947cb8aec37012c` |
| UNIVERSAL_TASKS_part02.yaml | 123583 | 200 | `cee48a6f7892cc0e73ff3877430e63078fc5063d5ebd296b514a8fa8120b4c4a` |
| UNIVERSAL_TASKS_part03.yaml | 238735 | 200 | `de9dfa1c0be7ee8d1f8541d9ad03dd8668579030a6c5baa07ebcfdb356a4392e` |
| UNIVERSAL_TASKS_part04.yaml | 1182525 | 200 | `15dc70fd2fa72eaaa58ff47521cd5f5ca5640fbd307193c29619312e36002acd` |
| UNIVERSAL_TASKS_part05.yaml | 2321257 | 200 | `010fd96840ba0f64571941edc1d396109a7e47ba61ffd8e6f0073dd009e79b20` |
| UNIVERSAL_TASKS_part06.yaml | 2402147 | 200 | `caa4587d59b3427231f63e1f9b83f1d4e664c36e51cb50a991b3884c4921f716` |
| UNIVERSAL_TASKS_part07.yaml | 2236731 | 200 | `40683da4c52a42d56d8d8de979bc16a1cacf7bd1ff86add6c73f2d859bb57963` |
| UNIVERSAL_TASKS_part08.yaml | 2679409 | 200 | `6e5b216e3ad0c3427e82a58abc2bf17c2bf3b0c3ac47018227a958bedd911889` |
| UNIVERSAL_TASKS_part09.yaml | 2695706 | 200 | `dd65b737635a7fc6aaa08ea14d2c708051612637c9f43150db131112a9189078` |
| UNIVERSAL_TASKS_part10.yaml | 2575626 | 200 | `0c694535aab4254e6aaeba4264c3ff61ba724325c92f5eee506afc9220d104fc` |
| UNIVERSAL_TASKS_part11.yaml | 1117107 | 87 | `04efd26cc2225789d2534f04287b177fd9714273502f123441b84b3fa458a951` |

Reassembled whole: 18266006 bytes, sha256
`695efec5853f5bdccdcee1ab9b7311a19bc94ab0c092aff6e7ec777ef50011ce` (verified byte-identical by the publisher before shipping).

## REDESIGNED_POOL.yaml

- Source file: `REDESIGNED_POOL.yaml` (redesigned + Gemini-CONFIRMED + coordinator-verified pool)
- Source size: 11354304 bytes
- Source sha256: `b148f6949272e33e8c37753c052a4736acb8759479af6eec8b57faffa14e911b`
- record_count: 946
- Parts: 5
- Published: 2026-12-07 (full-sync run 5; pool moved 935 → 946 since run 4 (pass 110) — parts 01 and 05 change, parts 02–04 are byte-identical)

| Part | Bytes | Records | sha256 |
| --- | ---: | ---: | --- |
| REDESIGNED_POOL_part01.yaml | 2347529 | 200 | `ebddd89184858ebe777fbade5bbc8dc9ab67704c8931e6eeae9d3065e74c9f19` |
| REDESIGNED_POOL_part02.yaml | 2456660 | 200 | `e5be8f049526b9c51c25c35f5419afd2e06095ecf69d14df0dc53efe9efac132` |
| REDESIGNED_POOL_part03.yaml | 2579711 | 200 | `1a79e91ca39f66fe96c75cec9602155954b4a6ec5af5a8771a5f27b9bc3590ae` |
| REDESIGNED_POOL_part04.yaml | 2328128 | 200 | `a924c776fafcf9531181b987894d7ec4db7a0ab891a452cc39876af234386777` |
| REDESIGNED_POOL_part05.yaml | 1642276 | 146 | `f86617209ac148515d80c1e16ff52510b5e85db7e7ee73e3e766d1fa9e6ece5a` |

Reassembled whole: 11354304 bytes, sha256
`b148f6949272e33e8c37753c052a4736acb8759479af6eec8b57faffa14e911b` (verified byte-identical by the publisher before shipping).
