"""Memora Gemini embedding warmup runs the client build and first call off-request."""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from storage.vector.embedding import EmbeddingGenerator


class _FakeModels:
    def __init__(self):
        self.calls = []

    def embed_content(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(embeddings=[SimpleNamespace(values=[0.1, 0.2])])


class _FakeClient:
    def __init__(self):
        self.models = _FakeModels()


def test_warm_gemini_builds_client_and_makes_one_small_call(monkeypatch):
    client = _FakeClient()
    monkeypatch.setattr(EmbeddingGenerator, "_gemini_client", None)
    monkeypatch.setattr(EmbeddingGenerator, "_get_gemini_api_key", classmethod(lambda cls: "test-key"))
    monkeypatch.setattr(EmbeddingGenerator, "_get_gemini_client", classmethod(lambda cls: client))

    result = EmbeddingGenerator.warm_gemini()
    assert result["state"] == "ok"
    assert result["client_build_s"] >= 0.0
    assert result["first_embed_s"] >= 0.0
    assert len(client.models.calls) == 1
    assert client.models.calls[0]["contents"] == "warmup"


def test_warm_gemini_failure_is_fail_soft(monkeypatch):
    class _BrokenModels:
        def embed_content(self, **_kwargs):
            raise RuntimeError("network down")

    class _BrokenClient:
        models = _BrokenModels()

    monkeypatch.setattr(EmbeddingGenerator, "_gemini_client", None)
    monkeypatch.setattr(EmbeddingGenerator, "_get_gemini_api_key", classmethod(lambda cls: "test-key"))
    monkeypatch.setattr(EmbeddingGenerator, "_get_gemini_client", classmethod(lambda cls: _BrokenClient()))

    result = EmbeddingGenerator.warm_gemini()
    assert result["state"] == "failed"
    assert result["error"] == "RuntimeError"


def test_warm_gemini_without_key_is_skipped(monkeypatch):
    monkeypatch.setattr(EmbeddingGenerator, "_get_gemini_api_key", classmethod(lambda cls: None))
    result = EmbeddingGenerator.warm_gemini()
    assert result["state"] == "no_api_key"
