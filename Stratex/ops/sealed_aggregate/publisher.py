"""Default-off isolated systemd OpenFile aggregate sender. No listener or orders."""
from __future__ import annotations

from datetime import datetime, timezone
import http.client
import os
from pathlib import Path
import ssl
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from stratex_aggregate_sealed import load_private,load_recipient_public,seal
from stored_aggregate import read_stored_aggregate

RECEIVER_HOST="friday-universe.duckdns.org"
RECEIVER_PATH="/api/internal/v1/stratex/stored-aggregate-receipt"


def publish_once(*,environ=None,reader=None,connection_factory=None,key_loader=None):
    env=os.environ if environ is None else environ
    if env.get("STRATEX_SEALED_AGGREGATE_ENABLED")!="1":
        return "DISABLED"
    conn=None
    try:
        reader=read_stored_aggregate if reader is None else reader
        key_loader=load_private if key_loader is None else key_loader
        signer_path=Path(env["CREDENTIALS_DIRECTORY"])/"signer.pem"
        signer=key_loader(str(signer_path),Ed25519PrivateKey)
        recipient=load_recipient_public(env["STRATEX_SEALED_RECIPIENT_PUB_B64"])
        data=reader()
        ciphertext=seal(data,signer,recipient,datetime.now(timezone.utc))
        context=ssl.create_default_context()
        if not context.check_hostname or context.verify_mode!=ssl.CERT_REQUIRED:
            return "UNAVAILABLE"
        factory=http.client.HTTPSConnection if connection_factory is None else connection_factory
        # Direct stdlib HTTPS client uses verified hostname, no proxies,
        # redirects, body response/logging or retry. Oneshot unit hard deadline.
        conn=factory(RECEIVER_HOST,port=443,timeout=3.0,context=context)
        conn.request("POST",RECEIVER_PATH,body=ciphertext,
                     headers={"Content-Type":"application/json","Content-Length":str(len(ciphertext))})
        response=conn.getresponse()
        try:
            return "ACKNOWLEDGED" if response.status==204 else "UNAVAILABLE"
        finally:
            response.close()
    except Exception:
        return "UNAVAILABLE"
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


if __name__=="__main__":
    print(publish_once())  # Fixed status only; never amounts, keys or raw errors.
