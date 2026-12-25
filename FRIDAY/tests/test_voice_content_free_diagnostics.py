"""Exercise exact worker event handlers with synthetic sensitive markers."""
import ast
import logging
import time
from pathlib import Path
from types import SimpleNamespace

SOURCE = Path(__file__).resolve().parents[1] / "src/friday/voice/livekit_worker.py"


def _find(name):
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    return next(n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)


class Session:
    def __init__(self):
        self.callbacks = {}

    def on(self, event):
        def register(fn):
            self.callbacks[event] = fn
            return fn
        return register


def test_actual_live_callbacks_keep_transcript_in_memory_and_ui_not_journal(caplog):
    marker = "SYNTHETIC_PRIVATE_TRANSCRIPT_8271"
    reply = "SYNTHETIC_PRIVATE_REPLY_8272"
    session = Session()
    turn = {"transcript": [], "assistant_items": []}
    published = []
    ns = {
        "time": time, "logger": logging.getLogger("voice.diagnostic.fixture"),
        "turn": turn, "input_watch": {}, "greeting_state": {}, "fragment_watch": {},
        "ctx": SimpleNamespace(room=object()),
        "asyncio": SimpleNamespace(ensure_future=lambda value: value),
        "_publish_user_transcript_in_order": lambda previous, room, seq, text, final: published.append((text, final)),
        "_correct_fleet_terms": lambda text: text + " corrected",
        "_fragment_user_final": lambda *args: [{"text": marker, "during": ["fixture-turn"]}],
        "_append_transcript": lambda records, role, text: records.append((role, text)),
        "live": {"session": session},
        "_error_event_details": lambda ev: (str(ev.error), False),
        "session_listening": SimpleNamespace(set=lambda: None),
        "owner_reader": SimpleNamespace(capture_final=lambda *args: None),
    }
    exec(compile(ast.Module(body=[_find("_wire_session")], type_ignores=[]), "<worker callbacks>", "exec"), ns)
    with caplog.at_level(logging.INFO, logger="voice.diagnostic.fixture"):
        ns["_wire_session"](session)
        session.callbacks["user_input_transcribed"](SimpleNamespace(is_final=False, transcript=marker))
        session.callbacks["user_input_transcribed"](SimpleNamespace(is_final=True, transcript=marker))
        session.callbacks["conversation_item_added"](SimpleNamespace(item=SimpleNamespace(role="user", text_content=marker)))
        session.callbacks["conversation_item_added"](SimpleNamespace(item=SimpleNamespace(role="assistant", text_content=reply)))
        session.callbacks["error"](SimpleNamespace(error=RuntimeError(marker)))
    assert published == [(marker, False), (marker, True)]
    assert turn["last_control_turn"][:2] == (marker, 1)
    assert turn["last_control_turn"][3] is session
    assert turn["pending_text"] == marker + " corrected"
    assert turn["transcript"] == [("user", marker + " corrected"), ("assistant", reply)]
    assert marker not in caplog.text and reply not in caplog.text
    assert "final=True chars=" in caplog.text
    assert "fleet-term correction applied" in caplog.text
    assert "role=assistant chars=" in caplog.text
    assert "RuntimeError" in caplog.text
    assert ns["live"]["session_error"]["text"] == marker


def test_watchdog_and_recovery_logging_never_slice_payload_into_diagnostics():
    for name in ("_watch_turns", "_attempt_rung", "_flush_watch_on_stop", "_recover_dropped_fragment"):
        fn = _find(name)
        for call in ast.walk(fn):
            if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
                continue
            if not isinstance(call.func.value, ast.Name) or call.func.value.id != "logger":
                continue
            rendered = ast.unparse(call)
            assert "pending_text[:" not in rendered
            assert "text[:" not in rendered
            assert 'get("text")' not in rendered or "len(" in rendered
            assert "exc_info=True" not in rendered
