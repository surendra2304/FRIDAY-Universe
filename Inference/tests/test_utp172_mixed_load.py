"""UTP-172: every request accounted in a controlled mixed-load rehearsal."""
from __future__ import annotations

import pytest

from app.inference_runtime.mixed_load_rehearsal import (
    PROFILE,
    ProfileEntry,
    run_rehearsal,
    validate_profile,
)


@pytest.mark.asyncio
async def test_all_twelve_ids_have_one_terminal_outcome():
    report = await run_rehearsal()
    ids = [o["request_id"] for o in report["outcomes"]]
    assert ids == [e.request_id for e in PROFILE]
    assert len(set(ids)) == 12
    assert report["totals"] == {"expected": 12, "accounted": 12, "success": 10, "failure": 2}
    assert report["reconciled"] is True
    assert all(o["attempts"] == 1 for o in report["outcomes"])


@pytest.mark.asyncio
async def test_per_class_totals_reconcile():
    report = await run_rehearsal()
    assert report["per_class"]["chat"] == {"expected": 4, "accounted": 4, "success": 4, "failure": 0}
    assert report["per_class"]["json"] == {"expected": 4, "accounted": 4, "success": 3, "failure": 1}
    assert report["per_class"]["tools"] == {"expected": 4, "accounted": 4, "success": 3, "failure": 1}


@pytest.mark.asyncio
async def test_successes_select_capability_compatible_fake_route():
    report = await run_rehearsal()
    for outcome in report["outcomes"]:
        if outcome["status"] == "success":
            assert outcome["provider"] == f"fake-{outcome['capability_class']}"
            assert outcome["model"] == f"fake-{outcome['capability_class']}-model"
            assert outcome["failure"] is None


@pytest.mark.asyncio
async def test_delayed_and_invalid_are_typed_failures_not_complete():
    report = await run_rehearsal()
    by_id = {o["request_id"]: o for o in report["outcomes"]}
    assert by_id["utp172-tools-4"]["status"] == "failure"
    assert by_id["utp172-tools-4"]["failure"] == "deadline_exceeded"
    assert by_id["utp172-tools-4"]["latency_seconds"] >= 1.0
    assert by_id["utp172-json-4"]["status"] == "failure"
    assert by_id["utp172-json-4"]["failure"] == "schema_mismatch"


@pytest.mark.asyncio
async def test_concurrency_capped_at_three_and_no_capacity_claim():
    report = await run_rehearsal()
    assert report["concurrency_cap"] == 3
    assert 2 <= report["max_in_flight"] <= 3
    assert report["deadline_seconds"] == 1.0
    assert report["fixture"] is True
    assert report["production_capacity_claim"] is False
    assert report["wave5_claim"] is False


def test_profile_validation_rejects_duplicate_and_short_profiles():
    validate_profile()
    with pytest.raises(ValueError):
        validate_profile(PROFILE + (PROFILE[0],))
    with pytest.raises(ValueError):
        validate_profile(PROFILE[:-1])
    bad = tuple(
        ProfileEntry(e.request_id, "chat", e.delay_seconds, e.fault) for e in PROFILE
    )
    with pytest.raises(ValueError):
        validate_profile(bad)



def _mutate(index, **over):
    rows = list(PROFILE)
    e = rows[index]
    rows[index] = ProfileEntry(
        over.get("request_id", e.request_id),
        over.get("capability_class", e.capability_class),
        over.get("delay_seconds", e.delay_seconds),
        over.get("fault", e.fault))
    return tuple(rows)


def test_profile_validation_rejects_blank_padded_surrogate_ids():
    for rid in ("", "   ", " utp172-chat-1", "utp172-chat-1 ", "bad\ud800", 7, None):
        with pytest.raises(ValueError):
            validate_profile(_mutate(0, request_id=rid))
    with pytest.raises(ValueError):
        validate_profile(_mutate(1, request_id="utp172-chat-1"))


def test_profile_validation_rejects_bogus_fault_class_and_delays():
    import math
    with pytest.raises(ValueError):
        validate_profile(_mutate(0, fault="bogus"))
    with pytest.raises(ValueError):
        validate_profile(_mutate(0, capability_class="bogus"))
    for delay in (math.nan, math.inf, -1, True, "0.1", 1e9, None):
        with pytest.raises(ValueError):
            validate_profile(_mutate(0, delay_seconds=delay))


def test_profile_validation_materializes_generator_and_typed_entries():
    assert validate_profile(iter(PROFILE)) == PROFILE
    with pytest.raises(ValueError):
        validate_profile(iter(["not-an-entry"]))
    with pytest.raises(ValueError):
        validate_profile("not-a-profile")
    with pytest.raises(ValueError):
        validate_profile(None)

def test_muse1_residuals():
    import copy
    base=list(PROFILE)
    def bad(**kw):
        items=list(base); e=items[0]
        items[0]=ProfileEntry(request_id=kw.get("rid",e.request_id),capability_class=kw.get("cls",e.capability_class),delay_seconds=kw.get("delay",e.delay_seconds),fault=kw.get("fault",e.fault))
        return items
    for items in [bad(delay=10**400),bad(rid="x"*5000000),bad(rid="UTP172-CHAT-1"),bad(rid="ｕtp172-chat-1")]:
        try:
            validate_profile(items); assert False
        except ValueError as exc:
            assert "x"*100 not in str(exc)
    def hostile():
        yield base[0]; raise RuntimeError("boom")
    try:
        validate_profile(hostile()); assert False
    except ValueError:
        pass

def test_muse1_residuals3():
    base=list(PROFILE)
    def with_entry(i,**kw):
        items=list(base);e=items[i]
        items[i]=ProfileEntry(request_id=kw.get("rid",e.request_id),capability_class=kw.get("cls",e.capability_class),delay_seconds=kw.get("delay",e.delay_seconds),fault=kw.get("fault",e.fault))
        return items
    for items in [with_entry(0,rid="a\u200bb"),with_entry(0,rid="a\x00b"),with_entry(0,rid="a\nb"),
                  with_entry(0,fault="deadline"),with_entry(0,fault="schema_mismatch"),
                  with_entry(0,delay=2.0)]:
        try:
            validate_profile(items); assert False
        except ValueError:
            pass

def test_muse1_residuals4():
    base=list(PROFILE)
    # schema entry past deadline
    items=list(base)
    for i,e in enumerate(items):
        if e.fault=="schema_mismatch":
            items[i]=ProfileEntry(e.request_id,e.capability_class,1.2,e.fault)
    try:
        validate_profile(items); assert False
    except ValueError:
        pass
    class Hostile(ProfileEntry):
        @property
        def request_id(self): raise RuntimeError("secret")
    items=list(base); items[0]=Hostile.__new__(Hostile)
    try:
        validate_profile(items); assert False
    except ValueError as exc:
        assert "secret" not in str(exc)

def test_muse1_residuals5():
    base=list(PROFILE)
    class S(str):
        def strip(self,*a): raise RuntimeError("secret")
    class F(float):
        def __le__(self,o): raise RuntimeError("secret")
    def with0(**kw):
        items=list(base);e=items[0]
        items[0]=ProfileEntry(request_id=kw.get("rid",e.request_id),capability_class=kw.get("cls",e.capability_class),delay_seconds=kw.get("delay",e.delay_seconds),fault=kw.get("fault",e.fault));return items
    for items in [with0(rid=S("x")),with0(delay=F(0.1)),with0(delay=1.0)]:
        try:
            validate_profile(items); assert False
        except ValueError as exc:
            assert "secret" not in str(exc)

def test_muse1_residuals6():
    def infinite():
        while True: yield PROFILE[0]
    for prof in [infinite(), list(PROFILE)+[PROFILE[0]]]:
        try:
            validate_profile(prof); assert False
        except ValueError:
            pass
    items=list(PROFILE);e=items[0]
    items[0]=ProfileEntry(e.request_id,e.capability_class,0.999999,e.fault)
    try:
        validate_profile(items); assert False
    except ValueError:
        pass

def test_muse1_residuals7():
    items=list(PROFILE)
    for i,e in enumerate(items):
        if e.fault=="deadline":
            items[i]=ProfileEntry(e.request_id,e.capability_class,1.000001,e.fault)
    try:
        validate_profile(items); assert False
    except ValueError:
        pass
    class Boom(BaseException): pass
    def bad():
        yield PROFILE[0]
        raise Boom("x")
    try:
        validate_profile(bad()); assert False
    except ValueError:
        pass


def test_m16_residuals8_caller_value_error_typed_no_secret():
    def bad():
        yield PROFILE[0]
        raise ValueError("SECRET-VALUE")
    try:
        validate_profile(bad()); assert False
    except ValueError as exc:
        assert "SECRET-VALUE" not in str(exc)


def test_m16_residuals8_interrupt_exit_propagate():
    for exc_type in (KeyboardInterrupt, SystemExit, GeneratorExit):
        def bad(exc_type=exc_type):
            yield PROFILE[0]
            raise exc_type()
        try:
            validate_profile(bad()); assert False
        except exc_type:
            pass


def test_m16_residuals8_unordered_profile_rejected():
    for prof in (set(PROFILE), frozenset(PROFILE)):
        try:
            validate_profile(prof); assert False
        except ValueError:
            pass


def test_m16_duplicate_never_reconciled():
    with pytest.raises(ValueError):
        validate_profile(_mutate(1, request_id=PROFILE[0].request_id))
