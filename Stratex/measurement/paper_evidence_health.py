"""Read-only paper evidence readiness, not a trading/evaluation trigger.

Input records are caller-supplied existing snapshots; no file, network,
database, broker, portfolio or strategy side effect. A process heartbeat
never substitutes for an actual economic observation.
"""
from datetime import datetime, timezone
import math

def _epoch(value):
    if type(value) in (int,float):
        try:
            if math.isfinite(value) and 0<value<253402300799:
                return float(value)
        except OverflowError:
            pass
    elif isinstance(value,str) and 0<len(value)<=80:
        try:
            parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
            if parsed.tzinfo is not None:
                return parsed.timestamp()
        except (ValueError,OverflowError,OSError):
            pass
    return None

def _age(record, field, now, threshold=None):
    if type(record) is not dict:
        return {"status":"UNAVAILABLE","age_seconds":None}
    at=_epoch(record.get(field))
    if at is None or not 0<=now-at:
        return {"status":"INVALID_TIMESTAMP","age_seconds":None}
    age=now-at
    status="HISTORICAL" if threshold is None else ("FRESH" if age<=threshold else "STALE")
    return {"status":status,"age_seconds":round(age,3)}

def summarize_paper_evidence(*, runner, forward_health, equity, fill, ledger, now):
    if not isinstance(now,datetime) or now.tzinfo is None:
        raise ValueError("explicit aware clock required")
    epoch=now.astimezone(timezone.utc).timestamp()
    heartbeat=_age(runner,"timestamp",epoch,120)
    poll=_age(forward_health,"last_update",epoch,180)
    observation=_age(equity,"timestamp",epoch,900)
    recent_fill=_age(fill,"fill_time",epoch) if type(fill) is dict and fill.get("paper_only") is True else {"status":"PAPER_SCOPE_UNVERIFIED","age_seconds":None}
    prior_exit=_age(ledger,"exit_time",epoch) if type(ledger) is dict and ledger.get("evidence_status")=="UNVALIDATED_PAPER_EXPERIMENT" else {"status":"EXPERIMENT_SCOPE_UNVERIFIED","age_seconds":None}
    runner_reported=(heartbeat["status"]=="FRESH" and type(runner) is dict and
                     runner.get("status")=="RUNNING" and runner.get("alive") is True and
                     runner.get("last_error") is None)
    poll_reported=(poll["status"]=="FRESH" and type(forward_health) is dict and
                   all(forward_health.get(k)=="OK" for k in ("market_data","strategy","portfolio")))
    return {
        "schema":"stratex.paper_evidence_readiness.v1",
        "scope":"stored_paper_experiment_evidence_only",
        "runner_heartbeat":heartbeat,
        "runner_reported_running":runner_reported,
        "forward_poll":poll,
        "forward_poll_reported_ok":poll_reported,
        "equity_observation":observation,
        "last_paper_fill":recent_fill,
        "last_unvalidated_experiment_exit":prior_exit,
        "actual_process_liveness_verified":False,
        "strategy_profitability_verified":False,
        "live_trading_performed":False,
        "ledger_wallet_reconciliation_verified":False,
    }
