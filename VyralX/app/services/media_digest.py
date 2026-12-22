"""Streaming SHA-256 for exact media receipts, including Python 3.10."""
from __future__ import annotations

import hashlib
from typing import BinaryIO

_CHUNK_BYTES = 1024 * 1024


def stream_sha256(stream: BinaryIO) -> str:
    """Hash every byte from the current stream position without loading all media.

    File opening, authorization, size restrictions, and immutable staging stay
    with the caller. Any I/O failure propagates to its existing fail-closed gate.
    """
    digest = hashlib.sha256()
    while True:
        chunk = stream.read(_CHUNK_BYTES)
        if not chunk:
            break
        digest.update(chunk)
    return digest.hexdigest()
