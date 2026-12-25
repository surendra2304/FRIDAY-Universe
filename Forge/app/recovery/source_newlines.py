"""UTP-147: preserve real source newlines without changing intended
literals.

Some producers emit Python source with literal ``\\n`` two-character
sequences where structural newlines belong, mixed with real newlines
and with intentionally escaped literals inside strings.  Wholesale
unescaping rewrites those intended literals too.

This repair is narrower and honest:

- source that already parses is returned byte-identical: real
  newlines and intended literals are untouched;
- otherwise, only literal ``\\n`` sequences *outside* string literals
  become real newlines; ``\\n`` (and every other escape) inside a
  string stays exactly as written, and existing real newlines are
  preserved as-is;
- the candidate must parse to be returned as repaired;
- invalid or ambiguous source (still unparseable, unterminated
  string) fails honestly: no repaired source, ``parsed`` is False,
  and ``tests_passed`` is never marked True by this repair.
"""

from __future__ import annotations

import ast
import io
import re
import tokenize
from dataclasses import dataclass


MAX_SOURCE_CHARS = 1000000
_CODE_LIKE = re.compile(
    r"^\s*(?:[A-Za-z_][\w.]*\s*(?:=|\(|:)|"
    r"(?:def|class|import|from|return|if|for|while)\b)")


@dataclass(frozen=True)
class SourceNewlineRepair:
    status: str  # "already_valid" | "repaired" | "failed"
    source: str | None
    parsed: bool
    tests_passed: bool = False
    error: str | None = None
    structural_newlines_restored: int = 0

    def __post_init__(self):
        # This repair never runs tests; a receipt claiming otherwise
        # is forged and cannot be constructed.
        if self.tests_passed:
            raise ValueError("tests_passed cannot be claimed by this repair")


def _parses(source: str) -> str | None:
    """None when source parses, else the syntax error message."""
    try:
        compile(source, "<utp-147>", "exec")
    except SyntaxError as exc:
        return f"{exc.msg} (line {exc.lineno})"
    except (UnicodeEncodeError, ValueError):
        return "source contains unencodable characters"
    return None


def _restore_structural_newlines(source: str, restore_in_comments: bool = False) -> tuple[str, int] | None:
    """Turn literal \\n outside strings into real newlines.

    Returns None on an unterminated string (ambiguous: guessing where
    the literal ends could change intended content).  Triple-quoted
    strings are tracked so their real newlines and escapes survive.
    """
    out: list[str] = []
    restored = 0
    i = 0
    end = len(source)
    quote: str | None = None  # active quote delimiter, e.g. '"' or '"""'
    in_comment = False
    while i < end:
        if in_comment:
            if source[i] == "\n":
                in_comment = False
                out.append("\n"); i += 1; continue
            if restore_in_comments and source.startswith("\\n", i):
                out.append("\n"); restored += 1; i += 2
                in_comment = False
                continue
            out.append(source[i]); i += 1; continue
        if quote is not None:
            if source.startswith(quote, i):
                out.append(quote)
                i += len(quote)
                quote = None
                continue
            ch = source[i]
            out.append(ch)
            i += 1
            if ch == "\\" and i < end:
                # Intended escape inside a literal: keep both chars.
                out.append(source[i])
                i += 1
            elif ch == "\n" and len(quote) == 1:
                return None  # unterminated single-line string: ambiguous
            continue
        if source.startswith('"""', i) or source.startswith("'''", i):
            quote = source[i : i + 3]
            out.append(quote)
            i += 3
            continue
        ch = source[i]
        if ch == "#":
            in_comment = True
            out.append(ch); i += 1; continue
        if ch in "\"'":
            quote = ch
            out.append(ch)
            i += 1
            continue
        if ch == "\\" and i + 1 < end and source[i + 1] == "n":
            out.append("\n")
            restored += 1
            i += 2
            continue
        out.append(ch)
        i += 1
    if quote is not None:
        return None
    return "".join(out), restored


def _comment_swallows_code(source: str) -> bool:
    """True when a comment holds literal \\n followed by code-like text."""
    try:
        tokens = tokenize.generate_tokens(io.StringIO(source).readline)
        for tok in tokens:
            if tok.type == tokenize.COMMENT and "\\n" in tok.string:
                after = tok.string.split("\\n", 1)[1]
                if _CODE_LIKE.search(after):
                    return True
    except (tokenize.TokenError, SyntaxError, UnicodeEncodeError, ValueError):
        return False
    return False


def repair_source_newlines(source: str) -> SourceNewlineRepair:
    if type(source) is not str:
        return SourceNewlineRepair(
            status="failed", source=None, parsed=False,
            error="source is not text",
        )
    if len(source) > MAX_SOURCE_CHARS:
        return SourceNewlineRepair(
            status="failed", source=None, parsed=False,
            error="source too large",
        )
    error = _parses(source)
    if error is None:
        # A comment holding literal \n followed by code-like text
        # swallows that code, whether or not other statements exist:
        # never certify already_valid. Repair it, or fail ambiguous
        # when the swallowed text is itself invalid.
        if _comment_swallows_code(source):
            restored_result = _restore_structural_newlines(
                source, restore_in_comments=True)
            if restored_result is not None:
                candidate, restored = restored_result
                if restored and _parses(candidate) is None:
                    return SourceNewlineRepair(
                        status="repaired", source=candidate, parsed=True,
                        structural_newlines_restored=restored)
            return SourceNewlineRepair(
                status="failed", source=None, parsed=False,
                error="ambiguous source: code swallowed by comment",
            )
        return SourceNewlineRepair(
            status="already_valid", source=source, parsed=True
        )
    if "\\n" not in source:
        return SourceNewlineRepair(
            status="failed", source=None, parsed=False, error=error
        )
    restored_result = _restore_structural_newlines(source)
    if restored_result is None:
        return SourceNewlineRepair(
            status="failed", source=None, parsed=False,
            error="ambiguous source: unterminated string literal",
        )
    candidate, restored = restored_result
    if restored == 0:
        return SourceNewlineRepair(
            status="failed", source=None, parsed=False, error=error
        )
    candidate_error = _parses(candidate)
    if candidate_error is not None:
        return SourceNewlineRepair(
            status="failed", source=None, parsed=False,
            error=candidate_error,
            structural_newlines_restored=restored,
        )
    return SourceNewlineRepair(
        status="repaired", source=candidate, parsed=True,
        structural_newlines_restored=restored,
    )
