#!/usr/bin/env python3
"""Retired standalone uploader. Use the exact owner-reviewed publishing workflow."""
import sys


def main() -> int:
    print(
        "HELD: standalone publishing retired; exact owner-reviewed digest workflow required.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
