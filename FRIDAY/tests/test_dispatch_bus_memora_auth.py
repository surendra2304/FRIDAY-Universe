"""TASK-P19-22 (F2): Memora dispatch must authenticate as the FRIDAY caller.

Memora resolves the expected key by X-Agent-Name
(Memora/apps/api/dependencies.py AGENT_API_KEY_ENV_VARS: friday ->
FRIDAY_API_KEY). The bus previously sent x-api-key only, resolving the
generic MEMORA_API_KEY fallback -- Memora's own identity key -- which
Memora rejects with 401 "Invalid agent credentials" for the friday
identity (P17-03 run 4, P19-21 cp1 hop 2).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

_CORE_SRC = Path(__file__).resolve().parent.parent / "apps" / "core" / "src"
if _CORE_SRC.is_dir() and str(_CORE_SRC) not in sys.path:
    sys.path.insert(0, str(_CORE_SRC))

from friday_core.universe_dispatch_bus import UniverseDispatchBus  # noqa: E402


@pytest.fixture()
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in list(os.environ):
        if name.startswith("FRIDAY_DISPATCH_") or name.endswith("_API_KEY") or name.endswith("_URL"):
            monkeypatch.delenv(name, raising=False)


def _memora_headers() -> dict[str, str]:
    bus = UniverseDispatchBus()
    return UniverseDispatchBus._headers(bus._configs["Memora"])


def test_memora_headers_carry_friday_identity_and_caller_key(
    clean_env: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FRIDAY_API_KEY", "test-friday-key")
    monkeypatch.setenv("MEMORA_API_KEY", "test-memora-identity-key")
    headers = _memora_headers()
    assert headers["X-Agent-Name"] == "FRIDAY"
    assert headers["x-api-key"] == "test-friday-key"


def test_memora_never_falls_back_to_memora_identity_key(
    clean_env: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MEMORA_API_KEY", "test-memora-identity-key")
    headers = _memora_headers()
    assert headers["X-Agent-Name"] == "FRIDAY"
    assert "x-api-key" not in headers


def test_dispatch_specific_memora_key_wins(
    clean_env: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FRIDAY_API_KEY", "test-friday-key")
    monkeypatch.setenv("FRIDAY_DISPATCH_MEMORA_API_KEY", "test-dispatch-key")
    headers = _memora_headers()
    assert headers["x-api-key"] == "test-dispatch-key"


def test_extra_header_env_overrides_agent_name(
    clean_env: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FRIDAY_API_KEY", "test-friday-key")
    monkeypatch.setenv("FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER", "X-Agent-Name: friday")
    headers = _memora_headers()
    assert headers["X-Agent-Name"] == "friday"


def test_other_agents_unchanged(
    clean_env: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("INFERENCE_API_KEY", "test-inference-key")
    bus = UniverseDispatchBus()
    headers = UniverseDispatchBus._headers(bus._configs["Inference"])
    assert headers == {"x-api-key": "test-inference-key"}
