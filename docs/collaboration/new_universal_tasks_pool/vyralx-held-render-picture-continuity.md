# VyralX held-render picture continuity

Partial execution evidence for UTP-010 and UTP-021. [Review-branch implementation](https://github.com/surendra2304/FRIDAY-Universe/commit/bead4a5067f841ac1cfea16853b1384fa810e03f), based on `7581ee0bb96d43149c3ad487d307dfffcc2c477b`. No changes to main, deployment, or publishing.

- Called the real `run_held_render_qa` entry point on three-second owned fixture videos. The actual FFmpeg black-frame scanner reported a black interval at 1.00–2.00 seconds. Before the patch a fixture containing that unplanned interval passed when the unrelated gates were stubbed to pass. After it, the held-render review rejected the interval and returned matching timestamps. A clean three-color control passed.
- The identical black interval passed only with a fully covering, in-bounds explicit timeline. Partial coverage and an out-of-bounds allowance failed. A missing file returned `picture_scan_unavailable` and failed rather than passing without evidence.
- Three actual FFmpeg fixture tests passed; 25 existing cases also passed via a direct Python harness (pytest was unavailable). The continuity check uses the existing half-second detection threshold. The audio, caption, BGM and watermark gates were stubbed in the three new tests; no production media, model, upload, or publish sink was used.

Still open: run the normal staged subtitle-first render through all real gates together, and prove the intended artifact is the one handed to review after a failed retry. The task catalog and proposed states are unchanged.
