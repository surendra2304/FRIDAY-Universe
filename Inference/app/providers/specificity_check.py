"""UTP-272: deterministic specificity check for overlapping categories.

Local benign fixture phrases only; tool invocation disabled, nothing
is dispatched. Each category scores by its specific multi-word
signals, which outweigh incidental shared single words, so the
specific category wins overlaps. When the top two specific scores
tie, the typed outcome is a clarification request rather than a
misroute. Outputs are repeatable: same input, same category and
reason metadata, every run.
"""

from __future__ import annotations

import re, unicodedata, urllib.parse as _up
from typing import Any

# Specific phrases weigh 3; incidental shared words weigh 1.
_SIGNALS: dict[str, dict[str, int]] = {
    "fleet_status": {"fleet status": 3, "agent health": 3,
                     "status": 1, "fleet": 1},
    "memory": {"remember this": 3, "recall memory": 3,
               "memory": 1, "remember": 1},
    "build": {"build the": 3, "write code": 3,
              "build": 1, "code": 1},
    "content": {"write a poem": 3, "draft content": 3,
                "write": 1, "content": 1},
}


def classify(text: str) -> dict[str, Any]:
    if type(text) is not str or len(text) > 10000 or text != text.strip():
        return {"status": "clarification_needed", "category": None,
                "scores": {category: 0 for category in _SIGNALS},
                "dispatched": False, "reason": "ambiguous_or_no_specific_signal"}
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return {"status": "clarification_needed", "category": None,
                "scores": {category: 0 for category in _SIGNALS},
                "dispatched": False, "reason": "ambiguous_or_no_specific_signal"}
    _skeleton = re.sub(r"[^a-z0-9]+", "", _up.unquote(unicodedata.normalize("NFKC", text)).casefold())
    if any(marker in _skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential")) or _skeleton in ("key","auth","pwd") or not any(unicodedata.category(ch).startswith(("L","N")) for ch in text):
        return {"status": "clarification_needed", "category": None,
                "scores": {category: 0 for category in _SIGNALS},
                "dispatched": False, "reason": "ambiguous_or_no_specific_signal"}
    lowered = " " + re.sub(r"[^a-z0-9]+", " ", text.lower()).strip() + " "
    if any(neg in lowered for neg in (" do not ", " don t ", " never ")):
        return {"status": "clarification_needed", "category": None,
                "scores": {category: 0 for category in _SIGNALS},
                "dispatched": False, "reason": "ambiguous_or_no_specific_signal"}
    scores = {
        category: sum(weight for phrase, weight in signals.items()
                      if f" {phrase} " in lowered)
        for category, signals in _SIGNALS.items()
    }
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    top_category, top_score = ranked[0]
    second_score = ranked[1][1]
    if top_score == 0 or top_score == second_score:
        return {"status": "clarification_needed", "category": None,
                "scores": scores, "dispatched": False,
                "reason": "ambiguous_or_no_specific_signal"}
    return {"status": "classified", "category": top_category,
            "scores": scores, "dispatched": False,
            "reason": "specific_signal_wins"}
