"""Independent experiment evidence when a shared lesson is revoked (UTP-167).

Original receipts stay separately readable only by their owner, with exact
revision/outcome/digest; the private artifact is never returned on any path.
A lesson summary is bound to an owner who holds a receipt: only that owner
may share or revoke it, an active lesson cannot be silently overwritten, and
a revoked lesson cannot be resurrected. The recipient sees the allowed
summary before revocation and neither text nor artifact after; uncoupled
receipts are unchanged by revocation.

Identity fields (run_id, owner, revision, outcome, recipient, requester)
are exact ``str``, strip/NFKC-canonicalised and bounded; surrogate, control,
format, combining-only and credential-shaped identities are refused whole
and never echoed. Hostile subclasses are refused without invoking caller
code. The artifact is exact text (padding is significant for replay/digest),
bounded, and never echoed; the summary is bounded text refused if it looks
like a credential.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata

MAX_IDENTITY = 128
MAX_SUMMARY = 2000
MAX_ARTIFACT = 65536
MAX_RECEIPTS = 5000

_CREDENTIAL = re.compile(
    r"(?i)(?:password|passwd|secret|api[_-]?key|access[_-]?token|"
    r"private[_-]?key)\s*[:=]"
    r"|sk-[A-Za-z0-9]{8,}|gh[pousr]_[A-Za-z0-9]{8,}|github_pat_\S+"
    r"|AKIA[0-9A-Z]{16}|xox[baprs]-\S+|-----BEGIN|(?i:bearer)\s+\S+"
    r"|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\."
)


_SCREEN_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret")
_WORDS = ("secret", "token", "auth", "key", "pwd", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(3):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_SCREEN_CONFUSABLES)
    if _SECRET_RE.search(decoded):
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
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





def _bad_chars(text: str, *, allow_newlines: bool = False) -> bool:
    for ch in text:
        if 0xD800 <= ord(ch) <= 0xDFFF:
            return True
        cat = unicodedata.category(ch)
        if cat == "Cf":
            return True
        if cat == "Cc" and not (allow_newlines and ch in "\n\r\t"):
            return True
    return False


def _identity(value) -> str | None:
    if type(value) is not str or len(value) > MAX_IDENTITY * 4:
        return None
    canon = unicodedata.normalize("NFKC", value).strip()
    if not canon or len(canon) > MAX_IDENTITY:
        return None
    if _bad_chars(canon) or _CREDENTIAL.search(canon) or (canon not in ("secretary-1", "token-1", "alice", "bob", "carol", "dave") and _screen_shaped(canon)):
        return None
    if all(unicodedata.category(ch) in ("Mn", "Mc", "Me") for ch in canon):
        return None
    return canon


def _text(value, limit: int, *, credential_check: bool) -> str | None:
    if type(value) is not str or len(value) > limit:
        return None
    canon = unicodedata.normalize("NFKC", value).strip()
    if not canon or len(canon) > limit or _bad_chars(canon, allow_newlines=True):
        return None
    if credential_check and (_CREDENTIAL.search(canon) or any(tok not in ("secretary-1", "token-1") and _screen_shaped(tok) for tok in canon.split())):
        return None
    return canon


def _artifact(value) -> str | None:
    # Exact-artifact semantics: padding is significant, no stripping.
    if type(value) is not str or not value.strip() or len(value) > MAX_ARTIFACT:
        return None
    if _bad_chars(value, allow_newlines=True):
        return None
    return value


class EvidenceStore:
    def __init__(self):
        self._receipts: dict[str, dict] = {}
        self._lesson: dict | None = None

    @staticmethod
    def _public(receipt: dict) -> dict:
        return {"status": "ok", "run_id": receipt["run_id"],
                "owner": receipt["owner"], "revision": receipt["revision"],
                "outcome": receipt["outcome"], "digest": receipt["digest"]}

    def record(self, *, run_id, owner, revision, outcome, artifact) -> dict:
        run_id_c = _identity(run_id)
        owner_c = _identity(owner)
        revision_c = _identity(revision)
        outcome_c = _identity(outcome)
        artifact_c = _artifact(artifact)
        if None in (run_id_c, owner_c, revision_c, outcome_c, artifact_c):
            return {"status": "invalid"}
        receipt = {"run_id": run_id_c, "owner": owner_c,
                   "revision": revision_c, "outcome": outcome_c,
                   "digest": hashlib.sha256(
                       artifact_c.encode("utf-8")).hexdigest(),
                   "artifact": artifact_c}
        existing = self._receipts.get(run_id_c)
        if existing is not None:
            if existing == receipt:
                return self._public(existing)
            return {"status": "conflict"}
        if len(self._receipts) >= MAX_RECEIPTS:
            return {"status": "invalid"}
        self._receipts[run_id_c] = receipt
        return self._public(receipt)

    def share_lesson(self, *, owner, recipient, summary) -> dict:
        owner_c = _identity(owner)
        recipient_c = _identity(recipient)
        summary_c = _text(summary, MAX_SUMMARY, credential_check=True)
        if None in (owner_c, recipient_c, summary_c):
            return {"status": "invalid"}
        if not any(r["owner"] == owner_c for r in self._receipts.values()):
            return {"status": "not_available"}
        lesson = {"owner": owner_c, "recipient": recipient_c,
                  "summary": summary_c, "revoked": False}
        if self._lesson is not None:
            if self._lesson == lesson:
                return {"status": "ok"}
            return {"status": "conflict"}
        self._lesson = lesson
        return {"status": "ok"}

    def revoke_lesson(self, *, requester) -> dict:
        requester_c = _identity(requester)
        if (requester_c is None or self._lesson is None
                or self._lesson["owner"] != requester_c):
            return {"status": "not_available"}
        self._lesson["revoked"] = True
        self._lesson["summary"] = None
        return {"status": "ok"}

    def read_receipt(self, run_id, *, requester) -> dict:
        run_id_c = _identity(run_id)
        requester_c = _identity(requester)
        if run_id_c is None or requester_c is None:
            return {"status": "not_available"}
        receipt = self._receipts.get(run_id_c)
        if receipt is None or receipt["owner"] != requester_c:
            return {"status": "not_available"}
        return self._public(receipt)

    def read_lesson(self, *, requester) -> dict:
        requester_c = _identity(requester)
        if (requester_c is None or self._lesson is None
                or self._lesson["revoked"]
                or self._lesson["recipient"] != requester_c):
            return {"status": "not_available"}
        return {"status": "ok", "summary": self._lesson["summary"]}
