"""One-shot Binance Futures demo-only observation, never a trading adapter.

Official docs: https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/general-info
Account Information V2 is USER_DATA GET /fapi/v2/account. This module does
not load credentials, initialize trading clients, set position mode, or write
state. The caller must supply independently scoped demo credentials.
"""
from datetime import datetime, timezone
from decimal import Decimal
import base64
import hashlib
import hmac
import http.client
import json
import ssl
import time
from urllib.parse import urlencode

from demo_risk_evidence import ObservedDemoAccount, build_demo_risk_observation, DEMO_ORIGIN
from demo_account_scope import describe_account_scope
from demo_account_capabilities import build_demo_account_capabilities

HOST = "demo-fapi.binance.com"
PATH = "/fapi/v2/account"
MAX_BODY = 2 * 1024 * 1024


class DemoReadUnavailable(ValueError):
    """Content-free reason and HTTP status. Never transport exception/body."""
    def __init__(self, reason, http_status=None, scope_evidence=None):
        super().__init__(reason)
        self.reason=reason
        self.http_status=http_status if type(http_status) is int and 100<=http_status<=599 else None
        self.scope_evidence=scope_evidence


def _unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate JSON")
        result[k] = v
    return result


def _constant(_):
    raise ValueError("nonfinite JSON")


def read_demo_account(*, api_key, secret_key, config, environment,
                      credential_scope_verified, key_type="hmac", private_key=None, connection_factory=None,
                      _independent_capabilities=False):
    """One GET, exact demo endpoint, no redirects/retries/ambient proxies.

    Return an internal observation only. Caller may publish a separately
    authenticated, scope-validated projection; never log the response/URL.
    """
    if (credential_scope_verified is not True or environment != "demo"
            or key_type not in {"hmac","ed25519"} or getattr(config,"LIVE_TRADING_ENABLED",None) is not False
            or getattr(config,"TRADING_MODE",None) not in {"TESTNET","FUTURES","PAPER"}
            or not isinstance(api_key,str) or not api_key
            or (key_type=="hmac" and (not isinstance(secret_key,str) or not secret_key))):
        raise DemoReadUnavailable("DEMO_SCOPE_UNVERIFIED")
    if key_type=="ed25519":
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        if not isinstance(private_key,Ed25519PrivateKey):
            raise DemoReadUnavailable("DEMO_SIGNER_UNVERIFIED")
    conn=None
    received_status=None
    try:
        started=time.monotonic()
        query=urlencode({"timestamp":int(time.time()*1000),"recvWindow":5000})
        if key_type=="hmac":
            signature=hmac.new(secret_key.encode(),query.encode(),hashlib.sha256).hexdigest()
        else:
            signature=base64.b64encode(private_key.sign(query.encode())).decode("ascii")
        signed=query+"&"+urlencode({"signature":signature})
        context=ssl.create_default_context()
        if not context.check_hostname or context.verify_mode != ssl.CERT_REQUIRED:
            raise ValueError("TLS verification unavailable")
        factory=connection_factory or http.client.HTTPSConnection
        conn=factory(HOST,port=443,timeout=5,context=context)
        conn.request("GET",PATH+"?"+signed,headers={"X-MBX-APIKEY":api_key,"Accept":"application/json"})
        response=conn.getresponse()
        received_status=response.status if type(response.status) is int and 100<=response.status<=599 else None
        try:
            if response.status != 200:
                raise DemoReadUnavailable("DEMO_HTTP_REJECTED",response.status)
            declared=response.getheader("Content-Length")
            if declared is not None:
                try:
                    if not 0<int(declared)<=MAX_BODY:
                        raise ValueError("size")
                except (ValueError,TypeError,OverflowError):
                    raise DemoReadUnavailable("DEMO_RESPONSE_SIZE_INVALID",200) from None
            raw=response.read(MAX_BODY+1)
            if not 0<len(raw)<=MAX_BODY or time.monotonic()-started>8:
                raise DemoReadUnavailable("DEMO_RESPONSE_BOUND_EXCEEDED",200)
            try:
                payload=json.loads(raw,object_pairs_hook=_unique,parse_constant=_constant)
            except (ValueError,UnicodeError,RecursionError):
                raise DemoReadUnavailable("DEMO_RESPONSE_JSON_INVALID",200) from None
            if type(payload) is not dict:
                raise DemoReadUnavailable("DEMO_RESPONSE_SCHEMA_INVALID",200)
            observed=ObservedDemoAccount(payload,datetime.now(timezone.utc))
            scope=describe_account_scope(payload)
            if _independent_capabilities is True:
                return build_demo_account_capabilities(observed,config=config,
                    base_url=DEMO_ORIGIN,environment=environment)
            result=build_demo_risk_observation(
                observed,config=config,
                base_url=DEMO_ORIGIN,environment=environment)
            if result is None or scope["reason_codes"]:
                raise DemoReadUnavailable("DEMO_ACCOUNT_SCOPE_UNVERIFIED",200,scope)
            result["account_structure"]=scope
            # A separate equity attestation is optional. Exact decimal
            # equality avoids introducing inferred amounts or currency.
            try:
                wallet=Decimal(payload["totalWalletBalance"])
                pnl=Decimal(payload["totalUnrealizedProfit"])
                margin=Decimal(payload["totalMarginBalance"])
                assets=payload["assets"]
                usdt=next(row for row in assets if row["asset"]=="USDT")
                if (all(v.is_finite() for v in (wallet,pnl,margin))
                        and margin>=0 and margin==wallet+pnl
                        and Decimal(usdt["marginBalance"])==margin
                        and Decimal(usdt["unrealizedProfit"])==pnl
                        and all(Decimal(row["marginBalance"])==0 and Decimal(row["unrealizedProfit"])==0
                                for row in assets if row["asset"]!="USDT")):
                    result["equity_decimal"]=str(margin)
                    result["equity_evidence"]="single_asset_usdt_margin_balance"
            except (KeyError,ValueError,TypeError,ArithmeticError,StopIteration):
                pass
            return result
        finally:
            try:response.close()
            except Exception:pass
    except DemoReadUnavailable:
        raise
    except TimeoutError:
        raise DemoReadUnavailable("DEMO_TRANSPORT_TIMEOUT",received_status) from None
    except Exception:
        raise DemoReadUnavailable("DEMO_TRANSPORT_UNAVAILABLE",received_status) from None
    finally:
        if conn is not None:
            try:conn.close()
            except Exception:pass


def read_demo_account_capabilities(**kwargs):
    """Same single GET, independent nullable attestations; not a legacy snapshot."""
    return read_demo_account(**kwargs,_independent_capabilities=True)
