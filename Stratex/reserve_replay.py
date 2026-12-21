"""Offline sensitivity study for the FU-X87 breakout. No strategy selection."""
import argparse
import json
from pathlib import Path

from monthly_replay import continuous, earlier_history, original_history


def study(root):
    for reserve in (0, 21):
        for multiplier in (1, 2):
            yield from continuous(root, reserve_bps=reserve, debit_multiplier=multiplier, audit=True)


def compare_stops(root, *, earlier=False):
    """Keep the original reserve, signal, risk and cost scenarios fixed."""
    for enabled in (False, True):
        for multiplier in (1, 2):
            for row in continuous(root, reserve_bps=21, debit_multiplier=multiplier,
                                  audit=True, funding_stop=enabled,
                                  history=earlier_history if earlier else original_history):
                yield dict(row, funding_stop=enabled,
                           period="2022-01/2023-12" if earlier else "2024-01/2026-11")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_root", type=Path)
    parser.add_argument("--compare-stops", action="store_true")
    parser.add_argument("--earlier", action="store_true",
                        help="Use only the separate January 2022 through December 2023 data")
    args = parser.parse_args()
    if args.earlier and not args.compare_stops:
        parser.error("--earlier requires --compare-stops")
    results = list(compare_stops(args.archive_root, earlier=args.earlier)
                   if args.compare_stops else study(args.archive_root))
    print(json.dumps(results, allow_nan=False, indent=2))
