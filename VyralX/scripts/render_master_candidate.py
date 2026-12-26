#!/usr/bin/env python3
"""VyralX Master Benchmark Production Script.

Legacy render-and-draft workflow is retired: a private draft upload still
sends media externally, and the old hardcoded source/voice/audio workflow has
no independently verified source grant. Retain catalogue and helper definitions
for callers, but hold before rendering, provider calls or publication. Use the
normal rights-reviewed render and exact-digest owner-approved publish workflow.
"""
from __future__ import annotations

import asyncio
import logging
import re
import sys
from pathlib import Path
from typing import Any

# NOTE: edge_tts is imported lazily inside generate_speech_cues so that
# importing this retired entrypoint (or running it to its HELD guard)
# never tracebacks on a missing optional voice dependency.
# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] [VyralX-Master] %(message)s")
log = logging.getLogger("vyralx.master")

MASTER_CATALOG: dict[str, dict[str, Any]] = {
    "heI4DLab-l8": {
        "title": "Trying Not to Laugh in a Dead-Silent Classroom 😭💀 #Shorts",
        "topic": "school relatable comedy",
        "category_id": "24",
        "voice": "en-US-GuyNeural",
        "script": (
            "Nothing tests your poker face quite like trying not to burst out laughing in a dead-silent classroom. "
            "The exact second you make eye contact across the room, it is completely game over."
        ),
        "cyan_keywords": {"POKER", "FACE", "LAUGHING", "DEAD-SILENT", "CLASSROOM", "EYE", "CONTACT", "GAME", "OVER"},
        "debate_question": "What is the worst moment you ever burst out laughing? Drop it below! 😭👇",
        "tags": ["shorts", "comedy", "school humor", "relatable", "funny", "every student ever", "viral"]
    },
    "BmW5Qb3fqlk": {
        "title": "That One Golibaaz Friend We All Have 💀😂 | Pure Comedy #Shorts",
        "topic": "viral friendship comedy",
        "category_id": "24",
        "voice": "en-US-GuyNeural",
        "script": (
            "We all have that one friend whose stories get ten times more insane every single time he tells them. "
            "Watch the sheer disbelief on everyone's faces as his fictional story completely falls apart."
        ),
        "cyan_keywords": {"ONE", "FRIEND", "STORIES", "INSANE", "EVERY", "SINGLE", "TIME", "DISBELIEF", "FICTIONAL", "STORY", "FALLS", "APART"},
        "debate_question": "Tag that ONE friend who tells the craziest fake stories 😭👇",
        "tags": ["shorts", "comedy", "funny", "that one friend", "relatable", "friends", "viral comedy"]
    },
    "mHE8rDhCWAw": {
        "title": "Pure Respect and Sportsmanship That Melted Hearts 🤝❤️ #Shorts",
        "topic": "sportsmanship and respect",
        "category_id": "17",
        "voice": "en-US-GuyNeural",
        "script": (
            "When an opponent went down clutching his knee, this player immediately stopped an open-goal counterattack to call for medical help. "
            "Some moments are much bigger than trophies. This is what true respect in sports looks like."
        ),
        "cyan_keywords": {"OPPONENT", "CLUTCHING", "KNEE", "STOPPED", "OPEN-GOAL", "MEDICAL", "HELP", "BIGGER", "TROPHIES", "TRUE", "RESPECT", "SPORTS"},
        "debate_question": "Is this the greatest sportsmanship moment ever recorded? 🏆👇",
        "tags": ["shorts", "sports", "respect", "sportsmanship", "fair play", "football", "viral"]
    },
    "sOZrJUkCLYU": {
        "title": "Wait For The Most Unexpected Plot Twist 😱🤯 #Shorts",
        "topic": "shocking unexpected twists",
        "category_id": "24",
        "voice": "en-US-GuyNeural",
        "script": (
            "Watch closely right here. Everyone expected a standard outcome, but what unfolded in the next three seconds "
            "caught millions of viewers completely off guard."
        ),
        "cyan_keywords": {"WATCH", "CLOSELY", "EXPECTED", "OUTCOME", "UNFOLDED", "THREE", "SECONDS", "MILLIONS", "OFF", "GUARD"},
        "debate_question": "Did you see that plot twist coming? Be honest! 🤯👇",
        "tags": ["shorts", "viral", "plot twist", "unexpected", "wait for it", "trending"]
    },
    "8kggT2ej-lo": {
        "title": "Why Cheetahs Sound Like Sports Cars 🐆💨 | Nature Is Unreal #Shorts",
        "topic": "mind-blowing wildlife",
        "category_id": "24",
        "voice": "en-US-GuyNeural",
        "script": (
            "This might sound like a high-performance sports car, but it's actually an 8-month-old cheetah cub purring. "
            "Unlike lions and tigers, cheetahs cannot roar because they have a flexible vocal bone. "
            "Instead, they purr at a steady twenty-five Hertz whenever they feel completely safe and relaxed."
        ),
        "cyan_keywords": {"SPORTS", "CAR", "CHEETAH", "PURRING", "ROAR", "VOCAL", "BONE", "TWENTY-FIVE", "HERTZ", "SAFE", "RELAXED"},
        "debate_question": "Would you pet a wild cheetah if you had the chance? YES or NO? 🐆👇",
        "tags": ["shorts", "wildlife", "cheetah", "animals", "nature", "purring", "viral"]
    },
    "JjuQ2ink05Q": {
        "title": "The Most Satisfying Video On The Internet 🤤✨ #Shorts",
        "topic": "oddly satisfying precision",
        "category_id": "24",
        "voice": "en-US-GuyNeural",
        "script": (
            "This might be the single most oddly satisfying video on the entire internet. "
            "From razor-sharp blades slicing through kinetic sand to millimeter-perfect liquid flow, "
            "every single second resets your brain. "
            "You are already watching this for the second time."
        ),
        "cyan_keywords": {"ODDLY", "SATISFYING", "INTERNET", "RAZOR-SHARP", "BLADES", "SLICING", "KINETIC", "SAND", "MILLIMETER-PERFECT", "RESETS", "BRAIN", "SECOND", "TIME"},
        "debate_question": "On a scale of 1 to 10, how satisfying was this? Be honest! 🤤👇",
        "tags": ["shorts", "satisfying", "oddly satisfying", "kinetic sand", "relaxing", "trending", "viral"]
    },
    "bS_CSAPHjUY": {
        "title": "How To Open A Can With Just Concrete 🏕️🥫 #Shorts",
        "topic": "survival genius hacks",
        "category_id": "24",
        "voice": "en-US-GuyNeural",
        "script": (
            "If you are ever trapped in the wild with canned food and no can opener, do not panic. "
            "Turn the can upside down and rub the rim vigorously against rough concrete for twenty seconds. "
            "The friction wears down the seal instantly. Give it a gentle squeeze, and the lid pops right off."
        ),
        "cyan_keywords": {"TRAPPED", "WILD", "CANNED", "FOOD", "OPENER", "PANIC", "CONCRETE", "RUB", "FRICTION", "SEAL", "INSTANTLY", "POPS", "LID"},
        "debate_question": "Did you know about this concrete trick before watching this? YES or NO? 🏕️👇",
        "tags": ["shorts", "survival", "lifehacks", "bushcraft", "camping", "diy", "smart hacks", "viral"]
    },
    "k--pkJcePTM": {
        "title": "Millimeter-Perfect Extreme Stunt That Shocked Millions 😱🔥 #Shorts",
        "topic": "extreme precision stunts",
        "category_id": "24",
        "voice": "en-US-GuyNeural",
        "script": (
            "One inch to the left, and this would have been an absolute catastrophe. "
            "Watch the insane level of millimeter precision as this stunt is executed with zero margin for error. "
            "That is pure raw talent and nerves of steel."
        ),
        "cyan_keywords": {"ONE", "INCH", "CATASTROPHE", "INSANE", "MILLIMETER", "PRECISION", "ZERO", "MARGIN", "ERROR", "TALENT", "STEEL"},
        "debate_question": "Rate this insane stunt from 1 to 10! 🔥👇",
        "tags": ["shorts", "stunt", "extreme", "precision", "insane", "one in a million", "viral"]
    }
}


def sec_to_ass(s: float) -> str:
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    sec = s % 60
    return f"{h:d}:{m:02d}:{sec:05.2f}"


async def generate_speech_cues(text: str, voice: str, audio_file: Path) -> list[dict[str, Any]]:
    import edge_tts  # lazy: retired entrypoint must hold without it

    comm = edge_tts.Communicate(text, voice)
    audio_bytes = b""
    cues = []
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio_bytes += chunk["data"]
        elif chunk["type"] == "SentenceBoundary":
            st = chunk["offset"] / 1e7
            dur = chunk["duration"] / 1e7
            words = chunk["text"].strip().split()
            if not words:
                continue
            chunk_size = 2
            chunks = [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]
            total_chars = sum(len(c) for c in chunks)
            curr = st
            for ch in chunks:
                ch_dur = dur * (len(ch) / max(1, total_chars))
                cues.append({"start": curr, "end": curr + ch_dur, "text": ch})
                curr += ch_dur

    audio_file.parent.mkdir(parents=True, exist_ok=True)
    audio_file.write_bytes(audio_bytes)
    return cues


def create_anton_ass(cues: list[dict[str, Any]], cyan_words: set[str], ass_path: Path):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: AntonBold,Anton,96,&H00FFFFFF,&H000000FF,&H00000000,&HAA000000,0,0,0,0,100,100,1.5,0,1,6.0,3.5,2,70,70,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    cyan_code = r"{\c&H00FFE500&}"
    white_code = r"{\c&H00FFFFFF&}"

    clean_cyan = {re.sub(r"[^A-Z0-9]", "", w.upper()) for w in cyan_words}

    for c in cues:
        st = sec_to_ass(c["start"])
        et = sec_to_ass(c["end"])
        raw_words = c["text"].upper().split()
        styled = []
        for w in raw_words:
            clean_w = re.sub(r"[^A-Z0-9]", "", w)
            if clean_w in clean_cyan:
                styled.append(f"{cyan_code}{w}{white_code}")
            else:
                styled.append(w)
        line = " ".join(styled)
        events.append(f"Dialogue: 0,{st},{et},AntonBold,,0,0,0,,{line}")

    ass_path.parent.mkdir(parents=True, exist_ok=True)
    ass_path.write_text(header + "\n".join(events), encoding="utf-8")


def render_and_draft_video(vid: str, conf: dict[str, Any]) -> dict[str, Any]:
    """Compatibility hold; no file, render, voice provider, or upload access."""
    raise RuntimeError(
        "HELD: legacy render-and-draft retired; verified source and "
        "exact-digest owner review required"
    )


def main() -> int:
    print(
        "HELD: legacy render-and-draft retired; use the normal source-rights "
        "and exact-digest owner-reviewed workflow; no upload or metadata write attempted.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
