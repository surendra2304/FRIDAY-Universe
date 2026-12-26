#!/usr/bin/env python3
"""Retired legacy publication entrypoint.

The normal durable owner-reviewed workflow must bind exact media, metadata
and privacy to owner approval. Standalone upload, replay, deletion or provider
metadata operations are prohibited here.
"""
from __future__ import annotations

import sys

def delete_old_video(service, video_id: str):
    raise RuntimeError("HELD: legacy direct publication retired; exact-digest owner review required")


def main() -> int:
    print(
        "HELD: standalone publishing retired. Use the normal exact-digest "
        "owner-reviewed publish workflow; no upload or metadata write attempted.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
