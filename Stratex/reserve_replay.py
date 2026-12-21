"""Offline sensitivity study for the FU-X87 breakout. No strategy selection."""
import argparse
import json
from pathlib import Path

from monthly_replay import continuous


def study(root):
    for reserve in (0, 21):
        for multiplier in (1, 2):
            yield from continuous(root, reserve_bps=reserve, debit_multiplier=multiplier, audit=True)


def compare_stops(root):
    """Keep the original reserve, signal, risk and cost scenarios fixed."""
    for enabled in (False, True):
        for multiplier in (1, 2):
            for row in continuous(root, reserve_bps=21, debit_multiplier=multiplier,
                                  audit=True, funding_stop=enabled):
                yield dict(row, funding_stop=enabled)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_root", type=Path)
    parser.add_argument("--compare-stops", action="store_true")
    args = parser.parse_args()
    results = list((compare_stops if args.compare_stops else study)(args.archive_root))
    print(json.dumps(results, allow_nan=False, indent=2))
