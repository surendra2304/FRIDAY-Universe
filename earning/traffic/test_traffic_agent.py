import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from traffic_agent import (  # noqa: E402
    Asset,
    MetricsLedger,
    TrafficGateError,
    plan_week,
    publish,
)

PRODUCTS = [
    {"name": "7-Day Email List Starter Kit", "link": "https://example.invalid/kit",
     "headline": "Start your email list in 7 days", "body": "Draft body."},
    {"name": "Email Sequences Gig Pack", "link": "https://example.invalid/pack",
     "headline": "Done-for-you email sequences", "body": "Draft body."},
]


def test_plan_covers_all_channels_and_cadences():
    assets = plan_week(PRODUCTS)
    assert len(assets) == 7 + 3 + 2 + 2 + 7 + 3 + 7
    assert {a.channel for a in assets} == {
        "pinterest", "quora", "medium", "blog", "x", "linkedin", "fiverr_briefs"}


def test_plan_rejects_product_without_link():
    with pytest.raises(TrafficGateError):
        plan_week([{"name": "X", "link": "", "headline": "h", "body": "b"}])


def test_publish_refused_without_account():
    a = plan_week(PRODUCTS)[0]
    with pytest.raises(TrafficGateError, match="owner-gated"):
        publish(a)
    assert a.status == "draft"


def test_publish_refused_without_owner_approval():
    a = plan_week(PRODUCTS)[0]
    a.account_configured = True
    with pytest.raises(TrafficGateError, match="owner approval"):
        publish(a)


def test_publish_allowed_only_with_both_gates():
    a = plan_week(PRODUCTS)[0]
    a.account_configured = True
    a.owner_approved = True
    assert publish(a)["status"] == "published"


def test_unknown_channel_and_kind_rejected():
    bad = Asset("x1", "myspace", "pin", "P", "https://e.invalid", "h", "b")
    with pytest.raises(TrafficGateError):
        bad.validate()
    bad2 = Asset("x2", "pinterest", "article", "P", "https://e.invalid", "h", "b")
    with pytest.raises(TrafficGateError):
        bad2.validate()


def test_metrics_ledger_arithmetic_and_guards(tmp_path):
    led = MetricsLedger(path=tmp_path / "m.json")
    led.record("a1", 100, 5, "manual")
    led.record("a2", 50, 5, "manual")
    s = led.summary()
    assert s == {"assets_measured": 2, "views": 150, "clicks": 10, "ctr": 10 / 150}
    with pytest.raises(TrafficGateError):
        led.record("a3", 10, 11, "manual")
    with pytest.raises(TrafficGateError):
        led.record("a4", -1, 0, "manual")
    led.save()
    assert MetricsLedger.load(tmp_path / "m.json").summary() == s
