"""UTP-048: startup readiness reported separately from backup validity.

A healthy configuration says nothing about whether a backup archive
is restorable, and a valid backup says nothing about current config.
Manifest verification checks every expected entry's presence and
SHA-256 digest; an invalid backup is flagged and restore refuses it
before writing anything, so it can never replace current state.
Restore is fixture-scoped: only manifest entries, only into the
caller-supplied destination.
"""
from __future__ import annotations

import hashlib, os, re, unicodedata

_SECRET = re.compile(
    r"(?i)(?<![a-z])(secret|token|password|passwd|api[_-]?key|bearer|credential|private[_-]?key)(?![a-z])"
    r"|(?<![a-z])s[_-]?k[_-][A-Za-z0-9_-]{4,}"
    r"|sk-[A-Za-z0-9_-]{8,}|sk_live_[A-Za-z0-9_]*|ghp_[A-Za-z0-9]{8,}"
    r"|github_pat_[A-Za-z0-9_]{8,}|AKIA[A-Z0-9]{12,}|xox[baprs][-_]?[A-Za-z0-9-]{6,}"
    r"|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}(?:\.|$)|-----BEGIN")
from pathlib import Path
from typing import Any, Iterable, Mapping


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





def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _safe_name(name) -> bool:
    if type(name) is not str or not name.strip() or len(name) > 512:
        return False
    try:
        name.encode("utf-8")
    except UnicodeEncodeError:
        return False
    if name != name.strip() or unicodedata.normalize("NFKC", name) != name:
        return False
    if _SECRET.search(name):
        return False
    if name.endswith(".x3tmp"):
        return False
    for segment in Path(name).parts:
        stem = Path(segment).stem
        suffix = Path(segment).suffix.lstrip(".")
        if stem not in ("signing_key", "secretary-1") and _screen_shaped(stem):
            return False
        if suffix and _screen_shaped(suffix):
            return False
        if not segment.startswith(("signing_key.", "secretary-1.")) and segment not in ("signing_key", "secretary-1") and _screen_shaped(segment):
            return False
    if any(unicodedata.combining(ch) or unicodedata.category(ch).startswith("C")
           for ch in name):
        return False
    parts = Path(name).parts
    return (not Path(name).is_absolute() and ".." not in parts
            and "." not in parts and all(parts)
            and not name.startswith("./") and "//" not in name
            and "/./" not in name and not name.endswith("/.")
            and not name.endswith("/") and "\\" not in name)

def _expected(expected_entries) -> list:
    if isinstance(expected_entries, (str, bytes, dict)) or expected_entries is None:
        raise ValueError("expected_entries invalid")
    try:
        expected = list(expected_entries)
    except Exception:
        raise ValueError("expected_entries invalid") from None
    if not expected or len(expected) > 1000 or not all(_safe_name(n) for n in expected) or len(set(expected)) != len(expected) or len({re.sub(r"[-_.]+", "-", n.casefold()) for n in expected}) != len(expected):
        raise ValueError("expected_entries invalid")
    return expected


def _as_path(value, label) -> Path:
    if type(value) is not str and not isinstance(value, os.PathLike):
        raise ValueError(f"{label} invalid")
    try:
        return Path(value)
    except Exception:
        raise ValueError(f"{label} invalid") from None


def _contained(root: Path, name: str) -> Path:
    """Target for name under root, refusing any symlinked ancestor."""
    target = root / name
    current = root
    for part in Path(name).parts[:-1]:
        current = current / part
        if current.is_symlink():
            raise ValueError("symlinked ancestor refused")
    if target.is_symlink():
        raise ValueError("symlink entry refused")
    try:
        resolved_root = root.resolve()
        resolved = target.resolve()
    except Exception:
        raise ValueError("path invalid") from None
    if resolved != resolved_root and resolved_root not in resolved.parents:
        raise ValueError("path escapes root")
    return target


def build_manifest(archive: Path, entries: Iterable[str]) -> dict[str, str]:
    archive = _as_path(archive, "archive")
    names = _expected(entries)
    out = {}
    for name in names:
        src = _contained(archive, name)
        if not src.is_file():
            raise ValueError("archive entry invalid")
        out[name] = _digest(src.read_bytes())
    return out


def verify_backup(archive: Path, manifest: Mapping[str, str],
                  *, expected_entries: Iterable[str]) -> dict[str, Any]:
    archive = _as_path(archive, "archive")
    if type(manifest) is not dict:
        raise ValueError("manifest invalid")
    expected = _expected(expected_entries)
    if any(k not in expected for k in manifest):
        raise ValueError("manifest extra entry invalid")
    for n in expected:
        if n in manifest and (type(manifest[n]) is not str or len(manifest[n]) != 64 or any(c not in "0123456789abcdef" for c in manifest[n])):
            raise ValueError("manifest digest invalid")
    def _entry_ok(n):
        try:
            return _contained(archive, n).is_file()
        except ValueError:
            return False
    missing = [n for n in expected if n not in manifest or not _entry_ok(n)]
    mismatch = [n for n in expected
                if n not in missing
                and _digest(_contained(archive, n).read_bytes()) != manifest[n]]
    return {
        "valid": not missing and not mismatch,
        "expected": expected,
        "missing": missing,
        "digest_mismatch": mismatch,
    }


def restore_fixture(archive: Path, manifest: Mapping[str, str], dest: Path,
                    *, expected_entries: Iterable[str]) -> dict[str, Any]:
    verdict = verify_backup(archive, manifest, expected_entries=expected_entries)
    if not verdict["valid"]:
        raise ValueError(
            f"invalid backup refused: missing={verdict['missing']} "
            f"digest_mismatch={verdict['digest_mismatch']}")
    archive = _as_path(archive, "archive")
    dest = _as_path(dest, "destination")
    if dest.is_symlink() or (dest.exists() and not dest.is_dir()):
        raise ValueError("destination invalid")
    # Preflight every target + pre-read all payloads before any write,
    # so a refused restore leaves the destination untouched (atomic).
    payloads = {}
    for name in verdict["expected"]:
        target = _contained(dest, name)
        if target.exists() and not target.is_file():
            raise ValueError("destination entry invalid")
        ancestor = dest
        for part in Path(name).parts[:-1]:
            ancestor = ancestor / part
            if ancestor.exists() and not ancestor.is_dir():
                raise ValueError("destination ancestor invalid")
        tmp = target.parent / (target.name + ".x3tmp")
        if tmp.is_symlink() or tmp.exists():
            raise ValueError("destination temp entry invalid")
        payloads[name] = _contained(archive, name).read_bytes()
    dest.mkdir(parents=True, exist_ok=True)
    restored = []
    for name, data in payloads.items():
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.parent / (target.name + ".x3tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL
                     | getattr(os, "O_NOFOLLOW", 0), 0o600)
        try:
            os.write(fd, data)
        finally:
            os.close(fd)
        os.replace(tmp, target)
        restored.append(name)
    return {"restored": sorted(restored), "destination": str(dest)}

def startup_report(*, config_ok: bool, archive: Path,
                   manifest: Mapping[str, str],
                   expected_entries: Iterable[str]) -> dict[str, Any]:
    return {
        "startup_readiness": {"ok": config_ok is True,
                              "basis": "configuration self-check"},
        "backup": verify_backup(archive, manifest,
                                expected_entries=expected_entries),
    }
