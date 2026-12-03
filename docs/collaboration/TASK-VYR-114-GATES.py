"""VYR-114 gate runner: exact pure-function copies from main VyralX/app/services/viral_remix.py + scene_text from scene_analysis.py."""

from __future__ import annotations
import re
from typing import Any


_SCENE_STOPWORDS = {
    "that", "this", "with", "from", "into", "over", "then", "they", "them",
    "their", "while", "when", "what", "have", "been", "were", "will", "your",
    "about", "after", "before", "because", "there", "here", "just", "like",
    "more", "most", "some", "very", "also", "onto", "than", "only", "even",
    "still", "much", "many", "such", "each", "other", "both", "same", "does",
    "doing", "make", "made", "gets", "goes", "going", "come", "comes", "says",
    "said", "looks", "looking", "shows", "showing", "starts", "started",
}


def _mentions_scene(commentary: str, scene: str) -> bool:
    """True when the script names real things from the footage, not filler."""
    def content(text: str) -> set[str]:
        return {word for word in re.findall(r"[a-z]{4,}", text.lower())} - _SCENE_STOPWORDS

    return len(content(commentary) & content(scene)) >= 2



_MEANING_POINT_MIN_WORDS = 3
_MEANING_POINT_MAX_WORDS = 30


def _normalise_point(point: str) -> str:
    """Lowercase, de-punctuate, single-space — for boilerplate matching."""
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", str(point or "").lower()).split())


_MEANING_BOILERPLATE = frozenset({
    # Generic hooks with no point of their own — the point must say what
    # the clip IS, not that it should be watched.
    "wait for it",
    "watch this",
    "watch till the end",
    "watch until the end",
    "you wont believe what happens next",
    "you wont believe this",
    "funny video",
    "funny clip",
    "viral video",
    "viral clip",
    "amazing video",
    "insane video",
    "crazy video",
    "best video ever",
    "must watch",
    "like and subscribe",
    "follow for more",
})


def meaning_gate(
    assessment: dict[str, Any] | None,
    record: dict[str, Any] | None,
    *,
    duration: float,
) -> tuple[str, str, dict[str, Any]]:
    """Judge a meaning assessment: does this clip have a point?

    The assessment is the operator's (or model's) record of the clip's
    point, in the shape::

        {
            "point": "The dog steals the blanket and the cat lets him keep it",
            "payoff": "The dog drags the blanket across the room",
            "payoff_at_seconds": 14.5,
            "point_source": "footage",  # "footage" only — see below
        }

    A clip passes only when the point is a real one-sentence point a
    stranger gets in 3 seconds (3-30 words, not boilerplate), the payoff
    is a moment inside the clip grounded in the vision record (the payoff
    names real things from the footage — the same content-word test the
    consistency gate uses), and the point lives in the FOOTAGE. A point
    carried only by bolted-on commentary (``point_source == "commentary"``)
    or by the title is rejected: random viral clip + commentary is the
    exact package video 2 was. A missing assessment is PENDING, not a
    rejection — the publish waits instead of the render being discarded.
    """
    if assessment is None:
        return "PENDING", "meaning_gate_unassessed", {}
    if not isinstance(assessment, dict):
        return "REJECT", "meaning_gate_malformed", {}
    point = str(assessment.get("point") or "").strip()
    if not point:
        return "REJECT", "meaning_gate_no_point", {}
    # Boilerplate first: a two-word hook like "watch this" is a
    # boilerplate point, not merely a short one — the specific reason
    # wins over the length check.
    if _normalise_point(point) in _MEANING_BOILERPLATE:
        return "REJECT", "meaning_gate_boilerplate_point", {"point": point}
    words = point.split()
    if len(words) < _MEANING_POINT_MIN_WORDS:
        return "REJECT", "meaning_gate_point_too_short", {"point_words": len(words)}
    if len(words) > _MEANING_POINT_MAX_WORDS:
        return "REJECT", "meaning_gate_point_too_long", {"point_words": len(words)}
    payoff = str(assessment.get("payoff") or "").strip()
    if not payoff:
        return "REJECT", "meaning_gate_no_payoff", {}
    payoff_at = assessment.get("payoff_at_seconds")
    if (
        isinstance(payoff_at, bool)
        or not isinstance(payoff_at, (int, float))
        or float(payoff_at) <= 0
        or float(payoff_at) > float(duration)
    ):
        return "REJECT", "meaning_gate_payoff_outside_clip", {
            "payoff_at_seconds": payoff_at, "duration": duration,
        }
    point_source = str(assessment.get("point_source") or "").strip().lower()
    if point_source == "commentary":
        return "REJECT", "meaning_gate_commentary_bolt_on", {
            "point_source": point_source,
        }
    if point_source != "footage":
        return "REJECT", "meaning_gate_point_not_in_footage", {
            "point_source": point_source,
        }
    if not isinstance(record, dict):
        return "REJECT", "meaning_gate_unverifiable", {}
    if not _mentions_scene(payoff, scene_text(record)):
        return "REJECT", "meaning_gate_payoff_ungrounded", {
            "payoff": payoff[:120],
        }
    return "PASS", "meaning_gate_pass", {
        "point": point,
        "payoff_at_seconds": float(payoff_at),
    }



def watch_gate(
    attestation: dict[str, Any] | None,
    *,
    render_path: Any,
    duration: float,
) -> tuple[str, str, dict[str, Any]]:
    """Judge an end-to-end watch attestation for one finished render.

    The attestation is the watcher's record of having watched the final
    render whole, in the shape::

        {
            "render_path": "/.../viral-<id>-<rand>.mp4",  # THIS render
            "watched_whole": True,
            "watched_seconds": 19.5,       # >= the render duration
            "narration_matches_visuals": True,
            "makes_sense_whole": True,
        }

    A missing attestation is PENDING (publish waits). Any failed check is
    REJECT — the publish stays blocked (pending_approval) so the owner can
    re-watch or reject the render; the render itself is never discarded
    by this gate. The attestation must name this exact render path: an
    attestation for a different render proves nothing about this one.
    """
    if attestation is None:
        return "PENDING", "watch_gate_unwatched", {}
    if not isinstance(attestation, dict):
        return "REJECT", "watch_gate_malformed", {}
    attested_render = str(attestation.get("render_path") or "")
    if not attested_render or attested_render != str(render_path):
        return "REJECT", "watch_gate_render_mismatch", {
            "attested_render": attested_render,
            "render": str(render_path),
        }
    if attestation.get("watched_whole") is not True:
        return "REJECT", "watch_gate_not_watched_whole", {}
    watched = attestation.get("watched_seconds")
    if isinstance(watched, bool) or not isinstance(watched, (int, float)):
        return "REJECT", "watch_gate_unmeasured", {}
    if float(watched) < float(duration):
        return "REJECT", "watch_gate_partial_watch", {
            "watched_seconds": watched, "duration": duration,
        }
    if attestation.get("narration_matches_visuals") is not True:
        return "REJECT", "watch_gate_narration_mismatch", {}
    if attestation.get("makes_sense_whole") is not True:
        return "REJECT", "watch_gate_no_sense", {}
    return "PASS", "watch_gate_pass", {
        "watched_seconds": float(watched),
        "duration": float(duration),
    }



_SUBTITLE_STYLE_CAP_HEIGHT_RATIO = 0.7
_SUBTITLE_STYLE_BAND_LOW = 0.52
_SUBTITLE_STYLE_BAND_HIGH = 0.57
_SUBTITLE_STYLE_CAP_LOW = 0.03
_SUBTITLE_STYLE_CAP_HIGH = 0.04
_SUBTITLE_STYLE_MIN_OUTLINE = 10.0
_SUBTITLE_STYLE_MIN_SHADOW = 1.0
_SUBTITLE_STYLE_SCALE_X_LOW = 70
_SUBTITLE_STYLE_SCALE_X_HIGH = 100
_SUBTITLE_STYLE_KARAOKE_CYAN = "#00FFFF"
_SUBTITLE_STYLE_WHITE = "#FFFFFF"
_SUBTITLE_STYLE_BLACK = "#000000"

_SUBTITLE_SHORTS_STYLE: dict[str, Any] = {
    # The reference style (WATCH522 §5). Fontsize 100 at PlayResY 1920:
    # cap height 0.7 * 100 / 1920 = 3.6% of frame height. MarginV 824 at
    # alignment 2 (bottom-centre): band centre
    # (1920 - 824 - 100 / 2) / 1920 = 54.5% of frame height.
    "font": "Anton",
    "fontsize": 100,
    "bold": True,
    "italic": True,
    "scale_x": 90,
    "primary_colour": "#FFFFFF",
    "outline_colour": "#000000",
    "border_style": 1,
    "outline": 12.0,
    "shadow": 2.0,
    "alignment": 2,
    "margin_v": 824,
    "karaoke_colour": "#00FFFF",
}


def subtitle_shorts_style() -> dict[str, Any]:
    """A copy of the reference subtitle style for the subtitle-shorts lane."""
    return dict(_SUBTITLE_SHORTS_STYLE)


def _subtitle_style_colour(value: Any) -> str:
    """Normalise a colour to #RRGGBB uppercase for comparison."""
    text = str(value or "").strip().upper()
    if text.startswith("#"):
        text = text[1:]
    if len(text) == 6 and all(ch in "0123456789ABCDEF" for ch in text):
        return "#" + text
    return ""


def _strip_ass_tags(text: str) -> str:
    """Remove ASS override blocks ({...}) from caption text."""
    return re.sub(r"\{[^}]*\}", "", str(text or ""))


def subtitle_style_gate(
    style: dict[str, Any] | None,
    cues: list[dict[str, Any]] | None,
    *,
    play_res_y: int = 1920,
    silence_spans: list[tuple[float, float]] | None = None,
) -> tuple[str, str, dict[str, Any]]:
    """Judge a planned subtitle style + cue list against the reference spec.

    The style is the planned ASS style, in the shape::

        {
            "font": "Anton",
            "fontsize": 100, "bold": True, "italic": True, "scale_x": 90,
            "primary_colour": "#FFFFFF", "outline_colour": "#000000",
            "border_style": 1, "outline": 12.0, "shadow": 2.0,
            "alignment": 2, "margin_v": 824,
            "karaoke_colour": "#00FFFF",
        }

    The cues are the planned caption rows, each ``{"start", "end",
    "text", "words": [{"text", "start", "end"}]}`` — the word timings
    are the karaoke mechanism (the spoken word renders bright cyan).
    ``silence_spans`` is an optional list of (start, end) silent beats;
    when supplied, any cue overlapping one is rejected (captions vanish
    in silent beats); when absent, that check is skipped and noted.

    Verdicts follow meaning_gate / watch_gate: "PASS" (plan conforms),
    "REJECT" (plan violates the spec — the publish is blocked, the
    render is kept), "PENDING" (no style or no cues supplied yet).
    """
    if style is None:
        return "PENDING", "subtitle_style_unassessed", {}
    if not isinstance(style, dict):
        return "REJECT", "subtitle_style_malformed", {}
    if style.get("bold") is not True:
        return "REJECT", "subtitle_style_not_bold", {}
    if style.get("italic") is not True:
        return "REJECT", "subtitle_style_not_italic", {}
    scale_x = style.get("scale_x")
    if (
        isinstance(scale_x, bool)
        or not isinstance(scale_x, (int, float))
        or not (
            _SUBTITLE_STYLE_SCALE_X_LOW
            <= float(scale_x)
            <= _SUBTITLE_STYLE_SCALE_X_HIGH
        )
    ):
        return "REJECT", "subtitle_style_not_condensed", {"scale_x": scale_x}
    fontsize = style.get("fontsize")
    if (
        isinstance(fontsize, bool)
        or not isinstance(fontsize, (int, float))
        or float(fontsize) <= 0
        or float(play_res_y) <= 0
    ):
        return "REJECT", "subtitle_style_bad_size", {"fontsize": fontsize}
    cap_fraction = (
        _SUBTITLE_STYLE_CAP_HEIGHT_RATIO * float(fontsize) / float(play_res_y)
    )
    if not (_SUBTITLE_STYLE_CAP_LOW <= cap_fraction <= _SUBTITLE_STYLE_CAP_HIGH):
        return "REJECT", "subtitle_style_cap_height", {
            "cap_height_fraction": round(cap_fraction, 4),
        }
    if (
        _subtitle_style_colour(style.get("primary_colour"))
        != _SUBTITLE_STYLE_WHITE
    ):
        return "REJECT", "subtitle_style_not_white", {
            "primary_colour": style.get("primary_colour"),
        }
    if (
        _subtitle_style_colour(style.get("outline_colour"))
        != _SUBTITLE_STYLE_BLACK
    ):
        return "REJECT", "subtitle_style_outline_not_black", {
            "outline_colour": style.get("outline_colour"),
        }
    outline = style.get("outline")
    if (
        isinstance(outline, bool)
        or not isinstance(outline, (int, float))
        or float(outline) < _SUBTITLE_STYLE_MIN_OUTLINE
    ):
        return "REJECT", "subtitle_style_outline_thin", {"outline": outline}
    shadow = style.get("shadow")
    if (
        isinstance(shadow, bool)
        or not isinstance(shadow, (int, float))
        or float(shadow) < _SUBTITLE_STYLE_MIN_SHADOW
    ):
        return "REJECT", "subtitle_style_no_glow", {"shadow": shadow}
    if style.get("border_style") != 1:
        return "REJECT", "subtitle_style_border_style", {
            "border_style": style.get("border_style"),
        }
    alignment = style.get("alignment")
    margin_v = style.get("margin_v")
    if (
        alignment not in (2, 8)
        or isinstance(margin_v, bool)
        or not isinstance(margin_v, (int, float))
    ):
        return "REJECT", "subtitle_style_band", {
            "alignment": alignment,
            "margin_v": margin_v,
        }
    if alignment == 2:
        band_centre = float(play_res_y) - float(margin_v) - float(fontsize) / 2.0
    else:
        band_centre = float(margin_v) + float(fontsize) / 2.0
    band_fraction = band_centre / float(play_res_y)
    if not (_SUBTITLE_STYLE_BAND_LOW <= band_fraction <= _SUBTITLE_STYLE_BAND_HIGH):
        return "REJECT", "subtitle_style_band", {
            "band_fraction": round(band_fraction, 4),
        }
    if (
        _subtitle_style_colour(style.get("karaoke_colour"))
        != _SUBTITLE_STYLE_KARAOKE_CYAN
    ):
        return "REJECT", "subtitle_style_karaoke_colour", {
            "karaoke_colour": style.get("karaoke_colour"),
        }
    if cues is None:
        return "PENDING", "subtitle_style_cues_missing", {
            "cap_height_fraction": round(cap_fraction, 4),
            "band_fraction": round(band_fraction, 4),
        }
    if not isinstance(cues, list) or not cues:
        return "REJECT", "subtitle_style_no_cues", {}
    spans: list[tuple[float, float]] = []
    silence_check = "skipped — no silence map"
    if silence_spans is not None:
        spans = [
            (float(a), float(b))
            for a, b in silence_spans
            if float(b) > float(a)
        ]
        silence_check = f"checked {len(spans)} silent spans"
    previous_end: float | None = None
    for cue in cues:
        if not isinstance(cue, dict):
            return "REJECT", "subtitle_style_malformed_cue", {}
        text = _strip_ass_tags(str(cue.get("text") or ""))
        if not text.strip():
            return "REJECT", "subtitle_style_empty_cue", {}
        if "\\N" in text or "\n" in text or "\r" in text:
            return "REJECT", "subtitle_style_multi_line", {"text": text[:80]}
        plain = " ".join(text.split())
        if plain != plain.upper():
            return "REJECT", "subtitle_style_not_caps", {"text": plain[:80]}
        words = cue.get("words")
        if not isinstance(words, list) or not words:
            return "REJECT", "subtitle_style_no_karaoke_words", {"text": plain[:80]}
        start = cue.get("start")
        end = cue.get("end")
        if (
            isinstance(start, bool)
            or isinstance(end, bool)
            or not isinstance(start, (int, float))
            or not isinstance(end, (int, float))
            or float(end) <= float(start)
        ):
            return "REJECT", "subtitle_style_bad_cue_timing", {"text": plain[:80]}
        word_cursor = float(start)
        for word in words:
            if not isinstance(word, dict):
                return "REJECT", "subtitle_style_malformed_cue", {}
            w_start, w_end = word.get("start"), word.get("end")
            if (
                isinstance(w_start, bool)
                or isinstance(w_end, bool)
                or not isinstance(w_start, (int, float))
                or not isinstance(w_end, (int, float))
                or float(w_start) < float(start)
                or float(w_end) > float(end)
                or float(w_end) <= float(w_start)
                or float(w_start) < word_cursor
            ):
                return "REJECT", "subtitle_style_bad_karaoke_timing", {
                    "text": plain[:80],
                }
            word_cursor = float(w_end)
        if previous_end is not None and float(start) < previous_end:
            return "REJECT", "subtitle_style_phrase_overlap", {"text": plain[:80]}
        previous_end = float(end)
        for span_start, span_end in spans:
            if float(start) < span_end and float(end) > span_start:
                return "REJECT", "subtitle_style_cue_in_silence", {
                    "text": plain[:80],
                    "silent_span": [span_start, span_end],
                }
    return "PASS", "subtitle_style_pass", {
        "cap_height_fraction": round(cap_fraction, 4),
        "band_fraction": round(band_fraction, 4),
        "cue_count": len(cues),
        "silence_check": silence_check,
    }




def scene_text(record):
    """Render the record as the numbered beat lines the editorial expects."""
    lines = []
    for index, beat in enumerate(record.get("beats") or [], start=1):
        if isinstance(beat, dict) and beat.get("summary"):
            lines.append(f"{index}) {beat['summary']}")
    return "\n".join(lines)
