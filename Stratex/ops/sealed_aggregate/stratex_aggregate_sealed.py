"""Shared, fixed-schema, end-to-end sealed Stratex aggregate receipt codec.

Only host-local dedicated keys are used. Ed25519 signature authenticates
the full encrypted envelope BEFORE decrypt. X25519 ephemeral + HKDF +
AES-GCM protects the financial payload through an HTTP reverse-proxy hop.
No account or market access, persistent storage, network or key generation
at import time.
"""
from __future__ import annotations

import base64
from datetime import datetime, timezone
import hashlib
import json
import math
import os
import stat
from typing import Any

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

VERSION = "stratex.aggregate.sealed.v1"
MAX_ENVELOPE = 4096
MAX_PLAINTEXT = 2048
MAX_AGE = 60
_CONTEXT = b"FRIDAY/Stratex/stored-aggregate/receipt/v1\0"
_FIELDS = {"schema","source","evidence_scope","total_balance","total_equity",
    "published_at","heartbeat_age_seconds","file_age_seconds","read_at",
    "observed_at","observation_status","daemon_pid","daemon_pid_match","currency_basis",
    "account_scope","demo_attestation","account_identity_verified","wallet_ledger_reconciled",
    "reconciliation_status"}
_HEADER_FIELDS = {"version","signer","recipient","ephemeral","nonce"}
_ENVELOPE_FIELDS = _HEADER_FIELDS | {"ciphertext","signature"}


class ReceiptInvalid(ValueError):
    """Fixed validation failure, never input bytes or raw crypto exception."""


def _pairs(pairs):
    result = {}
    for k,v in pairs:
        if k in result:
            raise ReceiptInvalid("INVALID_RECEIPT")
        result[k] = v
    return result


def _constant(_):
    raise ReceiptInvalid("INVALID_RECEIPT")


def _decode(raw: bytes, size: int) -> dict:
    if type(raw) is not bytes or not 0 < len(raw) <= size:
        raise ReceiptInvalid("INVALID_RECEIPT")
    value = json.loads(raw, object_pairs_hook=_pairs, parse_constant=_constant)
    if type(value) is not dict:
        raise ReceiptInvalid("INVALID_RECEIPT")
    return value


def _canonical(value: dict) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",",":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def _b64(value: bytes) -> str:
    return base64.b64encode(value).decode("ascii")


def _unb64(value: Any, count: int | None = None, maximum: int = MAX_PLAINTEXT + 16) -> bytes:
    if type(value) is not str or not value or len(value) > 4*((maximum+2)//3):
        raise ReceiptInvalid("INVALID_RECEIPT")
    out = base64.b64decode(value, validate=True)
    if _b64(out) != value or len(out) > maximum or (count is not None and len(out) != count):
        raise ReceiptInvalid("INVALID_RECEIPT")
    return out


def _raw_public(key) -> bytes:
    return key.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)


def key_id(key) -> str:
    return hashlib.sha256(_raw_public(key)).hexdigest()


def load_signer_public(value: str) -> Ed25519PublicKey:
    return Ed25519PublicKey.from_public_bytes(_unb64(value,32,32))


def load_recipient_public(value: str) -> X25519PublicKey:
    return X25519PublicKey.from_public_bytes(_unb64(value,32,32))


def load_private(path: str, kind):
    """Read a host-local regular owner-only PEM; never broad env or raw logs."""
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd,"rb") as file:
        metadata = os.fstat(file.fileno())
        if (not stat.S_ISREG(metadata.st_mode) or metadata.st_mode & 0o077
                or metadata.st_uid not in {0,os.geteuid()} or not 0 < metadata.st_size <= 4096):
            raise ReceiptInvalid("KEY_UNAVAILABLE")
        content = file.read(4097)
        if len(content) != metadata.st_size:
            raise ReceiptInvalid("KEY_UNAVAILABLE")
    key = serialization.load_pem_private_key(content,password=None)
    if not isinstance(key,kind):
        raise ReceiptInvalid("KEY_UNAVAILABLE")
    return key


def _utc(value):
    if type(value) is not str or not value or len(value)>80:
        raise ReceiptInvalid("INVALID_RECEIPT")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ReceiptInvalid("INVALID_RECEIPT")
    return dt.astimezone(timezone.utc)


def _finite(value):
    try:
        return type(value) in (int,float) and math.isfinite(value)
    except (OverflowError,TypeError,ValueError):
        return False


def validate_payload(data: dict, now: datetime, *, not_before: datetime | None = None) -> tuple[datetime,datetime]:
    if type(data) is not dict or set(data) != _FIELDS:
        raise ReceiptInvalid("INVALID_RECEIPT")
    fixed={"schema":"stratex.stored_aggregate.v1","source":"daemon_heartbeat",
           "evidence_scope":"legacy_daemon_stored_aggregate","observed_at":None,
           "observation_status":"UNVERIFIED","daemon_pid_match":True,"currency_basis":None,
           "account_scope":"UNVERIFIED","demo_attestation":"UNVERIFIED",
           "account_identity_verified":False,"wallet_ledger_reconciled":False,
           "reconciliation_status":"UNVERIFIED"}
    if any(type(data[k]) is not type(v) or data[k] != v for k,v in fixed.items()):
        raise ReceiptInvalid("INVALID_RECEIPT")
    if (not all(_finite(data[k]) for k in ("total_balance","total_equity","heartbeat_age_seconds","file_age_seconds"))
            or not 0 <= data["file_age_seconds"] <= MAX_AGE
            or not 0 <= data["heartbeat_age_seconds"] <= MAX_AGE
            or type(data["daemon_pid"]) is not int or not 1 < data["daemon_pid"] < 2**31):
        raise ReceiptInvalid("INVALID_RECEIPT")
    published, read_at = _utc(data["published_at"]), _utc(data["read_at"])
    age=(read_at-published).total_seconds()
    if (not 0 <= (now-published).total_seconds() <= MAX_AGE
            or not 0 <= (now-read_at).total_seconds() <= MAX_AGE
            or not 0 <= age <= MAX_AGE
            or abs(age-data["heartbeat_age_seconds"])>0.1
            or abs(data["file_age_seconds"]-data["heartbeat_age_seconds"])>5.1
            or (not_before is not None and read_at < not_before)):
        raise ReceiptInvalid("STALE_RECEIPT")
    return published,read_at


def _derive(secret: bytes, header: dict, nonce: bytes) -> bytes:
    return HKDF(algorithm=hashes.SHA256(),length=32,salt=nonce,
                info=_CONTEXT+b"key\0"+_canonical(header)).derive(secret)


def seal(data: dict, signer: Ed25519PrivateKey, recipient: X25519PublicKey,
         now: datetime) -> bytes:
    validate_payload(data,now)
    plaintext = _canonical(data)
    if len(plaintext)>MAX_PLAINTEXT:
        raise ReceiptInvalid("INVALID_RECEIPT")
    ephemeral = X25519PrivateKey.generate()
    nonce = os.urandom(12)
    header = {"version":VERSION,"signer":key_id(signer.public_key()),
              "recipient":key_id(recipient),"ephemeral":_b64(_raw_public(ephemeral.public_key())),
              "nonce":_b64(nonce)}
    key = _derive(ephemeral.exchange(recipient),header,nonce)
    ciphertext = AESGCM(key).encrypt(nonce,plaintext,_CONTEXT+b"aad\0"+_canonical(header))
    envelope = {**header,"ciphertext":_b64(ciphertext)}
    signature = signer.sign(_CONTEXT+b"sig\0"+_canonical(envelope))
    result = _canonical({**envelope,"signature":_b64(signature)})
    if len(result)>MAX_ENVELOPE:
        raise ReceiptInvalid("INVALID_RECEIPT")
    return result


def open_receipt(raw: bytes, signer: Ed25519PublicKey, recipient: X25519PrivateKey,
                 now: datetime, *, not_before: datetime | None = None) -> tuple[dict,datetime,datetime]:
    """Verify signature first, only then derive key/decrypt/validate exact data."""
    try:
        env = _decode(raw,MAX_ENVELOPE)
        if (set(env)!=_ENVELOPE_FIELDS or env["version"]!=VERSION
                or env["signer"]!=key_id(signer) or env["recipient"]!=key_id(recipient.public_key())):
            raise ReceiptInvalid("INVALID_RECEIPT")
        signature=_unb64(env["signature"],64,64)
        signed={k:v for k,v in env.items() if k!="signature"}
        signer.verify(signature,_CONTEXT+b"sig\0"+_canonical(signed))
        header={k:env[k] for k in _HEADER_FIELDS}
        nonce=_unb64(header["nonce"],12,12)
        ephemeral=X25519PublicKey.from_public_bytes(_unb64(header["ephemeral"],32,32))
        ciphertext=_unb64(env["ciphertext"])
        key=_derive(recipient.exchange(ephemeral),header,nonce)
        plaintext=AESGCM(key).decrypt(nonce,ciphertext,_CONTEXT+b"aad\0"+_canonical(header))
        data=_decode(plaintext,MAX_PLAINTEXT)
        published, read_at=validate_payload(data,now,not_before=not_before)
        return data,published,read_at
    except ReceiptInvalid:
        raise
    except Exception:
        raise ReceiptInvalid("INVALID_RECEIPT") from None
