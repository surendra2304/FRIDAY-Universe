#!/usr/bin/env python3
"""TASK-P22-551 RE-PROOF live Gemini ~9k-token measurement harness.

Runs on FRIDAY-Server (server 3) in the live Inference environment as a
separate process. Direct adapter trials measure Gemini completion time;
HTTP trials exercise the running Inference service routing path on
127.0.0.1:8001. No secret value is printed or stored: credentials are
used in-process/server-side only.
"""
import asyncio
import json
import socket
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime

import app.providers
from app.core.config import settings
from app.providers.base import ProviderMessage, ProviderRequest
from app.providers.gateway import estimate_prompt_tokens, model_gateway

SNIPPET = (
    "# module utils.py - helper %d\n"
    "def add(a, b):\n    \"\"\"Return a + b.\"\"\"\n    return a + b\n\n"
)
OUT_PATH = "/tmp/infp22551_reproof_measure.json"
SERVICE = "http://127.0.0.1:8001"


def build_prompt():
    return (
        "Review the following Python module for bugs and style issues. "
        "List each finding on its own line; if none, say NO FINDINGS.\n\n"
        + "".join(SNIPPET % i for i in range(400))
    )


def save(result):
    with open(OUT_PATH, "w") as f:
        json.dump(result, f, indent=2)


def pool_snapshot():
    out = {}
    for p, pool in sorted(model_gateway.key_pools.items()):
        try:
            out[p] = {
                "total": pool.total_keys_count,
                "active": pool.get_active_keys_count(),
                "quarantined": pool.get_quarantined_keys_count(),
            }
        except Exception as exc:  # noqa: BLE001 - snapshot must never break the run
            out[p] = {"error": type(exc).__name__}
    return out


def http_json(method, path, payload=None, timeout=15.0, auth=False):
    data = None
    headers = {"Content-Type": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode()
    if auth:
        key = (
            getattr(settings, "INFERENCE_API_KEY", None)
            or getattr(settings, "FRIDAY_UNIVERSE_API_KEY", None)
            or getattr(settings, "X_FRIDAY_API_KEY", None)
            or getattr(settings, "FRIDAY_API_KEY", None)
        )
        if key:
            headers["X-INFERENCE-API-KEY"] = key
    req = urllib.request.Request(SERVICE + path, data=data, headers=headers, method=method)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode(errors="replace")
            return {
                "http_status": r.status,
                "elapsed_s": round(time.perf_counter() - t0, 3),
                "body": json.loads(body) if body else None,
                "error": None,
            }
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            parsed = json.loads(body) if body else None
        except json.JSONDecodeError:
            parsed = {"raw": body[:500]}
        return {
            "http_status": e.code,
            "elapsed_s": round(time.perf_counter() - t0, 3),
            "body": parsed,
            "error": f"HTTPError {e.code}",
        }
    except Exception as exc:  # noqa: BLE001 - measurement reports, never crashes
        return {
            "http_status": None,
            "elapsed_s": round(time.perf_counter() - t0, 3),
            "body": None,
            "error": f"{type(exc).__name__}: {str(exc)[:300]}",
        }


def service_status():
    r = http_json("GET", "/status", timeout=15.0)
    body = r.get("body") or {}
    routing = body.get("routing", {}) if isinstance(body, dict) else {}
    return {
        "http_status": r.get("http_status"),
        "elapsed_s": r.get("elapsed_s"),
        "error": r.get("error"),
        "receipt_counts": routing.get("receipt_counts"),
        "recent_receipts": routing.get("recent_receipts", []),
    }


def receipt_key(rec):
    return json.dumps(rec, sort_keys=True, default=str)


def match_receipt(before, after):
    before_keys = {receipt_key(r) for r in before.get("recent_receipts", [])}
    candidates = []
    for rec in after.get("recent_receipts", []):
        if receipt_key(rec) in before_keys:
            continue
        if rec.get("stage") != "unified_direct":
            continue
        if rec.get("provider_requested") != "gemini":
            continue
        if rec.get("model_requested") != "gemini-flash-latest":
            continue
        candidates.append(rec)
    return candidates[0] if candidates else None


def direct_record(resp, elapsed, error):
    if error is not None:
        return {"elapsed_s": round(elapsed, 3), "error": error, "served": None}
    raw = resp.raw_response or {}
    served = {
        "provider": resp.provider,
        "model": resp.model,
        "content_chars": len(resp.content or ""),
        "content_head": (resp.content or "")[:160],
        "finish_reason": resp.finish_reason,
        "latency_s": round(resp.latency_seconds, 3) if resp.latency_seconds is not None else None,
        "prompt_tokens": resp.prompt_tokens,
        "completion_tokens": resp.completion_tokens,
        "total_tokens": resp.total_tokens,
        "reasoning_tokens": resp.reasoning_tokens,
    }
    if raw.get("fallback_provenance"):
        served["fallback_provenance"] = raw.get("fallback_provenance")
    if raw.get("token_accounting"):
        served["token_accounting"] = raw.get("token_accounting")
    return {"elapsed_s": round(elapsed, 3), "error": None, "served": served}


def http_trial(prompt, variant, timeout_value):
    before = service_status()
    payload = {
        "provider": "gemini",
        "model": "gemini-flash-latest",
        "agent_role": "general",
        "prompt": prompt,
        "max_tokens": 200,
        "temperature": 0,
        "no_cache": True,
        "fast_lane": False,
        "speculative": False,
    }
    if timeout_value is not None:
        payload["timeout"] = timeout_value
    started_at = datetime.now(UTC).isoformat()
    r = http_json("POST", "/v1/providers/execute", payload=payload, timeout=90.0, auth=True)
    after = service_status()
    body = r.get("body") or {}
    rec = {
        "variant": variant,
        "started_at": started_at,
        "http_status": r.get("http_status"),
        "elapsed_s": r.get("elapsed_s"),
        "error": r.get("error"),
        "receipt_counts_before": before.get("receipt_counts"),
        "receipt_counts_after": after.get("receipt_counts"),
        "matched_receipt": match_receipt(before, after),
    }
    if isinstance(body, dict):
        rec["served"] = {
            "provider_used": body.get("provider_used"),
            "model_used": body.get("model_used"),
            "status": body.get("status"),
            "degraded": body.get("degraded"),
            "error": body.get("error"),
            "latency_ms": body.get("latency_ms"),
            "finish_reason": body.get("finish_reason"),
            "token_usage": body.get("token_usage"),
            "served_by_provider": body.get("served_by_provider"),
            "served_by_policy": body.get("served_by_policy"),
            "fallback_reason": body.get("fallback_reason"),
            "content_chars": len(body.get("content") or ""),
            "content_head": (body.get("content") or "")[:160],
        }
    else:
        rec["served"] = None
    return rec


async def main():
    prompt = build_prompt()
    req0 = ProviderRequest(
        messages=[ProviderMessage(role="user", content=prompt)],
        model="gemini-flash-latest",
        max_tokens=200,
        temperature=0,
    )
    result = {
        "task": "TASK-P22-551-REPROOF",
        "host": socket.gethostname(),
        "started_at": datetime.now(UTC).isoformat(),
        "model_requested": "gemini-flash-latest",
        "prompt_chars": len(prompt),
        "prompt_tokens_est": estimate_prompt_tokens(req0),
        "settings": {
            "REQUEST_TIMEOUT": settings.REQUEST_TIMEOUT,
            "PRIMARY_ATTEMPT_FRACTION": settings.PRIMARY_ATTEMPT_FRACTION,
            "PRIMARY_ATTEMPT_MAX_SECONDS": settings.PRIMARY_ATTEMPT_MAX_SECONDS,
        },
        "primary_slice_s": min(
            float(settings.REQUEST_TIMEOUT or 60.0) * float(settings.PRIMARY_ATTEMPT_FRACTION),
            float(settings.PRIMARY_ATTEMPT_MAX_SECONDS),
        ),
        "key_pools_before": pool_snapshot(),
        "service_status_before": service_status(),
        "direct_trials": [],
        "gateway_http_trials": [],
        "key_pools_after": None,
        "service_status_after": None,
        "finished_at": None,
    }
    save(result)
    print(
        "start host=%s prompt_chars=%d tokens_est=%d slice=%.1f"
        % (result["host"], result["prompt_chars"], result["prompt_tokens_est"], result["primary_slice_s"]),
        flush=True,
    )

    pool = model_gateway.key_pools.get("gemini")
    key = pool.choose() if pool is not None else None
    print("gemini key present: %s (value never printed)" % bool(key), flush=True)
    provider = (
        app.providers.get_provider("gemini", api_key=key, timeout=150.0)
        if key is not None
        else app.providers.get_provider("gemini", timeout=150.0)
    )

    for i in (1, 2, 3, 4, 5):
        req = ProviderRequest(
            messages=[ProviderMessage(role="user", content=prompt)],
            model="gemini-flash-latest",
            max_tokens=200,
            temperature=0,
            extra_params={"timeout": 150.0},
        )
        t0 = time.perf_counter()
        error = None
        resp = None
        try:
            resp = await asyncio.wait_for(provider.generate(req), timeout=150.0)
        except Exception as exc:  # noqa: BLE001 - report every run
            error = f"{type(exc).__name__}: {str(exc)[:500]}"
        rec = direct_record(resp, time.perf_counter() - t0, error)
        rec["trial"] = i
        rec["variant"] = "direct-full-prompt"
        rec["started_at"] = datetime.fromtimestamp(time.time() - rec["elapsed_s"], UTC).isoformat()
        result["direct_trials"].append(rec)
        save(result)
        print("direct trial %d: %s" % (i, json.dumps(rec)[:700]), flush=True)

    for variant, timeout_value in (
        ("gateway-http-default-budget", None),
        ("gateway-http-explicit-60s", 60.0),
    ):
        rec = http_trial(prompt, variant, timeout_value)
        result["gateway_http_trials"].append(rec)
        save(result)
        print("gateway trial %s: %s" % (variant, json.dumps(rec)[:900]), flush=True)

    result["key_pools_after"] = pool_snapshot()
    result["service_status_after"] = service_status()
    result["finished_at"] = datetime.now(UTC).isoformat()
    save(result)
    print("DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))

