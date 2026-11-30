import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from affiliate_agent import (
    NETWORKS,
    AffiliateGateError,
    CommissionLedger,
    ProfitLink,
    first_link_draft,
    mint_request,
    record_minted,
    share,
)

# CI wiring (TASK-EARN-057, #2667 CI-fix leg): this file runs in the
# "test" job's engine invocation (friday-universe-ci.yml) via
# --testmon; testmon selects it whenever it or affiliate_agent.py
# changes. Proven to execute by the probe commit on this branch.

PRODUCT_URL = "https://www.amazon.in/dp/1847941834"
PRODUCT_NAME = "Atomic Habits (paperback) — James Clear"


def _draft(network="earnkaro", url=PRODUCT_URL):
    return ProfitLink(
        link_id="test-link-001",
        network=network,
        product_name=PRODUCT_NAME,
        product_url=url,
    )


def test_registry_has_all_three_networks():
    assert set(NETWORKS) == {"earnkaro", "cuelinks", "amazon_associates"}
    # EarnKaro is the only configured account (owner account already exists).
    assert NETWORKS["earnkaro"]["account_configured"] is True
    assert NETWORKS["cuelinks"]["account_configured"] is False
    assert NETWORKS["amazon_associates"]["account_configured"] is False


def test_validate_rejects_unknown_network():
    with pytest.raises(AffiliateGateError, match="unknown network"):
        _draft(network="nope").validate()


def test_validate_rejects_non_partner_store():
    with pytest.raises(AffiliateGateError, match="not a .* partner store"):
        _draft(url="https://example.invalid/item").validate()


def test_validate_rejects_empty_url():
    with pytest.raises(AffiliateGateError, match="not a valid http"):
        _draft(url="").validate()


def test_mint_request_refused_for_unconfigured_network():
    with pytest.raises(AffiliateGateError, match="owner-gated"):
        mint_request(_draft(network="cuelinks"))


def test_mint_request_refused_for_amazon_without_associates():
    with pytest.raises(AffiliateGateError, match="owner-gated"):
        mint_request(_draft(network="amazon_associates"))


def test_mint_request_returns_steps_and_no_url():
    link = _draft()
    req = mint_request(link)
    assert link.status == "mint_requested"
    assert req["minted_url"] is None
    assert req["product_url"] == PRODUCT_URL
    assert any("Make Profit Link" in s for s in req["steps"])
    assert link.minted_url is None  # Never a fabricated profit URL.


def test_mint_request_refuses_re_mint():
    link = _draft()
    mint_request(link)
    with pytest.raises(AffiliateGateError, match="not draft"):
        mint_request(link)


def test_record_minted_requires_mint_requested_first():
    link = _draft()
    with pytest.raises(AffiliateGateError, match="not mint_requested"):
        record_minted(link, "https://minted.example/abc")


def test_record_minted_refuses_raw_product_url():
    link = _draft()
    mint_request(link)
    with pytest.raises(AffiliateGateError, match="not a tracked link"):
        record_minted(link, PRODUCT_URL)


def test_record_minted_accepts_real_url_and_transitions():
    link = _draft()
    mint_request(link)
    record_minted(link, "https://minted.example/earn-057-link-001")
    assert link.status == "minted"
    assert link.minted_url == "https://minted.example/earn-057-link-001"


def test_record_minted_refuses_amazon_link_without_tag():
    link = ProfitLink(
        link_id="test-link-002",
        network="amazon_associates",
        product_name=PRODUCT_NAME,
        product_url=PRODUCT_URL,
    )
    # Force past the account gate for the tag check: configure in-test only.
    NETWORKS["amazon_associates"]["account_configured"] = True
    try:
        mint_request(link)
        with pytest.raises(AffiliateGateError, match="no tag="):
            record_minted(link, PRODUCT_URL + "?ref=plain")
        record_minted(link, PRODUCT_URL + "?tag=fridayuniverse-21")
        assert link.status == "minted"
    finally:
        NETWORKS["amazon_associates"]["account_configured"] = False


def test_share_refused_before_minted():
    link = _draft()
    with pytest.raises(AffiliateGateError, match="not minted"):
        share(link, "whatsapp")


def test_share_refused_without_owner_approval():
    link = _draft()
    mint_request(link)
    record_minted(link, "https://minted.example/earn-057-link-001")
    with pytest.raises(AffiliateGateError, match="no owner approval"):
        share(link, "whatsapp")
    assert link.status == "minted"


def test_share_allowed_only_with_both_gates():
    link = _draft()
    mint_request(link)
    record_minted(link, "https://minted.example/earn-057-link-001")
    link.owner_approved = True
    out = share(link, "whatsapp")
    assert link.status == "shared"
    assert out["shared_url"] == "https://minted.example/earn-057-link-001"


def test_ledger_refuses_orders_before_sharing():
    link = _draft()
    ledger = CommissionLedger()
    with pytest.raises(AffiliateGateError, match="not shared"):
        ledger.record_order(link, 526.0, 20.0)


def test_ledger_pending_then_confirmed_and_payout_flag():
    link = _draft()
    mint_request(link)
    record_minted(link, "https://minted.example/earn-057-link-001")
    link.owner_approved = True
    share(link, "telegram")
    ledger = CommissionLedger()
    ledger.record_order(link, 526.0, 20.0)
    assert link.status == "pending_profit"
    assert link.pending_profit_inr == 20.0
    assert ledger.payout_ready(link) is False
    ledger.confirm_profit(link, 20.0)
    assert link.status == "confirmed_profit"
    assert link.confirmed_profit_inr == 20.0
    assert ledger.payout_ready(link) is True  # EarnKaro min is Rs.10.


def test_ledger_refuses_over_confirmation():
    link = _draft()
    mint_request(link)
    record_minted(link, "https://minted.example/earn-057-link-001")
    link.owner_approved = True
    share(link, "telegram")
    ledger = CommissionLedger()
    ledger.record_order(link, 526.0, 20.0)
    with pytest.raises(AffiliateGateError, match="cannot confirm"):
        ledger.confirm_profit(link, 21.0)


def test_first_link_draft_is_earnkaro_draft():
    link = first_link_draft(PRODUCT_NAME, PRODUCT_URL)
    assert link.link_id == "earn-057-link-001"
    assert link.network == "earnkaro"
    assert link.status == "draft"
    assert link.minted_url is None
