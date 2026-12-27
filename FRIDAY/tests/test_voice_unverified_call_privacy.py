"""Production entrypoint must fail closed until signed owner proof is enforced."""
import ast
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "src/friday/voice/livekit_worker.py"


def _module():
    return ast.parse(SOURCE.read_text(encoding="utf-8"))


def _top_function(name):
    return next(node for node in _module().body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name)


def _calls(node):
    for call in ast.walk(node):
        if isinstance(call, ast.Call):
            function = call.func
            yield function.id if isinstance(function, ast.Name) else function.attr if isinstance(function, ast.Attribute) else None


def test_no_private_memory_preload_or_late_injection_from_entrypoint():
    job = _top_function("entrypoint")
    calls = set(_calls(job))
    assert "_owner_memory_lines_async" not in calls
    assert "_owner_memory_lines" not in calls
    assert "_inject_memory_block" not in calls
    assert "_instructions" not in calls
    assert "_unverified_call_instructions" in calls


def test_initial_and_rebuilt_sessions_have_only_guarded_reader_and_current_call_control():
    job = _top_function("entrypoint")
    calls = set(_calls(job))
    assert "_voice_tools" not in calls
    assert "build_voice_tools" not in calls
    constructors = [node for node in ast.walk(job) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "Agent"]
    assert len(constructors) == 1
    tools = next(kw.value for kw in constructors[0].keywords if kw.arg == "tools")
    assert isinstance(tools, ast.Name) and tools.id == "tools"
    builder = next(node.value for node in ast.walk(job) if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == "tools"
                           for target in node.targets))
    assert isinstance(builder, ast.Call) and builder.func.id == "build_scoped_voice_tools"
    base = builder.args[0]
    assert isinstance(base, ast.List) and len(base.elts) == 2
    assert set(_calls(base)) == {"make_end_current_call_tool", "make_owner_read_tool"}
    assert isinstance(builder.args[1], ast.Name) and builder.args[1].id == "device_action"


def test_no_cross_session_private_results_or_recovery_dispatch():
    job = _top_function("entrypoint")
    assert "pop_late_results" not in set(_calls(job))
    assert "_recover_dropped_fragment" not in set(_calls(job))


def test_public_prompt_does_not_contain_owner_data_and_preserves_call_control():
    function = _top_function("_unverified_call_instructions")
    module = ast.Module(body=[function], type_ignores=[])
    ns = {}
    exec(compile(module, "<public voice prompt>", "exec"), ns)
    prompt = ns["_unverified_call_instructions"]()
    assert "Surendra" not in prompt and "Hyderabad" not in prompt
    assert "execute_friday_task" not in prompt
    assert "no verified owner access" in prompt
    assert "English" in prompt and "Telugu" in prompt
    assert "end_current_call" in prompt
    assert "Never claim" in prompt


def test_no_private_imports_in_boot_warmup():
    imports = [alias.name for node in ast.walk(_top_function("_warm_up_background")) if isinstance(node, ast.Import) for alias in node.names]
    assert "friday.memory.memora_client" not in imports
    assert "friday.voice.brain_bridge" not in imports


def test_guard_actual_worker_lifecycle_and_default_off():
    job = _top_function("entrypoint")
    calls = set(_calls(job))
    assert {"capture_sdk_final", "retire_final", "membership_changed"} <= calls
    assert "capture_final" not in calls  # never bypass the SDK item authority guard
    assert "OwnerVoiceReader" in calls and "close" in calls
    assert "FRIDAY_VOICE_SIGNED_READER_ENABLED" in [node.value for node in ast.walk(job)
        if isinstance(node, ast.Constant)]
    recover = next(node for node in ast.walk(job) if isinstance(node, ast.AsyncFunctionDef)
                   and node.name == "_recover")
    assert "invalidate" in set(_calls(recover))


def test_unverified_transcription_does_not_prime_owner_name():
    module = _module()
    vocabulary = next(n.value for n in module.body if isinstance(n, ast.AnnAssign)
                      and isinstance(n.target, ast.Name) and n.target.id == "_FLEET_VOCABULARY")
    words = ast.literal_eval(vocabulary)
    assert "Surendra" not in words
    assert "FRIDAY" in words


def test_actual_worker_default_off_ignores_signing_key(monkeypatch):
    """The real worker expression must not enable a configured key by itself."""
    import os
    from friday.voice.owner_session import usable_voice_signing_key

    job = _top_function("entrypoint")
    assignment = next(node for node in ast.walk(job) if isinstance(node, ast.Assign)
                      and any(isinstance(target, ast.Name) and target.id == "owner_key"
                              for target in node.targets))
    expression = compile(ast.Expression(body=assignment.value), "<actual default-off expression>", "eval")
    monkeypatch.setenv("FRIDAY_VOICE_BRIDGE_SIGNING_KEY", "synthetic-voice-key-0123456789-abcd")
    monkeypatch.delenv("FRIDAY_VOICE_SIGNED_READER_ENABLED", raising=False)
    assert eval(expression, {"os": os}) == ""
    assert not usable_voice_signing_key(eval(expression, {"os": os}))
    for value in ("0", "true", "True", "yes"):
        monkeypatch.setenv("FRIDAY_VOICE_SIGNED_READER_ENABLED", value)
        assert eval(expression, {"os": os}) == ""
    monkeypatch.setenv("FRIDAY_VOICE_SIGNED_READER_ENABLED", "1")
    assert eval(expression, {"os": os}) is None
