"""Default-disabled, owner-reader-only in-memory sealed Stratex receipt intake."""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
import os
import stat
import struct
import threading
import time

from fastapi import APIRouter, Request, Response
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

from friday.agent.stratex_aggregate_sealed import (
    MAX_AGE, MAX_ENVELOPE, ReceiptInvalid, load_private, load_signer_public,
    open_receipt, validate_payload,
)

PATH = "/api/internal/v1/stratex/stored-aggregate-receipt"


class ReceiptSlot:
    """One bounded process-local slot. Restart is empty and rejects old replay."""

    def __init__(self, *, clock=None, monotonic=None):
        self._clock = clock or (lambda: datetime.now(timezone.utc))
        self._mono = monotonic or time.monotonic
        self._started = self._clock()
        self._lock = threading.Lock()
        self._latest = None
        self._witness = None
        self._fence_published = None
        self._fence_read = None
        self._accepted_mono = None
        self._window_started = self._mono()
        self._attempts = 0

    def allow_attempt(self):
        with self._lock:
            now = self._mono()
            if now - self._window_started >= 60:
                self._window_started, self._attempts = now, 0
            if self._attempts >= 120:
                return False
            self._attempts += 1
            return True

    def accept(self, raw, signer, recipient):
        now = self._clock()
        data, published, read_at = open_receipt(
            raw, signer, recipient, now, not_before=self._started)
        with self._lock:
            if ((self._fence_published is not None and published <= self._fence_published)
                    or (self._fence_read is not None and read_at <= self._fence_read)):
                raise ReceiptInvalid("REPLAYED_RECEIPT")
            self._latest = dict(data)
            self._witness = object()
            self._fence_published, self._fence_read = published, read_at
            self._accepted_mono = self._mono()

    def _fresh_locked(self):
        if self._latest is None:
            return False
        now = self._mono()
        try:
            if self._accepted_mono is None or not 0 <= now-self._accepted_mono <= MAX_AGE:
                raise ReceiptInvalid("STALE_RECEIPT")
            validate_payload(self._latest,self._clock(),not_before=self._started)
            return True
        except (ReceiptInvalid,ValueError,TypeError,OverflowError):
            self._latest, self._witness = None, None
            return False

    def read_with_witness(self):
        with self._lock:
            if not self._fresh_locked():
                return None
            return dict(self._latest), self._witness

    def verify_witness(self, witness):
        with self._lock:
            return self._fresh_locked() and witness is not None and witness is self._witness

    def read(self):
        result = self.read_with_witness()
        return result[0] if result is not None else None


_RECEIPT_CREDENTIAL_ROOT = "/run/credentials"
_RECEIPT_CREDENTIAL_UNIT = "FRIDAY.service"
_RECEIPT_CREDENTIAL_NAME = "receipt-recipient.pem"


def _exclusive_service_acl(fd, uid, permission):
    """Linux ACL v2: only root owner and exactly this service UID may read."""
    if uid <= 0 or permission not in (4, 5):
        raise ReceiptInvalid("KEY_UNAVAILABLE")
    raw = os.getxattr(fd, "system.posix_acl_access")
    expected = struct.pack("<I", 2) + b"".join(
        struct.pack("<HHI", tag, perms, ident)
        for tag, perms, ident in (
            (1, permission, 0xFFFFFFFF), (2, permission, uid),
            (4, 0, 0xFFFFFFFF), (16, permission, 0xFFFFFFFF),
            (32, 0, 0xFFFFFFFF),
        )
    )
    if raw != expected:
        raise ReceiptInvalid("KEY_UNAVAILABLE")


def _load_systemd_receiver_private(path):
    """Only the exact immutable systemd credential for this API, never generic ACLs."""
    directory = os.path.join(_RECEIPT_CREDENTIAL_ROOT, _RECEIPT_CREDENTIAL_UNIT)
    if (path != os.path.join(directory, _RECEIPT_CREDENTIAL_NAME)
            or os.environ.get("CREDENTIALS_DIRECTORY") != directory):
        raise ReceiptInvalid("KEY_UNAVAILABLE")
    uid = os.geteuid()
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY | os.O_CLOEXEC
    root_fd = os.open(_RECEIPT_CREDENTIAL_ROOT, os.O_PATH | os.O_NOFOLLOW | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        root_meta = os.fstat(root_fd)
        if (not stat.S_ISDIR(root_meta.st_mode) or root_meta.st_uid != 0 or root_meta.st_gid != 0
                or root_meta.st_mode & 0o022):
            raise ReceiptInvalid("KEY_UNAVAILABLE")
        directory_fd = os.open(_RECEIPT_CREDENTIAL_UNIT, flags, dir_fd=root_fd)
        try:
            metadata = os.fstat(directory_fd)
            if (not stat.S_ISDIR(metadata.st_mode) or metadata.st_uid != 0
                    or metadata.st_gid != 0 or stat.S_IMODE(metadata.st_mode) != 0o550
                    or not os.fstatvfs(directory_fd).f_flag & os.ST_RDONLY):
                raise ReceiptInvalid("KEY_UNAVAILABLE")
            _exclusive_service_acl(directory_fd, uid, 5)
            fd = os.open(_RECEIPT_CREDENTIAL_NAME, os.O_RDONLY | os.O_NOFOLLOW
                         | os.O_NONBLOCK | os.O_CLOEXEC, dir_fd=directory_fd)
            with os.fdopen(fd, "rb") as file:
                key_meta = os.fstat(file.fileno())
                if (not stat.S_ISREG(key_meta.st_mode) or key_meta.st_uid != 0
                        or key_meta.st_gid != 0 or stat.S_IMODE(key_meta.st_mode) != 0o440
                        or key_meta.st_dev != metadata.st_dev or key_meta.st_nlink != 1
                        or not os.fstatvfs(file.fileno()).f_flag & os.ST_RDONLY
                        or not 0 < key_meta.st_size <= 4096):
                    raise ReceiptInvalid("KEY_UNAVAILABLE")
                _exclusive_service_acl(file.fileno(), uid, 4)
                content = file.read(4097)
                if len(content) != key_meta.st_size:
                    raise ReceiptInvalid("KEY_UNAVAILABLE")
            key = serialization.load_pem_private_key(content, password=None)
            if not isinstance(key, X25519PrivateKey):
                raise ReceiptInvalid("KEY_UNAVAILABLE")
            return key
        finally:
            os.close(directory_fd)
    finally:
        os.close(root_fd)


def _load_receiver_private(path):
    # A generic local PEM still must pass the original owner-only loader.
    # A systemd credential path gets no generic fallback on validation failure.
    if path.startswith(_RECEIPT_CREDENTIAL_ROOT + "/"):
        return _load_systemd_receiver_private(path)
    return load_private(path, X25519PrivateKey)


def _load_pins():
    if os.environ.get("FRIDAY_STRATEX_SEALED_ENABLED") != "1":
        return None
    try:
        signer = load_signer_public(os.environ["FRIDAY_STRATEX_SEALED_SIGNER_PUB_B64"])
        recipient = _load_receiver_private(os.environ["FRIDAY_STRATEX_SEALED_RECIPIENT_KEY_FILE"])
        return signer,recipient
    except Exception:
        # Unconfigured or invalid pin fails closed. Never log key paths/bytes.
        return None


_SLOT = ReceiptSlot()
_PINS = _load_pins()


def read_cached_stratex_aggregate():
    """Internal only: caller must have already enforced owner proof."""
    if _PINS is None:
        return None
    return _SLOT.read()


def read_cached_stratex_aggregate_with_witness():
    """Internal typed reader only; witness is process-local and never serialized."""
    if _PINS is None:
        return None
    return _SLOT.read_with_witness()


def verify_cached_stratex_aggregate_witness(witness):
    """Confirm that the internal read really consumed the authenticated slot."""
    return _PINS is not None and _SLOT.verify_witness(witness)


def create_sealed_stratex_router(*, slot=None, pins=None):
    router = APIRouter()
    slot = _SLOT if slot is None else slot
    # A supplied callable is only a synthetic test fixture; production uses
    # immutable startup pins. Unknown/unconfigured remains disabled.
    get_pins = pins if pins is not None else (lambda: _PINS)

    @router.post(PATH)
    async def intake(request: Request):
        key_pair = get_pins()
        if key_pair is None:
            return Response(status_code=503,headers={"Cache-Control":"no-store"})
        if not slot.allow_attempt():
            return Response(status_code=429,headers={"Cache-Control":"no-store"})
        no_store = {"Cache-Control":"no-store"}
        if request.headers.get("content-type","").split(";",1)[0].strip().lower() != "application/json":
            return Response(status_code=415,headers=no_store)
        try:
            declared=request.headers.get("content-length")
            if declared is not None and not 0 < int(declared) <= MAX_ENVELOPE:
                return Response(status_code=413,headers=no_store)
            async def bounded_body():
                raw=bytearray()
                async for part in request.stream():
                    if len(raw)+len(part)>MAX_ENVELOPE:
                        return None
                    raw.extend(part)
                return bytes(raw)
            raw=await asyncio.wait_for(bounded_body(),timeout=2)
            if raw is None:
                return Response(status_code=413,headers=no_store)
            slot.accept(raw,*key_pair)
        except ReceiptInvalid as exc:
            code=409 if str(exc)=="REPLAYED_RECEIPT" else 400
            return Response(status_code=code,headers=no_store)
        except Exception:
            return Response(status_code=400,headers=no_store)
        return Response(status_code=204,headers=no_store)

    return router
