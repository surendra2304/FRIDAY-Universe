"""Content-free structure of an existing Binance USD-M account response.

No amounts, symbols, records, credentials, account identifiers or inferred
currency conversion leave this function. Position *row* shape is not a
verified account configuration; a multi-asset USD valuation is not USDT.
"""
import re
from demo_risk_evidence import _decimal

def describe_account_scope(payload):
    reasons=set()
    if type(payload) is not dict:
        payload={};reasons.add("RESPONSE_NOT_OBJECT")
    mode=payload.get("multiAssetsMargin")
    account_mode="MULTI_ASSET" if mode is True else "SINGLE_ASSET" if mode is False else "UNKNOWN"
    if mode is True:reasons.add("MULTI_ASSET_MODE")
    elif mode is not False:reasons.add("MARGIN_MODE_UNAVAILABLE")
    asset_rows=payload.get("assets"); wallets={}
    assets_valid=isinstance(asset_rows,list) and bool(asset_rows)
    if assets_valid:
        try:
            for row in asset_rows:
                asset=row["asset"]
                if not isinstance(asset,str) or not re.fullmatch(r"[A-Z0-9]{1,20}",asset) or asset in wallets:
                    raise ValueError("asset row")
                wallets[asset]=_decimal(row["walletBalance"])
        except (KeyError,TypeError,ValueError,OverflowError):
            assets_valid=False
    if not assets_valid:reasons.add("ASSET_ROWS_INVALID")
    usdt_present=assets_valid and "USDT" in wallets
    if not usdt_present:reasons.add("USDT_WALLET_MISSING")
    other_zero=assets_valid and all(v==0 for k,v in wallets.items() if k!="USDT")
    if assets_valid and not other_zero:reasons.add("NON_USDT_WALLET_NONZERO")
    total_matches=False
    if usdt_present:
        try:
            t=_decimal(payload["totalWalletBalance"])
            total_matches=t>=0 and wallets["USDT"]==t
        except (KeyError,TypeError,ValueError,OverflowError):pass
    if not total_matches:reasons.add("WALLET_TOTAL_UNVERIFIED")
    rows=payload.get("positions"); row_valid=isinstance(rows,list); sides=set();seen=set();active_usdt_only=True
    if row_valid:
        try:
            for row in rows:
                symbol,side=row["symbol"],row["positionSide"]
                if not isinstance(symbol,str) or not re.fullmatch(r"[A-Z0-9_]{1,40}",symbol) or side not in {"BOTH","LONG","SHORT"} or (symbol,side) in seen:
                    raise ValueError("position row")
                sides.add(side);seen.add((symbol,side))
                amount=_decimal(row["positionAmt"])
                if amount!=0 and not symbol.endswith("USDT"):active_usdt_only=False
        except (KeyError,TypeError,ValueError,OverflowError):row_valid=False
    if not row_valid:reasons.add("POSITION_ROWS_INVALID")
    row_scope=("UNKNOWN" if not row_valid or not sides else "BOTH_ROWS_ONLY" if sides=={"BOTH"} else
               "HEDGE_SIDE_ROWS" if sides.issubset({"LONG","SHORT"}) else "MIXED_SIDE_ROWS")
    if row_scope!="BOTH_ROWS_ONLY":reasons.add("ONE_WAY_ROW_SCOPE_UNVERIFIED")
    if row_valid and not active_usdt_only:reasons.add("ACTIVE_NON_USDT_POSITION")
    currency=("USD_MULTI_ASSET_VALUATION_DOCUMENTED" if mode is True else
              "USDT_SINGLE_ASSET_WALLET_SCHEMA" if mode is False and usdt_present and other_zero and total_matches else "UNVERIFIED")
    return {"schema":"stratex.demo_account_structure.v1","account_mode":account_mode,
            "position_row_scope":row_scope,"account_position_mode_verified":False,
            "currency_schema":currency,"asset_rows_valid":bool(assets_valid),
            "usdt_wallet_row_present":bool(usdt_present),"other_wallet_rows_zero":bool(other_zero),
            "usdt_wallet_total_matches":bool(total_matches),"position_rows_valid":bool(row_valid),
            "active_positions_usdt_only":bool(row_valid and active_usdt_only),
            "reason_codes":sorted(reasons),"wallet_amount_provided":False,"equity_amount_provided":False}
