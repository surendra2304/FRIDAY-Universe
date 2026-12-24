"""VyralX source-cache regression tests; transport mocked, no network/media downloads."""
from dataclasses import replace
from contextlib import contextmanager

import pytest

from app.services import remix_flow as flow


def source(url="https://example.invalid/first.mp4"):
    return flow.ProvenanceRecord(
        platform="wikimedia_commons",
        title="Synthetic", author="Test",
        source_page_url="https://example.invalid/source",
        media_url=url,
        license_name="CC BY", license_url="https://creativecommons.org/licenses/by/4.0/",
        retrieved_at="2026-12-23", license_class="cc_by", allowed=True,
    )


def transport(monkeypatch, responses):
    calls = []

    class Client:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        @contextmanager
        def stream(self, method, url):
            calls.append(url)
            chunks, status_error, close_error = responses.pop(0)

            class Response:
                def raise_for_status(self):
                    if status_error:
                        raise RuntimeError("synthetic HTTP failure")

                def iter_bytes(self, size):
                    for chunk in chunks:
                        if isinstance(chunk, Exception):
                            raise chunk
                        yield chunk

            yield Response()
            if close_error:
                raise RuntimeError("synthetic stream close failure")

    monkeypatch.setattr(flow.httpx, "Client", Client)
    return calls


def test_complete_download_is_reused(monkeypatch, tmp_path):
    r = source()
    calls = transport(monkeypatch, [([b"complete", b"-bytes"], False, False)])
    path = flow.download_media(r, tmp_path)
    assert path.read_bytes() == b"complete-bytes"
    assert flow.download_media(r, tmp_path) == path
    assert calls == [r.media_url]
    assert list(tmp_path.iterdir()) == [path]


def test_interrupted_download_is_not_cached(monkeypatch, tmp_path):
    r = source()
    calls = transport(monkeypatch, [
        ([b"partial", RuntimeError("synthetic interruption")], False, False),
        ([b"complete"], False, False),
    ])
    with pytest.raises(RuntimeError, match="interruption"):
        flow.download_media(r, tmp_path)
    assert not list(tmp_path.iterdir())
    assert flow.download_media(r, tmp_path).read_bytes() == b"complete"
    assert calls == [r.media_url, r.media_url]


def test_changed_media_url_never_reuses_old_bytes(monkeypatch, tmp_path):
    r = source()
    changed = replace(r, media_url="https://example.invalid/second.mp4")
    assert r.record_id == changed.record_id
    calls = transport(monkeypatch, [([b"first"], False, False), ([b"second"], False, False)])
    old_path = flow.download_media(r, tmp_path)
    new_path = flow.download_media(changed, tmp_path)
    assert old_path != new_path
    assert old_path.read_bytes() == b"first"
    assert new_path.read_bytes() == b"second"
    assert calls == [r.media_url, changed.media_url]


def test_empty_stream_rejected(monkeypatch, tmp_path):
    transport(monkeypatch, [([], False, False)])
    with pytest.raises(ValueError, match="no media bytes"):
        flow.download_media(source(), tmp_path)
    assert not list(tmp_path.iterdir())


def test_http_error_never_writes_cache(monkeypatch, tmp_path):
    transport(monkeypatch, [([b"unused"], True, False)])
    with pytest.raises(RuntimeError, match="HTTP failure"):
        flow.download_media(source(), tmp_path)
    assert not list(tmp_path.iterdir())


def test_stream_close_failure_never_writes_cache(monkeypatch, tmp_path):
    transport(monkeypatch, [([b"false complete"], False, True)])
    with pytest.raises(RuntimeError, match="close failure"):
        flow.download_media(source(), tmp_path)
    assert not list(tmp_path.iterdir())


def test_legacy_cache_is_not_trusted(monkeypatch, tmp_path):
    r = source()
    old_path = tmp_path / (r.record_id + ".mp4")
    old_path.write_bytes(b"legacy incomplete")
    calls = transport(monkeypatch, [([b"fresh"], False, False)])
    new_path = flow.download_media(r, tmp_path)
    assert new_path != old_path
    assert new_path.read_bytes() == b"fresh"
    assert old_path.read_bytes() == b"legacy incomplete"
    assert calls == [r.media_url]


def test_failed_rights_gate_never_downloads(monkeypatch, tmp_path):
    calls = transport(monkeypatch, [])
    with pytest.raises(ValueError):
        flow.download_media(replace(source(), allowed=False), tmp_path)
    assert calls == []
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("revoked", [
    {"license_url": "https://creativecommons.org/licenses/by-nc/4.0/"},
    {"license_name": "CC BY-ND"},
    {"license_url": "https://creativecommons.org/licenses/by-nd/4.0/"},
])
def test_changed_restrictive_rights_never_reuse_cached_bytes(monkeypatch, tmp_path, revoked):
    reusable = source()
    calls = transport(monkeypatch, [([b"synthetic-complete"], False, False)])
    cached = flow.download_media(reusable, tmp_path)
    conflicting = replace(reusable, **revoked)
    assert conflicting.allowed is True  # Persisted decision predates the metadata change.
    assert conflicting.media_url == reusable.media_url
    assert conflicting.record_id == reusable.record_id
    with pytest.raises(ValueError, match="source licence metadata is not reusable"):
        flow.download_media(conflicting, tmp_path)
    assert calls == [reusable.media_url]
    assert cached.read_bytes() == b"synthetic-complete"
    assert list(tmp_path.iterdir()) == [cached]
    assert flow.download_media(reusable, tmp_path) == cached
    assert calls == [reusable.media_url]
