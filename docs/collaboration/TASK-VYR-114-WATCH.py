#!/usr/bin/env python3
"""VYR-114 machine watch v3: sample at cue/gap MIDPOINTS (the fps=1
extraction samples ~0.2-0.4 s late, so integer-second sampling straddles
cue boundaries). For each of the 31 cues, -ss extract the render at the
cue midpoint and require cyan pixels in the subtitle strip (y 1026-1096);
for each gap between cues, extract at the gap midpoint and require none.
"""
import json
import subprocess

import cv2
import numpy as np

cues = json.load(open("/tmp/vyr114_cues.json"))["cues"]
DURATION = 39.427483


def cyan_at(t: float) -> int:
    subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(t), "-i",
         "/tmp/vyr114_render.mp4", "-frames:v", "1", "/tmp/probe.png", "-y"],
        check=True,
    )
    img = cv2.imread("/tmp/probe.png")
    strip = img[1026:1096, :, :]
    b, g, r = (strip[:, :, i].astype(int) for i in (0, 1, 2))
    return int(np.sum((r < 80) & (g > 200) & (b > 200)))


bad = 0
for c in cues:
    mid = (c["start"] + c["end"]) / 2
    n = cyan_at(mid)
    ok = n >= 50
    if not ok:
        bad += 1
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
    print("gap %6.2f-%6.2f mid=%5.2f cyan=%5d %s"
          % (a, b, mid, n, "ok" if ok else "BAD"))
print("total BAD:", bad)
