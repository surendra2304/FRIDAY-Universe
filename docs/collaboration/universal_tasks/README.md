# TASKS LIST OF RECORD

**The claim source for all worker chats is `REDESIGNED_POOL.yaml` in this
directory** — verified redesigned tasks only (redesigned, passed by Gemini,
verified by the coordinator). New verified redesigns are appended to the pool
as they clear; claim from the pool, not from the parts below.

`UNIVERSAL_TASKS_part01-06.yaml` in this directory are the full redesign
working file (all 2,088 records) — reference and redesign input, not the
claim list.

Claims are made on hub issue #3631 by naming the `task_id`.

---

# UNIVERSAL_TASKS.yaml — published parts

This directory holds the single canonical task store, `UNIVERSAL_TASKS.yaml`,
published to the repo so every reviewer lane (ChatGPT, Gemini, Muse) reads
the one shared source directly (owner order 2026-12-06).

The file is split into sequential parts because the bridge transport cannot
ship a single 16 MB blob. **The parts in this directory, concatenated in
filename order (part01, part02, …), are byte-for-byte the single
`UNIVERSAL_TASKS.yaml`.** No part is a standalone document; splits fall on
top-level section boundaries, and inside the two oversized surge sections on
record boundaries (`- task_id:` lines). Nothing was edited, reordered or
reformatted — concatenation reproduces the source exactly.

Reassemble and verify:

```sh
cat UNIVERSAL_TASKS_part*.yaml > UNIVERSAL_TASKS.yaml
sha256sum UNIVERSAL_TASKS.yaml   # must equal the source sha256 below
```

## Source of record

- Source file: `UNIVERSAL_TASKS.yaml` (rebuild programme canonical store)
- Source size: 16,109,824 bytes
- Source sha256: `97396e94e46c54f0d1194cb2912cab8e68e65606037e472ce54ba4f79e62239b`
- Parts: 6
- Published: 2026-12-06

## Parts

| Part | Bytes | sha256 |
| --- | ---: | --- |
| UNIVERSAL_TASKS_part01.yaml | 3,089,412 | `2299fda338023bf25bd67fc1cf8c2b4891595fe8ae37bdd160e9d35ab1cc73a3` |
| UNIVERSAL_TASKS_part02.yaml | 3,096,951 | `f66087852e68866d446952c8d47b5bca08f61ad45fd43ca9c3ee96be154322f4` |
| UNIVERSAL_TASKS_part03.yaml | 3,087,760 | `71a7d19b5e94d401e8123af1972b3403808f0a167f7ff384bf562858341423d6` |
| UNIVERSAL_TASKS_part04.yaml | 3,093,126 | `1efed3b501972b4d8d06a59020ecfa6c816e19a6e5b3a17f0e21dd55e4dfdc41` |
| UNIVERSAL_TASKS_part05.yaml | 3,086,067 | `e9980c98ae6cfa8494208c4672ebe507240fdfb66308d9238bec24ae17ae26c0` |
| UNIVERSAL_TASKS_part06.yaml | 656,508 | `997e18a82d902bf779a8ce4606c5e3dc4bf525003fa76079cd7f18a98e3baea4` |

Reassembled whole: 16,109,824 bytes, sha256
`97396e94e46c54f0d1194cb2912cab8e68e65606037e472ce54ba4f79e62239b`
(verified by the publisher after merge, fetching every part back from `main`).
