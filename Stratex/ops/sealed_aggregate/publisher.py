"""Default-off one-shot read-only Stratex receipt sender.

Stage as an isolated code-only package with the exact shared sealed codec,
validated stored_aggregate reader and daemon_book helper. Run under a
dedicated systemd sandbox with only the heartbeat and dedicated signer
credential readable; do not inherit Stratex or FRIDAY service env.
No listener, exchange imports, order paths, or state writes.
"""
from __future__ import annotations

from datetime import datetime, timezone
import os
import httpx
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from stratex_aggregate_sealed import load_private, load_recipient_public, seal
from stored_aggregate import read_stored_aggregate

RECEIVER = "https://friday-universe.duckdns.org/api/internal/v1/stratex/stored-aggregate-receipt"


def publish_once(*, environ=None, reader=None, client_factory=None, key_loader=None):
    env = os.environ if environ is None else environ
    if env.get("STRATEX_SEALED_AGGREGATE_ENABLED") != "1":
        return "DISABLED"
    try:
        reader = read_stored_aggregate if reader is None else reader
        key_loader = load_private if key_loader is None else key_loader
        signer = key_loader(env["STRATEX_SEALED_SIGNER_KEY_FILE"],Ed25519PrivateKey)
        recipient = load_recipient_public(env["STRATEX_SEALED_RECIPIENT_PUB_B64"])
        data = reader()
        ciphertext = seal(data,signer,recipient,datetime.now(timezone.utc))
        factory = httpx.Client if client_factory is None else client_factory
        # Fixed destination, no redirects, no ambient proxies, no raw body logs,
        # no retry after uncertain response. The financial data is encrypted
        # end-to-end even if the edge reverse-proxy upstream uses HTTP.
        with factory(verify=True,follow_redirects=False,trust_env=False,
                     timeout=httpx.Timeout(3.0,connect=2.0)) as client:
            with client.stream("POST",RECEIVER,content=ciphertext,
                               headers={"Content-Type":"application/json"}) as response:
                return "ACKNOWLEDGED" if response.status_code == 204 else "UNAVAILABLE"
    except Exception:
        return "UNAVAILABLE"


if __name__ == "__main__":
    # Status only; no amounts, payloads, exception strings, key paths or secrets.
    print(publish_once())
