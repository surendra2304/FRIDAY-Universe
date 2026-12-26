"""Offline review cut of NASA/JPL-Caltech JPL-20210222-M2020f-0001 large MP4.

Run with the 1920x1080 archive file and an output path. Caption timings
follow the archive SRT, with the radio pause shortened before Tango Delta.
No account access, upload or rights clearance is implied.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.io.wavfile import write


def score(path):
    t = np.arange(20 * 48000) / 48000
    music = np.zeros_like(t)
    for start, chord in [
        (0, [73.42, 110, 174.61]),
        (4, [58.27, 110, 146.83]),
        (8, [65.41, 98, 164.81]),
        (14.6, [87.31, 130.81, 220]),
    ]:
        x = np.maximum(t - start, 0)
        for f in chord:
            music += 0.05 * np.sin(2 * np.pi * f * x) * np.minimum(1, x * 3) * np.exp(-x / 3)
        for j in range(16):
            y = np.maximum(x - j / 4, 0)
            music += 0.028 * np.sin(4 * np.pi * chord[j % 3] * y) * np.exp(-y * 8)
    for beat in [*range(12), 10.5, 11.5, 12, 14.6]:
        x = np.maximum(t - beat, 0)
        music += 0.16 * np.sin(2 * np.pi * (51 * x + 2 * (1 - np.exp(-35 * x)))) * np.exp(-7 * x)
    write(path, 48000, music.astype("float32"))


def render(source, output, folder):
    score(folder / "score.wav")
    captions = """[Script Info]
PlayResX: 720
PlayResY: 1280
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Base,DejaVu Sans,48,&HFFFFFF,&HFFFFFF,&H14100F,&H88000000,-1,0,0,0,100,100,0,0,1,3,2,2,48,48,258,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    gold = r"{\c&H71DCFF&}"
    for a, b, line in [
        ("00.00", "19.99", r"{\an8\fs24\bord1\fsp2\pos(360,85)}NASA / JPL-CALTECH"),
        ("00.00", "02.45", r"{\fs58}HOW WE LANDED\N" + gold + "ON MARS"),
        ("02.50", "04.20", gold + r"Sky crane maneuver\N{\c&HFFFFFF&}has started."),
        ("06.26", "08.09", r"About " + gold + r"20 meters\N{\c&HFFFFFF&}off the surface."),
        ("13.00", "14.60", "Tango Delta."),
        ("14.60", "16.84", gold + r"{\fs60}TOUCHDOWN\NCONFIRMED"),
        ("16.85", "17.67", "[cheering]"),
        ("17.68", "19.98", r"Perseverance safely\Non the surface of " + gold + "Mars."),
    ]:
        captions += f"Dialogue: 0,0:00:{a},0:00:{b},Base,,0,0,0,,{line}\n"
    (folder / "titles.ass").write_text(captions)
    # Switch between both left cameras, the downward camera and mission control.
    clips = [
        (0, 4, 554, 990, 163, 25),
        (4, 6, 414, 736, 1150, 150),
        (6, 13, 554, 990, 163, 25),
        (17.38, 18.5, 380, 680, 740, 156),
        (18.5, 24.38, 400, 710, 730, 150),
    ]
    filters = []
    for i, (start, end, w, h, x, y) in enumerate(clips):
        filters.append(
            f"[0:v]trim=start={start}:end={end},setpts=PTS-STARTPTS,"
            f"crop={w}:{h}:{x}:{y},scale=720:1280,setsar=1[v{i}]"
        )
    filters.extend(
        [
            "".join(f"[v{i}]" for i in range(len(clips)))
            + f"concat=n={len(clips)},ass={folder}/titles.ass[v]",
            "[0:a]atrim=end=13,asetpts=PTS-STARTPTS[a]",
            "[0:a]atrim=start=17.38:end=24.38,asetpts=PTS-STARTPTS[b]",
            "[a][b]concat=n=2:v=0:a=1,acompressor=threshold=0.1:ratio=3:makeup=2[d]",
            "[d][1:a]amix=inputs=2:weights=1 0.55,loudnorm=I=-16:TP=-2.8:LRA=7,afade=t=out:st=19.8:d=0.2[out]",
        ]
    )
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-ss",
            "170",
            "-t",
            "24.4",
            "-i",
            source,
            "-i",
            folder / "score.wav",
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[v]",
            "-map",
            "[out]",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-preset",
            "fast",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            "-n",
            output,
        ],
        check=True,
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        render(*sys.argv[1:], Path(temp))
