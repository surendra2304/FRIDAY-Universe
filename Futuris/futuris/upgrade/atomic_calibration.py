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
import sqlite3
from typing import Any, Callable, Mapping, Sequence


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
        if not isinstance(cohort,str) or not cohort.strip() or not calibrations:
            raise ValueError("cohort and calibrations required")
        cohort=cohort.strip()
        for row in calibrations:
            if not isinstance(row.get("observation_ref"),str) or not row["observation_ref"].strip():
                raise ValueError("observation_ref required")
            score=row.get("score")
            if isinstance(score,bool) or not isinstance(score,(int,float)) or not math.isfinite(float(score)):
                raise ValueError("score must be finite")
        existing = self._db.execute(
            "SELECT id, status FROM evaluations WHERE cohort = ?", (cohort,)
        ).fetchone()
        if existing:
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
        except Exception:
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
        return [r[0] for r in self._db.execute(
            "SELECT observation_ref FROM calibrations"
            " WHERE evaluation_id = ? ORDER BY id", (evaluation_id,))]
