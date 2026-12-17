"""Offline Python release calendar short. Run with python -m app.services.october_draft OUTPUT."""

import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .intelx import normalize_intelx_reports
from .media_quality import analyze_media_signals

FPS = 24
SIZE = (540, 960)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
COLORS = ("#86f1cd", "#ffc366", "#ff9185", "#86f1cd")
RELEASES = (("3.12.0", "2023-10-02"), ("3.13.0", "2024-10-07"), ("3.14.0", "2025-10-07"))


def evidence():
    # Reviewed transcriptions of the Release date field, not page publication dates.
    return [
        dict(
            report_id=v,
            title=f"Python {v}",
            date=d,
            url=f"https://www.python.org/downloads/release/python-{v.replace('.', '')}/",
            summary=f"Release date: Oct. {int(d[-2:])}, {d[:4]}",
        )
        for v, d in RELEASES
    ]


def storyboard(payload):
    reports = normalize_intelx_reports(payload, "Python")
    if reports != normalize_intelx_reports(evidence(), "Python"):
        raise ValueError("Expected reviewed Python release evidence")
    shots = []
    for i, r in enumerate(reports):
        d = r["published_at"]
        shots.append(
            dict(
                start=i * 4,
                visual=f"Calendar orbit lands on {d}",
                day=int(d[-2:]),
                lines=[r["title"] + " arrived", f"on October {int(d[-2:])}, {d[:4]}."],
                sources=[r["report_id"]],
            )
        )
    shots.append(
        dict(
            start=12,
            visual="Three concentric calendar rings",
            day=7,
            lines=["Three Python releases.", "All in October."],
            sources=[r["report_id"] for r in reports],
        )
    )
    return reports, shots


def label(draw, y, value, size, color="white"):
    font = ImageFont.truetype(FONT, size)
    pos = (270, y)
    left, t, r, b = draw.textbbox(pos, value, font=font, anchor="mm")
    if left < 40 or r > 500 or t < 48 or b > 820:
        raise ValueError("unsafe text bounds")
    draw.text(pos, value, font=font, anchor="mm", fill=color)


def frame(i, phase, shot, cover=False):
    im = Image.new("RGB", SIZE, "#10162b")
    draw = ImageDraw.Draw(im)
    ink = COLORS[i]
    label(draw, 97, "CODE   /   CALENDAR", 18, ink)
    for k in range(31):
        a = math.tau * k / 31

        def point(radius):
            return 270 + radius * math.sin(a), 387 - radius * math.cos(a)

        draw.line([point(201), point(214 if k % 5 == 0 else 207)], fill="#7784a5", width=3)
    for j in range(3 if i == 3 else 1):
        radius = 183 - j * 19
        box = (270 - radius, 387 - radius, 270 + radius, 387 + radius)
        color = COLORS[j] if i == 3 else ink
        draw.ellipse(box, outline="#36415c", width=3)
        day = (2, 7, 7)[j] if i == 3 else shot["day"]
        angle = -90 + (day - 1) * 360 / 31 - 360 * (1 - min(1, phase * 1.6)) ** 3
        draw.arc(box, angle - 165, angle, fill=color, width=5)
        a = math.radians(angle)
        x, y = 270 + radius * math.cos(a), 387 + radius * math.sin(a)
        draw.ellipse((x - 10, y - 10, x + 10, y + 10), fill=color)
    label(draw, 329, "O C T", 26, ink)
    label(draw, 414, "×3" if i == 3 else f"{shot['day']:02}", 108)
    lines = ["PYTHON’S", "OCTOBER RUN"] if cover else shot["lines"]
    for n, line in enumerate(lines):
        label(draw, 703 + n * 58, line, 48 if cover else 35, ink if n else "white")
    return im


def score(path):
    # Two bars per four-second scene at 120 BPM.
    rate = 48000
    t = np.arange(rate * 16) / rate
    audio = np.zeros_like(t)
    for bar, root in enumerate([50, 50, 55, 55, 59, 57, 55, 50]):
        for beat, interval in enumerate([0, 7, 12, 16, 14, 7, 19, 12]):
            u = t - (bar * 2 + beat * 0.25)
            u = np.maximum(0, u)
            hz = 440 * 2 ** ((root + interval - 69) / 12)
            audio += 0.21 * np.sin(math.tau * hz * u) * np.exp(-5 * u) * (1 - np.exp(-160 * u))
            if beat % 4 == 0:
                audio += 0.18 * np.sin(math.pi * hz * u) * np.exp(-2 * u) * (1 - np.exp(-60 * u))
    audio *= np.minimum(1, (16 - t) * 4)
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 2, rate, 0, "NONE", ""))
        stream.writeframes((audio * 32767).astype("<i2").tobytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build(out, payload):
    sources, shots = storyboard(payload)
    out.mkdir(exist_ok=False)
    music = out / "pulse.wav"
    video = out / "short.mp4"
    score(music)
    frame(3, 1, shots[-1], True).save(out / "cover.png")
    ff = ["ffmpeg", "-v", "error", "-xerror"]
    raw = ["-f", "rawvideo", "-pix_fmt", "rgb24"]
    hashes = []
    with subprocess.Popen(
        ff
        + raw
        + [
            "-s",
            "540x960",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-i",
            str(music),
            "-c:v",
            "libx264rgb",
            "-preset",
            "veryfast",
            "-crf",
            "0",
            "-c:a",
            "aac",
            str(video),
        ],
        stdin=subprocess.PIPE,
    ) as proc:
        for i, shot in enumerate(shots):
            for n in range(4 * FPS):
                pixels = frame(i, n / (4 * FPS), shot).tobytes()
                hashes.append(digest(pixels))
                proc.stdin.write(pixels)
        proc.stdin.close()
        if proc.wait():
            raise ValueError("encode failed")
    with subprocess.Popen(ff + ["-i", str(video)] + raw + ["-"], stdout=subprocess.PIPE) as proc:
        for expected in hashes:
            if digest(proc.stdout.read(math.prod(SIZE) * 3)) != expected:
                proc.kill()
                raise ValueError("frame mismatch")
        if proc.stdout.read() or proc.wait():
            raise ValueError("unexpected video length or decode error")
    qa = analyze_media_signals(video, actual_duration=16, audio_stream_count=1)
    metrics = qa["audio_metrics"]
    if (
        qa["status"] != "analyzed"
        or qa["black_intervals"]
        or qa["silence_intervals"]
        or not -24 <= metrics["integrated_loudness_lufs"] <= -10
        or metrics["true_peak_dbfs"] > -1
    ):
        raise ValueError(qa)
    review = dict(
        status="owner_review",
        publish_allowed=False,
        sources=sources,
        storyboard=shots,
        title="Python’s October run | 2023–2025",
        description=" ".join(" ".join(s["lines"]) for s in shots),
        tags=["Python", "release dates", "October"],
        verified_frames=len(hashes),
        signals=qa,
        rights=dict(
            music="Original synthesized Pulse, 120 BPM, two bars per cut. Owner review only.",
            visuals="Original procedural calendar artwork",
            type="DejaVu Sans Bold, Bitstream Vera license",
        ),
        sha256={p.name: digest(p.read_bytes()) for p in (video, music, out / "cover.png")},
    )
    (out / "review.json").write_text(json.dumps(review, indent=2))


if __name__ == "__main__":
    build(Path(sys.argv[1]), evidence())
