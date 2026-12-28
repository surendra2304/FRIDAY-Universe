"""
paper_engine/reconciliation.py

Daily reconciliation for the forward validation experiment.
Verifies: signals → trades → ledger → portfolio → equity curve are consistent.

CRITICAL CONTRACT:
- Every closed trade must appear exactly once in the ledger (no duplicate trade IDs).
- Any mismatch → RECONCILIATION_ERROR → new trades blocked until investigated.
"""
import json
import math
import os
import time
import uuid

from logger import get_logger
from paper_engine.portfolio import PaperPortfolio

logger = get_logger("reconciliation")

TOLERANCE = 0.01  # $0.01 floating-point tolerance


class PortfolioReconciler:
    """Original portfolio reconciler — preserved for backwards compatibility."""

    def __init__(self, portfolio: PaperPortfolio):
        self.portfolio = portfolio

    def check_consistency(self):
        issues = []
        if os.path.exists(self.portfolio.ledger_file):
            ledger_funding = 0.0
            with open(self.portfolio.ledger_file, "r") as f:
                for line in f:
                    try:
                        trade = json.loads(line)
                        if trade.get("status") == "CLOSED":
                            ledger_funding += trade.get("funding_pnl", 0.0)
                    except Exception:
                        issues.append("CORRUPTED_LEDGER_RECORD")

            if self.portfolio.cumulative_funding != 0 and abs(
                self.portfolio.cumulative_funding - ledger_funding
            ) > TOLERANCE:
                issues.append(
                    f"FUNDING_MISMATCH: Portfolio {self.portfolio.cumulative_funding} vs Ledger {ledger_funding}"
                )

        if issues:
            from paper_engine.exceptions import PortfolioError
            raise PortfolioError(f"Reconciliation failed: {issues}")

        return True


def _strict_closed_ledger_json(text: str):
    """Reject ambiguous object identity and both explicit/overflow nonfinite numbers."""
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON object key")
            result[key] = value
        return result

    def finite_number(raw):
        value = float(raw)
        if not math.isfinite(value):
            raise ValueError("nonfinite JSON number")
        return value

    def reject_constant(_raw):
        raise ValueError("nonfinite JSON constant")

    return json.loads(text, object_pairs_hook=unique_object,
                      parse_float=finite_number, parse_constant=reject_constant)


def classification_timestamp_is_valid(value):
    # Same persisted writer uses numeric epoch seconds; a bool/string or
    # nonfinite value is not chronology evidence.
    try:
        return type(value) in (int,float) and math.isfinite(value) and value > 0
    except OverflowError:
        return False


def _is_forward_uuid(value, version):
    """Canonical identities emitted by this forward runner, not arbitrary text.

    Position/trade IDs are str(uuid4()); completed-bar signal IDs are
    str(uuid5(NAMESPACE_URL, bar_identity)). The parser alone accepts alternate
    casing, braces and missing separators, so require exact canonical spelling.
    Legacy IDs remain observable in historical duplicate reconciliation but are
    never counted as current forward-classification evidence. No raw ID logging.
    """
    if type(value) is not str or len(value) != 36:
        return False
    try:
        parsed = uuid.UUID(value)
    except (ValueError, AttributeError):
        return False
    return (parsed.variant == uuid.RFC_4122 and parsed.version == version
            and str(parsed) == value)


class PaperReconciliation:
    """
    Forward-validation reconciler.
    Checks for duplicate trade IDs and duplicate signal IDs in the ledger.
    """

    def __init__(self, ledger_file: str, reconciliation_file: str | None = None):
        self.ledger_file = ledger_file
        # Populated only by the same successful, recorded check.
        self.classification_trade_ids: frozenset[str] | None = None
        self.classification_trade_times: dict[str, tuple[float, float]] | None = None
        self.classification_trade_signals: dict[str, str] | None = None
        self.reconciliation_file = (
            reconciliation_file
            or os.getenv("FORWARD_RECONCILIATION_FILE", "forward_reconciliation.jsonl")
        )

    def _read_ledger(self) -> list[dict]:
        records = []
        try:
            # Binary iteration preserves physical line numbers and lets strict
            # UTF-8 decoding reject corrupt data rather than replace it.
            with open(self.ledger_file, "rb") as f:
                for line_number, raw in enumerate(f, 1):
                    if not raw.strip():
                        continue
                    try:
                        record = _strict_closed_ledger_json(raw.decode("utf-8"))
                    except (ValueError, UnicodeError, RecursionError):
                        raise ValueError(f"INVALID_LEDGER_RECORD: line={line_number}") from None
                    if not isinstance(record, dict):
                        raise ValueError(f"INVALID_LEDGER_RECORD: line={line_number}")
                    trade_id = record.get("trade_id")
                    if not isinstance(trade_id, str) or not trade_id.strip():
                        raise ValueError(f"INVALID_TRADE_ID: line={line_number}")
                    # Older portfolio records may lack an associated signal.
                    # None means unobserved, not a reusable signal identity.
                    signal_id = record.get("signal_id")
                    if signal_id is not None and (
                        not isinstance(signal_id, str) or not signal_id.strip()
                    ):
                        raise ValueError(f"INVALID_SIGNAL_ID: line={line_number}")
                    records.append(record)
        except FileNotFoundError:
            # A new paper experiment may have no closed trades yet.
            return []
        return records

    def run(self) -> bool:
        self.classification_trade_ids = None
        self.classification_trade_times = None
        self.classification_trade_signals = None
        try:
            records = self._read_ledger()
        except ValueError as exc:
            # Error strings above contain only a controlled reason/line number.
            detail = str(exc)
            logger.error("RECONCILIATION ERROR: %s", detail)
            _write_reconciliation_record(False, detail, filename=self.reconciliation_file)
            return False
        except OSError:
            detail = "LEDGER_UNREADABLE"
            logger.error("RECONCILIATION ERROR: %s", detail)
            _write_reconciliation_record(False, detail, filename=self.reconciliation_file)
            return False
        trade_ids = [r["trade_id"] for r in records]

        # 1. Check for duplicate trade IDs
        seen_ids: set = set()
        duplicates = []
        for tid in trade_ids:
            if tid in seen_ids:
                duplicates.append(tid)
            seen_ids.add(tid)

        if duplicates:
            logger.error(
                f"RECONCILIATION ERROR: {len(duplicates)} duplicate trade IDs"
            )
            _write_reconciliation_record(
                False, f"DUPLICATE_TRADE_IDS: count={len(duplicates)}", filename=self.reconciliation_file
            )
            return False

        # 2. Check for duplicate signal IDs
        sig_ids = [r["signal_id"] for r in records if r.get("signal_id") is not None]
        seen_sigs: set = set()
        dup_sigs = []
        for sid in sig_ids:
            if sid in seen_sigs:
                dup_sigs.append(sid)
            seen_sigs.add(sid)

        if dup_sigs:
            logger.error(f"RECONCILIATION ERROR: {len(dup_sigs)} duplicate signal IDs")
            _write_reconciliation_record(
                False, f"DUPLICATE_SIGNAL_IDS: count={len(dup_sigs)}", filename=self.reconciliation_file
            )
            return False

        receipt_written = _write_reconciliation_record(True, "OK", filename=self.reconciliation_file)
        # Legacy rows without an explicit CLOSED status can pass the historical
        # duplicate-ID check, but cannot substantiate classification readiness.
        if (receipt_written
                and all(record.get("status") == "CLOSED" for record in records)
                and all(_is_forward_uuid(tid, 4) for tid in trade_ids)
                and len(sig_ids) == len(records)
                and all(_is_forward_uuid(sid, 5) for sid in sig_ids)):
            # Historical reconciliation permits legacy/missing signal identifiers;
            # classification cannot count any noncanonical signal or a shadow
            # variant as a verified forward sample. Do not normalize, drop rows,
            # echo identifiers, or change historical health semantics.
            # Use the same read and recorded receipt, never a second ledger read.
            self.classification_trade_ids = frozenset(trade_ids)
            self.classification_trade_signals = {record["trade_id"]: record["signal_id"]
                                                 for record in records}
            if all(classification_timestamp_is_valid(record.get("entry_time"))
                   and classification_timestamp_is_valid(record.get("exit_time"))
                   and record["entry_time"] <= record["exit_time"] for record in records):
                self.classification_trade_times = {record["trade_id"]: (record["entry_time"], record["exit_time"])
                                                   for record in records}
        logger.info(
            f"Reconciliation PASS: {len(records)} ledger records, "
            f"{len(seen_ids)} unique trade IDs, {len(seen_sigs)} unique signal IDs"
        )
        return True


def _write_reconciliation_record(ok: bool, detail: str, filename: str | None = None) -> bool:
    out_file = filename or os.getenv("FORWARD_RECONCILIATION_FILE", "forward_reconciliation.jsonl")
    record = {
        "reconciled_at": time.time(),
        "status": "OK" if ok else "RECONCILIATION_ERROR",
        "detail": detail,
    }
    try:
        with open(out_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
        return True
    except Exception as e:
        logger.error("Failed to write reconciliation record (error type: %s)", type(e).__name__)
        return False
