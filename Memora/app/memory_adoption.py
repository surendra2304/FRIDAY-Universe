"""UTP-068: show an authorized agent actually adopts a shared memory.

Adoption means downstream use with a consumer receipt referencing the
exact retrieved item — a search hit alone is not adoption. Private
records and records not shared with the requesting agent are invisible
(decoys never surface); a removed/absent fact yields missing_evidence,
never an invented value.
"""
from __future__ import annotations

from typing import Any
import copy
import re
import unicodedata
import urllib.parse

_CRED_ROOTS = {
    "secret", "secrets", "token", "tokens", "password", "passwords",
    "passwd", "pwd", "apikey", "mnemonic", "passphrase", "passcode",
    "seed", "seedphrase", "otp", "pin", "masterkey", "privatekey",
    "keypair", "passkey", "session", "cookie", "credential",
    "credentials", "bearer", "jwt", "key", "auth", "recoveryphrase",
    "refreshtoken", "accesstoken",
}
_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"})


_COMPOUND_SUFFIXES = {
    "value", "values", "code", "codes", "id", "ids", "key", "keys",
    "token", "tokens", "secret", "secrets", "password", "passwords",
    "passwd", "pwd", "hash", "phrase", "word", "string", "text",
    "data", "field", "name", "type", "x",
}
_COMPOUND_PREFIXES = ("the", "my", "your", "our", "a", "an", "api")


def _root_compound(form: str) -> bool:
    """Root compounds: secretvalue, otpcode, sessionid, thesecret.

    Benign lookalikes stay clean: secretary (secret+ary), tokenizer
    (token+izer), monkey/keyboard (no credential prefix/suffix pair),
    author (auth+or).
    """
    if form in ("secretary", "tokenizer", "monkey", "keyboard", "author"):
        return False
    for prefix in _COMPOUND_PREFIXES:
        if form.startswith(prefix) and len(form) > len(prefix):
            rest = form[len(prefix):]
            if rest in _CRED_ROOTS or _root_compound(rest):
                return True
    for root in _CRED_ROOTS:
        if form.startswith(root) and len(form) > len(root):
            remainder = form[len(root):].rstrip("0123456789")
            if remainder in _COMPOUND_SUFFIXES or remainder in _CRED_ROOTS:
                return True
        if form.endswith(root) and len(form) > len(root):
            prefix = form[:-len(root)]
            if prefix in _CRED_ROOTS or prefix in _COMPOUND_PREFIXES:
                return True
    return False


def _credential_shaped(value: str) -> bool:
    text = value
    for _ in range(3):
        decoded = urllib.parse.unquote(text)
        if decoded == text:
            break
        text = decoded
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in unicodedata.normalize("NFKD", text)
                   if not unicodedata.combining(c))
    low = text.lower()
    if ":" in low or "://" in low:
        return True
    if re.search(r"\b(ghp|gho|github_pat|sk|akia|xox[baprs])[-_]", low):
        return True
    tokens = [t for t in re.split(r"[^a-z0-9]+", low) if t]
    joined = "".join(tokens)
    candidates = tokens + [joined]
    for cand in candidates:
        forms = {cand, cand.translate(_LEET)}
        for form in forms:
            if form in _CRED_ROOTS:
                return True
            for root in _CRED_ROOTS:
                if form.startswith(root) and form[len(root):].isdigit():
                    return True
                if form.startswith("my" + root):
                    return True
            if _root_compound(form):
                return True
    # dotted/spaced single letters: s.e.c.r.e.t
    if joined.translate(_LEET) in _CRED_ROOTS:
        return True
    return False



class MemoryAdoptionStore:
    def __init__(self) -> None:
        self._records: dict[str, dict[str, Any]] = {}

    def put(self, memory_id: str, *, owner: str, scope: str, key: str,
            value: Any, allowed_agents: set[str] | None = None) -> None:
        def _clean(v):
            return v.strip() if isinstance(v, str) and v.strip() else None
        memory_id, owner, key = _clean(memory_id), _clean(owner), _clean(key)
        if any(v and _credential_shaped(v) for v in (memory_id, owner, key)):
            raise ValueError("invalid memory record")
        scope = scope.strip().upper() if isinstance(scope, str) else None
        if not memory_id or not owner or not key or scope not in ("PRIVATE", "SHARED", "UNIVERSAL"):
            raise ValueError("invalid memory record")
        if memory_id in self._records:
            raise ValueError("memory_id already exists")
        if isinstance(allowed_agents, (str, bytes)):
            raise ValueError("allowed_agents must be a collection of strings")
        try:
            agents = {_clean(a) for a in (allowed_agents or set())}
        except TypeError:
            raise ValueError("allowed_agents must be a collection of strings")
        if None in agents or any(_credential_shaped(a) for a in agents):
            raise ValueError("allowed_agents must be non-blank strings")
        self._records[memory_id] = {
            "memory_id": memory_id, "owner": owner, "scope": scope,
            "key": key, "value": copy.deepcopy(value),
            "allowed_agents": agents}

    def remove(self, memory_id: str) -> None:
        self._records.pop(memory_id, None)

    def adopt(self, *, agent_id: str, key: str) -> dict[str, Any]:
        agent_id = agent_id.strip() if isinstance(agent_id, str) else agent_id
        key = key.strip() if isinstance(key, str) else key
        if not isinstance(agent_id, str) or not agent_id or not isinstance(key, str) or not key:
            return {"status": "missing_evidence", "value": None,
                    "receipt": {"consumer": None, "key": None, "memory_id": None}}
        if _credential_shaped(agent_id) or _credential_shaped(key):
            return {"status": "missing_evidence", "value": None,
                    "receipt": {"consumer": None, "key": None, "memory_id": None}}
        # exact SHARED grant precedence over UNIVERSAL
        records = sorted(self._records.values(), key=lambda r: 0 if r["scope"] == "SHARED" else 1)
        for record in records:
            if record["key"] != key:
                continue
            permitted = (
                record["owner"] == agent_id
                or record["scope"] == "UNIVERSAL"
                or (record["scope"] == "SHARED"
                    and agent_id in record["allowed_agents"]))
            if not permitted:
                continue
            return {
                "status": "adopted",
                "value": copy.deepcopy(record["value"]),
                "receipt": {"memory_id": record["memory_id"],
                            "consumer": agent_id, "key": key,
                            "scope": record["scope"]},
            }
        return {"status": "missing_evidence", "value": None,
                "receipt": {"consumer": agent_id, "key": key,
                            "memory_id": None}}
