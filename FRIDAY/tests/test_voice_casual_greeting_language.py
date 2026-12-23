"""Actual LiveKit greeting entrypoint and shared reply-language prompt regression."""
import ast
import asyncio
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from friday.voice import language_profiles


def _functions():
    source = Path(__file__).resolve().parents[1] / "src/friday/voice/livekit_worker.py"
    nodes = ast.parse(source.read_text(encoding="utf-8"))
    return [node for node in ast.walk(nodes)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name in {"_greet_when_ready", "_initial_greeting_prompt", "_instructions"}]


def _context():
    ctx = {
        "asyncio": asyncio, "time": time,
        "logger": SimpleNamespace(info=lambda *a: None, error=lambda *a: None),
        "greeting_enabled": True, "live": {"closing": False}, "greet_timing": {},
        "ctx": SimpleNamespace(room=SimpleNamespace(remote_participants=[1])),
        "turn": {}, "_t_connected": time.time(), "_GREETING_MODEL_WAIT_S": 1,
        "_format_greeting_onset": lambda _: "fixture",
        "_greeting_delivered": lambda *args: True,
        "BASE_INSTRUCTIONS": "Fixture",
        "_extra_instruction_sections": language_profiles.instruction_section,
    }
    exec(compile(ast.Module(body=_functions(), type_ignores=[]), "actual-worker", "exec"), ctx)
    return ctx


@pytest.mark.asyncio
@pytest.mark.parametrize("profile", ["", "bilingual", "en-IN"])
async def test_unsolicited_greeting_is_casual_english_only(monkeypatch, profile):
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", profile)
    ctx = _context()
    ctx["greeting_state"] = {"attempted": False, "user_spoke": False}
    spoken = []
    session = SimpleNamespace(generate_reply=lambda *, user_input: spoken.append(user_input))
    await ctx["_greet_when_ready"](session)
    await ctx["_greet_when_ready"](session)
    assert len(spoken) == 1
    assert spoken[0].startswith("Greet the user warmly as FRIDAY")
    assert "English (India) ONLY" in spoken[0]
    assert "close friend" in spoken[0]
    assert "Telugu line" not in spoken[0]
    assert not any("\u0c00" <= c <= "\u0c7f" for c in spoken[0])


@pytest.mark.asyncio
async def test_user_first_turn_does_not_trigger_second_greeting(monkeypatch):
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "bilingual")
    ctx = _context()
    ctx["greeting_state"] = {"attempted": False, "user_spoke": True}
    spoken = []
    await ctx["_greet_when_ready"](SimpleNamespace(generate_reply=lambda *, user_input: spoken.append(user_input)))
    assert spoken == []
    assert not ctx["greeting_state"]["attempted"]


def test_explicit_language_profile_and_natural_turn_switch(monkeypatch):
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "te-IN")
    ctx = _context()
    assert "Telugu ONLY" in ctx["_initial_greeting_prompt"]()
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "bilingual")
    prompt = ctx["_instructions"](with_memory=False)
    assert "English only" in prompt
    assert "Romanized Telugu" in prompt
    assert "switch to English" in prompt
    assert "one primary reply language" in prompt
    assert "unless explicitly requested" in prompt
    assert "mirroring a mix" not in prompt
