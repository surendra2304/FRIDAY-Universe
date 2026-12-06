import asyncio, json, hashlib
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

EIGHT = [
    "service:checkout:capacity_exceedance_24h",
    "macro:SPY:return_exceedance_24h",
    "macro:UNRATE:unemployment_drift_90d",
    "macro:DGS10:yield_shift_30d",
    "macro:T10Y2Y:curve_inversion_30d",
    "trading:BTCUSDT:price_variance_24h",
    "trading:ETHUSDT:price_variance_24h",
    "trading:SOLUSDT:price_variance_24h",
]
THREE = [
    "friday:fleet:forecast_demand_24h",
    "vyralx:trends:topic_volume_24h",
    "intelx:research:finding_volume_24h",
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

async def main():
    start = datetime.now(timezone.utc)
    out = {"probe_start_utc": dt(start), "code_sha256": {}}
    for p in CODE_FILES:
        out["code_sha256"][p] = hashlib.sha256(Path(p).read_bytes()).hexdigest()

    lo = datetime(2026, 12, 4, 1, 0, tzinfo=timezone.utc)
    hi = datetime(2026, 12, 4, 7, 0, tzinfo=timezone.utc)
    async with async_session_factory() as s:
        repo = ForecastScoreRepository(s)
        out["scores_total"] = await repo.count_scores()
        out["forecasts_total"] = int((await s.execute(select(func.count(ForecastModel.forecast_id)))).scalar_one())
        out["outcomes_total"] = int((await s.execute(select(func.count(OutcomeModel.outcome_id)))).scalar_one())

        rows = (await s.execute(
            select(ForecastModel.forecast_id, ForecastModel.target, ForecastModel.as_of,
                   ForecastModel.created_at, ForecastModel.evidence_class,
                   ForecastModel.prediction, ForecastModel.model_version, ForecastModel.status)
            .where(ForecastModel.as_of >= lo, ForecastModel.as_of < hi)
            .order_by(ForecastModel.as_of.asc(), ForecastModel.target.asc())
        )).all()
        out["window_rows_n"] = len(rows)
        detail = []
        for fid, target, as_of, created_at, ev, pred, mv, st in rows:
            detail.append({
                "fid": str(fid)[:8], "target": target, "as_of": dt(as_of),
                "created_at": dt(created_at), "ev": str(ev), "pred": pred,
                "model": mv, "status": str(st),
            })
        out["window_rows"] = detail

        # Per as_of-minute group counts, split 8-target vs 3-provider targets.
        groups = defaultdict(lambda: {"n": 0, "eight": [], "three": [], "other": []})
        for d in detail:
            key = d["as_of"][:16]  # YYYY-MM-DDTHH:MM
            groups[key]["n"] += 1
            if d["target"] in EIGHT:
                groups[key]["eight"].append(d["target"])
            elif d["target"] in THREE:
                groups[key]["three"].append(d["target"])
            else:
                groups[key]["other"].append(d["target"])
        out["by_asof_minute"] = {k: {"n": v["n"], "eight_n": len(v["eight"]),
                                      "eight": sorted(set(v["eight"])),
                                      "three": sorted(set(v["three"])),
                                      "other": sorted(set(v["other"]))}
                                 for k, v in sorted(groups.items())}

        # The 8 filler rows: as_of exactly 2026-12-04T02:00:00.002818Z.
        filler_asof = datetime(2026, 12, 4, 2, 0, 0, 2818, tzinfo=timezone.utc)
        filler = [d for d in detail if aware(datetime.fromisoformat(d["as_of"])) == filler_asof]
        out["filler_rows"] = filler
        out["filler_targets"] = sorted(d["target"] for d in filler)
        out["filler_created_range"] = [min((d["created_at"] for d in filler), default=None),
                                       max((d["created_at"] for d in filler), default=None)]
        out["filler_pred_set"] = sorted({d["pred"] for d in filler})
        out["filler_model_set"] = sorted({d["model"] for d in filler})

        # Scores + outcomes for the filler rows (by forecast_id prefix).
        fids = {d["fid"] for d in filler}
        scores = (await s.execute(
            select(ForecastScoreModel.forecast_id, ForecastScoreModel.scored_at,
                   ForecastScoreModel.resolved_at, ForecastScoreModel.observed_value,
                   ForecastScoreModel.prediction)
            .where(ForecastScoreModel.scored_at >= datetime(2026, 12, 4, 2, 30, tzinfo=timezone.utc))
        )).all()
        filler_scores = []
        for fid_, scored_at, resolved_at, obs, pred in scores:
            if str(fid_)[:8] in fids:
                filler_scores.append({"fid": str(fid_)[:8], "scored_at": dt(scored_at),
                                      "resolved_at": dt(resolved_at), "observed": obs,
                                      "pred": pred})
        out["filler_scores"] = sorted(filler_scores, key=lambda r: r["fid"])
        out["filler_scores_n"] = len(filler_scores)

        # Any 02:08-anchor rows for the 8 targets? (as_of minute 02:08)
        out["c76_eight_rows"] = [d for d in detail
                                 if d["as_of"].startswith("2026-12-04T02:08") and d["target"] in EIGHT]
        out["c76_three_rows"] = [d for d in detail
                                 if d["as_of"].startswith("2026-12-04T02:08") and d["target"] in THREE]
        # Anchor rows for the control cycles 03:08 / 04:08 / 05:08 / 06:08.
        for hh in ("03:08", "04:08", "05:08", "06:08"):
            out[f"c{hh}_eight_n"] = len([d for d in detail
                                         if d["as_of"].startswith(f"2026-12-04T{hh}") and d["target"] in EIGHT])
            out[f"c{hh}_three_n"] = len([d for d in detail
                                         if d["as_of"].startswith(f"2026-12-04T{hh}") and d["target"] in THREE])
            out[f"c{hh}_eight_preds"] = sorted({d["pred"] for d in detail
                                                if d["as_of"].startswith(f"2026-12-04T{hh}") and d["target"] in EIGHT})
            out[f"c{hh}_eight_models"] = sorted({d["model"] for d in detail
                                                 if d["as_of"].startswith(f"2026-12-04T{hh}") and d["target"] in EIGHT})
        await s.rollback()

    out["probe_end_utc"] = dt(datetime.now(timezone.utc))
    text = json.dumps(out, indent=2, default=str)
    Path("/tmp/m003_p22_594_probe.json").write_text(text)
    summary = {
        "probe_start_utc": out["probe_start_utc"],
        "probe_end_utc": out["probe_end_utc"],
        "window_rows_n": out["window_rows_n"],
        "by_asof_minute": out["by_asof_minute"],
        "filler_targets": out["filler_targets"],
        "filler_created_range": out["filler_created_range"],
        "filler_pred_set": out["filler_pred_set"],
        "filler_model_set": out["filler_model_set"],
        "filler_scores_n": out["filler_scores_n"],
        "c76_eight_rows": out["c76_eight_rows"],
        "c76_three_rows": out["c76_three_rows"],
        "c03:08_eight_n": out["c03:08_eight_n"],
        "c04:08_eight_n": out["c04:08_eight_n"],
        "c05:08_eight_n": out["c05:08_eight_n"],
        "c06:08_eight_n": out["c06:08_eight_n"],
        "scores_total": out["scores_total"],
        "forecasts_total": out["forecasts_total"],
        "outcomes_total": out["outcomes_total"],
        "output_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "output_bytes": len(text.encode()),
    }
    print(json.dumps(summary, indent=2, default=str))

asyncio.run(main())
