"""Review-only, default-off demo capability receipt codec and process-local slot.

Distinct cryptographic domain from stored aggregate receipts. No routes, IO,
environment keys, scheduling, venue requests, or deployment configuration.
Owner authorization is an external prerequisite; never accept a request flag
as owner proof. Fixture-only until a separate owner-reviewed wiring release.
"""
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
import threading
import time
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from friday.api.stratex_demo_capability_read import select_demo_capability, SCHEMA, CAPABILITIES

VERSION="stratex.demo-capabilities.sealed.v1"
CONTEXT=b"FRIDAY/Stratex/demo-capabilities/receipt/v1\0"
MAX_AGE=60
MAX_PLAINTEXT=4096
MAX_ENVELOPE=8192
HEADER={"version","signer","recipient","ephemeral","nonce"}
FIELDS=HEADER|{"ciphertext","signature"}
STRUCT_BOOLS={"account_position_mode_verified","asset_rows_valid","usdt_wallet_row_present",
              "other_wallet_rows_zero","usdt_wallet_total_matches","position_rows_valid",
              "active_positions_usdt_only","wallet_amount_provided","equity_amount_provided"}
STRUCT_FIELDS=STRUCT_BOOLS|{"schema","account_mode","position_row_scope","currency_schema","reason_codes"}
REASONS={"RESPONSE_NOT_OBJECT","MULTI_ASSET_MODE","MARGIN_MODE_UNAVAILABLE","ASSET_ROWS_INVALID",
         "USDT_WALLET_MISSING","NON_USDT_WALLET_NONZERO","WALLET_TOTAL_UNVERIFIED",
         "POSITION_ROWS_INVALID","ONE_WAY_ROW_SCOPE_UNVERIFIED","ACTIVE_NON_USDT_POSITION"}
PAYLOAD_FIELDS={"schema","demo_attested","live_trading_enabled","trading_mode","venue","evidence_source",
                "observed_at","wallet","equity","positions","account_structure"}

class ReceiptInvalid(ValueError):
    pass

def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")

def pairs(items):
    out={}
    for k,v in items:
        if k in out: raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
        out[k]=v
    return out

def constant(_):
    raise ReceiptInvalid("INVALID_DEMO_RECEIPT")

def decode(raw,limit):
    if type(raw) is not bytes or not 0<len(raw)<=limit:
        raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
    result=json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
    if type(result) is not dict:raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
    return result

def b64(value):
    return base64.b64encode(value).decode("ascii")

def unb64(value,*,size=None,maximum=MAX_PLAINTEXT+16):
    if type(value) is not str or not value or len(value)>4*((maximum+2)//3):
        raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
    raw=base64.b64decode(value,validate=True)
    if b64(raw)!=value or len(raw)>maximum or (size is not None and len(raw)!=size):
        raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
    return raw

def raw_public(key):
    return key.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)

def key_id(key):
    return hashlib.sha256(raw_public(key)).hexdigest()

def utc(value):
    if type(value) is not str or not 1<=len(value)<=80:raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
    dt=datetime.fromisoformat(value)
    if dt.tzinfo is None or dt.utcoffset() is None:raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
    return dt.astimezone(timezone.utc)

def validate(data,now,*,not_before=None):
    try:
        if type(data) is not dict or set(data)!=PAYLOAD_FIELDS:
            raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
        if (data["schema"]!=SCHEMA or data["demo_attested"] is not True
                or data["live_trading_enabled"] is not False or data["trading_mode"]!="DEMO"
                or data["venue"]!="binance_futures" or data["evidence_source"]!="binance_demo_authenticated_account"):
            raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
        observed=utc(data["observed_at"])
        if not 0<=(now-observed).total_seconds()<=MAX_AGE or (not_before is not None and observed<not_before):
            raise ReceiptInvalid("STALE_DEMO_RECEIPT")
        structure=data["account_structure"]
        if (type(structure) is not dict or set(structure)!=STRUCT_FIELDS
                or structure["schema"]!="stratex.demo_account_structure.v1"
                or structure["account_mode"] not in {"SINGLE_ASSET","MULTI_ASSET","UNKNOWN"}
                or structure["position_row_scope"] not in {"UNKNOWN","BOTH_ROWS_ONLY","HEDGE_SIDE_ROWS","MIXED_SIDE_ROWS"}
                or structure["currency_schema"] not in {"USDT_SINGLE_ASSET_WALLET_SCHEMA","USD_MULTI_ASSET_VALUATION_DOCUMENTED","UNVERIFIED"}
                or any(type(structure[k]) is not bool for k in STRUCT_BOOLS)
                or any(structure[k] is not False for k in ("account_position_mode_verified","wallet_amount_provided","equity_amount_provided"))
                or type(structure["reason_codes"]) is not list
                or len(structure["reason_codes"])>len(REASONS)
                or any(type(r) is not str or r not in REASONS for r in structure["reason_codes"])
                or structure["reason_codes"]!=sorted(set(structure["reason_codes"]))):
            raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
        if data["equity"] is not None and data["wallet"] is None:
            raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
        for capability in CAPABILITIES:
            if data[capability] is not None and select_demo_capability(data,capability,authenticated_receipt=True,now=now) is None:
                raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
        return observed
    except ReceiptInvalid:
        raise
    except Exception:
        raise ReceiptInvalid("INVALID_DEMO_RECEIPT") from None

def derive(secret,header,nonce):
    return HKDF(algorithm=hashes.SHA256(),length=32,salt=nonce,info=CONTEXT+b"key\0"+canonical(header)).derive(secret)

def seal(data,signer,recipient,now):
    try:
        if not isinstance(signer,Ed25519PrivateKey) or not isinstance(recipient,X25519PublicKey):
            raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
        validate(data,now)
        plain=canonical(data)
        if len(plain)>MAX_PLAINTEXT:raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
        ephemeral=X25519PrivateKey.generate();nonce=os.urandom(12)
        header={"version":VERSION,"signer":key_id(signer.public_key()),"recipient":key_id(recipient),
                "ephemeral":b64(raw_public(ephemeral.public_key())),"nonce":b64(nonce)}
        key=derive(ephemeral.exchange(recipient),header,nonce)
        encrypted=AESGCM(key).encrypt(nonce,plain,CONTEXT+b"aad\0"+canonical(header))
        signed={**header,"ciphertext":b64(encrypted)}
        result=canonical({**signed,"signature":b64(signer.sign(CONTEXT+b"sig\0"+canonical(signed)))})
        if len(result)>MAX_ENVELOPE:raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
        return result
    except ReceiptInvalid:
        raise
    except Exception:
        raise ReceiptInvalid("INVALID_DEMO_RECEIPT") from None

def open_receipt(raw,signer,recipient,now,*,not_before=None):
    try:
        if not isinstance(signer,Ed25519PublicKey) or not isinstance(recipient,X25519PrivateKey):
            raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
        env=decode(raw,MAX_ENVELOPE)
        if (set(env)!=FIELDS or env["version"]!=VERSION or env["signer"]!=key_id(signer)
                or env["recipient"]!=key_id(recipient.public_key())):
            raise ReceiptInvalid("INVALID_DEMO_RECEIPT")
        signed={k:v for k,v in env.items() if k!="signature"}
        signer.verify(unb64(env["signature"],size=64,maximum=64),CONTEXT+b"sig\0"+canonical(signed))
        header={k:env[k] for k in HEADER}
        nonce=unb64(env["nonce"],size=12,maximum=12)
        ephemeral=X25519PublicKey.from_public_bytes(unb64(env["ephemeral"],size=32,maximum=32))
        key=derive(recipient.exchange(ephemeral),header,nonce)
        plain=AESGCM(key).decrypt(nonce,unb64(env["ciphertext"]),CONTEXT+b"aad\0"+canonical(header))
        data=decode(plain,MAX_PLAINTEXT)
        return data,validate(data,now,not_before=not_before)
    except ReceiptInvalid:
        raise
    except Exception:
        raise ReceiptInvalid("INVALID_DEMO_RECEIPT") from None

class DemoReceiptSlot:
    """In-memory, default disabled, strict replay fence, no public entry point."""
    def __init__(self,*,enabled=False,signer=None,recipient=None,clock=None,monotonic=None):
        self._enabled=(enabled is True and isinstance(signer,Ed25519PublicKey) and isinstance(recipient,X25519PrivateKey))
        self._signer=signer;self._recipient=recipient
        self._clock=clock or (lambda:datetime.now(timezone.utc));self._mono=monotonic or time.monotonic
        self._started=self._clock();self._last=None;self._accepted=None;self._data=None
        self._lock=threading.Lock()
    def accept(self,raw):
        if not self._enabled:raise ReceiptInvalid("DEMO_RECEIPT_DISABLED")
        data,observed=open_receipt(raw,self._signer,self._recipient,self._clock(),not_before=self._started)
        with self._lock:
            if self._last is not None and observed<=self._last:raise ReceiptInvalid("REPLAYED_DEMO_RECEIPT")
            self._last=observed;self._accepted=self._mono();self._data=data
    def read(self,requested,*,owner_scope_verified=False):
        # This flag must only be supplied by a separately authenticated internal owner path.
        if not self._enabled or owner_scope_verified is not True:return None
        with self._lock:
            if self._data is None:return None
            now=self._clock()
            try:
                if not 0<=self._mono()-self._accepted<=MAX_AGE:raise ReceiptInvalid("STALE_DEMO_RECEIPT")
                validate(self._data,now,not_before=self._started)
            except ReceiptInvalid:
                self._data=None;return None
            return select_demo_capability(self._data,requested,authenticated_receipt=True,now=now)
