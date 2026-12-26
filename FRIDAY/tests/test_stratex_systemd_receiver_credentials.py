"""Receiver-only systemd ACL credential gate; no provider, real key or DB."""
from __future__ import annotations

import base64
import io
import os
import stat
import struct
from types import SimpleNamespace

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

from friday.agent.stratex_aggregate_sealed import ReceiptInvalid, load_private
from friday.api import stratex_aggregate_receipt as m


ROOT = "/run/credentials"
UNIT = "FRIDAY.service"
DIR = ROOT + "/" + UNIT
PATH = DIR + "/receipt-recipient.pem"
UID = 1000


def pem(key):
    return key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                             serialization.NoEncryption())


def pub(key):
    return key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)


def acl(permission, uid=UID, *, group=0, other=0, extra=(), version=2):
    return struct.pack("<I", version) + b"".join(struct.pack("<HHI", *row) for row in (
        (1, permission, 0xFFFFFFFF), (2, permission, uid), *extra,
        (4, group, 0xFFFFFFFF), (16, permission, 0xFFFFFFFF), (32, other, 0xFFFFFFFF)
    ))


class File(io.BytesIO):
    def fileno(self):
        return 103


@pytest.fixture
def fake_systemd(monkeypatch):
    key = X25519PrivateKey.generate()
    raw = pem(key)
    def meta(mode, *, uid=0, gid=0, dev=17, size=0, links=1):
        return SimpleNamespace(st_mode=mode, st_uid=uid, st_gid=gid, st_dev=dev,
                               st_size=size, st_nlink=links)
    state = SimpleNamespace(
        key=key, raw=raw, opened=[], closed=[],
        stat={101: meta(stat.S_IFDIR | 0o755), 102: meta(stat.S_IFDIR | 0o550),
              103: meta(stat.S_IFREG | 0o440, size=len(raw))},
        acls={102: acl(5), 103: acl(4)},
        readonly={102: True, 103: True}, fail_name=None,
    )
    def open_(name, flags, *, dir_fd=None):
        state.opened.append((name,flags,dir_fd))
        assert flags & os.O_NOFOLLOW
        if name == state.fail_name:
            raise OSError("symlink or unreadable")
        return {(ROOT,None):101,(UNIT,101):102,("receipt-recipient.pem",102):103}[(name,dir_fd)]
    proxy = SimpleNamespace(**vars(os))
    proxy.open=open_; proxy.fstat=lambda fd:state.stat[fd]
    proxy.fstatvfs=lambda fd:SimpleNamespace(f_flag=os.ST_RDONLY if state.readonly[fd] else 0)
    proxy.getxattr=lambda fd,name:state.acls[fd]
    proxy.geteuid=lambda:UID; proxy.close=state.closed.append
    proxy.fdopen=lambda fd,mode:File(state.raw)
    monkeypatch.setattr(m,"os",proxy)
    monkeypatch.setenv("CREDENTIALS_DIRECTORY",DIR)
    return state


def test_exact_systemd_receiver_key_and_startup_pins(fake_systemd,monkeypatch):
    s=fake_systemd
    k=m._load_receiver_private(PATH)
    assert pub(k)==pub(s.key)
    assert [row[2] for row in s.opened]==[None,101,102]
    assert s.closed==[102,101]
    signer=Ed25519PrivateKey.generate()
    monkeypatch.setenv("FRIDAY_STRATEX_SEALED_ENABLED","1")
    monkeypatch.setenv("FRIDAY_STRATEX_SEALED_SIGNER_PUB_B64",base64.b64encode(pub(signer)).decode())
    monkeypatch.setenv("FRIDAY_STRATEX_SEALED_RECIPIENT_KEY_FILE",PATH)
    pins=m._load_pins()
    assert pins is not None
    assert pub(pins[1])==pub(s.key)


@pytest.mark.parametrize("case", [
    "directory_group_grant","file_other_grant","other_service_uid","extra_named_user",
    "extra_named_group","acl_version","writable_directory","writable_file",
    "wrong_root_owner","wrong_file_owner","wrong_file_group","wrong_file_mode",
    "directory_writable_mount","file_writable_mount","foreign_device","hardlink",
    "oversize","directory_symlink","file_symlink","wrong_key_type","truncated_read",
])
def test_systemd_adverse_never_loads_pins(fake_systemd,monkeypatch,case):
    s=fake_systemd
    if case=="directory_group_grant":s.acls[102]=acl(5,group=5)
    elif case=="file_other_grant":s.acls[103]=acl(4,other=4)
    elif case=="other_service_uid":s.acls[103]=acl(4,uid=1001)
    elif case=="extra_named_user":s.acls[103]=acl(4,extra=((2,4,1001),))
    elif case=="extra_named_group":s.acls[103]=acl(4,extra=((8,4,1001),))
    elif case=="acl_version":s.acls[103]=acl(4,version=3)
    elif case=="writable_directory":s.stat[102].st_mode=stat.S_IFDIR|0o750
    elif case=="writable_file":s.stat[103].st_mode=stat.S_IFREG|0o640
    elif case=="wrong_root_owner":s.stat[101].st_uid=UID
    elif case=="wrong_file_owner":s.stat[103].st_uid=UID
    elif case=="wrong_file_group":s.stat[103].st_gid=UID
    elif case=="wrong_file_mode":s.stat[103].st_mode=stat.S_IFREG|0o444
    elif case=="directory_writable_mount":s.readonly[102]=False
    elif case=="file_writable_mount":s.readonly[103]=False
    elif case=="foreign_device":s.stat[103].st_dev=18
    elif case=="hardlink":s.stat[103].st_nlink=2
    elif case=="oversize":s.stat[103].st_size=4097
    elif case=="directory_symlink":s.fail_name=UNIT
    elif case=="file_symlink":s.fail_name="receipt-recipient.pem"
    elif case=="wrong_key_type":
        s.raw=pem(Ed25519PrivateKey.generate());s.stat[103].st_size=len(s.raw)
    elif case=="truncated_read":s.raw=s.raw[:-1]
    signer=Ed25519PrivateKey.generate()
    monkeypatch.setenv("FRIDAY_STRATEX_SEALED_ENABLED","1")
    monkeypatch.setenv("FRIDAY_STRATEX_SEALED_SIGNER_PUB_B64",base64.b64encode(pub(signer)).decode())
    monkeypatch.setenv("FRIDAY_STRATEX_SEALED_RECIPIENT_KEY_FILE",PATH)
    assert m._load_pins() is None


@pytest.mark.parametrize("path,directory", [
    (PATH,ROOT+"/other.service"), (DIR+"/another.pem",DIR),
    (ROOT+"/other.service/receipt-recipient.pem",ROOT+"/other.service"),
    (DIR+"/../FRIDAY.service/receipt-recipient.pem",DIR), (PATH,""),
])
def test_wrong_credential_paths_fail_before_open(fake_systemd,monkeypatch,path,directory):
    monkeypatch.setenv("CREDENTIALS_DIRECTORY",directory)
    with pytest.raises(ReceiptInvalid):m._load_receiver_private(path)
    assert not fake_systemd.opened


def test_default_off_never_opens_credential(fake_systemd,monkeypatch):
    monkeypatch.delenv("FRIDAY_STRATEX_SEALED_ENABLED",raising=False)
    assert m._load_pins() is None
    assert not fake_systemd.opened


def test_generic_pem_remains_strict_owner_only(tmp_path):
    key=X25519PrivateKey.generate()
    p=tmp_path/"key.pem"
    p.write_bytes(pem(key));p.chmod(0o600)
    assert pub(m._load_receiver_private(str(p)))==pub(key)
    p.chmod(0o640)
    with pytest.raises(ReceiptInvalid):load_private(str(p),X25519PrivateKey)
    with pytest.raises(ReceiptInvalid):m._load_receiver_private(str(p))
