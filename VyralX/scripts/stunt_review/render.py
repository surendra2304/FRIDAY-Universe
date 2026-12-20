"""Private review renderer for the 1924 Sherlock Jr. Commons source."""
import subprocess as sp
import sys
from pathlib import Path
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from score import score

# Seconds in the Commons 1080p VP9 transcode, length, horizontal crop centres.
SHOTS = [(2187.98, 2, [.70, .70]), (2190.69, 4, [.32, .42, .50, .47, .41]),
         (2197.58, 2, [.52, .5]), (2322.64, 5, [.57, .62, .55, .43, .5]),
         (2329.80, 1.5, [.5, .51]), (2332.46, 3.5, [.50, .50])]
TEXT = [(0, "WATCH THE", "DRIVER."), (2, "HERE COMES", "THE BUMP."),
        (3.5, "DRIVER:", "GONE."), (6, "HE’S STILL", "TALKING."),
        (8, "IS THAT", "A TRAIN?"), (11, "THAT", "CLOSE."),
        (13, "ONLY NOW", "HE CHECKS."), (16, "WHO’S", "STEERING?")]
YELLOW = "#ffe446"


@lru_cache(None)
def font(size):
    return ImageFont.truetype("OpenSans-ExtraBoldItalic.ttf", size)


def label(draw, y, text, size, color="white"):
    while draw.textlength(text, font=font(size)) > 610:
        size -= 1
    draw.text((350, y), text, anchor="mm", fill=color, font=font(size),
              stroke_width=3 if size > 36 else 1, stroke_fill="#0a0a10")


def render(src, out):
    out.mkdir(parents=True, exist_ok=False)
    score(out / "score.wav")
    dest = out / "Passenger.mp4"
    args = ["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "720x1280", "-r", "24", "-i", "-", "-i", str(out / "score.wav"),
            "-af", "loudnorm=I=-15:TP=-2.7:LRA=7", "-ar", "48000", "-c:a", "aac",
            "-b:a", "160k", "-c:v", "libx264", "-threads", "3", "-preset", "veryfast",
            "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dest)]
    frame = 0
    y = np.arange(1280)
    weight = np.interp(y, [0, 190, 265, 780, 1010, 1150, 1280], [.04,.55,1,1,.35,.06,.01])
    lut = np.clip((np.arange(256)-16)*1.16, 0, 255)
    tones = np.clip(lut[:, None]*[1.01, 1, .95]+[3, 4, 8], 0, 255)
    palette = (tones[None,:,:]*weight[:,None,None]+[3,4,7]).clip(0,255).astype('uint8')
    with sp.Popen(args, stdin=sp.PIPE) as enc:
        for start, length, centers in SHOTS:
            n = int(length*24)
            with sp.Popen(["ffmpeg","-v","error","-ss",str(start),"-i",src,"-frames:v",str(n),
                           "-vf","fps=24,scale=1280:960,format=gray","-f","rawvideo","-"],
                          stdout=sp.PIPE) as dec:
                for i in range(n):
                    pixels = np.frombuffer(dec.stdout.read(1280*960), dtype=np.uint8).reshape(960,1280)
                    cx = np.interp(i, np.linspace(0,n-1,len(centers)), centers)
                    x = int(cx*1280)-360
                    crop = np.pad(pixels[:,x:x+720], ((160,160),(0,0)), mode="edge")
                    img = Image.fromarray(palette[y[:,None],crop])
                    d = ImageDraw.Draw(img)
                    label(d, 116, "VYRALX    /    STUNTS     01", 21, YELLOW)
                    time = frame/24
                    cue, first, second = next(c for c in reversed(TEXT) if c[0] <= time)
                    label(d, 932, first, 53)
                    if time-cue >= .125:
                        label(d, 1014, second, 88 + max(0, 10-int((time-cue-.125)*80)), YELLOW)
                    label(d, 1114, "SHERLOCK JR.    /    1924", 22)
                    if frame == 24:
                        img.save(out / "Passenger-cover.png")
                    enc.stdin.write(img.tobytes())
                    frame += 1
            if dec.returncode:
                raise RuntimeError("source decode failed")
    if enc.returncode or frame != 432:
        raise RuntimeError("incomplete review render")


if __name__ == "__main__":
    render(sys.argv[1], Path(sys.argv[2]))
