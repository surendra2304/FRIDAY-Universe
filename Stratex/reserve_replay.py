"""Offline sensitivity study for the FU-X87 breakout. No strategy selection."""
import argparse
import json
from pathlib import Path

from monthly_replay import continuous


def study(root):
    for reserve in (0, 21):
        for multiplier in (1, 2):
            yield from continuous(root, reserve_bps=reserve, debit_multiplier=multiplier, audit=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_root", type=Path)
    results = list(study(parser.parse_args().archive_root))
    print(json.dumps(results, allow_nan=False, indent=2))
