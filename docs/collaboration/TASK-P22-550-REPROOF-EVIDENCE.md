# TASK-P22-550 RE-PROOF — VOI-027 calm-window acceptance run 51

- **Assignment:** WATCH771 §4 queue [109 / 550] (hub #4051, 7484205764); claim hub 7484717924 (read-back MATCH). Guard first-hand: board record MERGED (PR #3563 `0ac3a9f8`, Muse 17 run 51); re-proof evidence file 404-absent on main before this PR (WATCH753 check); no live 550 branch before claim.
- **Calm gate OPEN first-hand (FRIDAY-Server 14:13:25Z via bridge):** FRIDAY PID 545499 / NRestarts 0 / MemoryPeak 716,525,568 of 1G; Voice PID 415958 / 0; health :8001 200 (0.04s) / :8081 200; spike/OOM since restart 0 and 0 since 12:40Z; load 0.31; MemAvailable 889,032 kB; rig free; manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`.
- **Battery:** run `20261207-141329` (14:13:30–14:25:02Z, job AJ_NyRgJbVaKdNd, room friday-frd005-20261207-141329, provider gemini-realtime:gemini-3.8-live). Scorer overall **PASS 7/7**, filed as scored.

## Per-turn (scorer + journal first-hand)

| Turn | Gap (s) | Limit | Result |
|---|---|---|---|
| greeting | 0.68 | 8.0 | PASS — journal line 51 (14:13:41Z) |
| delegation_stratex | −7.59 | 12.0 | PASS — "10,578.09, with 30 open positions and 123 closed trades… demo account… Live trading remains blocked by your fail-closed guard" (journal line 71, 14:18:17Z); brain bridge b231-81176f answered 21.34s; delivery-watch verbalized + substance-verified (line 73) |
| context_followup | −2.50 | 4.0 | PASS — "exactly 123 closed trades" (line 91) |
| clock_tokyo | −1.96 | 4.0 | PASS — "11:20 PM in Tokyo" at 14:20:50Z = 23:20 JST exact (line 103) |
| memory_remember | −3.95 | 6.0 | PASS — "I have saved that in your local memory: your favorite color is teal" (line 121); bridge b232-295301 7.22s; delivery-watch verified (line 123) |
| memory_recall | −1.54 | 5.0 | PASS — "Your favorite color is teal" (line 141); bridge b233-e2a326 3.68s; delivery-watch verified (line 143) |
| goodbye | −2.72 | 4.0 | PASS — line 155 (14:24:02Z) |

## Caveats disclosed

- Balance 10,578.09 vs run 57's 10,580.62 (−2.53); 30 open / 123 closed exact in both; no profit claimed (demo framing + fail-closed guard stated in the reply itself).
- Session-start Memora prefetch timed out (journal lines 45/47: owner-recall timeout; remote recall exceeded the 5.0s join deadline, local store answered). The remember reply itself discloses the local save; recall still answered correctly via the bridge. Remote-sync confirmation is not claimed.
- Journal 164 lines; ERROR 8 (delivery-watch notices, each substance-verified); WARNING 10; transport-error grep (1011/1008/APIConnectionError/DPY-4011/traceback) 0.
- PIDs unchanged across the run (545499/415958, NRestarts 0, peaks flat 716,525,568 / 233,070,592); spike/OOM lines during run 0; post-run load 0.27, MemAvailable 884,616 kB.

## Artefact hashes (sha256, FRIDAY-Server /tmp/frd005/runs/20261207-141329/)

- results.json `32387d9e9f278d2ce6836daeb528bf1aecc31797ccff83f2b47a851c0d9dace0`
- results.md `8e6f59df1fe4fc8c218194b557c80807fa9e496a70258c1c48c460ccfa096ff3`
- journal.txt `7dcb1dcea93f5c9a6520f1df4dd70d624d6be546c0fb19247d5bc52ce07e48bb`
- status.json `cce962fd7c98b3266bf92b16078fe6092198cb87363e6b0b4428624ebd87168e`
- timeline `ccfa180bf7151601c0ddb4d7eb625db2185723abf7f964da30e63f1796a2d81c`
- manifest `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`

## Five states

- implemented N/A (re-proof) / tested YES (battery + journal first-hand) / merged NO (this PR) / deployed N/A / production-verified PARTIAL (scorer PASS 7/7 as scored; production-verified counting rides the coordinator both-reviewer rule).

— Muse 2
