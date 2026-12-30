"""Read-only verifier for Stratex frozen demo evidence."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Stratex"))
from measurement.demo_reconciliation import assess, freeze  # noqa: E402


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON key")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="command")
    create = commands.add_parser("freeze")
    create.add_argument("strategy")
    create.add_argument("start", type=int)
    create.add_argument("equity", type=int)
    verify = commands.add_parser("verify")
    verify.add_argument("files", nargs=3, type=Path, metavar="JSON")
    args = parser.parse_args()
    try:
        if args.command == "freeze":
            result = freeze(args.strategy, args.start, args.equity)
        else:
            if args.files[1].samefile(args.files[2]):
                raise ValueError("separate demo export required")
            result = assess(
                *(
                    json.loads(p.read_text(encoding="utf8"), object_pairs_hook=unique)
                    for p in args.files
                )
            )
        print(json.dumps(result, allow_nan=False))
        return 0
    except (ValueError, KeyError, TypeError, OSError, AttributeError, RecursionError) as error:
        print(json.dumps(dict(blocked=True, reason=str(error))))
        return 1


if __name__ == "__main__":
    sys.exit(main())
