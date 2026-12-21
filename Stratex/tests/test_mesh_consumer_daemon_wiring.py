"""The live Stratex daemon wires the paper-only Memora advisory consumer."""

from __future__ import annotations

import os
import sys
import threading
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))


def test_daemon_starts_and_stops_mesh_consumer_thread(monkeypatch):
    import autonomy.memora_client as memora_client_module
    import autonomy.mesh_decision as mesh_decision_module
    from autonomy.run_daemon import StratexTradingEngine

    calls = []
    called = threading.Event()

    def fake_consume(feed_client, *, consumer_id="stratex-journey", **_kw):
        calls.append((feed_client, consumer_id))
        called.set()
        return {
            "status": "ok",
            "consumer_id": consumer_id,
            "decisions": [],
            "next_after_id": 0,
        }

    monkeypatch.setenv("STRATEX_MESH_CONSUMER_ID", "stratex-journey")
    monkeypatch.setenv("STRATEX_MESH_CONSUMER_INTERVAL_SEC", "1")
    monkeypatch.setattr(memora_client_module, "memora_client", object())
    monkeypatch.setattr(mesh_decision_module, "consume_and_decide", fake_consume)

    engine = object.__new__(StratexTradingEngine)
    engine._mesh_consumer_stop = threading.Event()
    engine._mesh_consumer_thread = None

    engine._start_mesh_consumer()
    assert called.wait(timeout=3), "mesh consumer loop did not run"
    engine._stop_mesh_consumer()

    assert calls and calls[0][1] == "stratex-journey"
    assert engine._mesh_consumer_thread is None
