"""TASK-REL-047-C live probe (IntelX-Server, server 6).

Acceptance (Batch 1a v3 spec): when IntelX's LLM client is instantiated by
the live service on IntelX-Server, the resulting AIUniverseProvider must
carry timeout_seconds = 60.0, and a call to a controlled endpoint
responding after 50 seconds must complete without a timeout exception.

Method (runs ON IntelX-Server via bridge run_shell, cwd = deployed IntelX,
venv python — the same interpreter the IntelX.service unit runs):
  1. Load live settings (intelx.core.settings.get_settings, reads the
     deployed .env) and construct ModelGateway exactly as the live
     service does; resolve the provider via _get_provider() and record
     timeout_seconds.
  2. Start a local controlled stub endpoint that sleeps 50 s before
     answering POST /v1/intelx/research with a JSON body.
  3. Construct AIUniverseProvider(settings=<live settings>,
     base_url=<stub>) — identical construction to the live path except
     the endpoint — and call complete(). It must finish (~50 s) with no
     timeout exception.
  4. Negative control: same stub, timeout_seconds=5.0 provider must fail
     with a timeout-class ProviderError in ~5 s, proving the 50 s
     survival is attributable to the 60 s timeout.

No secret values are printed or written: only setting names that carry
no credential (LLM_PROVIDER, MOCK_MODE) and the timeout value.
Writes /tmp/rel047c_results.json and prints a compact summary.
"""
import asyncio
import hashlib
import json
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

OUT = "/tmp/rel047c_results.json"
RECORD = {"started_at": datetime.now(timezone.utc).isoformat(), "legs": {}}

STUB_DELAY_S = 50.0
STUB_BODY = json.dumps(
    {"response": "REL-047-C controlled delayed response", "usage": {}}
).encode()


class StubHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)
        time.sleep(STUB_DELAY_S)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(STUB_BODY)))
        self.end_headers()
        self.wfile.write(STUB_BODY)

    def log_message(self, *args):  # keep stdout clean
        pass


def start_stub():
    server = HTTPServer(("127.0.0.1", 0), StubHandler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server, f"http://127.0.0.1:{port}"


async def main():
    from intelx.core.settings import get_settings
    from intelx.models.ai_universe_provider import AIUniverseProvider
    from intelx.models.gateway import ModelGateway

    settings = get_settings()
    RECORD["live_settings"] = {
        "LLM_PROVIDER": getattr(settings, "LLM_PROVIDER", None),
        "MOCK_MODE": getattr(settings, "MOCK_MODE", None),
    }

    # Leg 1: live-service construction path.
    gateway = ModelGateway(settings=settings)
    name, provider = gateway._get_provider()
    RECORD["legs"]["live_construction"] = {
        "provider_name": name,
        "provider_class": type(provider).__name__,
        "timeout_seconds": getattr(provider, "timeout_seconds", None),
    }
    print(
        f"[live] provider={name} class={type(provider).__name__} "
        f"timeout_seconds={getattr(provider, 'timeout_seconds', None)}",
        flush=True,
    )

    server, stub_url = start_stub()
    messages = [{"role": "user", "content": "REL-047-C timeout re-proof probe."}]

    # Leg 2: 50 s controlled response against the 60 s default provider.
    p60 = AIUniverseProvider(base_url=stub_url, settings=settings)
    t0 = time.monotonic()
    try:
        text, _usage = await p60.complete(messages, model="probe", role="analyst")
        elapsed = round(time.monotonic() - t0, 2)
        RECORD["legs"]["delayed_50s"] = {
            "timeout_seconds": p60.timeout_seconds,
            "elapsed_s": elapsed,
            "completed": True,
            "response_sha256": hashlib.sha256(text.encode()).hexdigest(),
            "response_excerpt": text[:80],
        }
        print(f"[50s] completed elapsed={elapsed}s text={text[:60]!r}", flush=True)
    except Exception as e:  # noqa: BLE001 - record any failure verbatim
        elapsed = round(time.monotonic() - t0, 2)
        RECORD["legs"]["delayed_50s"] = {
            "timeout_seconds": p60.timeout_seconds,
            "elapsed_s": elapsed,
            "completed": False,
            "error": f"{type(e).__name__}: {e}",
        }
        print(f"[50s] FAILED elapsed={elapsed}s error={e}", flush=True)

    # Leg 3: negative control — 5 s timeout must die on the same stub.
    p5 = AIUniverseProvider(base_url=stub_url, settings=settings, timeout_seconds=5.0)
    t0 = time.monotonic()
    try:
        await p5.complete(messages, model="probe", role="analyst")
        elapsed = round(time.monotonic() - t0, 2)
        RECORD["legs"]["negative_control_5s"] = {
            "timeout_seconds": 5.0,
            "elapsed_s": elapsed,
            "completed": True,
        }
        print(f"[ctl] UNEXPECTED completed elapsed={elapsed}s", flush=True)
    except Exception as e:  # noqa: BLE001
        elapsed = round(time.monotonic() - t0, 2)
        RECORD["legs"]["negative_control_5s"] = {
            "timeout_seconds": 5.0,
            "elapsed_s": elapsed,
            "completed": False,
            "error": f"{type(e).__name__}: {e}",
        }
        print(f"[ctl] failed as expected elapsed={elapsed}s error={e}", flush=True)

    server.shutdown()
    RECORD["finished_at"] = datetime.now(timezone.utc).isoformat()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(RECORD, f, indent=2)
    print("RESULTS_WRITTEN " + OUT, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
