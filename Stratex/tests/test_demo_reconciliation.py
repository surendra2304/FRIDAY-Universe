import json
import subprocess
import sys
from pathlib import Path

import pytest

from measurement.demo_reconciliation import DAY, assess, freeze

START = 19000 * DAY
CLI = Path(__file__).resolve().parents[2] / "Sentinel/scripts/verify_demo_forward.py"


def fixture(n=100):
    book = freeze("ichimoku_trend", START, 1000000)
    rows, marks = [], []
    balance = book["equity"]
    for i in range(56 * DAY // 30 + 1):
        ts = START + 30 * i
        if 0 < i <= 2 * n:
            gross = 0 if i % 2 else 10
            rows.append(
                dict(
                    strategy=book["strategy"],
                    mode="demo",
                    config_hash=book["config_hash"],
                    ts=ts,
                    symbol="BTCUSDT",
                    quantity=1,
                    price=100,
                    execution_id=str(i),
                    trade_id=str((i + 1) // 2),
                    event="open" if i % 2 else "close",
                    gross_pnl=gross,
                    fees=2,
                    funding=1,
                    slippage=1,
                    net_pnl=gross - 2,
                )
            )
            balance += gross - 2
        marks.append([ts, 0, balance])
    export = dict(book=book, end=ts, complete=True, fills=rows, marks=marks)
    return book, dict(export, fills=[r.copy() for r in reversed(rows)]), export


def test_sentinel_stress(tmp_path):
    book, local, venue = fixture(10000)
    files = [tmp_path / name for name in ("book", "local", "venue")]
    for path, obj in zip(files, (book, local, venue)):
        path.write_text(json.dumps(obj))
    command = [sys.executable, CLI, "verify", *files]
    result = json.loads(subprocess.check_output(command))
    assert result["closed"] == 10000 and result["net_micro_usd"] == 60000
    files[2].write_text('{"complete":true,"complete":false}')
    blocked = subprocess.run(command, capture_output=True)
    assert blocked.returncode == 1 and json.loads(blocked.stdout)["blocked"]


def test_reconciliation():
    book, local, venue = fixture()
    assert assess(book, local, venue)["closed"] == 100
    row = local["fills"][0]
    for key in row.copy():
        original = row.pop(key)
        with pytest.raises(ValueError):
            assess(book, local, venue)
        row[key] = original
    for key, value in dict(
        execution_id="x", fees=3, funding=2, slippage=2, price=101, strategy="other", mode="live", config_hash="bad"
    ).items():
        local["fills"][0] = dict(row, **{key: value})
        with pytest.raises(ValueError):
            assess(book, local, venue)
    local["fills"][0] = row
    venue["fills"].append(venue["fills"][0])
    with pytest.raises(ValueError, match="duplicate"):
        assess(book, local, venue)
    venue["fills"] = venue["fills"][:-2]
    with pytest.raises(ValueError, match="set mismatch"):
        assess(book, local, venue)


def test_gates():
    book, local, venue = fixture(99)
    with pytest.raises(ValueError, match="insufficient"):
        assess(book, local, venue)
    venue["end"] -= 1
    with pytest.raises(ValueError, match="window"):
        assess(book, local, venue)
    venue["end"] += 1
    venue["marks"].pop(1)
    with pytest.raises(ValueError, match="scan"):
        assess(book, local, venue)
    book["equity"] += 1
    with pytest.raises(ValueError, match="drift"):
        assess(book, local, venue)
    with pytest.raises(KeyError):
        freeze("unknown", START, 1)


@pytest.mark.parametrize("loss,reason", [(30000, "daily"), (50000, "drawdown")])
def test_transient_stop(loss, reason):
    book, local, venue = fixture()
    venue["marks"][1] = [START + 30, 2 - loss, 1000000 - loss]
    with pytest.raises(ValueError, match=reason):
        assess(book, local, venue)


def test_drawdown_across_days():
    book, local, venue = fixture()
    # Keep the first trade open across two midnights, defer all later fills.
    for source in (local, venue):
        for row in source["fills"]:
            if row["event"] != "open" or row["trade_id"] != "1":
                row["ts"] += 2 * DAY
    marks = venue["marks"]
    marks[2:] = [
        [START + i * 30, 2 - loss, 1000000 - loss]
        for i in range(2, 5762)
        for loss in [20000 if i <= 2880 else 40000 if i <= 5760 else 50000]
    ] + [[ts + 2 * DAY, u, e] for ts, u, e in marks[2:-5760]]
    with pytest.raises(ValueError, match="drawdown"):
        assess(book, local, venue)


def test_midnight_loss_cannot_reset_before_check():
    book, local, venue = fixture()
    for source in (local, venue):
        for fill in source["fills"]:
            if fill["execution_id"] != "1":
                fill["ts"] += DAY
    marks = venue["marks"]
    marks[2:] = [
        [START + i * 30, 2 - loss, 1000000 - loss]
        for i in range(2, 2882)
        for loss in [29000 if i < 2880 else 30000]
    ] + [[ts + DAY, u, e] for ts, u, e in marks[2:-2880]]
    with pytest.raises(ValueError, match="daily breaker"):
        assess(book, local, venue)
