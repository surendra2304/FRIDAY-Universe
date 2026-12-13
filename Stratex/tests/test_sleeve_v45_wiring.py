"""Tests for the v4.5 daemon wiring adapter (ENABLED, demo only).

Proves, first-hand, on seeded synthetic frames (same generator shape
as test_sleeve_v45 T8 — self-contained so this file also runs on the
server without the research module or kline data):
  W1  sleeve_v45_targets() answers while ENABLED + ORDER_PATH_ENABLED:
      weights match desired_weights, notionals = weights x sleeve_equity,
      stop levels sit on the correct side of the last close, heat ok
      with scale 1.0, entries not blocked, delay ok.
  W2  missing/zero/negative sleeve_equity raises ValueError (no
      invented allocation — the registry sets sleeve_capital_pct 0.25
      and the daemon supplies 0.25 x venue equity).
  W3  daily breaker / DD kill on a crashing equity series block
      entries (entries_blocked True); a rising series does not.
  W4  entry delay > 1 bar reports entry_delay_ok False.
  W5  wiring_status() reports ENABLED + ORDER_PATH_ENABLED True,
      MAX_STOP_PCT 0.15, the FWD-006 package.
  W6  flipping ENABLED False refuses (SleeveDisabledError); flipping
      ORDER_PATH_ENABLED False refuses too (the order path is gated
      separately from the weights computation).

Run locally:  python3 test_sleeve_v45_wiring.py
Run on server: /opt/friday_universe/venv/bin/python \\
               Stratex/tests/test_sleeve_v45_wiring.py
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# Stratex/ on sys.path FIRST: the package import must win over a bare
# top-level copy. strategies/strategy_registry.py discovers strategy
# modules by bare name (importlib.import_module('sleeve_v45') with
# the strategies dir on sys.path), which creates a SECOND module
# object for the same file; the wiring module uses the package copy,
# so this test must bind the package copy too, or ENABLED flips and
# exception classes split across the two copies (this exact split
# failed 5/6 in test_sleeve_v43_wiring.py when the daemon test ran
# first).

try:  # repo layout: Stratex/ on sys.path, strategies is a package
    from strategies import sleeve_v45 as A
except ImportError:  # port/test layout: sleeve_v45.py on sys.path
    import sleeve_v45 as A

try:
    import sleeve_v45_wiring as W
except ImportError:  # shipped layout: wiring lives in Stratex/autonomy/
    # Load by file location, not via the autonomy package: importing
    # the package runs autonomy/__init__.py (heavy daemon deps).
    import importlib.util
    _spec = importlib.util.spec_from_file_location(
        "sleeve_v45_wiring",
        os.path.join(os.path.dirname(HERE), "autonomy",
                     "sleeve_v45_wiring.py"))
    W = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(W)

SYMS = list(A.SYMBOLS_V45)


def synthetic_frames(seed=7, n=600):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-01-01", periods=n, freq="4h", tz="UTC")
    frames = {}
    for j, s in enumerate(SYMS):
        lr = rng.normal(0.0004 + 0.0002 * j, 0.012 + 0.002 * j, size=n)
        lr = lr + 0.004 * np.sin(np.arange(n) / 97.0 + j)
        close = 100.0 * (1.0 + 0.05 * j) * np.exp(np.cumsum(lr))
        o = np.empty(n)
        o[0] = close[0] * (1 + rng.normal(0, 0.001))
        o[1:] = close[:-1] * (1 + rng.normal(0, 0.001, n - 1))
        h = np.maximum(o, close) * (1 + np.abs(rng.normal(0, 0.002, n)))
        l = np.minimum(o, close) * (1 - np.abs(rng.normal(0, 0.002, n)))
        v = np.abs(rng.normal(1000.0, 200.0, size=n)) + 10.0
        qv = v * close * (0.9 + 0.2 * rng.random(n))
        tq = qv * (0.45 + 0.1 * np.sin(np.arange(n) / 53.0 + j)
                   + 0.02 * rng.normal(0, 1, size=n))
        tq = np.clip(tq, qv * 0.05, qv * 0.95)
        frames[s] = pd.DataFrame(
            {"o": o, "h": h, "l": l, "c": close, "v": v, "qv": qv,
             "tq": tq}, index=idx)
    return frames


def test_w1_targets_answer():
    F = synthetic_frames()
    t = W.sleeve_v45_targets(F, 10000.0)
    w = A.desired_weights(F)
    for s in SYMS:
        assert t["weights"][s] == w[s], s
        assert abs(t["notionals"][s] - w[s] * 10000.0) < 1e-9, s
    assert t["heat"]["ok"] and t["heat"]["scale"] == 1.0
    assert t["entries_blocked"] is False
    assert t["entry_delay_ok"] is True
    norm = A.normalize_frames(F)
    for s, stop in t["stop_levels"].items():
        last = float(norm[s].c.iloc[-1])
        if t["weights"][s] > 0:
            assert stop < last, (s, stop, last)
        else:
            assert stop > last, (s, stop, last)
        assert abs(stop - last) / last <= A.MAX_STOP_PCT, s
    print(f"  W1 targets answer: heat={t['heat']['heat']:.5f} "
          f"stops on correct side, inside 0.15 cap: ok")
    return "PASS"


def test_w2_equity_required():
    F = synthetic_frames()
    for bad in (None, 0.0, -100.0):
        try:
            W.sleeve_v45_targets(F, bad)
            raise AssertionError(f"equity {bad!r} did not raise")
        except ValueError:
            pass
    print("  W2 missing/zero/negative sleeve_equity raises: ok")
    return "PASS"


def test_w3_breaker_and_kill():
    F = synthetic_frames()
    idx = pd.date_range("2026-12-10", periods=3, freq="D", tz="UTC")
    rising = pd.Series([10000.0, 10050.0, 10100.0], index=idx)
    t = W.sleeve_v45_targets(F, 10000.0, equity_series=rising)
    assert t["entries_blocked"] is False
    crash = pd.Series([10000.0, 10050.0, 9400.0], index=idx)
    t = W.sleeve_v45_targets(F, 10000.0, equity_series=crash)
    assert t["daily_breaker_tripped"] is True
    assert t["dd_kill_tripped"] is True
    assert t["entries_blocked"] is True
    print("  W3 breaker/kill block entries on crash, not on rise: ok")
    return "PASS"


def test_w4_delay():
    F = synthetic_frames()
    t = W.sleeve_v45_targets(F, 10000.0, signal_bar_index=10,
                             current_bar_index=11)
    assert t["entry_delay_ok"] is True
    t = W.sleeve_v45_targets(F, 10000.0, signal_bar_index=10,
                             current_bar_index=12)
    assert t["entry_delay_ok"] is False
    print("  W4 delay 1 bar ok, 2 bars rejected: ok")
    return "PASS"


def test_w5_status():
    st = W.wiring_status()
    assert st["enabled"] is True
    assert st["order_path_enabled"] is True
    assert st["max_stop_pct"] == 0.15
    assert st["max_heat_pct"] == 0.02
    assert st["risk_per_trade_pct"] == 0.001
    assert st["daily_breaker_pct"] == 0.03
    assert st["dd_kill_pct"] == 0.05
    assert st["max_entry_delay_bars"] == 1
    assert st["leverage_max"] == 3.0
    print("  W5 wiring_status enabled + order path enabled, cap 0.15, "
          "FWD-006 package: ok")
    return "PASS"


def test_w6_gates_refuse():
    F = synthetic_frames()
    A.ENABLED = False
    try:
        W.sleeve_v45_targets(F, 10000.0)
        raise AssertionError("targets answered while DISABLED")
    except A.SleeveDisabledError:
        print("  W6a ENABLED=False refuses: ok")
    finally:
        A.ENABLED = True
    A.ORDER_PATH_ENABLED = False
    try:
        W.sleeve_v45_targets(F, 10000.0)
        raise AssertionError("targets answered while order path disabled")
    except A.SleeveDisabledError:
        print("  W6b ORDER_PATH_ENABLED=False refuses: ok")
    finally:
        A.ORDER_PATH_ENABLED = True
    # desired_weights still answers with the order path off (it only
    # needs ENABLED) — the wiring gate is what blocks order placement.
    t = W.sleeve_v45_targets(F, 10000.0)
    assert t["entries_blocked"] is False
    return "PASS"


TESTS = [
    ("W1 targets answer (enabled)", test_w1_targets_answer),
    ("W2 sleeve equity required", test_w2_equity_required),
    ("W3 breaker / DD kill", test_w3_breaker_and_kill),
    ("W4 entry delay", test_w4_delay),
    ("W5 wiring status", test_w5_status),
    ("W6 gates refuse", test_w6_gates_refuse),
]


def main():
    print(f"sleeve_v45 ENABLED={A.ENABLED} "
          f"ORDER_PATH_ENABLED={A.ORDER_PATH_ENABLED}")
    failed = 0
    for name, fn in TESTS:
        print(f"[{name}]")
        try:
            res = fn()
            print(f"  -> {res}")
            if res != "PASS":
                failed += 1
        except Exception:  # noqa: BLE001 - report, don't hide
            import traceback
            traceback.print_exc()
            print("  -> FAIL")
            failed += 1
    print(f"RESULT: {len(TESTS) - failed}/{len(TESTS)} passed "
          f"(failures: {failed})")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
