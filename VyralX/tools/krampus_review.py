"""Offline CC BY-SA 4.0 review cut. Requires FFmpeg/libass, DejaVu Sans and numpy."""

import hashlib
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

SOURCE = "https://upload.wikimedia.org/wikipedia/commons/a/a1/Krampus_und_Nikolaus_Styria.webm"
DIGEST = "b8a5bc66699ff3864541e7ecbb8b24f9caf9ecf512da0224feb053ed69608485"
# The archival WebM contains broken timestamps. Recover PAL cadence by frame count.
# Source frame, duration, left and right crop offsets. Each beat lasts 15 frames.
CUTS = [
    (1160, 12, 320, 340),
    (26, 3, 205, 205),
    (270, 60, 194, 131),
    (330, 60, 125, 260),
    (390, 45, 258, 281),
    (435, 45, 270, 183),
    (496, 30, 210, 155),
    (1090, 45, 85, 75),
    (1135, 30, 240, 295),
    (1165, 30, 369, 345),
]
FPS = 25
DURATION = sum(row[1] for row in CUTS) / FPS


def score(path):
    rate = 48000
    t = np.arange(round(DURATION * rate)) / rate
    rng = np.random.default_rng(1989)
    bed = np.zeros_like(t)
    noise = rng.normal(size=len(t))
    for beat in range(24):
        x = np.maximum(0, t - beat * 0.6)
        note = [293.66, 440, 349.23, 329.63, 293.66, 440, 311.13, 220][beat % 8]
        if beat in (8, 14, 15):
            continue
        # Inharmonic bell partials and a decaying felt-hammer transient.
        for ratio, amp in [(1, 0.14), (2.01, 0.07), (2.72, 0.035), (5.3, 0.015)]:
            bed += amp * np.sin(2 * np.pi * note * ratio * x) * np.exp(-x * (2 + ratio))
        if beat % 2 == 0 or beat >= 16:
            bed += 0.32 * np.sin(2 * np.pi * (48 * x + 2 * (1 - np.exp(-40 * x)))) * np.exp(-9 * x)
        if beat >= 9:
            bed += 0.035 * noise * np.exp(-35 * x) * (x > 0)
    for start, end in [(0, 5.35), (5.4, 9.55), (9.6, 14.4)]:
        x = np.clip((t - start) / (end - start), 0, 1)
        bed += (
            0.15
            * np.sin(np.pi * x)
            * (np.sin(2 * np.pi * 73.42 * t) + np.sin(2 * np.pi * 74.15 * t))
        )
        bed += 0.045 * noise * x**5 * (x < 1)
    bed[(t > 0.48) & (t < 0.6)] = noise[(t > 0.48) & (t < 0.6)] * 0.07
    bed *= np.clip((DURATION - t) * 5, 0, 1)
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, rate, 0, "NONE", "NONE"))
        w.writeframes((np.clip(bed, -1, 1) * 30000).astype("<i2").tobytes())


def captions(path):
    lines = [
        """[Script Info]
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,DejaVu Sans,60,&HFAFAFF,&HFFFFFF,&H100B0A,&H77000000,-1,0,0,0,100,100,0,0,1,3,2,5,10,10,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"""
    ]

    def cue(a, b, y, txt, size=60):
        lines.append(
            f"Dialogue: 0,0:00:{a:05.2f},0:00:{b:05.2f},Main,,0,0,0,,"
            rf"{{\pos(360,{y})\fs{size}\fad(40,65)}}" + txt
        )

    hot = r"{\c&H3BDBFF&}"
    cue(0, 14.4, 105, r"{\fsp3\bord1}VYRALX   /   ARCHIVE  01", 23)
    cue(0.6, 2.95, 866, "WHO'S BEHIND", 58)
    cue(0.97, 2.95, 934, hot + "ST. NICHOLAS?", 64)
    cue(3, 5.35, 854, "STYRIA, AUSTRIA", 53)
    cue(3.58, 5.35, 917, hot + "8 DEC 1989", 53)
    cue(5.4, 7.15, 890, r"LOOK AT THE " + hot + "HORNS.", 49)
    cue(7.2, 9.54, 838, "MEET", 44)
    cue(7.32, 9.54, 920, hot + r"{\fscx112\fscy112\t(0,160,\fscx100\fscy100)}KRAMPUS", 89)
    cue(10.2, 11.96, 898, "AND HE BROUGHT", 52)
    cue(12, 14.4, 880, hot + "FRIENDS.", 85)
    cue(
        11.98,
        14.4,
        1012,
        r"Footage by Nxr-at  /  Edited by VyralX\Ncreativecommons.org/licenses/by-sa/4.0/",
        24,
    )
    path.write_text("\n".join(lines) + "\n")


def render(source, out):
    if hashlib.sha256(source.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Wrong footage. Expected " + SOURCE)
    out.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        score(root / "bells.wav")
        captions(root / "titles.ass")
        # Decode once. Short out-of-order clips share the same timestamp origin.
        filters = [
            "[0:v]setpts=N/(25*TB),split="
            + str(len(CUTS))
            + "".join(f"[s{i}]" for i in range(len(CUTS)))
        ]
        for i, (first, n, x1, x2) in enumerate(CUTS):
            filters.append(
                f"[s{i}]trim=start_frame={first}:end_frame={first + n},"
                f"setpts=PTS-STARTPTS,crop=304:576:{x1}+({x2 - x1})*n/{n}:0[c{i}]"
            )
        filters.append(
            "".join(f"[c{i}]" for i in range(len(CUTS)))
            + f"concat=n={len(CUTS)},fps=25,scale=720:1280:flags=lanczos,setsar=1,"
            "eq=contrast=1.08:saturation=1.08,unsharp=5:5:0.45,"
            "vignette=angle=PI/5:eval=init,"
            f"ass={root}/titles.ass[v]"
        )
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-i",
                source,
                "-i",
                root / "bells.wav",
                "-filter_complex",
                ";".join(filters),
                "-map",
                "[v]",
                "-map",
                "1:a",
                "-af",
                "loudnorm=I=-15:TP=-2.5:LRA=7",
                "-ar",
                "48000",
                "-c:v",
                "libx264",
                "-crf",
                "17",
                "-pix_fmt",
                "yuv420p",
                "-threads",
                "4",
                "-movflags",
                "+faststart",
                "-n",
                out / "Krampus.mp4",
            ],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-ss",
                "8.2",
                "-i",
                out / "Krampus.mp4",
                "-frames:v",
                "1",
                "-n",
                out / "Krampus-cover.png",
            ],
            check=True,
        )


if __name__ == "__main__":
    render(*map(Path, sys.argv[1:]))
