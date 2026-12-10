# Offline execution: FRIDAY wake-word choice and VyralX media measurements

## FRIDAY UTP-202 (component passed)

[Review-branch fix](https://github.com/surendra2304/FRIDAY-Universe/commit/4a1045c1cba0f52ff7491d00ff2540a7ab8d8a95)

Two cases failed originally: an explicit disarm was lost with read-only storage, and a denied storage accessor threw. The owner-chosen initial default is unchanged; an explicit in-page decision now takes effect before subscribers read it, even if it cannot persist to a new page. Three new component cases and the existing wake-word test file pass together. Run from FRIDAY/ui/lib with `node --experimental-strip-types --test wakeWord-session.test.ts wakeWord.test.ts`.

This is not evidence of browser recognizer behavior, permission UI, or a real microphone test. The staged browser check remains open.

## VyralX UTP-211 (local gate regressions passed)

[Review-branch fix](https://github.com/surendra2304/FRIDAY-Universe/commit/a4b90e08f1f8a8521679b58f6207ffd97630c876)

Invalid audio/caption measurements were not reliably reported as blocking results. The actual local gate now treats them as invalid or unavailable and continues to accept a known valid owned fixture. Four local regression cases with multiple variants passed; no uploader or publication ran. Run from VyralX with `python -m unittest discover -s tests -p test_compliance_gate_measurement_integrity.py`.

No live tests, product deployment, or old-pool edits took place.
