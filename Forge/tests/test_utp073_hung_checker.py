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
    assert battery_verdict(iter([out]))["verified"] is True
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


def test_m16_timeout_never_passed():
    async def hung():
        await asyncio.sleep(1)
    receipt = asyncio.run(
        run_checker_with_deadline(hung, stage="tests", deadline_seconds=0.01))
    assert receipt["status"] == "timeout"
    assert receipt["passed"] is False
