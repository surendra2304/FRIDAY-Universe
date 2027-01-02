"""UTP-125: calibration write and parent evaluation, atomic.

Parent evaluation and child calibration rows are written in one
transaction on a disposable relational store. A failure between the
writes rolls back both — no orphan calibration, no fabricated
complete status. Retrying the same cohort creates exactly one
complete parent/child set (cohort key unique), preserving original
observation references. SQLite fixture only; not Oracle proof.

Recovery semantics: a childless parent row (any status) is replaced
inside the same transaction as the real write, so a failed recovery
leaves the original row untouched. A parent with children is never
silently replaced: an exact-match retry completes it in place, a
differing retry is a typed conflict and the stored set is preserved.
The write callback runs inside the transaction; re-entrant writes
are refused, and a callback that commits, rolls back, deletes or
otherwise tampers with the in-flight row fails the whole write with
no partial set left behind.
"""

from __future__ import annotations

import math
import re
import sqlite3
import unicodedata
from typing import Any, Callable, Mapping, Sequence


_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive", "redacted")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_CONFUSABLES)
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





MAX_ROWS = 10000

_CREDENTIAL_SHAPED = re.compile(
    r"(sk-[a-z0-9_-]{8,}|gh[pousr]_[a-z0-9]{8,}|github_pat_"
    r"|akia[0-9a-z]{12,}|xox[baprs]-|bearer\s+\S+"
    r"|sk_live_|private[_-]?key|(password|passwd|api[_-]?key|secret)\s*[:=])"
)


def _clean(value):
    if type(value) is not str:
        return None
    if len(value) > 512:
        return None
    # NFKC + casefold: NFC/NFD, case and fullwidth shadows are
    # one identity.
    value = unicodedata.normalize("NFKC", value).strip().casefold()
    if not value or len(value) > 512:
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in value):
        return None
    if _screen_shaped(value) or _CREDENTIAL_SHAPED.search(value):
        return None
    return re.sub(r"[-_.]+", "-", value)


class AtomicCalibrationStore:
    def __init__(self, path: str = ":memory:") -> None:
        if type(path) is not str or not path:
            raise ValueError("database unavailable")
        self._writing = False
        self._in_callback = False
        try:
            # Autocommit mode: every write below drives its own
            # explicit BEGIN IMMEDIATE / COMMIT / ROLLBACK.
            self._db = sqlite3.connect(path, isolation_level=None)
        except Exception:
            raise ValueError("database unavailable") from None
        self._db.set_authorizer(self._authorize)
        try:
            self._init_schema()
        except sqlite3.Error:
            raise ValueError("database unavailable") from None

    def _init_schema(self) -> None:
        self._db.execute("PRAGMA foreign_keys = ON")
        self._db.executescript(
            """
            CREATE TABLE IF NOT EXISTS evaluations (
                id INTEGER PRIMARY KEY,
                cohort TEXT UNIQUE NOT NULL,
                status TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS calibrations (
                id INTEGER PRIMARY KEY,
                evaluation_id INTEGER NOT NULL REFERENCES evaluations(id),
                observation_ref TEXT NOT NULL,
                score REAL NOT NULL
            );
            """
        )
        for table, columns in (
            ("evaluations", {"id", "cohort", "status"}),
            ("calibrations",
             {"id", "evaluation_id", "observation_ref", "score"}),
        ):
            present = {row[1] for row in
                       self._db.execute(f"PRAGMA table_info({table})")}
            if not columns.issubset(present):
                raise sqlite3.OperationalError("schema mismatch")

    def _authorize(self, action, arg1, arg2, db_name, trigger):
        # While the injection callback runs, the connection is
        # read-only: no commit/rollback, no writes to any table.
        if self._in_callback and action not in (
                sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ,
                sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE):
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    def _rollback_quiet(self) -> None:
        try:
            if self._db.in_transaction:
                self._db.execute("ROLLBACK")
        except sqlite3.Error:
            pass

    def write_evaluation(
        self,
        cohort: str,
        calibrations: Sequence[Mapping[str, Any]],
        *,
        fail_between_writes: Callable[[], None] | None = None,
    ) -> dict[str, Any]:
        if self._writing:
            raise ValueError("write already in progress")
        self._writing = True
        try:
            return self._write_evaluation(
                cohort, calibrations,
                fail_between_writes=fail_between_writes)
        finally:
            self._writing = False
        self._in_callback = False

    def _write_evaluation(self, cohort, calibrations, *,
                          fail_between_writes):
        cohort = _clean(cohort)
        if cohort is None:
            raise ValueError("cohort and calibrations required")
        if fail_between_writes is not None and not callable(
                fail_between_writes):
            raise ValueError("write callback failed")
        if type(calibrations) in (str, bytes, dict):
            raise ValueError("calibrations required")
        # Materialize once (generators included), bounded.
        raw_rows = []
        too_many = False
        try:
            for raw in calibrations:
                raw_rows.append(raw)
                if len(raw_rows) > MAX_ROWS:
                    too_many = True
                    break
        except BaseException:
            raise ValueError("calibrations required") from None
        if too_many or not raw_rows:
            raise ValueError("cohort and calibrations required")
        rows = []
        seen_refs = set()
        for raw in raw_rows:
            if not isinstance(raw, Mapping):
                raise ValueError("calibration row must be mapping")
            try:
                row = dict(raw.items())
            except BaseException:
                raise ValueError("calibration row must be mapping") from None
            ref = _clean(row.get("observation_ref"))
            if ref is None or ref in seen_refs:
                raise ValueError("observation_ref required and unique")
            seen_refs.add(ref)
            score = row.get("score")
            if type(score) not in (int, float):
                raise ValueError("score must be finite")
            try:
                score = float(score)
            except (OverflowError, ValueError, TypeError):
                raise ValueError("score must be finite") from None
            if not math.isfinite(score):
                raise ValueError("score must be finite")
            rows.append({"observation_ref": ref, "score": score})
        proposed = sorted((r["observation_ref"], r["score"]) for r in rows)

        try:
            self._db.execute("BEGIN IMMEDIATE")
        except sqlite3.Error:
            raise ValueError("database unavailable") from None
        try:
            existing = self._db.execute(
                "SELECT id, status FROM evaluations WHERE cohort = ?",
                (cohort,)).fetchone()
            if existing is not None:
                stored_raw = self._db.execute(
                    "SELECT observation_ref, score FROM calibrations"
                    " WHERE evaluation_id = ? ORDER BY id",
                    (existing[0],)).fetchall()
                stored = self._validated_stored(stored_raw)
                if stored:
                    if stored != proposed:
                        # Parent with children is never silently
                        # replaced, whatever its status.
                        raise ValueError(
                            "conflicting retry for existing cohort")
                    if existing[1] != "complete":
                        self._db.execute(
                            "UPDATE evaluations SET status = 'complete'"
                            " WHERE id = ?", (existing[0],))
                    self._db.execute("COMMIT")
                    return {"evaluation_id": existing[0],
                            "status": "complete", "created": False}
                # Childless parent: replace it in this same
                # transaction, so a later failure restores it.
                self._db.execute(
                    "DELETE FROM evaluations WHERE id = ?",
                    (existing[0],))
            # Explicit id above every existing id (including a
            # childless row being replaced), so post-rollback
            # cleanup of a callback-committed set can never delete
            # a restored original that reused the id.
            evaluation_id = self._db.execute(
                "SELECT COALESCE(MAX(id), 0) + 1 FROM evaluations"
            ).fetchone()[0]
            if existing is not None:
                evaluation_id = max(evaluation_id, existing[0] + 1)
            self._db.execute(
                "INSERT INTO evaluations (id, cohort, status)"
                " VALUES (?, ?, 'complete')", (evaluation_id, cohort))
            if fail_between_writes is not None:
                self._run_callback(fail_between_writes, evaluation_id,
                                   cohort)
            for row in rows:
                self._db.execute(
                    "INSERT INTO calibrations"
                    " (evaluation_id, observation_ref, score)"
                    " VALUES (?, ?, ?)",
                    (evaluation_id, row["observation_ref"], row["score"]),
                )
            self._db.execute("COMMIT")
        except ValueError:
            self._rollback_quiet()
            raise
        except sqlite3.Error:
            self._rollback_quiet()
            raise ValueError("database unavailable") from None
        except BaseException:
            self._rollback_quiet()
            raise
        return {"evaluation_id": evaluation_id, "status": "complete",
                "created": True}

    @staticmethod
    def _validated_stored(stored_raw):
        """Stored child set as sorted (ref, score) pairs, or a typed
        conflict if the stored rows are malformed/forged."""
        stored = []
        seen = set()
        for ref, score in stored_raw:
            if _clean(ref) != ref or ref in seen:
                raise ValueError("conflicting retry for existing cohort")
            seen.add(ref)
            if type(score) not in (int, float) or not math.isfinite(
                    float(score)):
                raise ValueError("conflicting retry for existing cohort")
            stored.append((ref, float(score)))
        return sorted(stored)

    def _run_callback(self, callback, evaluation_id, cohort):
        """Run the injection callback inside the transaction and
        verify it left the in-flight row exactly as inserted."""
        failure = None
        changes_before = self._db.total_changes
        self._in_callback = True
        try:
            callback()
        except BaseException as exc:
            failure = ValueError("write callback failed")
        finally:
            self._in_callback = False
            try:
                # A callback may have removed the authorizer.
                self._db.set_authorizer(self._authorize)
            except sqlite3.Error:
                pass
        tampered = False
        try:
            if not self._db.in_transaction:
                tampered = True
            elif self._db.total_changes != changes_before:
                tampered = True
            else:
                row = self._db.execute(
                    "SELECT cohort, status FROM evaluations WHERE id = ?",
                    (evaluation_id,)).fetchone()
                children = self._db.execute(
                    "SELECT COUNT(*) FROM calibrations"
                    " WHERE evaluation_id = ?",
                    (evaluation_id,)).fetchone()[0]
                if row != (cohort, "complete") or children:
                    tampered = True
        except sqlite3.Error:
            # Callback closed/broke the database: the uncommitted
            # set is gone with the connection; surface typed.
            if failure is not None and not isinstance(failure, ValueError):
                raise failure
            raise ValueError("database unavailable") from None
        if tampered:
            self._rollback_quiet()
            self._cleanup_committed(evaluation_id, cohort)
            if failure is not None and not isinstance(failure, ValueError):
                raise failure
            raise ValueError("write callback failed")
        if failure is not None:
            raise failure

    def _cleanup_committed(self, evaluation_id, cohort):
        """Remove a parent/child set a callback committed behind the
        transaction's back, so no partial set survives."""
        try:
            self._db.execute("BEGIN IMMEDIATE")
            self._db.execute(
                "DELETE FROM calibrations WHERE evaluation_id = ?",
                (evaluation_id,))
            self._db.execute(
                "DELETE FROM evaluations WHERE id = ? AND cohort = ?",
                (evaluation_id, cohort))
            self._db.execute("COMMIT")
        except sqlite3.Error:
            self._rollback_quiet()

    def counts(self) -> dict[str, int]:
        if self._writing:
            raise ValueError("write already in progress")
        try:
            return self._counts()
        except sqlite3.Error:
            raise ValueError("database unavailable") from None

    def _counts(self) -> dict[str, int]:
        evaluations = self._db.execute(
            "SELECT COUNT(*) FROM evaluations").fetchone()[0]
        calibrations = self._db.execute(
            "SELECT COUNT(*) FROM calibrations").fetchone()[0]
        orphans = self._db.execute(
            "SELECT COUNT(*) FROM calibrations c"
            " LEFT JOIN evaluations e ON e.id = c.evaluation_id"
            " WHERE e.id IS NULL").fetchone()[0]
        return {"evaluations": evaluations, "calibrations": calibrations,
                "orphans": orphans}

    def observation_refs(self, evaluation_id: int) -> list[str]:
        if self._writing:
            raise ValueError("write already in progress")
        if type(evaluation_id) is not int or not 1 <= evaluation_id <= 2**63 - 1:
            raise ValueError("evaluation_id must be a positive int")
        try:
            return [r[0] for r in self._db.execute(
                "SELECT observation_ref FROM calibrations"
                " WHERE evaluation_id = ? ORDER BY id", (evaluation_id,))]
        except sqlite3.Error:
            raise ValueError("database unavailable") from None
