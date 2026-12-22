"""Animated, depth-styled captions for the original speech in Shorts remixes.

Word highlighting uses actual recognized or reviewed word times, never
manufactured timings. Reviewed phrase captions receive a phrase entrance
animation without implying synchronous word timing.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

from app.services.captions import _ass_timestamp

STYLE = "RemixDepth"
# This style reserves a phone-readable block; these are conservative entry
# criteria, not a measured reading-speed or human quality guarantee.
MIN_CUE_CENTISECONDS = 30
MAX_CAPTION_ROWS = 4
CYAN = "&H00FFFF00&"
GOLD = "&H0000E8FF&"
WHITE = "&H00FFFFFF&"
POP = r"{\fscx90\fscy85\t(0,85,\fscx107\fscy107)\t(85,170,\fscx100\fscy100)}"
HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: RemixDepth,DejaVu Sans Condensed,78,&H00FFFFFF,&H00FFFFFF,&H00251A10,&H001D1740,-1,0,0,0,100,100,1,0,1,7,8,2,64,64,536,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def _clean(raw: str) -> str:
    if not isinstance(raw, str):
        raise ValueError("Each remix caption requires text")
    # Refuse unsafe markup rather than silently changing approved words.
    if any(ch in raw for ch in ("\x00", "{", "}", "\\")) or re.search(r"<[^>]*>", raw):
        raise ValueError("Remix caption contains unsafe markup; review the exact plain text")
    text = " ".join(raw.split())
    if not text:
        raise ValueError("A remix caption cannot be blank")
    return text


def _cs(raw: float) -> int:
    if type(raw) not in (int, float) or raw < 0 or raw > 60 or not math.isfinite(raw):
        raise ValueError("A remix caption requires finite nonnegative numeric times")
    return round(raw * 100)


def _rows(tokens: list[str]) -> list[list[int]]:
    # Restrained line length and max three words each, to remain legible on a phone.
    rows: list[list[int]] = []
    row: list[int] = []
    chars = 0
    for i, token in enumerate(tokens):
        if row and (len(row) >= 3 or chars + len(token) + 1 > 19):
            rows.append(row)
            row, chars = [], 0
        chars += len(token) + bool(row)
        row.append(i)
    if row:
        rows.append(row)
    return rows


def _phrase(tokens: list[str], active: int | None, accent: str, *, animate: bool) -> str:
    rows = _rows(tokens)
    # Long reviewed phrases get a smaller font rather than excessive wrapping/overflow.
    width = max(sum(len(tokens[i]) for i in row) + len(row) - 1 for row in rows)
    size = min(78, max(42, int(78 * 19 / max(width, 19))), max(42, 234 // len(rows)))
    prefix = r"{\fs" + str(size) + r"\xshad4\yshad10}"
    result = []
    for row in rows:
        parts = []
        for i in row:
            word = tokens[i]
            if i == active:
                parts.append(r"{\c" + accent + r"}" + word + r"{\c" + WHITE + "}")
            else:
                parts.append(word)
        result.append(" ".join(parts))
    return prefix + (POP if animate else "") + r"\N".join(result)


def _build_events(segments: list[dict]) -> list[str]:
    if not isinstance(segments, list) or not segments:
        raise ValueError("At least one timed remix caption is required")
    events: list[str] = []
    previous_end = 0

    def event(start: int, end: int, content: str):
        if end > start:
            events.append(f"Dialogue: 0,{_ass_timestamp(start / 100)},{_ass_timestamp(end / 100)},"
                          f"{STYLE},,0,0,0,,{content}")

    for cue_index, cue in enumerate(segments):
        if not isinstance(cue, dict):
            raise ValueError("A remix caption must be a text and timing record")
        start, end = _cs(cue.get("start_seconds")), _cs(cue.get("end_seconds"))
        text = _clean(cue.get("text"))
        if len(text) > 150 or any(len(token) > 32 for token in text.split()):
            raise ValueError("Remix captions must use short readable phrases")
        if start < previous_end or end <= start:
            raise ValueError("Remix caption segments must be ordered and nonoverlapping")
        if end - start < MIN_CUE_CENTISECONDS:
            raise ValueError("Remix caption is too brief to remain visible; review its timing")
        if len(_rows(text.split())) > MAX_CAPTION_ROWS:
            raise ValueError("Remix caption exceeds the phone-readable row budget; review shorter phrases")
        previous_end = end
        accent = CYAN if cue_index % 2 == 0 else GOLD
        timings = cue.get("words")
        if timings is None:
            tokens = text.split()
            # Editorial accents are phrase-level and do not pretend to be karaoke.
            keyword = max(range(len(tokens)), key=lambda i: len(tokens[i]))
            event(start, end, _phrase(tokens, keyword, accent, animate=True))
            continue
        if not isinstance(timings, list) or not timings or len(timings) > 24:
            raise ValueError("Caption word timing metadata must be a nonempty list")
        words, ranges = [], []
        cursor = start
        for word in timings:
            if not isinstance(word, dict):
                raise ValueError("Caption word timing metadata must be records")
            token = _clean(word.get("text"))
            begin, finish = _cs(word.get("start_seconds")), _cs(word.get("end_seconds"))
            if begin < cursor or finish <= begin or finish > end:
                raise ValueError("Caption word times must be ordered inside the caption cue")
            if len(token) > 32:
                raise ValueError("Caption word timing token is too long")
            words.append(token)
            ranges.append((begin, finish))
            cursor = finish
        if " ".join(words) != text:
            raise ValueError("Caption word timing text does not match the caption")
        if len(_rows(words)) > MAX_CAPTION_ROWS:
            raise ValueError("Remix caption word timing exceeds the phone-readable row budget")
        cursor = start
        for i, (begin, finish) in enumerate(ranges):
            event(cursor, begin, _phrase(words, None, accent, animate=False))
            event(begin, finish, _phrase(words, i, accent, animate=(i == 0 and begin == start)))
            cursor = finish
        event(cursor, end, _phrase(words, None, accent, animate=False))
    return events


def validate_remix_cues(segments: list[dict]) -> None:
    """Reject unreadable or unsafe reviewed cues without writing or retiming."""
    _build_events(segments)


def write_remix_ass(segments: list[dict], destination: str | Path) -> Path:
    events = _build_events(segments)
    target = Path(destination).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(HEADER + "\n".join(events) + "\n", encoding="utf-8")
    return target
