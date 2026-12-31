"""UTP-073: hung checker typed timeout, never marked passed."""

import asyncio

from app.verification.checker_deadline import battery_verdict, run_checker_with_deadline


def test_passing_control_executed_receipt():
    async def control():
        return {"passed": True, "tests_executed": 3}

    receipt = asyncio.run(
        run_checker_with_deadline(control, stage="tests", deadline_seconds=1.0))
    assert receipt["status"] == "passed"
    assert receipt["executed"] is True
    assert receipt["stage"] == "tests"


def test_hung_checker_typed_timeout_with_cleanup():
    async def hung():
        await asyncio.sleep(60)
        return {"passed": True}

    receipt = asyncio.run(
        run_checker_with_deadline(hung, stage="tests", deadline_seconds=0.05))
    assert receipt["status"] == "timeout"
    assert receipt["passed"] is False
    assert receipt["executed"] is False
    assert receipt["cleanup"] == "cancelled"
    assert receipt["elapsed_seconds"] < 5.0
    verdict = battery_verdict([receipt])
    assert verdict["all_passed"] is False
    assert verdict["verified"] is False


def test_zero_executed_never_verified():
    verdict = battery_verdict([])
    assert verdict["executed_count"] == 0
    assert verdict["all_passed"] is False
    assert verdict["verified"] is False


def test_nan_deadline_invalid():
    import asyncio
    async def ok(): return {"passed": True}
    out = asyncio.run(run_checker_with_deadline(ok, stage="x", deadline_seconds=float("nan")))
    assert out["passed"] is False


def test_m16_hung_timeout_status():
    import asyncio
    async def hung():
        await asyncio.sleep(1)
    out = asyncio.run(run_checker_with_deadline(hung, stage="s", deadline_seconds=0.01))
    assert out["status"] == "timeout" and out["passed"] is False
    assert battery_verdict("x")["verified"] is False


def test_m16_cleanup_hang_deadline_enforced_and_forged_rows():
    async def stubborn():
        try:
            await asyncio.sleep(60)
        except asyncio.CancelledError:
            await asyncio.sleep(0.6)
        return {"passed": True}

    receipt = asyncio.run(run_checker_with_deadline(
        stubborn, stage="tests", deadline_seconds=0.05))
    assert receipt["status"] == "timeout" and receipt["passed"] is False
    assert receipt["elapsed_seconds"] < 0.4
    forged = {"executed": True, "status": "failed", "passed": True}
    assert battery_verdict([forged])["verified"] is False
    assert battery_verdict([{"junk": 1}, None])["failed_count"] == 2

    async def self_timeout():
        raise TimeoutError("mine")

    out = asyncio.run(run_checker_with_deadline(
        self_timeout, stage="x" * 1000000, deadline_seconds=1.0))
    assert out["status"] == "invalid" and out["stage"] is None


def test_m16_result_redacted_and_battery_bound():
    async def leaky():
        return {"passed": True, "note": "SECRET-VALUE"}
    out = asyncio.run(run_checker_with_deadline(leaky, stage="s", deadline_seconds=1.0))
    assert "SECRET" not in str(out)
    assert battery_verdict([{"status": "passed", "passed": True, "executed": True}])["verified"] is False
    assert battery_verdict([out])["verified"] is True
    assert battery_verdict([out] * 200000)["verified"] is False


def test_m16_credential_screen_and_replay_dedupe():
    async def leaky():
        return {"passed": True, "note": "hunter2-password-value"}
    out = asyncio.run(run_checker_with_deadline(leaky, stage="s", deadline_seconds=1.0))
    assert "hunter2" not in str(out)
    assert battery_verdict([out, out])["verified"] is False
    assert battery_verdict(iter([out]))["verified"] is False  # exact-list only
    bad = asyncio.run(run_checker_with_deadline(leaky, stage="SECRET-VALUE", deadline_seconds=1.0))
    assert bad["status"] == "invalid" and bad["stage"] is None


def test_m16_padded_stage_rejected():
    async def control():
        return {"passed": True, "tests_executed": 1}

    receipt = asyncio.run(
        run_checker_with_deadline(control, stage=" tests ", deadline_seconds=1.0))
    assert receipt["status"] != "passed"


def test_m16_battery_exact_list():
    assert battery_verdict(())["verified"] is False


def test_m16_exact_result_dict():
    async def control():
        return {"passed": True, "tests_executed": 1}

    receipt = asyncio.run(
        run_checker_with_deadline(control, stage="tests", deadline_seconds=1.0))
    assert receipt["status"] == "passed"


def test_m16_battery_exact_row():
    assert battery_verdict([("x",)])["verified"] is False


def test_m16_credential_result_redacted():
    async def control():
        return {"passed": True, "note": "sk_live_abc"}

    receipt = asyncio.run(
        run_checker_with_deadline(control, stage="tests", deadline_seconds=1.0))
    assert receipt["result"] == {"redacted": True}


def test_m16_lowercase_stage():
    async def control():
        return {"passed": True, "tests_executed": 1}

    receipt = asyncio.run(
        run_checker_with_deadline(control, stage="Tests", deadline_seconds=1.0))
    assert receipt["status"] != "passed"


def test_m16_exact_float_deadline():
    async def control():
        return {"passed": True, "tests_executed": 1}

    receipt = asyncio.run(
        run_checker_with_deadline(control, stage="tests", deadline_seconds=1))
    assert receipt["status"] != "passed"


def test_utp073_credential_screen_ghp_bearer_and_sk_dash():
    async def leaky():
        return {"passed": True, "note": "sk-proj-abcdef"}

    out = asyncio.run(run_checker_with_deadline(
        leaky, stage="s", deadline_seconds=1.0))
    assert out["result"] == {"redacted": True}
    assert "sk-proj" not in str(out)
    for bad_stage in ("ghp_abcdef", "bearer-abcdef", "bearer abcdef",
                      "github_pat_abcdef"):
        bad = asyncio.run(run_checker_with_deadline(
            leaky, stage=bad_stage, deadline_seconds=1.0))
        assert bad["status"] == "invalid" and bad["stage"] is None
        assert bad_stage not in str(bad)


def test_utp073_binding_covers_result_cleanup_deadline_elapsed():
    async def control():
        return {"passed": True, "tests_executed": 1}

    out = asyncio.run(run_checker_with_deadline(
        control, stage="tests", deadline_seconds=1.0))
    assert battery_verdict([out])["verified"] is True
    for field, value in (("result", {"passed": True, "tests_executed": 99}),
                         ("cleanup", "cancelled"),
                         ("deadline_seconds", 9.0),
                         ("elapsed_seconds", 0.0),
                         ("extra", "added")):
        mutated = dict(out)
        mutated[field] = value
        assert battery_verdict([mutated])["verified"] is False, field


def test_utp073_nonfinite_and_surrogate_result_never_passes():
    import json

    for junk in (float("nan"), float("inf"), float("-inf"), "\ud800"):
        async def control(junk=junk):
            return {"passed": True, "value": junk}

        out = asyncio.run(run_checker_with_deadline(
            control, stage="tests", deadline_seconds=1.0))
        assert out["status"] == "failed" and out["passed"] is False
        assert out["executed"] is True
        # Receipt is strict-JSON-safe and UTF-8 encodable.
        json.dumps(out, allow_nan=False).encode("utf-8")
        assert battery_verdict([out])["verified"] is False


def test_utp073_outer_cancellation_cancels_checker():
    events = []

    async def hung():
        try:
            await asyncio.sleep(60)
        except asyncio.CancelledError:
            events.append("checker_cancelled")
            raise
        events.append("checker_completed")
        return {"passed": True}

    async def main():
        task = asyncio.ensure_future(run_checker_with_deadline(
            hung, stage="tests", deadline_seconds=30.0))
        await asyncio.sleep(0.05)
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            events.append("outer_cancelled")

    asyncio.run(main())
    assert events == ["checker_cancelled", "outer_cancelled"]


def test_m16_non_ascii_stage_rejected():
    from app.verification.checker_deadline import _clean_stage

    assert _clean_stage("st\u00e4ge") is None


def test_muse11_residual_variants_hostile_shadow():
    import asyncio as _a
    async def ok():
        return True
    for bad in ("auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","aiza123","xoxb.123"):
        r=_a.run(run_checker_with_deadline(ok,stage=bad,deadline_seconds=1.0))
        assert r["status"]=="invalid" and bad not in repr(r)
    r=_a.run(run_checker_with_deadline(ok,stage="secretary-1",deadline_seconds=1.0))
    assert r["status"]=="passed"
    def boom():
        raise KeyboardInterrupt("caller-text")
    r=_a.run(run_checker_with_deadline(boom,stage="check",deadline_seconds=1.0))
    assert r["status"]=="error" and "caller-text" not in repr(r)
    async def aboom():
        raise KeyboardInterrupt("caller-text")
    r=_a.run(run_checker_with_deadline(aboom,stage="check",deadline_seconds=1.0))
    assert r["status"]=="error" and "caller-text" not in repr(r)
    stages=[_a.run(run_checker_with_deadline(ok,stage=s,deadline_seconds=1.0))["stage"] for s in ("check-1","check_1","check.1")]
    assert stages==["check-1"]*3
