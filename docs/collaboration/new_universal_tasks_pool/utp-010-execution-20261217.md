# UTP-010 offline review — 2026-12-17

Tested revision `bc394ddbf6625b47cd7238cf8376059fe6a5a6c7` on the PR #4386 history.

From VyralX run `python3 -m unittest discover -s tests -p test_utp010_review.py` with FFmpeg and FFprobe. Three tests passed twice, including on the detached revision.

A single-worker queue rendered a two-second synthetic portrait clip with an original 440 Hz AAC track. All 20 frames decoded. Caption pixels appeared only on frames 5–14 at 10 fps. The renderer copied the audio stream without narration or mixing. Decoded PCM hashes matched and the review JSON retained both hashes, timing, rights reference and file digest.

The mock sink received the verified bytes once. Substituting the source file, clearing the rights reference or extending the cue past the clip failed the corresponding checks. The caller supplies a trusted receipt and rights reference. This separate local workflow does not verify licensing, the deployed queue, owner acceptance or production delivery. No publishing occurred.
