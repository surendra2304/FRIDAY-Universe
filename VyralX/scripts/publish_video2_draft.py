#!/usr/bin/env python3
"""Retired standalone private draft uploader.

Even a private/draft upload sends media to an external service. A standalone
script, previous failure, local filename or command-line flag is not exact
owner approval of media, metadata and privacy. Use the normal durable
owner-reviewed publishing workflow and its approved digest instead.
"""
from __future__ import annotations

import sys


def main() -> int:
    print(
        "HELD: standalone publishing retired. Use the normal exact-digest "
        "owner-reviewed publish workflow; no upload or metadata write attempted.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
