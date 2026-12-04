#!/usr/bin/env python3
"""TASK-REL-104 — live_probe.py: one command per agent, output filed as evidence.

Two modes (TASK-REL-119 added --public; the keyed mode below is REL-104):

  KEYED mode (default): probes the live Inference gateway (Server 1,
      port 8001) once per agent:
  leg A (health, genuinely per-agent): ``POST /v1/mesh/ping/{agent_id}``
      — the gateway pings that peer's ``/health`` with a 10 s deadline and
      returns ``reachable`` / ``status_code`` / ``latency_ms``
      (``Inference/app/api/mesh_routes.py``, ``ping_mesh_peer``). Inference
      itself is not a mesh peer, so its health leg is ``GET /v1/health`` —
      which, verified live 2026-11-28 (TASK-REL-122), 401s without the
      Inference key, so the script sends the key on that call (and on the
      gateway gate) whenever one is set.
  leg B (one real request per agent): ``POST /v1/task/execute`` with a small
      read-only ``TaskEnvelope`` per ``target_agent`` (action ``reason``,
      prompt "Reply with the single word OK."). The receipt is the content
      proof — not a bare 200: the result carries model/provider, latency and
      the gateway's ``verification_evidence``.

  PUBLIC mode (--public, TASK-REL-119): probes the PUBLIC gateway
      ``https://friday-universe.duckdns.org`` with no API key at all:
  leg A (health, genuinely per-agent): ``GET /{agent}/health`` — each
      agent's own health endpoint behind the public ingress, verified live
      2026-11-28 ~00:47 IST (7x 200, 3x 503 degraded: stratex, intelx,
      futuris — see TASK-REL-119-EVIDENCE.md). A 503/degraded health
      FAILS that agent; it is data, not a reason to re-run.
  leg B (one real request per agent): ``GET`` of one genuine read-only
      endpoint of that agent's own app (see PUBLIC_REAL_REQUEST): a second
      status/health read for most agents, the agent's root status object
      for memora, the VyralX Control Room page for vyralx (its only other
      public read — every other candidate 404s), and ``/intelx/healthz``
      for intelx (its root 404s). All GETs; nothing is mutated, no trade
      is placed, no LLM call is made. Leg B passes on HTTP 200; the
      body's own status (when JSON carries one) is recorded, so a 200
      that self-reports unhealthy stays visible (forge: /status reports
      unhealthy / database disconnected while /health reports ok).

TASK-P22-456 (per-agent CLI slice): a single agent can be probed with the
one-command form ``python scripts/live_probe.py memora [--public]`` — the
positional agent is mutually exclusive with ``--agents``, and ``--agents``
lists are de-duplicated preserving first-seen order. ``--list-agents``
prints the 10 agents with their per-agent example commands and exits 0
without any network call. ``--format md`` renders the same evidence as a
markdown summary (header, gateway-health line, per-agent PASS/FAIL table,
caveat footer) instead of JSON; ``--output`` writes whichever format was
printed to stdout. The JSON evidence now carries ``"schema_version": 2``
and each per-agent record carries its exact ``"command"`` invocation
string (``--public`` / ``--health-only`` appended as applicable). All
existing flags and JSON keys keep their meaning.

TASK-P22-500 (Forge live-probe CLI slice 4 — the 3 FAIL agents' health
paths): slice 3 (TASK-P22-489) left stratex, futuris and intelx FAIL on
the keyed health leg — stratex's mesh ping returns null because its
direct health takes ~7 s, beyond the ~2 s ping bound; futuris/intelx
return 503 degraded on both paths. The keyed probe now takes a no-key
direct-health second opinion (``GET {base}/{agent}/health`` on the public
ingress, default ``https://friday-universe.duckdns.org``,
``--second-opinion-base`` to point it elsewhere) whenever the mesh ping
does NOT prove an agent reachable, and records it as
``"health_second_opinion"`` plus a ``"health_class"`` on every record:
``healthy`` (mesh reachable), ``slow`` (mesh null but direct health 200
healthy/ok — the stratex class), ``degraded`` (direct health 503
degraded, or mesh peer 503 — the futuris/intelx class), ``unreachable``
(both paths fail). The verdict rule is UNCHANGED: ``pass`` still requires
the mesh ping reachable, so a second opinion never flips a FAIL to PASS —
it is evidence that names the failure class, not a redefinition of PASS.
Public mode records carry ``health_class`` too (healthy/degraded/
unreachable — the direct health IS the primary path there). The markdown
table shows the class and second opinion inside the Health cell.

TASK-P22-688 (Forge live-probe CLI slice 5 — --baseline compare mode):
``--baseline <path>`` loads a previous live_probe evidence record
(schema_version 2 JSON) after the probe run completes and compares the
current run against it per agent: PASS→FAIL is a ``regression``,
FAIL→PASS a ``recovery``, ``health_class`` changes are flagged, and
health/execute latency deltas are reported where both records carry a
comparable numeric latency. Agents present in only one record are
reported as ``added`` (current only) or ``removed`` (baseline only),
never silently dropped. The compare is additive only: JSON evidence
gains a ``"baseline_compare"`` object (baseline path, baseline
generated_at — the baseline's ``generated_at`` if present, else its
``finished_at``/``started_at`` — per-agent transition list, summary
counts) and ``--format md`` gains a baseline-compare section/table;
every existing flag, JSON key and meaning is unchanged and
``schema_version`` stays 2. Exit codes keep their 0/1/2 semantics with
one documented addition: a PASS→FAIL regression vs the baseline forces
exit 1 even if the current run's own legs would otherwise exit 0. A
missing, unreadable or malformed baseline file exits 2 with a clear
error and writes no partial compare (the probe evidence itself is
still rendered/written, without a ``baseline_compare`` key). Compare
mode itself makes no network calls and is stdlib-only, like the rest
of the file.

CODE-READ CAVEAT (checkpoint 2, verified first-hand on main): leg B reasons
IN-GATEWAY in keyed mode. ``execute_task`` (``Inference/app/api/universal_task_routes.py``)
never forwards to the peer: it detects specialist requirements from
``source_agent`` / ``action`` and runs the LLM call in Inference, and the
receipt always names ``target: "inference"``. So keyed leg B proves the gateway's
real-request path per ``target_agent`` label; leg A is the proof the request
path actually reaches each peer. Do not read leg B as peer execution.
In PUBLIC mode there is no such caveat: both legs hit the agent's own app
directly through the public ingress.

Auth: mesh and task routes require the Inference API key
(``require_inference_api_key``: ``X-Inference-API-Key`` / ``X-API-Key`` /
``X-Friday-API-Key`` / ``Authorization: Bearer``). The key comes from the
environment (default ``INFERENCE_API_KEY``) — never a CLI argument, never
pasted into output. ``GET /v1/health`` also requires the key on the live
gateway (verified 2026-11-28, TASK-REL-122: 401 without it, 200 with it —
the REL-104 "needs no key" reading no longer holds); the script sends the
key on the gateway gate and on inference's health leg whenever one is set,
and sends no key at all when none is set. Public mode needs no
key at all: ``GET /{agent}/health`` and the leg-B endpoints are unauthenticated
behind the public ingress (verified live; ``/v1/health`` under /inference
is NOT — it 401s without a key, which is why public mode does not use it).

Usage:
    INFERENCE_API_KEY=<key> python scripts/live_probe.py
    INFERENCE_API_KEY=<key> python scripts/live_probe.py --gateway https://friday-universe.duckdns.org/inference
    INFERENCE_API_KEY=<key> python scripts/live_probe.py --agents friday,memora --output /tmp/probe.json
    python scripts/live_probe.py --health-only        # no LLM calls, key still needed for ping
    python scripts/live_probe.py --public              # no key; public gateway, per-agent /{agent}/health + one real read
    python scripts/live_probe.py --public --health-only
    python scripts/live_probe.py --public --output /tmp/probe-public.json
    python scripts/live_probe.py memora
    python scripts/live_probe.py memora --public
    python scripts/live_probe.py --list-agents
    python scripts/live_probe.py --format md --output /tmp/probe.md
    python scripts/live_probe.py --public --format md
    python scripts/live_probe.py --public --output /tmp/probe-baseline.json
    python scripts/live_probe.py --public --baseline /tmp/probe-baseline.json
    python scripts/live_probe.py --public --baseline /tmp/probe-baseline.json --format md

Exit code: 0 when every probed agent passes both legs, 1 when any agent
fails a leg, 2 when the gateway itself is unreachable or misconfigured.
With --baseline (TASK-P22-688): a PASS→FAIL regression vs the baseline
also forces exit 1, and a missing/unreadable/malformed baseline file
exits 2 with no partial compare written.
No daemon, no timer, no new service; output is one JSON evidence record
(or, with --format md, its markdown rendering).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone

# The 10 FRIDAY Universe agents (checkpoint 1, §2; prod VCN URLs from
# Inference/app/core/config.py get_peer_config). Order is mesh order.
AGENTS = [
    "friday",
    "inference",
    "memora",
    "stratex",
    "futuris",
    "intelx",
    "forge",
    "sentinel",
    "cortex",
    "vyralx",
]

# Mesh peers: the 9 agents in PEER_METADATA (Inference/app/api/mesh_routes.py).
# Inference is the gateway itself, not a peer.
PEERS = [a for a in AGENTS if a != "inference"]

DEFAULT_GATEWAY = "http://10.0.0.121:8001"
PUBLIC_GATEWAY = "https://friday-universe.duckdns.org/inference"
DEFAULT_KEY_ENV = "INFERENCE_API_KEY"

# TASK-REL-119: public-gateway base (no /inference suffix — leg A/B hit each
# agent's own mount point) and one genuine read-only request per agent.
# Verified live 2026-11-28 ~00:47 IST against the public ingress; every
# other candidate probed for these agents 404'd (vyralx, memora) or the
# root 404'd (intelx — hence /healthz). See TASK-REL-119-EVIDENCE.md §2.
PUBLIC_BASE = "https://friday-universe.duckdns.org"
PUBLIC_REAL_REQUEST = {
    "friday": "/friday/api/health",
    "inference": "/inference/status",
    "memora": "/memora/",
    "stratex": "/stratex/api/status",
    "futuris": "/futuris/status",
    "intelx": "/intelx/healthz",
    "forge": "/forge/status",
    "sentinel": "/sentinel/status",
    "cortex": "/cortex/status",
    "vyralx": "/vyralx/",
}

# A public health body counts as healthy only when it says so itself:
# {"status": "healthy"|"ok"} or {"overall": "healthy"|"ok"}. A 503 with
# {"status": "degraded"} fails, as does any non-200.
HEALTHY_VALUES = {"healthy", "ok"}

# Tiny, read-only probe prompt. Kept minimal on purpose: the gateway bills
# max(100, len(payload)//4) estimated tokens per execute call, and the
# server-side max_tokens is 2048 — a one-word answer costs ~100 tokens.
PROBE_PROMPT = "Reply with the single word OK."


def _agent_command(agent: str, public: bool, health_only: bool) -> str:
    """TASK-P22-456: the exact per-agent one-command invocation string."""
    command = f"python scripts/live_probe.py {agent}"
    if public:
        command += " --public"
    if health_only:
        command += " --health-only"
    return command


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _request(
    method: str,
    url: str,
    api_key: str | None,
    payload: dict | None,
    timeout: float,
) -> tuple[int | None, dict | str | None, float]:
    """One HTTP call. Returns (status, parsed body or error text, latency_ms).

    A transport failure returns status None and the exception text as body.
    """
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/json")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if api_key:
        req.add_header("X-Inference-API-Key", api_key)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", "replace")
            latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            try:
                return resp.status, json.loads(body), latency_ms
            except json.JSONDecodeError:
                return resp.status, body, latency_ms
    except urllib.error.HTTPError as exc:
        latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        try:
            detail = exc.read().decode("utf-8", "replace")
        except Exception:
            detail = ""
        return exc.code, detail or f"HTTP {exc.code}", latency_ms
    except Exception as exc:  # unreachable gateway, DNS, timeout, ...
        latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return None, f"{type(exc).__name__}: {exc}", latency_ms


def _maybe_json(body: dict | str | None) -> dict | str | None:
    """TASK-P22-500: parse a JSON-string body.

    ``_request`` returns HTTPError bodies unparsed (raw text), so a 503
    health body arrives as a string and ``body.get("status")`` would be
    None. Parse it here so ``body_status`` carries the agent's own
    degraded/healthy self-report on error responses too. Non-JSON text
    passes through unchanged.
    """
    if isinstance(body, str):
        try:
            return json.loads(body)
        except json.JSONDecodeError:
            return body
    return body


def _classify_health(mesh_reachable: bool, second_opinion: dict | None) -> str:
    """TASK-P22-500: name the failure class of a keyed health leg.

    healthy — the mesh ping proved the agent reachable.
    slow — mesh ping null/unreachable but the direct-health second opinion
        is 200 healthy/ok (stratex: ~7 s direct health vs the ~2 s ping
        bound — alive, not down).
    degraded — the second opinion is 503 with a degraded body, or the mesh
        peer itself answered 503 (futuris/intelx).
    unreachable — both paths failed (or no second opinion was taken).
    Pure function: unit-tested without any network call.
    """
    if mesh_reachable:
        return "healthy"
    if not second_opinion:
        return "unreachable"
    if second_opinion.get("reachable"):
        return "slow"
    if second_opinion.get("status_code") == 503:
        return "degraded"
    return "unreachable"


def probe_direct_health(agent: str, base: str, timeout: float) -> dict:
    """TASK-P22-500: no-key direct-health second opinion for one agent.

    GET {base}/{agent}/health on the public ingress — the same read the
    public mode uses as leg A, reused here as the independent second path
    when the keyed mesh ping does not prove the agent reachable.
    """
    status, body, latency_ms = _request(
        "GET", f"{base.rstrip('/')}/{agent}/health", None, None, timeout
    )
    body = _maybe_json(body)
    healthy = _public_health_ok(status, body)
    return {
        "via": f"GET /{agent}/health",
        "status_code": status,
        "latency_ms": latency_ms,
        "reachable": healthy,
        "body_status": body.get("status") if isinstance(body, dict) else None,
        "detail": _body_snippet(body) if not healthy else None,
    }


def probe_agent(
    agent: str,
    gateway: str,
    api_key: str | None,
    timeout: float,
    health_only: bool,
    started_at: str,
    second_opinion_base: str | None = None,
) -> dict:
    """Probe one agent: health leg + (unless --health-only) execute leg."""
    record: dict = {
        "agent": agent,
        "command": _agent_command(agent, False, health_only),
        "started_at": started_at,
        "health": None,
        "health_second_opinion": None,
        "health_class": None,
        "execute": None,
        "pass": False,
        "notes": [],
    }

    # --- Leg A: health -------------------------------------------------
    if agent == "inference":
        # TASK-REL-122: the live gateway 401s GET /v1/health without the
        # key (verified 2026-11-28), so the key is sent when one is set.
        status, body, latency_ms = _request(
            "GET", f"{gateway}/v1/health", api_key, None, timeout
        )
        healthy = (
            status == 200
            and isinstance(body, dict)
            and body.get("status") == "healthy"
        )
        record["health"] = {
            "via": "GET /v1/health",
            "status_code": status,
            "latency_ms": latency_ms,
            "reachable": healthy,
            "detail": body if not healthy else body.get("service"),
        }
    else:
        status, body, latency_ms = _request(
            "POST", f"{gateway}/v1/mesh/ping/{agent}", api_key, {}, timeout
        )
        if status is None:
            record["health"] = {
                "via": f"POST /v1/mesh/ping/{agent}",
                "status_code": None,
                "latency_ms": latency_ms,
                "reachable": False,
                "detail": body,
            }
        elif status == 401:
            record["health"] = {
                "via": f"POST /v1/mesh/ping/{agent}",
                "status_code": 401,
                "latency_ms": latency_ms,
                "reachable": False,
                "detail": "unauthorized — check INFERENCE_API_KEY",
            }
        elif isinstance(body, dict):
            record["health"] = {
                "via": f"POST /v1/mesh/ping/{agent}",
                "status_code": status,
                "latency_ms": body.get("latency_ms", latency_ms),
                "reachable": bool(body.get("reachable")),
                "target_url": body.get("target_url"),
                "peer_status_code": body.get("status_code"),
            }
        else:
            record["health"] = {
                "via": f"POST /v1/mesh/ping/{agent}",
                "status_code": status,
                "latency_ms": latency_ms,
                "reachable": False,
                "detail": body if isinstance(body, str) else str(body),
            }
    health_ok = bool(record["health"]["reachable"])

    # --- TASK-P22-500: second opinion + failure class -------------------
    # Only when the mesh ping did NOT prove the agent reachable: a no-key
    # direct-health read on the public ingress. The verdict rule is
    # unchanged — pass still requires the mesh ping reachable — the second
    # opinion only names the failure class (slow/degraded/unreachable).
    if health_ok:
        record["health_class"] = "healthy"
    else:
        record["health_second_opinion"] = probe_direct_health(
            agent, second_opinion_base or PUBLIC_BASE, timeout
        )
        record["health_class"] = _classify_health(
            health_ok, record["health_second_opinion"]
        )
        record["notes"].append(
            f"health class {record['health_class']} "
            f"(mesh ping did not prove reachable; direct-health second "
            f"opinion: {record['health_second_opinion']['via']} status "
            f"{record['health_second_opinion']['status_code']})"
        )

    # --- Leg B: one real request ---------------------------------------
    if health_only:
        record["notes"].append("execute leg skipped (--health-only)")
        record["pass"] = health_ok
        return record
    if not api_key:
        record["execute"] = {
            "via": "POST /v1/task/execute",
            "status_code": None,
            "latency_ms": None,
            "result_status": "SKIPPED",
            "detail": f"no API key in ${DEFAULT_KEY_ENV} — set it to run leg B",
        }
        record["notes"].append("execute leg skipped: no API key")
        record["pass"] = False
        return record

    envelope = {
        "task_id": f"liveprobe-{agent}-{uuid.uuid4().hex[:8]}",
        "source_agent": "live_probe",
        "target_agent": agent,
        "action": "reason",
        "payload": {
            "prompt": PROBE_PROMPT,
            "probe": "live_probe",
            "target_agent": agent,
        },
        "priority": "low",
    }
    status, body, latency_ms = _request(
        "POST", f"{gateway}/v1/task/execute", api_key, envelope, timeout
    )
    if status is None or not isinstance(body, dict):
        record["execute"] = {
            "via": "POST /v1/task/execute",
            "status_code": status,
            "latency_ms": latency_ms,
            "result_status": "TRANSPORT_ERROR",
            "detail": body if isinstance(body, str) else str(body),
        }
    else:
        receipt = body.get("receipt") or {}
        evidence = receipt.get("verification_evidence") or {}
        result = body.get("result") or {}
        response_text = result.get("response", "")
        record["execute"] = {
            "via": "POST /v1/task/execute",
            "status_code": status,
            "latency_ms": body.get("execution_time_ms", latency_ms),
            "result_status": body.get("status"),
            "task_id": body.get("task_id"),
            # The receipt always names target "inference" (code-read fact):
            # leg B is in-gateway reasoning, not peer execution.
            "receipt_target": receipt.get("target"),
            "receipt_source": evidence.get("source"),
            "model_used": result.get("model_used"),
            "provider_used": result.get("provider_used"),
            "summary": (body.get("summary") or "")[:200],
            # Content receipt, not a bare 200.
            "content_receipt": response_text[:120] if response_text else "",
            "error": body.get("error"),
        }
    execute_ok = (
        record["execute"]["status_code"] == 200
        and record["execute"]["result_status"] == "SUCCESS"
        and bool(record["execute"].get("receipt_target"))
    )
    record["pass"] = health_ok and execute_ok
    return record


def _public_health_ok(status: int | None, body: dict | str | None) -> bool:
    """Public leg-A pass rule: HTTP 200 and the body self-reports healthy/ok."""
    if status != 200 or not isinstance(body, dict):
        return False
    for key in ("status", "overall"):
        value = body.get(key)
        if isinstance(value, str) and value.lower() in HEALTHY_VALUES:
            return True
    return False


def _body_snippet(body: dict | str | None, limit: int = 120) -> str:
    """Short evidence snippet of a leg-B body (no huge HTML dumps)."""
    if isinstance(body, dict):
        text = json.dumps(body, sort_keys=True)
    elif isinstance(body, str):
        text = body
    else:
        text = str(body)
    return " ".join(text.split())[:limit]


def _md_cell(value: object) -> str:
    """One markdown table cell: pipes escaped, newlines flattened."""
    text = "" if value is None else str(value)
    return text.replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


class BaselineError(Exception):
    """TASK-P22-688: the --baseline file is missing/unreadable/malformed."""


def load_baseline(path: str) -> dict:
    """TASK-P22-688: load and validate a previous evidence record.

    The baseline must be a live_probe JSON evidence record
    (schema_version 2): a JSON object whose ``agents`` is a list of
    per-agent records, each carrying an ``agent`` name and a boolean
    ``pass``. Anything else raises BaselineError with a clear message;
    the caller exits 2 and writes no partial compare.
    """
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        raise BaselineError(f"cannot read baseline file {path}: {exc}") from exc
    try:
        baseline = json.loads(text)
    except json.JSONDecodeError as exc:
        raise BaselineError(f"baseline file {path} is not valid JSON: {exc}") from exc
    if not isinstance(baseline, dict):
        raise BaselineError(
            f"baseline file {path} is malformed: top level must be a JSON object"
        )
    schema_version = baseline.get("schema_version")
    if schema_version is not None and schema_version != 2:
        raise BaselineError(
            f"baseline file {path} is malformed: schema_version "
            f"{schema_version!r}, expected 2"
        )
    agents = baseline.get("agents")
    if not isinstance(agents, list):
        raise BaselineError(
            f"baseline file {path} is malformed: 'agents' must be a list"
        )
    seen: set[str] = set()
    for entry in agents:
        if not isinstance(entry, dict):
            raise BaselineError(
                f"baseline file {path} is malformed: every agent record "
                "must be a JSON object"
            )
        name = entry.get("agent")
        if not isinstance(name, str) or not name:
            raise BaselineError(
                f"baseline file {path} is malformed: an agent record is "
                "missing its 'agent' name"
            )
        if not isinstance(entry.get("pass"), bool):
            raise BaselineError(
                f"baseline file {path} is malformed: agent {name!r} is "
                "missing a boolean 'pass'"
            )
        if name in seen:
            raise BaselineError(
                f"baseline file {path} is malformed: duplicate agent {name!r}"
            )
        seen.add(name)
    return baseline


def _latency_delta_ms(baseline_record: dict, current_record: dict, leg: str):
    """TASK-P22-688: current-minus-baseline latency for one leg, or None.

    A delta is reported only where BOTH records carry a comparable
    numeric ``latency_ms`` for the same leg (``health`` / ``execute``);
    anything else (missing leg, null, non-numeric) yields None — never
    a fabricated number.
    """
    baseline_leg = baseline_record.get(leg)
    current_leg = current_record.get(leg)
    if not isinstance(baseline_leg, dict) or not isinstance(current_leg, dict):
        return None
    baseline_ms = baseline_leg.get("latency_ms")
    current_ms = current_leg.get("latency_ms")
    for value in (baseline_ms, current_ms):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return None
    return round(current_ms - baseline_ms, 2)


def compare_baseline(baseline: dict, records: list[dict], baseline_path: str) -> dict:
    """TASK-P22-688: per-agent transitions of the current run vs baseline.

    Pure function (no I/O, no network): PASS→FAIL is ``regression``,
    FAIL→PASS is ``recovery``, same-verdict pairs are
    ``unchanged_pass`` / ``unchanged_fail``; agents in only one record
    are ``added`` (current only) or ``removed`` (baseline only), never
    silently dropped. ``health_class`` changes and latency deltas ride
    on each compared entry. Ordering: current-run order first
    (compared + added), then removed agents in baseline order.
    """
    baseline_by_agent = {r["agent"]: r for r in baseline.get("agents") or []}
    current_by_agent = {r["agent"]: r for r in records}
    transitions: list[dict] = []
    summary = {
        "compared": 0,
        "regressions": 0,
        "recoveries": 0,
        "unchanged_pass": 0,
        "unchanged_fail": 0,
        "health_class_changes": 0,
        "added": 0,
        "removed": 0,
    }
    for record in records:
        name = record["agent"]
        base = baseline_by_agent.get(name)
        if base is None:
            transitions.append(
                {
                    "agent": name,
                    "baseline_pass": None,
                    "current_pass": bool(record.get("pass")),
                    "transition": "added",
                    "baseline_health_class": None,
                    "current_health_class": record.get("health_class"),
                    "health_class_changed": False,
                    "health_latency_delta_ms": None,
                    "execute_latency_delta_ms": None,
                }
            )
            summary["added"] += 1
            continue
        baseline_pass = bool(base.get("pass"))
        current_pass = bool(record.get("pass"))
        if baseline_pass and not current_pass:
            transition = "regression"
            summary["regressions"] += 1
        elif not baseline_pass and current_pass:
            transition = "recovery"
            summary["recoveries"] += 1
        elif current_pass:
            transition = "unchanged_pass"
            summary["unchanged_pass"] += 1
        else:
            transition = "unchanged_fail"
            summary["unchanged_fail"] += 1
        baseline_class = base.get("health_class")
        current_class = record.get("health_class")
        class_changed = baseline_class != current_class
        if class_changed:
            summary["health_class_changes"] += 1
        summary["compared"] += 1
        transitions.append(
            {
                "agent": name,
                "baseline_pass": baseline_pass,
                "current_pass": current_pass,
                "transition": transition,
                "baseline_health_class": baseline_class,
                "current_health_class": current_class,
                "health_class_changed": class_changed,
                "health_latency_delta_ms": _latency_delta_ms(base, record, "health"),
                "execute_latency_delta_ms": _latency_delta_ms(base, record, "execute"),
            }
        )
    for base in baseline.get("agents") or []:
        name = base["agent"]
        if name in current_by_agent:
            continue
        transitions.append(
            {
                "agent": name,
                "baseline_pass": bool(base.get("pass")),
                "current_pass": None,
                "transition": "removed",
                "baseline_health_class": base.get("health_class"),
                "current_health_class": None,
                "health_class_changed": False,
                "health_latency_delta_ms": None,
                "execute_latency_delta_ms": None,
            }
        )
        summary["removed"] += 1
    return {
        "baseline_path": baseline_path,
        "baseline_generated_at": (
            baseline.get("generated_at")
            or baseline.get("finished_at")
            or baseline.get("started_at")
        ),
        "transitions": transitions,
        "summary": summary,
    }


def _apply_baseline_compare(evidence: dict, baseline_path: str | None) -> str | None:
    """TASK-P22-688: attach ``baseline_compare`` to evidence, in place.

    Returns None on success (or when no baseline was requested). On a
    missing/unreadable/malformed baseline, returns the error message
    and attaches NOTHING — no partial compare is ever written.
    """
    if baseline_path is None:
        return None
    try:
        baseline = load_baseline(baseline_path)
    except BaselineError as exc:
        return str(exc)
    evidence["baseline_compare"] = compare_baseline(
        baseline, evidence.get("agents") or [], baseline_path
    )
    return None


def render_markdown(evidence: dict) -> str:
    """TASK-P22-456: markdown evidence summary of one probe run.

    Header (tool/task/mode/gateway/timestamps/passed/failed/ok), one
    gateway-health line, a per-agent PASS/FAIL table, and the caveat as
    a footer line. Handles the gateway-down shape (agents == [], an
    "error" key, no caveat) without per-agent rows.
    """
    gateway_health = evidence.get("gateway_health") or {}
    ok = bool(evidence.get("ok"))
    lines = [
        f"# {evidence.get('tool', 'live_probe.py')} evidence — {evidence.get('task', '')}",
        "",
        f"- Tool: {evidence.get('tool', '')}",
        f"- Task: {evidence.get('task', '')}",
        f"- Mode: {evidence.get('mode', '')}",
        f"- Gateway: {evidence.get('gateway', '')}",
        f"- Started: {evidence.get('started_at', '')}",
        f"- Finished: {evidence.get('finished_at', '')}",
        f"- Result: passed {evidence.get('passed', 0)}, "
        f"failed {evidence.get('failed', 0)}, ok {str(ok).lower()}",
        f"- Gateway health: {gateway_health.get('via', '')} — "
        f"status {gateway_health.get('status_code')}, "
        f"reachable {gateway_health.get('reachable')}, "
        f"latency {gateway_health.get('latency_ms')} ms",
    ]
    if evidence.get("error"):
        lines.append(f"- Error: {evidence['error']}")
    lines += [
        "",
        "| Agent | Health | Real request | Verdict |",
        "|---|---|---|---|",
    ]
    records = evidence.get("agents") or []
    if records:
        for record in records:
            health = record.get("health") or {}
            health_cell = (
                f"{health.get('via', '')} — status {health.get('status_code')}, "
                f"{health.get('latency_ms')} ms, reachable {health.get('reachable')}"
            )
            # TASK-P22-500: the failure class and second opinion ride in
            # the Health cell so the table header stays stable.
            health_class = record.get("health_class")
            if health_class:
                health_cell += f", class {health_class}"
            second = record.get("health_second_opinion") or {}
            if second:
                health_cell += (
                    f"; 2nd opinion {second.get('via', '')} — status "
                    f"{second.get('status_code')}, {second.get('latency_ms')} ms, "
                    f"reachable {second.get('reachable')}"
                )
            execute = record.get("execute")
            if execute is None:
                real_cell = "skipped (--health-only)"
            else:
                real_cell = (
                    f"{execute.get('via', '')} — status {execute.get('status_code')}, "
                    f"result {execute.get('result_status')}"
                )
            verdict = "PASS" if record.get("pass") else "FAIL"
            lines.append(
                f"| {_md_cell(record.get('agent', ''))} | {_md_cell(health_cell)} "
                f"| {_md_cell(real_cell)} | {verdict} |"
            )
    else:
        lines.append("| — | no per-agent probes run | — | FAIL |")
    # TASK-P22-688: baseline-compare section (additive; absent entirely
    # when --baseline was not given or the baseline failed to load).
    compare = evidence.get("baseline_compare")
    if compare:
        summary = compare.get("summary") or {}
        lines += [
            "",
            "## Baseline compare",
            "",
            f"- Baseline: {compare.get('baseline_path', '')}",
            f"- Baseline generated at: {compare.get('baseline_generated_at')}",
            f"- Summary: compared {summary.get('compared', 0)}, "
            f"regressions {summary.get('regressions', 0)}, "
            f"recoveries {summary.get('recoveries', 0)}, "
            f"health-class changes {summary.get('health_class_changes', 0)}, "
            f"added {summary.get('added', 0)}, removed {summary.get('removed', 0)}, "
            f"unchanged PASS {summary.get('unchanged_pass', 0)}, "
            f"unchanged FAIL {summary.get('unchanged_fail', 0)}",
            "",
            "| Agent | Baseline | Current | Transition | Health class | Health latency Δ ms | Execute latency Δ ms |",
            "|---|---|---|---|---|---|---|",
        ]
        for entry in compare.get("transitions") or []:
            baseline_verdict = (
                "—"
                if entry.get("baseline_pass") is None
                else ("PASS" if entry["baseline_pass"] else "FAIL")
            )
            current_verdict = (
                "—"
                if entry.get("current_pass") is None
                else ("PASS" if entry["current_pass"] else "FAIL")
            )
            class_cell = (
                f"{entry.get('baseline_health_class') or '—'} → "
                f"{entry.get('current_health_class') or '—'}"
            )
            if entry.get("health_class_changed"):
                class_cell += " (changed)"
            health_delta = entry.get("health_latency_delta_ms")
            execute_delta = entry.get("execute_latency_delta_ms")
            lines.append(
                f"| {_md_cell(entry.get('agent', ''))} | {baseline_verdict} "
                f"| {current_verdict} | {_md_cell(entry.get('transition', ''))} "
                f"| {_md_cell(class_cell)} "
                f"| {'—' if health_delta is None else health_delta} "
                f"| {'—' if execute_delta is None else execute_delta} |"
            )
    footer = evidence.get("caveat") or evidence.get("error") or ""
    if footer:
        lines += ["", f"> {footer}"]
    return "\n".join(lines)


def _render(evidence: dict, fmt: str) -> str:
    """Render evidence in the --format chosen on the command line."""
    if fmt == "md":
        return render_markdown(evidence)
    return json.dumps(evidence, indent=2)


def probe_agent_public(
    agent: str,
    gateway: str,
    timeout: float,
    health_only: bool,
    started_at: str,
) -> dict:
    """TASK-REL-119 public probe: GET /{agent}/health + one real GET, no key."""
    record: dict = {
        "agent": agent,
        "command": _agent_command(agent, True, health_only),
        "started_at": started_at,
        "health": None,
        "health_second_opinion": None,
        "health_class": None,
        "execute": None,
        "pass": False,
        "notes": [],
    }

    # --- Leg A: the agent's own health endpoint behind the public ingress --
    status, body, latency_ms = _request(
        "GET", f"{gateway}/{agent}/health", None, None, timeout
    )
    body = _maybe_json(body)
    healthy = _public_health_ok(status, body)
    record["health"] = {
        "via": f"GET /{agent}/health",
        "status_code": status,
        "latency_ms": latency_ms,
        "reachable": healthy,
        "body_status": body.get("status") if isinstance(body, dict) else None,
        "detail": _body_snippet(body) if not healthy else None,
    }
    health_ok = healthy
    # TASK-P22-500: the direct health IS the primary path in public mode,
    # so the class follows it directly (no "slow" class here — there is no
    # mesh-ping bound to be slower than).
    if healthy:
        record["health_class"] = "healthy"
    elif status == 503:
        record["health_class"] = "degraded"
    else:
        record["health_class"] = "unreachable"

    # --- Leg B: one genuine read-only request to the agent's own app ------
    if health_only:
        record["notes"].append("real-request leg skipped (--health-only)")
        record["pass"] = health_ok
        return record
    path = PUBLIC_REAL_REQUEST[agent]
    status, body, latency_ms = _request(
        "GET", f"{gateway}{path}", None, None, timeout
    )
    real_ok = status == 200
    record["execute"] = {
        "via": f"GET {path}",
        "status_code": status,
        "latency_ms": latency_ms,
        "result_status": "SUCCESS" if real_ok else "FAILED",
        "body_status": body.get("status") if isinstance(body, dict) else None,
        "body_overall": body.get("overall") if isinstance(body, dict) else None,
        "content_receipt": _body_snippet(body),
    }
    record["pass"] = health_ok and real_ok
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Probe the live Inference gateway once per agent: "
        "gateway health + one real request, output filed as evidence."
    )
    parser.add_argument(
        "agent",
        nargs="?",
        default=None,
        help="Single agent to probe — the per-agent one-command form "
        "(TASK-P22-456), e.g. 'memora'. Mutually exclusive with --agents.",
    )
    parser.add_argument(
        "--gateway",
        default=os.environ.get("LIVE_PROBE_GATEWAY", DEFAULT_GATEWAY),
        help=f"Gateway base URL (default {DEFAULT_GATEWAY}; "
        f"public ingress {PUBLIC_GATEWAY}).",
    )
    parser.add_argument(
        "--agents",
        default=None,
        help="Comma-separated agent subset (default: all 10). "
        "Duplicates are dropped, first-seen order kept.",
    )
    parser.add_argument(
        "--list-agents",
        action="store_true",
        help="List the 10 agents with their per-agent example commands "
        "and exit 0 (no network calls).",
    )
    parser.add_argument(
        "--format",
        choices=["json", "md"],
        default="json",
        help="Output format: json (default) or md — a markdown evidence "
        "summary of the same run (TASK-P22-456).",
    )
    parser.add_argument(
        "--api-key-env",
        default=DEFAULT_KEY_ENV,
        help=f"Env var holding the Inference API key (default {DEFAULT_KEY_ENV}).",
    )
    parser.add_argument(
        "--second-opinion-base",
        default=None,
        help="TASK-P22-500: base URL for the no-key direct-health second "
        f"opinion taken when a keyed mesh ping fails (default {PUBLIC_BASE}).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=120.0,
        help="Per-request timeout in seconds (default 120; the gateway "
        "bounds each peer ping to 10 s server-side).",
    )
    parser.add_argument(
        "--health-only",
        action="store_true",
        help="Run only the health leg (no LLM calls).",
    )
    parser.add_argument(
        "--public",
        action="store_true",
        help="Public mode (TASK-REL-119): probe the public gateway "
        f"{PUBLIC_BASE} with no API key — GET /{{agent}}/health plus one "
        "genuine read-only GET per agent. Default gateway becomes "
        f"{PUBLIC_BASE} unless --gateway is given.",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Write the rendered evidence (JSON, or markdown with "
        "--format md) to this file as well as stdout.",
    )
    parser.add_argument(
        "--baseline",
        default=None,
        metavar="PATH",
        help="TASK-P22-688: compare this run against a previous "
        "live_probe evidence JSON (schema_version 2) at PATH. Adds a "
        "baseline_compare object (per-agent PASS→FAIL regressions, "
        "FAIL→PASS recoveries, health_class changes, latency deltas, "
        "added/removed agents) and, with --format md, a compare "
        "section. A PASS→FAIL regression forces exit 1 even if this "
        "run's own legs would otherwise exit 0; a missing, unreadable "
        "or malformed baseline exits 2 and writes no partial compare.",
    )
    args = parser.parse_args(argv)

    if args.list_agents:
        for name in AGENTS:
            print(
                f"{name}  python scripts/live_probe.py {name}  |  "
                f"python scripts/live_probe.py {name} --public"
            )
        return 0
    if args.agent is not None and args.agents is not None:
        print(
            "error: positional agent and --agents are mutually exclusive — "
            "give one or the other",
            file=sys.stderr,
        )
        return 2
    if args.agent is not None:
        agents = [args.agent.strip().lower()]
    else:
        raw_agents = args.agents if args.agents is not None else ",".join(AGENTS)
        agents = [a.strip().lower() for a in raw_agents.split(",") if a.strip()]
    # De-duplicate preserving first-seen order (TASK-P22-456).
    seen: set[str] = set()
    deduped: list[str] = []
    for name in agents:
        if name not in seen:
            seen.add(name)
            deduped.append(name)
    agents = deduped
    unknown = [a for a in agents if a not in AGENTS]
    if unknown:
        print(f"unknown agent(s): {', '.join(unknown)}", file=sys.stderr)
        return 2
    if args.public and args.gateway == os.environ.get(
        "LIVE_PROBE_GATEWAY", DEFAULT_GATEWAY
    ):
        gateway = PUBLIC_BASE
    else:
        gateway = args.gateway.rstrip("/")
    api_key = os.environ.get(args.api_key_env)
    if not api_key and not args.public:
        print(
            f"warning: no API key in ${args.api_key_env} — "
            "mesh ping / task execute legs will fail or skip",
            file=sys.stderr,
        )

    started_at = _iso_now()
    if args.public:
        gateway_health: dict = {"via": "GET /health"}
        status, body, latency_ms = _request(
            "GET", f"{gateway}/health", None, None, args.timeout
        )
        gateway_health.update(
            {
                "status_code": status,
                "latency_ms": latency_ms,
                "reachable": _public_health_ok(status, body),
                "detail": body.get("overall") if isinstance(body, dict) else body,
            }
        )
    else:
        gateway_health = {"via": "GET /v1/health"}
        # TASK-REL-122: the live gateway 401s GET /v1/health without the
        # key (verified 2026-11-28), so the key is sent when one is set.
        status, body, latency_ms = _request(
            "GET", f"{gateway}/v1/health", api_key, None, args.timeout
        )
        gateway_health.update(
            {
                "status_code": status,
                "latency_ms": latency_ms,
                "reachable": status == 200
                and isinstance(body, dict)
                and body.get("status") == "healthy",
                "detail": body if status != 200 or not isinstance(body, dict) else body.get("service"),
            }
        )
    if not gateway_health["reachable"]:
        gate_via = gateway_health["via"]
        evidence = {
            "tool": "live_probe.py",
            "schema_version": 2,
            "task": "TASK-REL-119" if args.public else "TASK-REL-104",
            "mode": "public" if args.public else "gateway",
            "gateway": gateway,
            "started_at": started_at,
            "finished_at": _iso_now(),
            "gateway_health": gateway_health,
            "agents": [],
            "passed": 0,
            "failed": len(agents),
            "ok": False,
            "error": f"gateway {gate_via} unreachable or unhealthy — no per-agent probes run",
        }
        # TASK-P22-688: the compare still runs (every baseline agent is
        # "removed" — none were probed); a bad baseline adds its error
        # to stderr. Either way this path exits 2.
        baseline_error = _apply_baseline_compare(evidence, args.baseline)
        text = _render(evidence, args.format)
        print(text)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as fh:
                fh.write(text + "\n")
        if baseline_error:
            print(f"error: {baseline_error}", file=sys.stderr)
        return 2

    if args.public:
        records = [
            probe_agent_public(a, gateway, args.timeout, args.health_only, started_at)
            for a in agents
        ]
    else:
        records = [
            probe_agent(
                a,
                gateway,
                api_key,
                args.timeout,
                args.health_only,
                started_at,
                second_opinion_base=args.second_opinion_base,
            )
            for a in agents
        ]
    passed = sum(1 for r in records if r["pass"])
    evidence = {
        "tool": "live_probe.py",
        "schema_version": 2,
        "task": "TASK-REL-119" if args.public else "TASK-REL-104",
        "mode": "public" if args.public else "gateway",
        "gateway": gateway,
        "started_at": started_at,
        "finished_at": _iso_now(),
        "gateway_health": gateway_health,
        "agents": records,
        "passed": passed,
        "failed": len(records) - passed,
        "ok": passed == len(records),
        "caveat": (
            (
                "Public mode: both legs hit each agent's own app through the "
                "public ingress, no key, no LLM call, no mutation. A 503 "
                "/degraded health fails that agent; a 200 whose body "
                "self-reports unhealthy stays visible in body_status. "
                "health_class names the failure class (healthy/degraded/"
                "unreachable)."
            )
            if args.public
            else (
                "Leg B (/v1/task/execute) reasons in-gateway; its receipt always "
                "names target 'inference'. Leg A (mesh ping) is the per-agent "
                "reach proof. TASK-P22-500: when the mesh ping does not prove "
                "an agent reachable, a no-key direct-health second opinion is "
                "recorded (health_second_opinion) and the failure is "
                "classified (health_class: slow/degraded/unreachable); the "
                "verdict still follows the mesh ping — a second opinion "
                "never flips a FAIL to PASS. See the script docstring."
            )
        ),
    }
    # TASK-P22-688: baseline compare runs after the probe completes.
    # A bad baseline exits 2 with no partial compare (the evidence
    # above is still rendered/written, without baseline_compare); a
    # PASS→FAIL regression forces exit 1 even if this run's own legs
    # would otherwise exit 0.
    baseline_error = _apply_baseline_compare(evidence, args.baseline)
    text = _render(evidence, args.format)
    print(text)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    if baseline_error:
        print(f"error: {baseline_error}", file=sys.stderr)
        return 2
    compare = evidence.get("baseline_compare") or {}
    if (compare.get("summary") or {}).get("regressions", 0) > 0:
        return 1
    return 0 if evidence["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
