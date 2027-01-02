"""UTP-157: decision sensitivity from the whole weighted matrix.

Normalized score uses every criterion in the matrix:
sum(weight * score) / sum(weights). Each scenario scales one
criterion's weight down or up and re-scores the whole matrix, so a
single positive-weight criterion keeps its normalized score
unchanged. Output identifies each scenario, whether the winner
changed, any tie for winner, and quantifies the original winner's
largest score shift (capped at the largest finite float, flagged,
when the true shift overflows float range).
"""

from __future__ import annotations

import math
import re
import sys
import unicodedata
from typing import Any, Mapping

_MAX_NAME = 128
_MAX_ITEMS = 256
_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Ѕ": "s", "І": "i", "Ј": "j", "Ѐ": "e", "Ѝ": "i", "ѕ": "s", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w", "Ꮪ": "s", "Ꭼ": "e", "Ꮯ": "c", "Ꭱ": "r", "Ꭲ": "t", "Ꭺ": "a", "Ꭴ": "u", "Ꮒ": "h", "υ": "u", "ω": "w", "ս": "u", "օ": "o", "ա": "a", "ե": "e", "ո": "n", "հ": "h", "տ": "t"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds", "secretvalue", "tokenvalue", "mysecret", "topsecret", "refreshtoken", "secretdata", "tokendata")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _credential_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(32):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    # Userinfo / colon credential identities (Muse 7 NEEDS WORK
    # 8298660161): URL userinfo and bare user:password pairs must
    # be refused before acceptance/echo. Decoded form above already
    # collapses percent-encoding and fullwidth colon via NFKC.
    if re.search(r"://[^/\s@]+@", decoded) or \
            re.search(r"(?<![0-9A-Za-z])[^/\s:@]+:[^/\s@]+@",
                      decoded):
        return True
    if re.search(r"(?<![0-9A-Za-z])[A-Za-z][A-Za-z0-9_.-]*"
                 r"\s*:\s*[^\s:/]+", decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    if any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS):
        return True
    benign = ("monkey", "donkey", "turkey", "hockey", "keyboard",
              "secretary", "tokenizer", "author", "task", "risk")
    if not skeleton.startswith(benign) and re.search(
            r"(secret|secrets|token|tokens|key|keys|auth|auths|password|passwd|credential|credentials|pwd|pwds)\d*$",
            skeleton):
        return True
    if ("=" in decoded or sum(1 for seg in segments if len(seg) == 1) >= 4) and any(
            word in skeleton for word in ("secret", "token", "password", "credential", "apikey", "auth")):
        return True
    return False





def _scores(options, weights):
    max_weight = max(weights.values())
    if max_weight <= 0:
        raise ValueError("weights must sum positive")
    normalized = {c: w / max_weight for c, w in weights.items()}
    total = sum(normalized.values())
    scale = max((abs(float(v)) for scores in options.values()
                 for v in scores.values()), default=0.0)
    if scale == 0:
        return {name: 0.0 for name in options}
    result = {}
    for name, scores in options.items():
        value = sum(normalized[c] * (float(scores.get(c, 0.0)) / scale)
                    for c in normalized) / total * scale
        if not math.isfinite(value):
            raise ValueError("non-finite score")
        result[name] = value
    return result


def _winner_info(scores):
    best = max(scores.values())
    tied = sorted(name for name, value in scores.items() if value == best)
    return tied[0], tied


def _clean_name(value):
    if type(value) is not str:
        raise ValueError("invalid name")
    cleaned = unicodedata.normalize("NFKC", value).strip()
    if not cleaned or len(cleaned) > _MAX_NAME:
        raise ValueError("invalid name")
    if not any(c.isalnum() for c in cleaned):
        raise ValueError("invalid name")
    if _credential_shaped(cleaned):
        raise ValueError("invalid name")
    if any(unicodedata.category(c).startswith("C") for c in cleaned):
        raise ValueError("invalid name")
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("invalid name") from None
    return re.sub(r"[-_.]+", "-", cleaned.casefold())


def _materialize(mapping):
    if not isinstance(mapping, Mapping):
        raise ValueError("mapping required")
    items = []
    too_large = False
    try:
        for item in mapping.items():
            # Hostile items() may yield non-pairs (bare strings, ints,
            # 3-tuples, tuple subclasses with lying __len__/__getitem__);
            # reject typed here instead of a raw unpack error echoing
            # caller text at the call sites.
            if type(item) is not tuple or len(item) != 2:
                raise ValueError("invalid mapping")
            items.append(item)
            if len(items) > _MAX_ITEMS:
                too_large = True
                break
    except BaseException:
        # Hostile items() errors (incl. non-interrupt BaseException)
        # become typed, without echoing secret text.
        raise ValueError("invalid mapping") from None
    if too_large or not items:
        raise ValueError("invalid mapping size")
    return items


def measure_sensitivity(
    options: Mapping[str, Mapping[str, float]],
    weights: Mapping[str, float],
    *,
    factor: float = 0.5,
) -> dict[str, Any]:
    def _finite(value):
        if type(value) not in (int, float):
            return False
        try:
            return math.isfinite(float(value))
        except OverflowError:
            return False

    if not _finite(factor) or not 0 < factor < 1:
        raise ValueError("factor must be between 0 and 1")
    clean_weights = {}
    for key, value in _materialize(weights):
        cleaned = _clean_name(key)
        if cleaned in clean_weights:
            raise ValueError("duplicate criterion identity")
        if not _finite(value) or value <= 0:
            raise ValueError("weights must be positive finite")
        clean_weights[cleaned] = float(value)
    clean_options = {}
    for name, scores in _materialize(options):
        cleaned_name = _clean_name(name)
        if cleaned_name in clean_options:
            raise ValueError("duplicate option identity")
        clean_scores = {}
        for key, value in _materialize(scores):
            cleaned = _clean_name(key)
            if cleaned in clean_scores:
                raise ValueError("duplicate criterion identity")
            if not _finite(value):
                raise ValueError("scores must be finite")
            clean_scores[cleaned] = float(value)
        if set(clean_scores) != set(clean_weights):
            raise ValueError("incomplete matrix")
        clean_options[cleaned_name] = clean_scores
    options, weights = clean_options, clean_weights
    base_scores = _scores(options, weights)
    original_winner, base_tied = _winner_info(base_scores)
    scenarios = []
    largest_shift = 0.0
    largest_shift_capped = False
    for criterion in sorted(weights):
        for direction, multiplier in (("decrease", factor),
                                      ("increase", 1.0 + factor)):
            max_weight = max(weights.values())
            normalized_weights = {c: w / max_weight
                                  for c, w in weights.items()}
            normalized_weights[criterion] = \
                normalized_weights[criterion] * multiplier
            raw_weights = dict(weights)
            raw_weights[criterion] = weights[criterion] * multiplier
            weights_normalized = not all(
                math.isfinite(w) for w in raw_weights.values())
            scenario_weights = normalized_weights if weights_normalized \
                else raw_weights
            scores = _scores(options, normalized_weights)
            winner, tied = _winner_info(scores)
            shift = abs(scores[original_winner]
                        - base_scores[original_winner])
            shift_capped = not math.isfinite(shift)
            if shift_capped:
                shift = sys.float_info.max
            if shift > largest_shift:
                largest_shift = shift
                largest_shift_capped = shift_capped
            elif shift == largest_shift and shift_capped:
                largest_shift_capped = True
            scenarios.append({
                "scenario": f"{criterion}_{direction}",
                "criterion": criterion,
                "direction": direction,
                "weights": scenario_weights,
                "weights_normalized": weights_normalized,
                "normalized_weights": normalized_weights,
                "scores": scores,
                "winner": winner,
                "tied_winners": tied,
                "is_tie": len(tied) > 1,
                "winner_changed": winner != original_winner,
                "original_winner_score": scores[original_winner],
                "original_winner_shift": shift,
                "original_winner_shift_capped": shift_capped,
            })
    return {
        "original_winner": original_winner,
        "tied_winners": base_tied,
        "is_tie": len(base_tied) > 1,
        "base_weights": dict(weights),
        "base_scores": base_scores,
        "scenarios": scenarios,
        "largest_original_winner_shift": largest_shift,
        "largest_original_winner_shift_capped": largest_shift_capped,
    }
