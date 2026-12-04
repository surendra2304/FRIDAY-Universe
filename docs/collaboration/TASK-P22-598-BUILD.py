#!/usr/bin/env python3
"""TASK-P22-598 build: karaoke phrases + ASS + gates for kojFY5r5LYg.

Fresh script for P22-598 following the VYR-114 method (TASK-VYR-114-BUILD.py
on main): reads base-whisper word timings from /tmp/p22598_words.json,
uppercases words (style gate requires ALL CAPS), groups into one-line
phrases (split on speech gaps >= 0.45 s or rendered width > 960 px at
Anton 100 pt, scale_x 0.9), writes the karaoke ASS and cue/assessment
JSON, and runs meaning_gate + subtitle_style_gate from main's gate code
(staged as /tmp/vyr114_gates.py, md5 == main TASK-VYR-114-GATES.py).
Silence map: ffmpeg silencedetect -40dB d=0.4 found no span >= 0.4 s,
so silence_spans=[] (checked, none found).
"""
import json
import sys

sys.path.insert(0, "/tmp")
from vyr114_gates import (
    meaning_gate,
    subtitle_shorts_style,
    subtitle_style_gate,
)

SRC = "kojFY5r5LYg"
DURATION = 48.970884
MAX_WIDTH_PX = 960
GAP_SPLIT = 0.45

# --- load word timings -------------------------------------------------------
rec = json.load(open("/tmp/p22598_words.json"))
assert rec["file"].startswith(SRC), rec["file"]
assert abs(rec["duration"] - DURATION) < 0.1, rec["duration"]
words = [dict(w) for w in rec["words"]]
for w in words:
    w["text"] = w["text"].upper()

# --- sanitize zero-duration whisper artifacts -------------------------------
fixes = []
for i, w in enumerate(words):
    if w["end"] <= w["start"]:
        t = w["start"]
        prev_end = words[i - 1]["end"] if i > 0 else 0.0
        next_start = words[i + 1]["start"] if i + 1 < len(words) else DURATION
        new_start = max(prev_end, t - 0.06)
        new_end = min(next_start, new_start + 0.06)
        if new_end <= new_start:
            new_start = new_end - 0.06
        fixes.append(
            {"word": w["text"], "was": [w["start"], w["end"]],
             "now": [round(new_start, 3), round(new_end, 3)]}
        )
        w["start"], w["end"] = new_start, new_end
words.sort(key=lambda w: (w["start"], w["end"]))

# --- phrase grouping ---------------------------------------------------------
from PIL import ImageFont

font = ImageFont.truetype(
    "/opt/friday_universe/VyralX/data/fonts/Anton-Regular.ttf", 100
)


def width_px(text: str) -> float:
    return font.getlength(text) * 0.9  # ScaleX 90


phrases: list[list[dict]] = []
cur: list[dict] = []
for w in words:
    if cur:
        gap = w["start"] - cur[-1]["end"]
        trial = " ".join([x["text"] for x in cur] + [w["text"]])
        if gap >= GAP_SPLIT or width_px(trial) > MAX_WIDTH_PX or len(cur) >= 10:
            phrases.append(cur)
            cur = []
    cur.append(w)
if cur:
    phrases.append(cur)

cues = []
for ph in phrases:
    text = " ".join(w["text"] for w in ph)
    cues.append(
        {
            "start": round(ph[0]["start"], 3),
            "end": round(ph[-1]["end"], 3),
            "text": text,
            "words": [
                {"text": w["text"], "start": round(w["start"], 3),
                 "end": round(w["end"], 3)}
                for w in ph
            ],
        }
    )

# --- meaning assessment + vision record (frames viewed first-hand) -----------
# Frames viewed: 4 s (talking intro, no captions), 10 s (holds toilet
# paper roll; nail polish bottles + UV lamp on table), 29 s (holds up a
# small white toilet paper nail in progress), 35 s (hand up showing long
# finished nails), 46 s (finished nails, surprised reaction).
record = {
    "beats": [
        {"summary": "She holds up a toilet paper roll and explains she saw on Instagram that you can make nails out of toilet paper"},
        {"summary": "She glues and shapes a small piece of toilet paper into a nail and holds the nail in progress up to the camera"},
        {"summary": "She holds her hand up to the camera showing long finished toilet paper nails and reacts with surprise that it works"},
    ]
}
assessment = {
    "point": "She makes fake nails out of toilet paper and shows off the result",
    "payoff": "She holds her hand up showing long finished toilet paper nails",
    "payoff_at_seconds": 35.0,
    "point_source": "footage",
}

# --- run the gates -----------------------------------------------------------
style = subtitle_shorts_style()
m_verdict = meaning_gate(assessment, record, duration=DURATION)
s_verdict = subtitle_style_gate(style, cues, silence_spans=[])
print("fixes:", json.dumps(fixes))
print("phrases:", len(cues), "max_width_px:",
      round(max(width_px(c["text"]) for c in cues), 1))
print("meaning_gate:", m_verdict[0], m_verdict[1], json.dumps(m_verdict[2]))
print("subtitle_style_gate:", s_verdict[0], s_verdict[1],
      json.dumps(s_verdict[2]))
for c in cues:
    print(f"  {c['start']:6.2f}-{c['end']:6.2f}  {c['text']}")

# --- write cues JSON ---------------------------------------------------------
json.dump(
    {
        "source": SRC, "duration": DURATION, "fixes": fixes,
        "assessment": assessment, "record": record,
        "meaning_gate": m_verdict, "subtitle_style_gate": s_verdict,
        "cues": cues,
    },
    open("/tmp/p22598_cues.json", "w"), indent=1,
)

# --- write the karaoke ASS ---------------------------------------------------
def ass_time(t: float) -> str:
    cs = int(round(t * 100))
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, c = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{c:02d}"


lines = [
    "[Script Info]",
    "Title: P22-598 karaoke subtitles for kojFY5r5LYg",
    "ScriptType: v4.00+",
    "PlayResX: 1080",
    "PlayResY: 1920",
    "WrapStyle: 0",
    "ScaledBorderAndShadow: yes",
    "",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
    "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
    "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
    "Alignment, MarginL, MarginR, MarginV, Encoding",
    "Style: Default,Anton,100,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,"
    "-1,-1,0,0,90,100,0,0,1,12,2,2,50,50,824,1",
    "",
    "[Events]",
    "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, "
    "Effect, Text",
]
for cue in cues:
    ws = cue["words"]
    full = [w["text"] for w in ws]
    for i, w in enumerate(ws):
        start = w["start"]
        end = ws[i + 1]["start"] if i + 1 < len(ws) else cue["end"]
        before = " ".join(full[:i])
        after = " ".join(full[i + 1:])
        text = ""
        if before:
            text += before + " "
        text += r"{\c&HFFFF00&}" + w["text"] + r"{\c&HFFFFFF&}"
        if after:
            text += " " + after
        lines.append(
            f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Default,,0,0,0,,{text}"
        )
open("/tmp/p22598_subs.ass", "w").write("\n".join(lines) + "\n")
print("wrote /tmp/p22598_subs.ass",
      len([l for l in lines if l.startswith("Dialogue:")]), "events")
print("wrote /tmp/p22598_cues.json")
