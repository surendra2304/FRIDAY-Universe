#!/usr/bin/env python3
"""TASK-P22-598 machine watch: sample at cue/gap MIDPOINTS (VYR-114 method).

For each cue in /tmp/p22598_cues.json, -ss extract the held render at the
cue midpoint and require cyan pixels in the subtitle strip (y 1026-1096);
for each gap between cues, extract at the gap midpoint and require none.
Writes /tmp/p22598_watch.json with per-sample counts and the verdict.
This is a machine watch, not human viewing.
"""
import json
import subprocess

import cv2
import numpy as np

RENDER = "/opt/friday_universe/VyralX/media/edited_videos/p22598_kojFY5r5LYg_karaoke.mp4"
cues = json.load(open("/tmp/p22598_cues.json"))["cues"]
DURATION = 48.970884


def cyan_at(t: float) -> int:
    subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(t), "-i",
         RENDER, "-frames:v", "1", "/tmp/p22598_probe.png", "-y"],
        check=True,
    )
    img = cv2.imread("/tmp/p22598_probe.png")
    strip = img[1026:1096, :, :]
    b, g, r = (strip[:, :, i].astype(int) for i in (0, 1, 2))
    return int(np.sum((r < 80) & (g > 200) & (b > 200)))


samples = []
bad = 0
for c in cues:
    mid = (c["start"] + c["end"]) / 2
    n = cyan_at(mid)
    ok = n >= 50
    if not ok:
        bad += 1
    samples.append({"kind": "cue", "start": c["start"], "end": c["end"],
                    "mid": round(mid, 3), "cyan": n, "ok": ok, "text": c["text"]})
    print("cue %6.2f-%6.2f mid=%5.2f cyan=%5d %s  %s"
          % (c["start"], c["end"], mid, n, "ok" if ok else "BAD", c["text"]))
gaps = []
prev_end = 0.0
for c in cues:
    if c["start"] > prev_end + 0.05:
        gaps.append((prev_end, c["start"]))
    prev_end = max(prev_end, c["end"])
if DURATION > prev_end + 0.05:
    gaps.append((prev_end, DURATION))
for a, b in gaps:
    mid = (a + b) / 2
    n = cyan_at(mid)
    ok = n < 50
    if not ok:
        bad += 1
    samples.append({"kind": "gap", "start": round(a, 3), "end": round(b, 3),
                    "mid": round(mid, 3), "cyan": n, "ok": ok})
    print("gap %6.2f-%6.2f mid=%5.2f cyan=%5d %s"
          % (a, b, mid, n, "ok" if ok else "BAD"))
print("total BAD:", bad)
json.dump({"render": RENDER, "duration": DURATION, "bad": bad,
           "samples": samples}, open("/tmp/p22598_watch.json", "w"), indent=1)
print("wrote /tmp/p22598_watch.json")
