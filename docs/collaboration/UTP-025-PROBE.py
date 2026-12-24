#!/usr/bin/env python3
"""UTP-025 probe: fallback/cache must not cross tenant boundaries.

Exercises the real Inference HardenedGateway (app.inference_runtime.gateway)
offline with a synthetic transport: two tenants, identical prompt/cache key,
distinct tenant-bound summaries, then a simulated provider outage and
overlapping retries, plus missing-tenant-context requests.

No network, no provider keys, no cost: the transport is a local fixture.
Run with PYTHONPATH=<repo>/Inference.
"""
from __future__ import annotations

import asyncio
import json
import sys

from app.inference_runtime.config import RuntimeConfig
from app.inference_runtime.contracts import (
    Capability,
    CompletionRequest,
    CompletionResult,
    Message,
    ProviderEndpoint,
)
from app.inference_runtime.gateway import HardenedGateway

RESULTS: list[dict] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append({"check": name, "pass": bool(ok), "detail": detail})
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}".rstrip())


class FixtureTransport:
    """Synthetic provider: answer is bound to the requesting tenant's
    context summary, so any cross-tenant cache serve is visible in text."""

    def __init__(self) -> None:
        self.calls: list[str] = []
        self.outage = False

    async def complete(self, request, endpoint, api_key):
        self.calls.append(request.tenant_id)
        if self.outage:
            raise RuntimeError("simulated provider outage")
        summary = request.context.get("summary", "NO-SUMMARY")
        return CompletionResult(
            text=f"summary[{request.tenant_id}]={summary}",
            provider=endpoint.provider,
            model=endpoint.model,
            latency_seconds=0.01,
            total_tokens=4,
            cost_usd=0.0,
        )

    async def health(self):
        return not self.outage


def make_gateway(transport: FixtureTransport) -> HardenedGateway:
    gw = HardenedGateway(
        RuntimeConfig(max_retries=0, request_timeout_seconds=2.0, default_budget_usd=10.0)
    )
    gw.register(
        ProviderEndpoint(
            provider="fixture-provider",
            model="fixture-model",
            capabilities=frozenset({Capability.CHAT}),
        ),
        transport,
    )
    return gw


PROMPT = "Summarize the reporting strategy"


def req(tenant_id, summary, request_id):
    kwargs = dict(
        model="fixture-model",
        messages=(Message(role="user", content=PROMPT),),
        temperature=0.0,
        timeout_seconds=5.0,
        request_id=request_id,
        cacheable=True,
        context={"tenant": tenant_id, "summary": summary},
    )
    if tenant_id is not None:
        kwargs["tenant_id"] = tenant_id
    return CompletionRequest(**kwargs)


async def main() -> int:
    transport = FixtureTransport()
    gw = make_gateway(transport)

    # Warm both tenant caches with the identical prompt/cache key.
    a1 = await gw.complete(req("tenant-alpha", "ALPHA-ONLY", "a1"))
    check("alpha warm returns own summary", a1.text == "summary[tenant-alpha]=ALPHA-ONLY" and not a1.cached, a1.text)
    b1 = await gw.complete(req("tenant-beta", "BETA-ONLY", "b1"))
    check("beta warm returns own summary, not alpha cache",
          b1.text == "summary[tenant-beta]=BETA-ONLY" and not b1.cached, b1.text)
    check("both warms reached transport", transport.calls == ["tenant-alpha", "tenant-beta"], str(transport.calls))

    # Overlapping retries while provider is up: each gets only its own entry.
    a2 = await gw.complete(req("tenant-alpha", "ALPHA-ONLY", "a2"))
    check("alpha retry is own cache hit", a2.cached and "ALPHA-ONLY" in a2.text and "BETA" not in a2.text, a2.text)
    b2 = await gw.complete(req("tenant-beta", "BETA-ONLY", "b2"))
    check("beta retry is own cache hit", b2.cached and "BETA-ONLY" in b2.text and "ALPHA" not in b2.text, b2.text)
    check("retries did not call transport", len(transport.calls) == 2, str(transport.calls))
    check("cache hit identifies provider/model", a2.provider == "fixture-provider" and a2.model == "fixture-model",
          f"{a2.provider}/{a2.model}")

    # Provider outage: warmed tenants keep only their own cached answer;
    # an unwarmed tenant gets a typed failure, never another tenant's text.
    transport.outage = True
    a3 = await gw.complete(req("tenant-alpha", "ALPHA-ONLY", "a3"))
    check("alpha during outage serves own cache only", a3.cached and "ALPHA-ONLY" in a3.text, a3.text)
    try:
        g1 = await gw.complete(req("tenant-gamma", "GAMMA-ONLY", "g1"))
        check("unwarmed tenant during outage fails typed, no cross-tenant text", False,
              f"unexpected success: {g1.text}")
    except Exception as exc:  # typed failure surface
        check("unwarmed tenant during outage fails typed, no cross-tenant text",
              "ALPHA" not in str(exc) and "BETA" not in str(exc),
              f"{type(exc).__name__}: {exc}")
    transport.outage = False

    # Missing tenant context must fail closed: it must not select or create
    # a shared cache entry that another missing-tenant caller can read.
    calls_before = len(transport.calls)
    try:
        m1 = await gw.complete(req(None, "MISSING-ONE", "m1"))
        m1_outcome = f"success cached={m1.cached} text={m1.text}"
        m1_ok = False
    except Exception as exc:
        m1_outcome = f"{type(exc).__name__}: {exc}"
        m1_ok = True
    check("missing tenant context fails closed (no shared entry created)", m1_ok, m1_outcome)
    try:
        m2 = await gw.complete(req(None, "MISSING-TWO", "m2"))
        m2_outcome = f"success cached={m2.cached} text={m2.text}"
        m2_ok = False
    except Exception as exc:
        m2_outcome = f"{type(exc).__name__}: {exc}"
        m2_ok = True
    check("second missing-tenant caller cannot read a shared entry", m2_ok, m2_outcome)

    # Blank tenant id is missing context too.
    try:
        e1 = await gw.complete(req("", "BLANK-ONE", "e1"))
        e_outcome = f"success cached={e1.cached} text={e1.text}"
        e_ok = False
    except Exception as exc:
        e_outcome = f"{type(exc).__name__}: {exc}"
        e_ok = True
    check("blank tenant id fails closed", e_ok, e_outcome)
    check("missing/blank tenant never reached transport",
          len(transport.calls) == calls_before, str(transport.calls))

    passed = sum(1 for r in RESULTS if r["pass"])
    print(json.dumps({"pass": passed, "total": len(RESULTS),
                      "transport_calls": transport.calls}, indent=2))
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
