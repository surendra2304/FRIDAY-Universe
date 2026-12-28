"""Sensitivity of the three-slot daily breakout replay to date and scan order."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from statistics import median
from pathlib import Path

from funding_replay import load_archive, UnsupportedFundingInterval
from union_lab import prepare, simulate, HERE


def rotate(book, offset):
    t, bars, signals, limits = book
    keys = list(bars)
    return t, {s: bars[s] for s in keys[offset:] + keys[:offset]}, signals, limits


def summarize(rows):
    nets = [r["net"] for r in rows]
    return dict(trials=len(rows), profitable=sum(bool(n>0) for n in nets),
                halted=sum(r["halt"] is not None for r in rows), worst_net=min(nets),
                median_net=median(nets), best_net=max(nets),
                max_drawdown=max(r["drawdown"] for r in rows),
                min_trades=min(r["trades"] for r in rows),
                consistent=all(r["net"]>0 and (r["pf"] or 0)>=1.2 and r["halt"] is None
                               and r["trades"]>=100 for r in rows))


def evaluate(job):
    book, name = job
    out = []
    for offset in range(len(book[1])):
        prepared = rotate(book, offset)
        for day in (261, 351, 441):
            r, _ = simulate(prepared, name, True, 1, start_day=day)
            out.append(dict(priority=offset, start_day=day, **r))
    return name, dict(summary=summarize(out), runs=out)


def run(root, early):
    extra = {}
    excluded = []
    if early:
        manifest = HERE/"expanded_history.json"
        for symbol in json.loads(manifest.read_text()):
            try:
                extra[symbol] = load_archive(root, symbol, manifest).reset_index(drop=True)
            except UnsupportedFundingInterval:
                excluded.append(symbol)
    book = prepare(root, early, extra)
    with ProcessPoolExecutor(max_workers=3) as pool:
        data = dict(pool.map(evaluate, [(book, name) for name in
                                        ("union", "bollinger", "donchian", "agreement", "union_long")]))
    return dict(markets=list(book[1]), unsupported_additions=excluded, results=data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--early", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.root, args.early), indent=2, allow_nan=False))
