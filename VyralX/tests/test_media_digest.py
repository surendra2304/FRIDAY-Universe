"""Digest implementation remains exact when Python 3.11's helper is absent."""
import hashlib
import io

import pytest

from app.services.media_digest import stream_sha256


def test_sha256_stream_is_exact_and_bounded(monkeypatch):
    monkeypatch.delattr(hashlib, "file_digest", raising=False)
    payload = b"0123456789" * 300000 + b"tail"
    class BoundedStream(io.BytesIO):
        def read(self, size=-1):
            assert 0 < size <= 1024 * 1024
            return super().read(size)
    assert stream_sha256(BoundedStream(payload)) == hashlib.sha256(payload).hexdigest()
    assert stream_sha256(BoundedStream(payload+b"tamper")) != hashlib.sha256(payload).hexdigest()
    assert stream_sha256(BoundedStream(b"")) == hashlib.sha256(b"").hexdigest()


def test_digest_io_failure_propagates(monkeypatch):
    monkeypatch.delattr(hashlib, "file_digest", raising=False)
    class BrokenStream:
        def read(self, size):
            raise OSError("synthetic file failure")
    with pytest.raises(OSError):
        stream_sha256(BrokenStream())
