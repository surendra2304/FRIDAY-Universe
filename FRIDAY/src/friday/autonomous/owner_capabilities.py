"""Bounded owner runtime inventory; no cloud account writes or secret disclosure."""
from __future__ import annotations

import asyncio
import os
import re
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

_SCOPES = {
    "repository": r"\b(?:repo|repository|codebase)\b",
    "oci": r"\b(?:oci|oracle cloud)\b",
    "aws": r"\b(?:aws|amazon web services)\b",
    "duckdns": r"\b(?:duckdns|dns)\b",
    "livekit": r"\blivekit\b",
    "github": r"\bgithub\b",
    "fleet": r"\b(?:agents?|agent services|fleet)\b",
}
_INTENT = re.compile(r"\b(?:capabilit(?:y|ies)|access|inspect|connect(?:ed|ivity|ion)?|check|read-only|read only|available)\b", re.I)
_WRITE = re.compile(r"\b(?:create|delete|remove|update|change|edit|deploy|restart|reboot|rotate|grant|publish|buy|sell|run|execute)\b", re.I)
_REPAIR = re.compile(r"(?:please\s+|friday[, ]+)?(?:you\s+)?(?:fix yourself|repair yourself|self[- ]repair|self[- ]heal|diagnose and repair|auto fix)(?:\s+(?:now|please))?[.!? ]*$", re.I)


def match_inventory(text: str) -> list[str]:
    clean = re.sub(r"\b(?:do not|don't|never)\s+(?:make changes|change anything|change any data|restart anything|deploy anything)\b", "", text, flags=re.I)
    capability_intent = re.search(r"\b(?:capabilit(?:y|ies)|access|connect(?:ed|ivity|ion)?|read-only|read only)\b", clean, re.I)
    if not _INTENT.search(clean) or not capability_intent or _WRITE.search(clean):
        return []
    scopes = [name for name, rx in _SCOPES.items() if re.search(rx, clean, re.I)]
    # A routine "check the agents" or single portfolio read is not an infra audit.
    if scopes == ["fleet"] and not re.search(r"\b(?:capabilities|inspect|access|connected|connectivity)\b", clean, re.I):
        return []
    return scopes


def match_repair_request(text: str) -> bool:
    return bool(_REPAIR.fullmatch(text.strip()))


def match_revision_request(text: str) -> bool:
    clean = re.sub(r"\b(?:do not|don't|never)\s+(?:change anything|make changes|deploy anything|restart anything)\b", "", text, flags=re.I)
    return bool(
        re.search(r"\b(?:git\s+(?:commit|branch|sha|revision)|commit\s+(?:hash|sha)|source revision|deployed revision|commit\b.*\bbranch)\b", clean, re.I)
        and re.search(r"\b(?:what|which|show|tell|report|check|exact|current|running|deployed)\b", clean, re.I)
        and not re.search(r"\b(?:create|delete|update|change|edit|deploy|restart|checkout|switch|push|reset|merge)\b", clean, re.I)
    )


def _revision_status() -> str:
    root = os.getenv("FRIDAY_UNIVERSE_ROOT") or os.getenv("FRIDAY_SELF_REPAIR_REPO") or str(Path(__file__).resolve().parent)
    try:
        head = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=4, check=True).stdout.strip()
        if not re.fullmatch(r"[0-9a-f]{40}", head):
            return "Local Git commit could not be verified. Running process revision is unavailable."
        branch = subprocess.run(["git", "-C", root, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True, timeout=4, check=True).stdout.strip()
        branch = "detached HEAD" if branch == "HEAD" else branch
        if not re.fullmatch(r"[A-Za-z0-9_./-]{1,160}|detached HEAD", branch):
            branch = "unverified"
    except (OSError, subprocess.SubprocessError):
        return "Local Git commit/branch could not be verified. Running process revision is unavailable."
    return f"Local source checkout commit: {head}\nLocal branch: {branch}\nRunning process/deployed revision: unavailable (no verified build identity; checkout alone cannot prove the running code)."


# Only the installed package path and the operator-defined release root are
# consulted; neither is obtained from chat input or arbitrary environment.
_RUNTIME_RELEASES = Path("/opt/friday-releases")
_RUNTIME_PACKAGE = Path(__file__).absolute().parent.parent
_IDENTITY_TTL_SECONDS = 30.0
_identity_lock = threading.Lock()
_identity_cache = None


def _mounted_identity():
    from friday.autonomous.runtime_source_identity import SourceIdentity, verify_runtime_source_identity
    global _identity_cache
    # A timed-out asyncio waiter cannot stop an already running thread.
    # Never queue additional hashes or claim that an old verification is fresh.
    if not _identity_lock.acquire(blocking=False):
        return SourceIdentity(reason="verification_in_progress"), None, False
    try:
        now = time.monotonic()
        if _identity_cache is not None and now - _identity_cache[0] < _IDENTITY_TTL_SECONDS:
            return _identity_cache[1], _identity_cache[2], True
        try:
            result = verify_runtime_source_identity(
                expected_mount=_RUNTIME_PACKAGE, releases_root=_RUNTIME_RELEASES,
            )
        except Exception:
            result = SourceIdentity(reason="source_identity_unavailable")
        checked = datetime.now(timezone.utc).isoformat()
        _identity_cache = (time.monotonic(), result, checked)
        return result, checked, False
    finally:
        _identity_lock.release()


async def _mounted_identity_bounded():
    from friday.autonomous.runtime_source_identity import SourceIdentity
    try:
        return await asyncio.wait_for(asyncio.to_thread(_mounted_identity), timeout=10)
    except Exception:
        return SourceIdentity(reason="source_identity_unavailable"), None, False


async def revision_reply() -> dict[str, Any]:
    local_reply, (identity, checked, cached) = await asyncio.gather(
        _safe_thread(_revision_status), _mounted_identity_bounded(),
    )
    # Report measured mount provenance separately from process startup and
    # local Git. Only validated fixed-width revision identifiers are exposed.
    meta = {"fast_path": True, "read_only": True, "source_revision_check": True,
            "deployed_revision_verified": False, "process_revision_verified": False,
            "mounted_source_verified": False, "mounted_source_checked_at": checked,
            "mounted_source_cached": cached}
    if (identity.mounted_source_verified and isinstance(identity.source_revision, str)
            and re.fullmatch(r"[0-9a-f]{40}", identity.source_revision)
            and isinstance(identity.source_tree_sha1, str)
            and re.fullmatch(r"[0-9a-f]{40}", identity.source_tree_sha1)):
        meta.update(mounted_source_verified=True,
                    mounted_source_revision=identity.source_revision,
                    mounted_source_tree_sha1=identity.source_tree_sha1,
                    mounted_source_file_count=identity.file_count)
        mount_reply = (f"Verified mounted runtime source (root-owned release manifest revision): "
                       f"{identity.source_revision}\nVerified source Git tree: {identity.source_tree_sha1}"
                       f"\nPackage files verified: {identity.file_count}"
                       f"\nChecked at: {checked}" + (" (cached measurement)" if cached else "")
                       + "\nIndependent commit-to-tree binding and process-start identity are not verified.")
    else:
        mount_reply = "Mounted runtime source revision: unavailable (no validated release manifest)."
    return {"reply": local_reply + "\n" + mount_reply, "metadata": meta}


def _tool_names(agent: Any) -> set[str] | None:
    try:
        return {str(tool.name) for tool in agent.tools.list_tools() if getattr(tool, "name", None)}
    except Exception:
        return None


def _repo_status() -> str:
    # A trusted deployment-configured source path or this installed module.
    # No user-supplied filesystem path, no git write, no remote URL disclosure.
    root = os.getenv("FRIDAY_UNIVERSE_ROOT") or os.getenv("FRIDAY_SELF_REPAIR_REPO") or str(Path(__file__).resolve().parent)
    try:
        head = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=4, check=True).stdout.strip()
        if not re.fullmatch(r"[0-9a-f]{40}", head):
            return "Local Git revision is unverified."
        names = subprocess.run(["git", "-C", root, "ls-tree", "--name-only", "HEAD"], capture_output=True, text=True, timeout=4, check=True).stdout.splitlines()
    except (OSError, subprocess.SubprocessError):
        return "Source-reading capability may exist, but a local Git checkout could not be verified."
    agents = {"FRIDAY", "Inference", "Memora", "Stratex", "IntelX", "Futuris", "Cortex", "Forge", "Sentinel", "VyralX"}
    count = len(agents.intersection(names))
    return f"Local Git revision {head[:12]} read; {count}/10 expected Universe agent directories in its root tree. Full repository analysis and remote write access are not verified."


def _get(url: str, headers: dict[str, str] | None = None) -> httpx.Response:
    # Explicit bounded GET, no credential redirects, no environment proxy.
    with httpx.Client(timeout=httpx.Timeout(7.0, connect=3.0), trust_env=False, follow_redirects=False) as client:
        return client.get(url, headers=headers or {})


def _github_status() -> str:
    from friday.core.config import get_settings
    key = getattr(get_settings(), "github_token", None) or os.getenv("FRIDAY_GITHUB_TOKEN") or ""
    if hasattr(key, "get_secret_value"):
        key = key.get_secret_value()
    headers = {"Accept": "application/vnd.github+json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    response = _get("https://api.github.com/repos/surendra2304/FRIDAY-Universe", headers)
    if response.status_code != 200:
        return f"Repository read unavailable: HTTP {response.status_code}. Write access unverified."
    body = response.json()
    if not isinstance(body, dict) or body.get("full_name", "").lower() != "surendra2304/friday-universe":
        return "Repository identity was not confirmed; no access claim."
    if key:
        return "Authenticated GitHub repository GET succeeded. Remote write permission and deployment are unverified."
    return "Public GitHub repository GET succeeded; no configured authentication was used. Private or write access unverified."


def _dns_status() -> str:
    response = _get("https://friday-universe.duckdns.org/")
    return f"The DuckDNS hostname resolved and its HTTPS gateway answered HTTP {response.status_code}. This verifies DNS reachability/route response only; no DuckDNS account or record-management adapter is verified."


def _livekit_status() -> str:
    configured = bool(os.getenv("LIVEKIT_URL"))
    try:
        response = _get("http://127.0.0.1:8081/health")
    except Exception as exc:
        return f"LiveKit endpoint configured: {'yes' if configured else 'no'}; worker health unavailable ({type(exc).__name__}). Voice audio and cloud administration unverified."
    return f"LiveKit endpoint configured: {'yes' if configured else 'no'}; local voice worker health returned HTTP {response.status_code}. Voice-call audio, room dispatch and cloud administration are not verified."


async def _fleet_status(fleet: Any) -> str:
    statuses = await fleet.get_all_statuses(force_refresh=True)
    if not statuses:
        return "No peer capability reports were returned."
    parts = []
    valid = {"ONLINE", "REACHABLE", "DEGRADED", "UNREACHABLE", "OFFLINE", "UNKNOWN"}
    expected = {"inference", "memora", "stratex", "intelx", "futuris", "cortex", "forge", "sentinel", "vyralx"}
    observed = {}
    for row in statuses:
        peer = str(getattr(row, "id", "")).lower()
        state = str(getattr(row, "status", "")).upper()
        if peer in expected:
            observed[peer] = state if state in valid else "UNKNOWN"
    for peer in sorted(expected):
        parts.append(f"{peer}: {observed.get(peer, 'NOT_REPORTED')}")
    return "; ".join(parts) + ". Health/readability only, not task execution proof."


async def _safe_thread(fn: Any) -> str:
    try:
        return await asyncio.wait_for(asyncio.to_thread(fn), timeout=14)
    except Exception as exc:
        return f"Read check unavailable ({type(exc).__name__}); no connection claim."


async def inventory_reply(agent: Any, fleet: Any, repair_loop: Any, scopes: list[str]) -> dict[str, Any]:
    names = _tool_names(agent)
    tools = () if names is None else tuple(sorted(names.intersection({
        "read_own_codebase", "list_github_issues", "create_github_issue", "git_status",
        "git_commit", "git_push", "create_git_branch", "forge_code_task", "fleet_dispatch",
        "fleet_status", "self_develop", "self_repair",
    })))
    handlers = {
        "repository": _repo_status,
        "github": _github_status,
        "duckdns": _dns_status,
        "livekit": _livekit_status,
    }
    tasks = {scope: asyncio.create_task(_safe_thread(handlers[scope])) for scope in scopes if scope in handlers}
    if "fleet" in scopes:
        async def fleet_read() -> str:
            try:
                return await asyncio.wait_for(_fleet_status(fleet), timeout=18)
            except Exception as exc:
                return f"Read check unavailable ({type(exc).__name__}); no peer connection claim."
        tasks["fleet"] = asyncio.create_task(fleet_read())
    reports = {
        "oci": "No verified tenancy-inventory or OCI control adapter in this runtime. Host IMDS is not a tenancy inventory; no cloud credentials or resources were changed.",
        "aws": "No verified AWS account/instance inventory or control adapter in this runtime. A deployment script is not account access.",
    }
    for key, task in tasks.items():
        reports[key] = await task
    try:
        repair = repair_loop.status()
        repair_status = str(repair.get("status") or "UNKNOWN")
        if not re.fullmatch(r"[A-Z_]{1,40}", repair_status):
            repair_status = "UNKNOWN"
    except Exception:
        repair_status = "UNKNOWN"
    lines = [f"**{key.upper()}:** {reports[key]}" for key in scopes]
    lines.append("Registered relevant tools: " + (", ".join(tools) if tools else "unverified or none") + ". Registration alone does not prove credentials or live execution.")
    lines.append(f"Proposal/review repair loop status: {repair_status}. It does not approve, apply or deploy changes by itself.")
    return {"reply": "\n".join(lines), "metadata": {"fast_path": True, "runtime_capability_inventory": True, "requested_scopes": scopes, "read_only": True}}


def repair_request_reply(repair_loop: Any) -> dict[str, Any]:
    receipt = repair_loop.request_review_pass()
    status = receipt.get("status")
    if status == "NOT_CONFIGURED":
        reply = "I cannot stage an automatic repair pass because the existing proposal/review loop is not configured. No repair was attempted. I'll need a configured, bounded watchlist and the existing review gate; I will not invent a patch or bypass that gate."
    elif status in {"QUEUED", "ALREADY_RUNNING"}:
        request_id = receipt.get("request_id")
        suffix = f" Receipt: {request_id}." if request_id else ""
        reply = ("I queued the configured watchlist's Forge proposal and Sentinel review pass." if status == "QUEUED" else "The configured proposal/review pass is already running; I did not start a duplicate.") + suffix + " Review only, not a fix or deployment. The request is process-local until the gate records a proposal; its result appears in repair status."
    else:
        reply = "A repair review pass could not be staged; no completed repair is claimed."
    return {"reply": reply, "metadata": {"fast_path": True, "repair_review_request": receipt, "success": status in {"QUEUED", "ALREADY_RUNNING"}, "task_state": "PENDING" if status in {"QUEUED", "ALREADY_RUNNING"} else "FAILED", "repairs_attempted": [], "approved_or_applied": False}}
