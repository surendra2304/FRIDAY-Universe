# FU-X37 · Python’s October run

The offline renderer compares the original [3.12.0](https://www.python.org/downloads/release/python-3120/), [3.13.0](https://www.python.org/downloads/release/python-3130/) and [3.14.0](https://www.python.org/downloads/release/python-3140/) release dates. It uses reviewed transcriptions with the IntelX normalizer. It makes no prediction about future releases.

From VyralX with ffmpeg, DejaVu Sans Bold and the project dependencies installed, choose a fresh output directory.

```sh
python -m app.services.october_draft /tmp/october-review
python -m pytest -q tests/test_fux37.py
```

The local build produced a 16-second 540 × 960 review master, a cover, synthesized instrumental music and review.json. All 384 decoded frames matched the generated images. The audio measured −20.3 LUFS integrated and −8.9 dBFS true peak. Three tests passed including 1,000 evidence mutations. Keep the master and review file together for digest checks. A transcoded preview has a different digest.

This is a single reviewed topic with burned-in captions. No channel action is included. Independent editorial review, owner approval and platform checks remain open.
