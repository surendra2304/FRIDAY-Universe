"""Independent capability projection of one authenticated demo account receipt.

Wallet/equity evidence is not position evidence. This is an internal DTO, not
an authorization or transport signature. Never substitute legacy aggregates.
"""
from datetime import datetime, timezone
from decimal import localcontext
import re
from demo_risk_evidence import ObservedDemoAccount, DEMO_ORIGIN, VENUE, EVIDENCE_SOURCE, _decimal
from demo_account_scope import describe_account_scope

SCHEMA="stratex.demo_account_capabilities.v1"

def _money(value):
    if type(value) is not str or not re.fullmatch(r"-?[0-9]{1,24}(?:\.[0-9]{1,18})?",value):
        raise ValueError("unsupported decimal schema")
    return _decimal(value)

def build_demo_account_capabilities(payload, *, config, base_url, environment):
    if (not isinstance(payload,ObservedDemoAccount)
            or base_url!=DEMO_ORIGIN or environment!="demo"
            or getattr(config,"LIVE_TRADING_ENABLED",None) is not False
            or getattr(config,"TRADING_MODE",None) not in {"TESTNET","FUTURES","PAPER"}):
        return None
    observed=payload.observed_at
    if not isinstance(observed,datetime) or observed.tzinfo is None or observed.utcoffset() is None:
        return None
    structure=describe_account_scope(dict(payload))
    wallet=equity=positions=None
    if structure["currency_schema"]=="USDT_SINGLE_ASSET_WALLET_SCHEMA":
        try:
            total=_money(payload["totalWalletBalance"])
            for row in payload["assets"]:_money(row["walletBalance"])
            wallet={"amount_decimal":format(total.copy_abs() if total==0 else total,"f"),"currency":"USDT","evidence":"single_asset_usdt_wallet_total"}
            pnl=_money(payload["totalUnrealizedProfit"])
            margin=_money(payload["totalMarginBalance"])
            assets=payload["assets"]
            usdt=next(row for row in assets if row["asset"]=="USDT")
            with localcontext() as ctx:
                ctx.prec=100
                reconciled=margin==total+pnl
            if (margin>=0 and reconciled
                    and _money(usdt["marginBalance"])==margin
                    and _money(usdt["unrealizedProfit"])==pnl
                    and all(_money(row["marginBalance"])==0 and _money(row["unrealizedProfit"])==0
                            for row in assets if row["asset"]!="USDT")):
                equity={"amount_decimal":format(margin.copy_abs() if margin==0 else margin,"f"),"currency":"USDT","evidence":"single_asset_usdt_margin_balance"}
        except (KeyError,ValueError,TypeError,ArithmeticError,StopIteration):
            pass
    # Position rows are observed evidence, never account-position-mode proof.
    # Empty/mixed/hedge/invalid rows cannot attest the one-way USDT count.
    if (structure["account_mode"]=="SINGLE_ASSET"
            and structure["position_row_scope"]=="BOTH_ROWS_ONLY"
            and structure["active_positions_usdt_only"] is True):
        positions={"count":sum(_decimal(row["positionAmt"])!=0 for row in payload["positions"]),
                   "evidence":"observed_one_way_usdt_position_rows",
                   "account_position_mode_verified":False}
    return {"schema":SCHEMA,"demo_attested":True,"live_trading_enabled":False,
            "trading_mode":"DEMO","venue":VENUE,"evidence_source":EVIDENCE_SOURCE,
            "observed_at":observed.astimezone(timezone.utc).isoformat(),
            "wallet":wallet,"equity":equity,"positions":positions,"account_structure":structure}
