import asyncio, json, hashlib, math
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

from sqlalchemy import func, select
from futuris.storage.db import async_session_factory
from futuris.storage.models import ForecastModel, OutcomeModel, ForecastScoreModel
from futuris.storage.score_repository import ForecastScoreRepository
from futuris.services.forecast_tracker import ForecastTracker

CODE_FILES = [
    "/opt/friday_universe/Futuris/futuris/services/forecast_tracker.py",
    "/opt/friday_universe/Futuris/futuris/storage/db.py",
    "/opt/friday_universe/Futuris/futuris/storage/models.py",
    "/opt/friday_universe/Futuris/futuris/storage/score_repository.py",
]

def dt(v):
    if v is None:
        return None
    if isinstance(v, datetime):
        return v.astimezone(timezone.utc).isoformat() if v.tzinfo else v.replace(tzinfo=timezone.utc).isoformat()
    return str(v)

def aware(v):
    if isinstance(v, datetime) and v.tzinfo is None:
        return v.replace(tzinfo=timezone.utc)
    return v

def agg(rows):
    n = len(rows)
    if n == 0:
        return {"n": 0}
    mae = sum(r.abs_error for r in rows) / n
    rmse = math.sqrt(sum((r.signed_error ** 2) for r in rows) / n)
    pcts = [r.pct_error for r in rows if r.pct_error is not None]
    out = {
        "n": n,
        "mae": mae,
        "rmse": rmse,
        "mean_pct_error": (sum(pcts) / len(pcts) if pcts else None),
        "interval_hit_rate": sum(1 for r in rows if r.interval_hit) / n,
        "mean_interval_width": sum(r.interval_width for r in rows) / n,
        "mean_winkler": sum(r.winkler for r in rows) / n,
    }
    for lvl in sorted({r.nominal_level for r in rows}):
        sub = [r for r in rows if r.nominal_level == lvl]
        key = f"coverage_{int(round(lvl*100))}"
        out[key] = sum(1 for r in sub if r.interval_hit) / len(sub)
        out[f"n_level_{lvl}"] = len(sub)
    return out

def group_agg(rows, keyfn):
    groups = defaultdict(list)
    for r in rows:
        groups[keyfn(r)].append(r)
    return {str(k): agg(v) for k, v in sorted(groups.items(), key=lambda kv: str(kv[0]))}

async def main():
    start = datetime.now(timezone.utc)
    out = {"task": "TASK-P22-858", "run": 33, "probe_start_utc": dt(start), "code_sha256": {}}

    for p in CODE_FILES:
        out["code_sha256"][p] = hashlib.sha256(Path(p).read_bytes()).hexdigest()

    async with async_session_factory() as s:
        repo = ForecastScoreRepository(s)
        unscored = await repo.list_unscored_resolved(limit=500)
        out["unscored_cohort_before"] = len(unscored)
        out["unscored_oldest_first_sample"] = [
            {
                "forecast_id": str(f.forecast_id),
                "target": f.target,
                "as_of": dt(f.as_of),
                "resolved_at": dt(o.resolved_at),
                "observed_value": o.observed_value,
            }
            for f, o in unscored[:10]
        ]
        out["event_only_resolved"] = await repo.count_event_only_resolved()
        out["scores_total_before"] = await repo.count_scores()
        out["forecasts_total_before"] = int((await s.execute(select(func.count(ForecastModel.forecast_id)))).scalar_one())
        out["outcomes_total_before"] = int((await s.execute(select(func.count(OutcomeModel.outcome_id)))).scalar_one())
        max_scored = (await s.execute(select(func.max(ForecastScoreModel.scored_at)))).scalar_one()
        out["max_scored_at_before"] = dt(max_scored)
        await s.rollback()


    sweep = {"ran": False, "reason": "empty cohort"}
    if out["unscored_cohort_before"] > 0:
        async with async_session_factory() as s:
            tracker = ForecastTracker(s)
            sweep = {"ran": True, "result": await tracker.score_resolved(limit=500)}
            await s.commit()
    out["sweep"] = sweep

    async with async_session_factory() as s:
        repo = ForecastScoreRepository(s)
        tracker = ForecastTracker(s)
        out["scores_total_after"] = await repo.count_scores()
        out["forecasts_total_after"] = int((await s.execute(select(func.count(ForecastModel.forecast_id)))).scalar_one())
        out["outcomes_total_after"] = int((await s.execute(select(func.count(OutcomeModel.outcome_id)))).scalar_one())
        max_scored = (await s.execute(select(func.max(ForecastScoreModel.scored_at)))).scalar_one()
        out["max_scored_at_after"] = dt(max_scored)
        out["unscored_cohort_after"] = len(await repo.list_unscored_resolved(limit=500))
        out["calibration_report"] = await tracker.calibration_report()
        out["calibration_report_live"] = await tracker.calibration_report(evidence_class="live")
        out["rolling_hit_rate"] = await tracker.rolling_hit_rate()
        rows = await repo.list_scores()
        out["scores_aggregates"] = {
            "all": agg(rows),
            "by_target": group_agg(rows, lambda r: r.target),
            "by_evidence_class": group_agg(rows, lambda r: r.evidence_class),

            "by_nominal_level": group_agg(rows, lambda r: r.nominal_level),
        }
        now = datetime.now(timezone.utc)
        last60 = [r for r in rows if aware(r.scored_at) >= now - timedelta(minutes=60)]
        out["scores_last_60m"] = {"n": len(last60), "rows": [
            {"target": r.target, "prediction": r.prediction, "observed_value": r.observed_value,
             "abs_error": r.abs_error, "pct_error": r.pct_error, "interval_hit": r.interval_hit,
             "resolved_at": dt(r.resolved_at), "scored_at": dt(r.scored_at)} for r in last60
        ]}
        newest = sorted(rows, key=lambda r: aware(r.scored_at), reverse=True)[:10]
        out["newest_scores"] = [
            {"forecast_id": str(r.forecast_id), "target": r.target, "evidence_class": r.evidence_class,
             "prediction": r.prediction, "observed_value": r.observed_value, "abs_error": r.abs_error,
             "pct_error": r.pct_error, "interval_hit": r.interval_hit, "resolved_at": dt(r.resolved_at),
             "scored_at": dt(r.scored_at)} for r in newest
        ]
        newest_res = sorted(rows, key=lambda r: aware(r.resolved_at), reverse=True)[:10]
        out["newest_scores_by_resolved_at"] = [
            {"forecast_id": str(r.forecast_id), "target": r.target, "evidence_class": r.evidence_class,
             "prediction": r.prediction, "observed_value": r.observed_value, "abs_error": r.abs_error,
             "pct_error": r.pct_error, "interval_hit": r.interval_hit, "resolved_at": dt(r.resolved_at),
             "scored_at": dt(r.scored_at)} for r in newest_res
        ]

        def window_slice(hours):

            cutoff = now - timedelta(hours=hours)
            sub = [r for r in rows if aware(r.resolved_at) >= cutoff]
            return {
                "all": agg(sub),
                "by_evidence_class": group_agg(sub, lambda r: r.evidence_class),
            }
        out["windows_resolved_at"] = {"24h": window_slice(24), "72h": window_slice(72)}

        cutoff = now - timedelta(hours=12)
        fc_rows = (await s.execute(
            select(ForecastModel.forecast_id, ForecastModel.target, ForecastModel.as_of, ForecastModel.created_at,
                   ForecastModel.evidence_class, ForecastModel.prediction, ForecastModel.range_lower,
                   ForecastModel.range_upper, ForecastModel.confidence, ForecastModel.model_version)
            .where(ForecastModel.as_of >= cutoff)
            .order_by(ForecastModel.as_of.asc())
        )).all()
        buckets = {}
        for fid, target, as_of, created_at, ev, pred, lo, hi, conf, mv in fc_rows:
            key = aware(as_of).strftime("%Y-%m-%dT%H")
            b = buckets.setdefault(key, {"n": 0, "as_of_min": dt(as_of), "as_of_max": dt(as_of), "created_min": dt(created_at), "created_max": dt(created_at), "targets": Counter(), "evidence_classes": Counter()})
            b["n"] += 1
            b["as_of_min"] = min(b["as_of_min"], dt(as_of)); b["as_of_max"] = max(b["as_of_max"], dt(as_of))
            b["created_min"] = min(b["created_min"], dt(created_at)); b["created_max"] = max(b["created_max"], dt(created_at))
            b["targets"][target] += 1; b["evidence_classes"][str(ev)] += 1
        for b in buckets.values():

            b["targets"] = dict(sorted(b["targets"].items())); b["evidence_classes"] = dict(sorted(b["evidence_classes"].items()))
        out["forecasts_last_12h_total"] = len(fc_rows)
        out["forecasts_by_asof_hour_last_12h"] = dict(sorted(buckets.items()))
        _sk = sorted(buckets.keys())
        out["last_3_cycles"] = [
            {"as_of_hour": k, "n": buckets[k]["n"], "as_of_min": buckets[k]["as_of_min"],
             "as_of_max": buckets[k]["as_of_max"], "created_min": buckets[k]["created_min"],
             "created_max": buckets[k]["created_max"], "targets": buckets[k]["targets"],
             "evidence_classes": buckets[k]["evidence_classes"],
             "live_class_rows": sum(1 for fid2, t2, a2, c2, e2, p2, lo2, hi2, cf2, mv2 in fc_rows
                                    if aware(a2).strftime("%Y-%m-%dT%H") == k and str(e2) == "live")}
            for k in _sk[-3:]
        ]
        out["latest_forecasts"] = [
            {"forecast_id": str(fid), "target": target, "as_of": dt(as_of), "created_at": dt(created_at),
             "evidence_class": ev, "prediction": pred, "range_lower": lo, "range_upper": hi,
             "confidence": conf, "model_version": mv}
            for fid, target, as_of, created_at, ev, pred, lo, hi, conf, mv in fc_rows[-40:]
        ]
        out["fleet_hourly_series_last_12h"] = [
            {"as_of": dt(as_of), "created_at": dt(created_at), "prediction": pred,
             "range_lower": lo, "range_upper": hi, "confidence": conf, "model_version": mv,
             "evidence_class": ev}
            for fid, target, as_of, created_at, ev, pred, lo, hi, conf, mv in fc_rows
            if target == "friday:fleet:forecast_demand_24h"
        ]

        no_outcome = (await s.execute(
            select(ForecastModel.forecast_id, ForecastModel.target, ForecastModel.as_of, ForecastModel.expires_at, ForecastModel.horizon)
            .outerjoin(OutcomeModel, OutcomeModel.forecast_id == ForecastModel.forecast_id)
            .where(OutcomeModel.outcome_id.is_(None))
        )).all()
        matured_exp = []
        matured_hor = []
        for fid, target, as_of, expires_at, horizon in no_outcome:

            if aware(expires_at) <= now:
                matured_exp.append((fid, target, as_of, expires_at, horizon))
            try:
                mature_at = aware(as_of) + horizon
            except Exception:
                mature_at = None
            if mature_at is not None and mature_at <= now:
                matured_hor.append((fid, target, as_of, expires_at, horizon))
        def matured_by_target(items):
            return dict(sorted(Counter(t for _, t, _, _, _ in items).items()))
        oldest = min(matured_hor, key=lambda x: aware(x[2])) if matured_hor else None
        out["resolution_gap"] = {
            "forecasts_no_outcome": len(no_outcome),
            "matured_expires_at": len(matured_exp),
            "matured_asof_plus_horizon": len(matured_hor),
            "matured_by_target_horizon": matured_by_target(matured_hor),
            "matured_by_target_expires": matured_by_target(matured_exp),
            "oldest_matured": None if oldest is None else {
                "forecast_id": str(oldest[0]), "target": oldest[1], "as_of": dt(oldest[2]), "expires_at": dt(oldest[3])
            },
        }
        future_outcomes = (await s.execute(
            select(OutcomeModel.forecast_id, OutcomeModel.resolved_at, OutcomeModel.observed_value)
            .where(OutcomeModel.resolved_at > now)
            .order_by(OutcomeModel.resolved_at.asc())

        )).all()
        out["future_resolved_outcomes"] = {
            "n": len(future_outcomes),
            "stamps": dict(sorted(Counter(dt(r[1]) for r in future_outcomes).items())),
            "forecast_id_prefixes": [str(r[0])[:8] for r in future_outcomes],
        }
        await s.rollback()

    out["probe_end_utc"] = dt(datetime.now(timezone.utc))
    out["consistency"] = {
        "by_target_n_sum": sum(v.get("n", 0) for v in out["scores_aggregates"]["by_target"].values()),
        "by_evidence_n_sum": sum(v.get("n", 0) for v in out["scores_aggregates"]["by_evidence_class"].values()),
        "by_level_n_sum": sum(v.get("n", 0) for v in out["scores_aggregates"]["by_nominal_level"].values()),
        "matured_by_target_sum": sum(out["resolution_gap"]["matured_by_target_horizon"].values()),
        "scores_total_after": out["scores_total_after"],
    }
    text = json.dumps(out, indent=2, default=str)
    Path("/tmp/musetp11_p22858_probe.json").write_text(text)
    summary = {
        "probe_start_utc": out["probe_start_utc"],
        "probe_end_utc": out["probe_end_utc"],
        "unscored_cohort_before": out["unscored_cohort_before"],
        "scores_total_before": out["scores_total_before"],
        "scores_total_after": out["scores_total_after"],
        "forecasts_total_after": out["forecasts_total_after"],

        "outcomes_total_after": out["outcomes_total_after"],
        "max_scored_at_before": out["max_scored_at_before"],
        "max_scored_at_after": out["max_scored_at_after"],
        "sweep": out["sweep"],
        "consistency": out["consistency"],
        "output_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "output_bytes": len(text.encode()),
    }
    print(json.dumps(summary, indent=2, default=str))

asyncio.run(main())


