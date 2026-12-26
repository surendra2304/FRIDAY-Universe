"""Validate one requested Stratex demo capability after authenticated transport.

Call only after a dedicated owner-authorized and verified source receipt.
This module neither authenticates transport nor grants access. It rejects
legacy aggregates, other capabilities, stale observations and unknown scope.
"""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import re

SCHEMA="stratex.demo_account_capabilities.v1"
CAPABILITIES={"wallet":"single_asset_usdt_wallet_total",
              "equity":"single_asset_usdt_margin_balance",
              "positions":"observed_one_way_usdt_position_rows"}

def select_demo_capability(receipt, requested, *, authenticated_receipt, now=None):
    if (authenticated_receipt is not True or type(receipt) is not dict
            or type(requested) is not str or requested not in CAPABILITIES or receipt.get("schema")!=SCHEMA
            or receipt.get("demo_attested") is not True
            or receipt.get("live_trading_enabled") is not False
            or receipt.get("trading_mode")!="DEMO" or receipt.get("venue")!="binance_futures"
            or receipt.get("evidence_source")!="binance_demo_authenticated_account"):
        return None
    try:
        observed=datetime.fromisoformat(receipt["observed_at"])
        current=now if now is not None else datetime.now(timezone.utc)
        age=(current-observed).total_seconds()
        if observed.tzinfo is None or not 0<=age<=120:return None
        structure=receipt["account_structure"]
        if (type(structure) is not dict or structure.get("schema")!="stratex.demo_account_structure.v1"
                or structure.get("account_mode")!="SINGLE_ASSET"):return None
        reasons=structure.get("reason_codes")
        if type(reasons) is not list or any(type(reason) is not str for reason in reasons):return None
        if {"RESPONSE_NOT_OBJECT","MULTI_ASSET_MODE","MARGIN_MODE_UNAVAILABLE"}.intersection(reasons):return None
        value=receipt[requested]
        if type(value) is not dict or value.get("evidence")!=CAPABILITIES[requested]:return None
        if requested=="positions":
            if ({"POSITION_ROWS_INVALID","ONE_WAY_ROW_SCOPE_UNVERIFIED","ACTIVE_NON_USDT_POSITION"}.intersection(reasons)
                    or set(value)!={"count","evidence","account_position_mode_verified"}
                    or type(value["count"]) is not int or not 0<=value["count"]<=100000
                    or value["account_position_mode_verified"] is not False
                    or structure.get("position_row_scope")!="BOTH_ROWS_ONLY"
                    or structure.get("position_rows_valid") is not True
                    or structure.get("active_positions_usdt_only") is not True):return None
        else:
            if ({"ASSET_ROWS_INVALID","USDT_WALLET_MISSING","NON_USDT_WALLET_NONZERO","WALLET_TOTAL_UNVERIFIED"}.intersection(reasons)
                    or set(value)!={"amount_decimal","currency","evidence"} or value["currency"]!="USDT"
                    or structure.get("currency_schema")!="USDT_SINGLE_ASSET_WALLET_SCHEMA"
                    or any(structure.get(k) is not True for k in ("asset_rows_valid","usdt_wallet_row_present",
                       "other_wallet_rows_zero","usdt_wallet_total_matches"))):return None
            amount=value["amount_decimal"]
            if not isinstance(amount,str) or not re.fullmatch(r"[0-9]{1,24}(?:\.[0-9]{1,18})?",amount):
                return None
            if not Decimal(amount).is_finite():return None
        return {"requested_capability":requested,"demo_only":True,"venue":"binance_futures",
                "observed_at":observed.isoformat(),"value":dict(value)}
    except (KeyError,TypeError,ValueError,OverflowError,InvalidOperation):
        return None
