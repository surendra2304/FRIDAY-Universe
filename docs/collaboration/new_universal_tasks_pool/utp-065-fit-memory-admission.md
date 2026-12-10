# UTP-065: Futuris fit memory admission and honest fallback receipt

[Review-branch implementation and local fixture](https://github.com/surendra2304/FRIDAY-Universe/commit/bdeaa3df47f132b4807c2331f2d6f33e2f153487). This is a modeled fit-memory limit, not a measurement of RSS, a forecast-quality result, or a pricing estimate.

- Before the change, a 0.60 MB cap still shortlisted an estimated 0.70 MB baseline if no candidate fit. A full-data baseline estimated at 0.74 MB was also admitted under a 0.70 MB cap. The real selection and final-fit code now defer if neither the requested model nor an eligible baseline fits. The legacy engine and pipeline share the same final-fit admission helper; a scheduler refresh can continue to other targets after a typed deferral.
- With a synthetic 1.00 MB cap the 1.70 MB candidate was never constructed. Only the 0.70 MB baseline was fitted, and the shortlist estimate was stable across repeated evaluations. In the full-data fixture, an estimated 1.94 MB winner was not fitted; the eligible 0.74 MB baseline was. The receipt separately names the rejected estimate and the estimate of the model actually fitted. Under a 0.70 MB cap neither full-data candidate ran. Invalid and nonfinite inputs were rejected.
- Four counted-adapter tests passed with local substitutes for unavailable logging, metrics and model registry dependencies. The exact refresh method was also exercised in isolation with two fixture targets: the over-cap target was deferred and the eligible one was committed to the fixture store. The changed modules compiled.

The full running scheduler, real model libraries, actual process memory, and persistent no-double-charge behavior were not verified. Nothing was deployed or sent to providers.
