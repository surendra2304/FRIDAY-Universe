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
- Source size: 16816873 bytes
- Source sha256: `5ff1dfea7d9c3fc54d083b9583d6d508970c2a57c818ac2694a610525b03f470`
- Records: 2087 task_id lines (2,088 records by the file's own walk)
- Parts: 11
- Published: 2026-12-07 (republish run 2; supersedes the PR #4108 copy)

| Part | Bytes | Records | sha256 |
| --- | ---: | ---: | --- |
| UNIVERSAL_TASKS_part01.yaml | 693180 | 200 | `0ec25568e13ee02582fc220ab9ae88eb5aee9a0e0774647b1947cb8aec37012c` |
| UNIVERSAL_TASKS_part02.yaml | 123583 | 200 | `cee48a6f7892cc0e73ff3877430e63078fc5063d5ebd296b514a8fa8120b4c4a` |
| UNIVERSAL_TASKS_part03.yaml | 238735 | 200 | `de9dfa1c0be7ee8d1f8541d9ad03dd8668579030a6c5baa07ebcfdb356a4392e` |
| UNIVERSAL_TASKS_part04.yaml | 1182525 | 200 | `15dc70fd2fa72eaaa58ff47521cd5f5ca5640fbd307193c29619312e36002acd` |
| UNIVERSAL_TASKS_part05.yaml | 1841816 | 200 | `c818b8d019d2c01e57526015629556af0e3243511ff0737b2c19d2c89ee0424f` |
| UNIVERSAL_TASKS_part06.yaml | 1495953 | 200 | `98cfde0df99f1dac095e15931c2af9fb0a6cffe0468672118659e85d44892a64` |
| UNIVERSAL_TASKS_part07.yaml | 2174104 | 200 | `3077d4ebf1a4b544b787850e2ffe2e386eb1a4fd6794e5b3594952bba294b1f1` |
| UNIVERSAL_TASKS_part08.yaml | 2679409 | 200 | `6e5b216e3ad0c3427e82a58abc2bf17c2bf3b0c3ac47018227a958bedd911889` |
| UNIVERSAL_TASKS_part09.yaml | 2695706 | 200 | `dd65b737635a7fc6aaa08ea14d2c708051612637c9f43150db131112a9189078` |
| UNIVERSAL_TASKS_part10.yaml | 2575626 | 200 | `0c694535aab4254e6aaeba4264c3ff61ba724325c92f5eee506afc9220d104fc` |
| UNIVERSAL_TASKS_part11.yaml | 1116236 | 87 | `a9193dd082d8111cc7bda5dc8c6c910e254f9b3834047a72aa618d978efb1a09` |

Reassembled whole: 16816873 bytes, sha256
`5ff1dfea7d9c3fc54d083b9583d6d508970c2a57c818ac2694a610525b03f470` (verified byte-identical by the publisher before shipping).

## REDESIGNED_POOL.yaml

- Source file: `REDESIGNED_POOL.yaml` (redesigned + Gemini-CONFIRMED + coordinator-verified pool)
- Source size: 9356820 bytes
- Source sha256: `a4a2cffe979ae2cb8c4277b6d2e0d8ab88145391a75166c6985e276f001527b2`
- record_count: 736
- Parts: 4
- Published: 2026-12-07 (republish run 2; supersedes the PR #4108 545-record copy)

| Part | Bytes | Records | sha256 |
| --- | ---: | ---: | --- |
| REDESIGNED_POOL_part01.yaml | 2350513 | 200 | `4f22fdec7221d257c65c77839de9b9f9e7b3d1b564a11403367ce4cdee653468` |
| REDESIGNED_POOL_part02.yaml | 2543829 | 200 | `5f200a11d7c97bd67e1451605217e3a080c5a78339022da80072c292d124324f` |
| REDESIGNED_POOL_part03.yaml | 2744736 | 200 | `7d7b21ea4de4be2254198c027fb119aa35da478327670d33cf70efdc456b7885` |
| REDESIGNED_POOL_part04.yaml | 1717742 | 136 | `e9625b2e6a0475177ed66395577345501c1ddfa2d83f9a254cfa8e87d330dd00` |

Reassembled whole: 9356820 bytes, sha256
`a4a2cffe979ae2cb8c4277b6d2e0d8ab88145391a75166c6985e276f001527b2` (verified byte-identical by the publisher before shipping).
