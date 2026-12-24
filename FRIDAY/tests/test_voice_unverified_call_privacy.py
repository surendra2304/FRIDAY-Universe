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


def test_initial_and_rebuilt_sessions_have_no_external_tools():
    job = _top_function("entrypoint")
    calls = set(_calls(job))
    assert "_voice_tools" not in calls
    assert "build_voice_tools" not in calls
    constructors = [node for node in ast.walk(job) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "Agent"]
    assert len(constructors) == 1
    tools = next(kw.value for kw in constructors[0].keywords if kw.arg == "tools")
    assert isinstance(tools, ast.List) and tools.elts == []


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
    assert "cannot end the call by voice" in prompt
    assert "Never claim" in prompt


def test_no_private_imports_in_boot_warmup():
    imports = [alias.name for node in ast.walk(_top_function("_warm_up_background")) if isinstance(node, ast.Import) for alias in node.names]
    assert "friday.memory.memora_client" not in imports
    assert "friday.voice.brain_bridge" not in imports


def test_unverified_transcription_does_not_prime_owner_name():
    module = _module()
    vocabulary = next(n.value for n in module.body if isinstance(n, ast.AnnAssign)
                      and isinstance(n.target, ast.Name) and n.target.id == "_FLEET_VOCABULARY")
    words = ast.literal_eval(vocabulary)
    assert "Surendra" not in words
    assert "FRIDAY" in words
