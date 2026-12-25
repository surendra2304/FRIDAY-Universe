"""UTP-125: calibration write and parent evaluation, atomic.

Parent evaluation and child calibration rows are written in one
transaction on a disposable relational store. A failure between the
writes rolls back both — no orphan calibration, no fabricated
complete status. Retrying the same cohort creates exactly one
complete parent/child set (cohort key unique), preserving original
observation references. SQLite fixture only; not Oracle proof.
"""

from __future__ import annotations

import math
import unicodedata
import sqlite3
from typing import Any, Callable, Mapping, Sequence


MAX_ROWS = 10000


def _clean(value):
    if type(value) is not str:
        return None
    # NFC-normalize: shadow ids (NFC vs NFD) are one identity.
    value = unicodedata.normalize("NFC", value).strip()
    if not value or len(value) > 512:
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in value):
        return None
    return value


class AtomicCalibrationStore:
    def __init__(self, path: str = ":memory:") -> None:
        self._db = sqlite3.connect(path)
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

    def write_evaluation(
        self,
        cohort: str,
        calibrations: Sequence[Mapping[str, Any]],
        *,
        fail_between_writes: Callable[[], None] | None = None,
    ) -> dict[str, Any]:
        cohort = _clean(cohort)
        if cohort is None:
            raise ValueError("cohort and calibrations required")
        # Materialize once (generators included), bounded.
        raw_rows = []
        too_many = False
        try:
            for raw in calibrations:
                raw_rows.append(raw)
                if len(raw_rows) > MAX_ROWS:
                    too_many = True
                    break
        except (KeyboardInterrupt, SystemExit, GeneratorExit):
            raise
        except BaseException:
            raise ValueError("calibrations required") from None
        if too_many:
            raise ValueError("cohort and calibrations required")
        if not raw_rows:
            raise ValueError("cohort and calibrations required")
        rows = []
        seen_refs = set()
        for raw in raw_rows:
            if not isinstance(raw, Mapping):
                raise ValueError("calibration row must be mapping")
            try:
                row = dict(raw.items())
            except (KeyboardInterrupt, SystemExit, GeneratorExit):
                raise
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
        calibrations = rows
        existing = self._db.execute(
            "SELECT id, status FROM evaluations WHERE cohort = ?", (cohort,)
        ).fetchone()
        if existing:
            stored = [(r[0], r[1]) for r in self._db.execute(
                "SELECT observation_ref, score FROM calibrations"
                " WHERE evaluation_id = ? ORDER BY id", (existing[0],))]
            proposed = [(r["observation_ref"], r["score"]) for r in calibrations]
            if existing[1] != "complete" or stored != proposed:
                raise ValueError("conflicting retry for existing cohort")
            return {"evaluation_id": existing[0], "status": existing[1],
                    "created": False}
        try:
            cur = self._db.execute(
                "INSERT INTO evaluations (cohort, status) VALUES (?, 'complete')",
                (cohort,),
            )
            evaluation_id = cur.lastrowid
            if fail_between_writes is not None:
                fail_between_writes()
            for row in calibrations:
                self._db.execute(
                    "INSERT INTO calibrations"
                    " (evaluation_id, observation_ref, score) VALUES (?, ?, ?)",
                    (evaluation_id, row["observation_ref"], float(row["score"])),
                )
            self._db.commit()
        except sqlite3.OperationalError:
            self._db.rollback()
            raise ValueError("database unavailable") from None
        except BaseException:
            self._db.rollback()
            raise
        return {"evaluation_id": evaluation_id, "status": "complete",
                "created": True}

    def counts(self) -> dict[str, int]:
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
        if type(evaluation_id) is not int or not 1 <= evaluation_id <= 2**63 - 1:
            raise ValueError("evaluation_id must be a positive int")
        return [r[0] for r in self._db.execute(
            "SELECT observation_ref FROM calibrations"
            " WHERE evaluation_id = ? ORDER BY id", (evaluation_id,))]
