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
        # is forged and cannot be constructed. Fields must also be
        # internally consistent: repaired/already_valid receipts carry
        # parseable source, failed receipts carry none.
        if self.tests_passed:
            raise ValueError("tests_passed cannot be claimed by this repair")
        if self.status not in ("already_valid", "repaired", "failed"):
            raise ValueError("unknown repair status")
        if type(self.parsed) is not bool:
            raise ValueError("parsed must be bool")
        if type(self.structural_newlines_restored) is not int or not 0 <= self.structural_newlines_restored <= 1000000:
            raise ValueError("restored count invalid")
        if self.status == "already_valid" and self.structural_newlines_restored != 0:
            raise ValueError("already_valid cannot claim restorations")
        if self.status == "repaired" and self.structural_newlines_restored < 1:
            raise ValueError("repaired receipt must restore at least one")
        if self.status == "failed":
            if type(self.error) is not str or not self.error:
                raise ValueError("failed receipt requires error text")
        elif self.error is not None:
            raise ValueError("successful receipt cannot carry error")
        if self.status == "failed":
            if self.parsed or self.source is not None:
                raise ValueError("failed receipt cannot claim parsed source")
        else:
            if not self.parsed or type(self.source) is not str:
                raise ValueError("successful receipt requires parsed source")
            try:
                ast.parse(self.source)
            except (SyntaxError, UnicodeEncodeError, ValueError):
                raise ValueError(
                    "successful receipt source does not parse") from None
            if self.status == "already_valid" and _comment_swallows_code(self.source):
                raise ValueError(
                    "already_valid source swallows code in a comment")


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


def _segment_is_code(segment: str) -> bool:
    """True when text after a comment literal \\n is a real statement.

    Parses the segment: assignments of every form, assert/del/global/
    raise/pass, walrus, yield, calls and unicode identifiers all parse
    as meaningful statements. Bare words/constants (intended comment
    escapes like "# use \\n escape") do not. Incomplete compound
    headers (with/async def/@decorator) are caught by prefix.
    """
    text = segment.strip()
    if not text:
        return False
    if text.startswith("@"):
        return True
    if re.match(r"(?:async\s+def|with|if|elif|else|except|finally|for|while|try|class|def|match|case)\b", text):
        return True
    try:
        tree = ast.parse(text)
    except (SyntaxError, UnicodeEncodeError, ValueError):
        # Invalid code-like text (e.g. "x = = 1") still must not be
        # certified valid; bare prose with "=" is rare in comments.
        return bool(_CODE_LIKE.search(text)) or "=" in text
    for node in tree.body:
        if isinstance(node, ast.Expr):
            # Every Expr form is code except bare prose: a lone name
            # ("escape") or >=3 bare names joined by in/and/or
            # ("escape in strings"). x and y, x==1, x[0], lambda,
            # comprehensions, constants all count as swallowed code.
            value = node.value
            if isinstance(value, ast.Name):
                continue
            if isinstance(value, (ast.Compare, ast.BoolOp)):
                # Prose exemption only for in/and/or phrasing
                # ("escape in strings"): every comparison operator
                # must be in/not-in; ==, <, chained comparisons etc.
                # are code, not prose.
                ops = [op for node in ast.walk(value)
                       if isinstance(node, ast.Compare)
                       for op in node.ops]
                if all(isinstance(op, (ast.In, ast.NotIn)) for op in ops):
                    names = [n for n in ast.walk(value)
                             if isinstance(n, ast.Name)]
                    others = [n for n in ast.walk(value)
                              if isinstance(n, (ast.Constant, ast.Call,
                                                ast.Attribute, ast.Subscript))]
                    if len(text.split()) >= 3 and all(len(n.id) >= 3 for n in names) and not others:
                        continue
            return True
        return True
    return False


def _comment_swallows_code(source: str) -> bool:
    """True when any comment literal \\n segment holds code."""
    try:
        tokens = tokenize.generate_tokens(io.StringIO(source).readline)
        for tok in tokens:
            if tok.type == tokenize.COMMENT and "\\n" in tok.string:
                for segment in tok.string.split("\\n")[1:]:
                    if _segment_is_code(segment):
                        return True
    except (tokenize.TokenError, SyntaxError, UnicodeEncodeError, ValueError):
        return False
    return False


def _repair_swallowed(source: str):
    """Restore code segments after comment literals; prose stays comment."""
    lines = source.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    edits = []
    try:
        tokens = tokenize.generate_tokens(io.StringIO(source).readline)
        for tok in tokens:
            if tok.type != tokenize.COMMENT or "\\n" not in tok.string:
                continue
            segments = tok.string.split("\\n")
            rebuilt = [segments[0]]
            restored = 0
            for segment in segments[1:]:
                if _segment_is_code(segment):
                    # Restored code takes the indentation of the line
                    # the comment trails, not the comment column, so
                    # a trailing comment inside an indented block
                    # repairs into that block.
                    line_prefix = lines[tok.start[0] - 1][:tok.start[1]]
                    indent = line_prefix[:len(line_prefix) - len(line_prefix.lstrip())]
                    stripped = segment.strip()
                    leading = segment[:len(segment) - len(segment.lstrip())]
                    rebuilt.append(
                        segment.rstrip() if len(leading) > len(indent)
                        else indent + stripped)
                    restored += 1
                else:
                    rebuilt.append("#" + segment)
            if restored:
                start = offsets[tok.start[0] - 1] + tok.start[1]
                end = offsets[tok.end[0] - 1] + tok.end[1]
                edits.append((start, end, "\n".join(rebuilt), restored))
    except (tokenize.TokenError, SyntaxError, UnicodeEncodeError, ValueError):
        return None
    if not edits:
        return None
    candidate = source
    total = 0
    for start, end, text, restored in sorted(edits, reverse=True):
        candidate = candidate[:start] + text + candidate[end:]
        total += restored
    return candidate, total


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
            restored_result = _repair_swallowed(source) or \
                _restore_structural_newlines(
                    source, restore_in_comments=True)
            if restored_result is not None:
                candidate, restored = restored_result
                if restored and _parses(candidate) is not None:
                    # Segments after a comment literal often carry a
                    # leading space ("# note \\n x = 1"); retry with
                    # restored lines dedented.
                    dedented = "\n".join(
                        line.lstrip() for line in candidate.split("\n"))
                    if _parses(dedented) is None:
                        candidate = dedented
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
