"""Read-only scorecard provenance: file publication is not position observation."""

import datetime
import json
import os

import pytest

import daemon_book


@pytest.mark.parametrize(("kind", "fresh", "age"), [
    ("fresh", True, 10.0),
    ("stale", False, 1900.0),
    ("future", False, None),
    ("missing", False, None),
    ("invalid", False, None),
    ("naive", False, None),
    ("nonstring", False, None),
    ("absent_file", False, None),
])
def test_scorecard_observation_provenance(monkeypatch, tmp_path, kind, fresh, age):
    # Frozen clock and freshly written fixture produce deliberately conflicting
    # mtime vs observation evidence without touching any actual daemon state.
    now = 1766491200.0
    stamp = lambda seconds: datetime.datetime.fromtimestamp(
        now + seconds, datetime.timezone.utc).isoformat()
    generated_at = {
        "fresh": stamp(-10), "stale": stamp(-1900), "future": stamp(60),
        "missing": None, "invalid": "bad timestamp",
        "naive": stamp(-10).split("+")[0], "nonstring": 42,
    }.get(kind)
    path = tmp_path / "forward_scorecard.json"
    if kind != "absent_file":
        path.write_text(json.dumps({
            "generated_at": generated_at,
            "entrants": [{"open_positions": [{
                "venue": "paper", "symbol": "TEST", "side": "LONG", "qty": 1,
            }]}],
        }))
        os.utime(path, (now - 1, now - 1))
    monkeypatch.setattr(daemon_book.time, "time", lambda: now)
    monkeypatch.setattr(daemon_book, "_state_candidates",
                        lambda filename, env_var: [str(path)] if filename == path.name else [])
    book = daemon_book.live_book()
    assert book["rows_withheld"] is not fresh
    assert len(book["rows"]) == int(fresh)
    if kind != "absent_file":
        assert book["scorecard"]["fresh"] is fresh
        assert book["scorecard"]["age_seconds"] == age
        assert book["scorecard"]["generated_at"] == (generated_at if age is not None else None)
    else:
        assert book["scorecard"] is None


def test_open_positions_endpoint_preserves_unknown_scorecard_age(monkeypatch):
    import dashboard

    monkeypatch.setattr(daemon_book, "read_forward_scorecard", lambda: {
        "card": {}, "generated_at": None, "age_seconds": None, "fresh": False,
    })
    response = dashboard.app.test_client().get("/api/positions?status=OPEN")
    assert response.status_code == 200, response.get_data(as_text=True)
    payload = response.get_json()
    assert payload["positions"] == []
    assert payload["positions_source"] == "unavailable"
    assert payload["data_age"] is None
    assert payload["positions_generated_at"] is None
