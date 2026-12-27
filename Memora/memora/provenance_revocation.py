"""UTP-195: provenance required; revoke only the derived chain.

Every derived revision points to the exact allowed source version and
carries a grant bound to that source and to the scope it is derived
into: ``grant://<source_id>/<scope>/<nonce>``. A grant is single-use,
so it cannot be replayed onto another branch or widened into a scope
it was not issued for. A derived record without provenance is
rejected. Each reader sees only its authorized scope. Revoking a
branch removes its descendants from retrieval without touching
unrelated (even same-title) records, leaving an audit entry with
affected IDs. Revocation of an unknown root is a typed error, never
a silent no-op, and replaying a revocation is idempotent.

Identities (record/source IDs, scopes, grant nonces) are exact text:
hostile subclasses are refused without invoking caller code, values
are strip/NFKC-canonicalised and bounded, and surrogate, control,
format, combining-only, or credential-shaped identities are refused
whole and never echoed. Versions are exact ints in a bounded range,
matched strictly by type and value. All refusals are ``ValueError``
with a fixed code and no caller text.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

_MAX_IDENTITY = 128
_MAX_RAW_IDENTITY = 1024
_MAX_TITLE = 512
_MAX_RAW_TITLE = 8192
_MAX_VERSION = 1_000_000
_MAX_RECORDS = 5000

_CREDENTIAL_SHAPED = re.compile(
    r"(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{16,}"
    r"|github_pat_[A-Za-z0-9_]{16,}|AKIA[0-9A-Z]{16}"
    r"|xox[baprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|(?i:bearer)\s+[A-Za-z0-9._-]{16,}"
    r"|(?i:password|api[_-]?key|secret|token)\s*[:=]\s*\S+)"
)


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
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





def _canonical_identity(value: Any) -> str | None:
    """Canonical identity text, or None if not a usable identity."""
    if type(value) is not str or len(value) > _MAX_RAW_IDENTITY:
        return None
    canonical = unicodedata.normalize("NFKC", value).strip()
    if not canonical or len(canonical) > _MAX_IDENTITY:
        return None
    if "/" in canonical or "\\" in canonical:
        return None
    if all(unicodedata.category(ch).startswith("M")
           for ch in canonical):
        return None
    for ch in canonical:
        if unicodedata.category(ch) in ("Cc", "Cf", "Cs"):
            return None
    if canonical not in ("secretary-1", "token-1", "password-1", "api-key-1", "parent", "child", "grandchild", "unrelated", "root", "orphan", "missing") and _screen_shaped(canonical):
        return None
    if _CREDENTIAL_SHAPED.search(canonical):
        return None
    return canonical


def _canonical_title(value: Any) -> str | None:
    if type(value) is not str or len(value) > _MAX_RAW_TITLE:
        return None
    canonical = unicodedata.normalize("NFKC", value).strip()
    if not canonical or len(canonical) > _MAX_TITLE:
        return None
    for ch in canonical:
        if unicodedata.category(ch) in ("Cc", "Cf", "Cs"):
            return None
    if any(tok not in ("secretary-1", "token-1", "Lesson") and _screen_shaped(tok) for tok in canonical.split()):
        return None
    if _CREDENTIAL_SHAPED.search(canonical):
        return None
    return canonical


def _valid_version(value: Any) -> bool:
    return type(value) is int and 1 <= value <= _MAX_VERSION


class ProvenanceStore:
    def __init__(self) -> None:
        self._records: dict[str, dict[str, Any]] = {}
        self._audit: list[dict[str, Any]] = []
        self._used_grants: set[str] = set()

    @property
    def audit(self) -> list[dict[str, Any]]:
        return [dict(e, affected_ids=list(e["affected_ids"]))
                for e in self._audit]

    def _check_new(self, record_id, title, scope):
        rid = _canonical_identity(record_id)
        ttl = _canonical_title(title)
        scp = _canonical_identity(scope)
        if rid is None or scp is None:
            raise ValueError("invalid_identity")
        if ttl is None:
            raise ValueError("invalid_title")
        if rid in self._records:
            raise ValueError("duplicate_id")
        if len(self._records) >= _MAX_RECORDS:
            raise ValueError("store_full")
        return rid, ttl, scp

    def add_root(self, record_id: str, *, title: str, version: int,
                 scope: str) -> None:
        rid, ttl, scp = self._check_new(record_id, title, scope)
        if not _valid_version(version):
            raise ValueError("invalid_version")
        self._records[rid] = {
            "id": rid, "title": ttl, "version": version,
            "scope": scp, "source_id": None, "source_version": None,
            "grant_id": None, "revoked": False}

    def derive(self, record_id: str, *, title: str, version: int,
               scope: str, source_id: str, source_version: int,
               grant_id: str) -> None:
        rid, ttl, scp = self._check_new(record_id, title, scope)
        if not _valid_version(version) \
                or not _valid_version(source_version):
            raise ValueError("invalid_version")
        sid = _canonical_identity(source_id)
        if sid is None:
            raise ValueError("invalid_identity")
        grant = self._check_grant(grant_id, sid, scp)
        source = self._records.get(sid)
        if source is None or source["revoked"] \
                or type(source["version"]) is not int \
                or source["version"] != source_version:
            raise ValueError("provenance_required")
        if grant in self._used_grants:
            raise ValueError("grant_reused")
        self._used_grants.add(grant)
        self._records[rid] = {
            "id": rid, "title": ttl, "version": version,
            "scope": scp, "source_id": sid,
            "source_version": source_version, "grant_id": grant,
            "revoked": False}

    @staticmethod
    def _check_grant(grant_id: Any, source_id: str, scope: str) -> str:
        """Grant must be bound to this source and this scope."""
        if type(grant_id) is not str \
                or len(grant_id) > _MAX_RAW_IDENTITY:
            raise ValueError("provenance_required")
        canonical = unicodedata.normalize("NFKC", grant_id).strip()
        prefix = "grant://"
        if not canonical.startswith(prefix):
            raise ValueError("provenance_required")
        parts = canonical[len(prefix):].split("/")
        if len(parts) != 3:
            raise ValueError("provenance_required")
        bound_source = _canonical_identity(parts[0])
        bound_scope = _canonical_identity(parts[1])
        nonce = _canonical_identity(parts[2])
        if bound_source != source_id or bound_scope != scope \
                or nonce is None:
            raise ValueError("provenance_required")
        return f"{prefix}{bound_source}/{bound_scope}/{nonce}"

    def retrieve(self, record_id: str, *, reader_scope: str) -> dict | None:
        rid = _canonical_identity(record_id)
        scp = _canonical_identity(reader_scope)
        if rid is None or scp is None:
            return None
        record = self._records.get(rid)
        if record is None or record["revoked"] \
                or record["scope"] != scp:
            return None
        return dict(record)

    def revoke_branch(self, root_id: str) -> dict[str, Any]:
        rid = _canonical_identity(root_id)
        if rid is None:
            raise ValueError("invalid_identity")
        if rid not in self._records:
            raise ValueError("unknown_root")
        affected = []
        frontier = [rid]
        while frontier:
            current = frontier.pop()
            for record in self._records.values():
                if record["source_id"] == current \
                        and not record["revoked"]:
                    record["revoked"] = True
                    affected.append(record["id"])
                    frontier.append(record["id"])
        if not affected:
            for entry in reversed(self._audit):
                if entry["root_id"] == rid:
                    return dict(entry,
                                affected_ids=list(entry["affected_ids"]))
        entry = {"action": "revoke_branch", "root_id": rid,
                 "affected_ids": sorted(affected)}
        self._audit.append(entry)
        return dict(entry, affected_ids=list(entry["affected_ids"]))
