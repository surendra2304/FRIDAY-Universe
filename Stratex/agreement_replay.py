"""Offline replay of cross-family agreement and two reversal controls."""

import argparse
import json
from pathlib import Path

import numpy as np

from funding_pressure import qualifies, replays
import strategy_ha_trend_one_candle_4h as one
import strategy_ha_trend_two_candle_4h as two
import strategy_donchian_turtle_n20_b26_4h as donchian
import strategy_bar_patterns_inside_bar_4h as inside

CONTROLS = ("ha", "donchian", "inside")
CANDIDATES = ("agree", "fade_agree")
ARMS = CONTROLS + CANDIDATES + ("isolated", "fade_isolated")


def votes(positions, volatility):
    result = {}
    best = 0
    for j, (a, b, d, i) in enumerate(positions):
        atr = float(volatility[j])
        if not np.isfinite(atr) or atr <= 0:
            continue
        family = (int(np.sign(a + b)), d, i)
        for key, side in zip(CONTROLS, family):
            if side:
                result.setdefault(key, (j, side, atr))
        n = sum(map(abs, family))
        score = sum(family)
        if n == 1:
            result.setdefault("isolated", (j, score, atr))
            result.setdefault("fade_isolated", (j, -score, atr))
        if n >= 2 and abs(score) == n and n > best:
            best = n
            sign = int(np.sign(score))
            result["agree"] = (j, sign, atr)
            result["fade_agree"] = (j, -sign, atr)
    return result


def opportunities(frames):
    def mask(module, frame):
        buy, sell = module.signal_masks(frame)
        if (buy & sell).any():
            raise ValueError("contradictory side")
        return buy.fillna(False).astype(int).to_numpy() - sell.fillna(False).astype(int).to_numpy()

    modules = (one, two, donchian, inside)
    active = np.array([[mask(m, d) for m in modules] for d in frames])
    atr = np.array([one.atr14(d, 14).to_numpy() for d in frames])
    first = max(260, *(m.WARMUP_BARS for m in modules))
    return [
        (i + 2, votes(active[:, :, i], atr[:, i]))
        for i in range(first, len(frames[0]) - 2)
        if active[:, :, i].any()
    ]


def decide(results, rows, arm):
    checks = {}
    for group, book in results.items():
        trial = book[arm]["stress"]
        beat = all(
            out["net"] > book[control]["stress"][delay][year]["net"]
            for delay, years in trial.items()
            for year, out in years.items()
            for control in CONTROLS
        )
        adjusted = []
        for delay in (0, 1):
            nets = [
                r["net"]
                for r in rows
                if r["panel"] == group and r["rule"] == arm and r["scenario"] == "stress" and r["delay"] == delay
            ]
            if len(nets) != sum(o["count"] for o in trial[str(delay)].values()):
                raise ValueError("missing ledger rows")
            if abs(sum(nets) - sum(o["net"] for o in trial[str(delay)].values())) > 1e-7:
                raise ValueError("ledger cash mismatch")
            adjusted.append(sum(sorted(nets)[:-2]))
        checks[group] = dict(qualified=qualifies(trial), beats_controls=beat, excluding_top_two=adjusted)
    return dict(
        passed=all(
            c["qualified"] and c["beats_controls"] and min(c["excluding_top_two"]) > 0 for c in checks.values()
        ),
        checks=checks,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data, ledger = replays(args.root, "agreement", "GRT FET STX EGLD AR MASK", opportunities, ARMS)
    decisions = {k: decide(data, ledger, k) for k in CANDIDATES}
    args.output.write_text(
        json.dumps(dict(decisions=decisions, orders=0, results=data), indent=2, allow_nan=False) + "\n"
    )
    args.output.with_suffix(".jsonl").write_text("".join(json.dumps(r, allow_nan=False) + "\n" for r in ledger))
