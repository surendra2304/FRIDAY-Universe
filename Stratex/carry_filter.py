"""Run FU-X107 without selecting parameters from the replication panel."""
import argparse
import json
from pathlib import Path
from statistics import mean

import pandas as pd

from carry_stress import STEPS, REPLICATION, PERIODS, evaluate, load_window, prices
from funding_replay import attach_funding, UnsupportedFundingInterval


def replication_history(root, symbol, year):
    manifest = json.loads(Path(__file__).with_name("carry_replication.json").read_text())[symbol]
    end = "2026-12-01" if year == 2026 else f"{year + 1}-01-01"
    grid = pd.date_range(f"{year}-01-01", end, freq="4h", tz="UTC", inclusive="left")

    def select(kind):
        return {k: v for k, v in manifest[kind].items() if f"-{year}-" in k}

    bars, marks, spot = (prices(root / kind, select(kind), grid)
                         for kind in ("klines", "markPriceKlines", "spot"))
    rates = []
    for name, digest in select("fundingRate").items():
        import hashlib
        path = root / "fundingRate" / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Bad checksum for {name}")
        rates.append(pd.read_csv(path))
    frame = attach_funding(bars, marks, pd.concat(rates, ignore_index=True))
    return frame.assign(spot_open=spot.open, spot_close=spot.close, mark_open=marks.open,
                        mark_high=marks.high, mark_close=marks.close)


def screen(results):
    summary = []
    for year in PERIODS:
        rows = [r for r in results if r["symbol"] in REPLICATION and r["year"] == year and r["stress"]]
        selected = [r for r in rows if r["policy"] == "filtered"]
        control = [r for r in rows if r["policy"] == "continuous"]
        if (any(len(group) != len(REPLICATION)
                or {r["symbol"] for r in group} != set(REPLICATION) for group in (selected, control))
                or any(r.get("net") is None for r in rows)):
            summary.append(dict(year=year, qualified=False, reason="incomplete or breached"))
            continue
        a, b = (mean(float(r["return_pct"]) for r in group) for group in (selected, control))
        summary.append(dict(year=year, filtered=a, continuous=b,
                            qualified=a > max(0, b) and all(r["drawdown_pct"] <= 5 for r in selected)))
    return summary


def study(root):
    results = []
    unsupported = []
    for symbol in STEPS | REPLICATION:
        for year in PERIODS:
            try:
                load = load_window if symbol in STEPS else replication_history
                data = load(root, symbol, year)
            except UnsupportedFundingInterval as exc:
                unsupported.append(dict(symbol=symbol, year=year, reason=str(exc)))
                continue
            for stress in (False, True):
                for policy in ("continuous", "filtered"):
                    result = evaluate(data, symbol, stress, policy=policy)
                    results.append(dict(symbol=symbol, year=year, policy=policy, stress=stress, **result))
    summary = screen(results)
    return dict(qualified=all(s["qualified"] for s in summary), replication=summary,
                unsupported=unsupported, results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    print(json.dumps(study(parser.parse_args().archive), indent=2, allow_nan=False))
