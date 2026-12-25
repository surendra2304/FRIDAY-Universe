"""Native isolated sender ACL, exact TLS egress and crypto41 proof."""
from datetime import datetime,timezone
import base64,json,ssl,struct
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

import publisher as sender
import stratex_aggregate_sealed as codec


def acl(uid,perm):
    undef=0xffffffff
    return [(1,perm,undef),(2,perm,uid),(4,0,undef),(16,perm,undef),(32,0,undef)]


def raw(entries):
    return struct.pack("<I",2)+b"".join(struct.pack("<HHI",*e) for e in entries)


def test_only_exact_named_uid_acl_permissions():
    uid=62065
    assert sender._exact_acl(raw(acl(uid,4)),uid,4)
    assert sender._exact_acl(raw(acl(uid,5)),uid,5)
    for idx,entry in [(0,(1,6,0xffffffff)),(1,(2,4,uid+1)),(2,(4,4,0xffffffff)),
                      (3,(16,6,0xffffffff)),(4,(32,4,0xffffffff)),(1,(8,4,uid))]:
        bad=acl(uid,4);bad[idx]=entry
        assert not sender._exact_acl(raw(bad),uid,4)
    extra=acl(uid,4)+[(2,4,65534)]
    assert not sender._exact_acl(raw(extra),uid,4)
    assert not sender._exact_acl(b"x",uid,4)
    assert not sender._exact_acl(raw(acl(uid,4)),uid,5)


def test_arbitrary_credential_path_never_opened(monkeypatch):
    def forbidden(*a,**k):raise AssertionError("unapproved path opened")
    monkeypatch.setattr(sender.os,"open",forbidden)
    with pytest.raises(codec.ReceiptInvalid,match="KEY_UNAVAILABLE"):
        sender.load_systemd_signer("/tmp/fake")


def data(now):
    at=now.isoformat()
    return {"schema":"stratex.stored_aggregate.v1","source":"daemon_heartbeat",
            "evidence_scope":"legacy_daemon_stored_aggregate","total_balance":123.25,
            "total_equity":124.5,"published_at":at,"heartbeat_age_seconds":0.0,
            "file_age_seconds":0.0,"read_at":at,"observed_at":None,
            "observation_status":"UNVERIFIED","daemon_pid":42,"daemon_pid_match":True,
            "currency_basis":None,"account_scope":"UNVERIFIED","demo_attestation":"UNVERIFIED",
            "account_identity_verified":False,"wallet_ledger_reconciled":False,
            "reconciliation_status":"UNVERIFIED"}


@pytest.mark.parametrize("status,expected",[(204,"ACKNOWLEDGED"),(301,"UNAVAILABLE"),(400,"UNAVAILABLE")])
def test_publisher_exact_tls_no_redirect_retry_or_plaintext(status,expected):
    signer=Ed25519PrivateKey.generate()
    recipient=X25519PrivateKey.generate()
    pub=recipient.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
    env={"STRATEX_SEALED_AGGREGATE_ENABLED":"1","CREDENTIALS_DIRECTORY":"/synthetic",
         "STRATEX_SEALED_RECIPIENT_PUB_B64":base64.b64encode(pub).decode()}
    calls=[]
    def loader(directory):
        assert directory=="/synthetic"
        return signer
    def factory(host,port,timeout,context):
        assert host=="friday-universe.duckdns.org" and port==443 and timeout==3.0
        assert context.check_hostname is True and context.verify_mode==ssl.CERT_REQUIRED
        class Conn:
            def request(self,method,path,body,headers):
                assert method=="POST" and path==sender.RECEIVER_PATH
                assert headers["Content-Type"]=="application/json"
                assert headers["Content-Length"]==str(len(body))
                assert set(json.loads(body))=={"version","signer","recipient","ephemeral","nonce","ciphertext","signature"}
                assert b"total_balance" not in body and b"total_equity" not in body
                out,_,_=codec.open_receipt(body,signer.public_key(),recipient,datetime.now(timezone.utc))
                assert out["total_balance"]==123.25 and out["observation_status"]=="UNVERIFIED"
                calls.append("once")
            def getresponse(self):
                class Resp:
                    def close(self): calls.append("response_closed")
                return type("SyntheticResponse",(Resp,),{"status":status})()
            def close(self): calls.append("connection_closed")
        return Conn()
    assert sender.publish_once(environ=env,reader=lambda:data(datetime.now(timezone.utc)),
                               key_loader=loader,connection_factory=factory)==expected
    assert calls==["once","response_closed","connection_closed"]


def test_disabled_or_missing_credential_never_networks():
    def forbidden(*a,**k):raise AssertionError("no network/read on disabled or missing key")
    assert sender.publish_once(environ={},reader=forbidden,key_loader=forbidden,connection_factory=forbidden)=="DISABLED"
    assert sender.publish_once(environ={"STRATEX_SEALED_AGGREGATE_ENABLED":"1"},
                               reader=forbidden,key_loader=forbidden,connection_factory=forbidden)=="UNAVAILABLE"


def test_review_unit_exact_egress_and_isolation():
    unit=Path(__file__).with_name("stratex-sealed-aggregate.service").read_text().splitlines()
    assert "DynamicUser=yes" in unit
    assert "InaccessiblePaths=/opt/friday_universe" in unit
    assert "OpenFile=/opt/friday_universe/Stratex/state/daemon_heartbeat.json:heartbeat:read-only" in unit
    assert "LoadCredential=signer.pem:/etc/stratex-sealed-aggregate/signer.pem" in unit
    assert "IPAddressDeny=any" in unit
    assert [x for x in unit if x.startswith("IPAddressAllow=")]==["IPAddressAllow=localhost","IPAddressAllow=140.245.243.168/32"]
    assert "Environment=STRATEX_SEALED_AGGREGATE_ENABLED=0" in unit
    assert all(not x.startswith(("Requires=Stratex","PartOf=Stratex","BindsTo=Stratex")) for x in unit)
