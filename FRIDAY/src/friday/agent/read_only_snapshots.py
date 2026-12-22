"""Owner-facing independent read-only snapshots and retained history."""
from __future__ import annotations
import re
import time
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any
import httpx

_PEERS = re.compile(r"\b(?:inference|stratex|vyralx|intelx|memora|futuris|cortex|forge|sentinel)\b", re.I)
_METRICS = {
    "inference": r"\b(?:models?|catalogue|catalog)\b",
    "stratex": r"\b(?:portfolio|balance|open positions|closed trades|pnl)\b",
    "vyralx": r"\b(?:views?|analytics|channel performance)\b",
}
_READ = re.compile(r"\b(?:check|see|show|tell|give|report|what|how many|read|get|list)\b", re.I)
_MUTATE = re.compile(r"\b(?:buy|sell|trade|order|execute|run|assign|delegate|send|upload|publish|render|create|generate|delete|remove|change|update|restart|deploy|reboot|refresh|sync|edit|write|approve|cancel|install|fix|start|stop|rebalance|recommend)\b", re.I)
_EXTERNAL = re.compile(r"\b(?:search|browse|google|website|internet|web|research)\b", re.I)
_HISTORY = re.compile(r"\b(?:first|last|previous|earliest|most recent)\b.{0,60}\b(?:word|words|message|messages|sentence|question|turn|thing|phrase)\b", re.I)
_HISTORY_CONTEXT = re.compile(r"\b(?:i|my|me)\b.{0,45}\b(?:said|talked|spoke|typed|sent|asked|chat|conversation|session|message)\b|\b(?:chat|conversation|session|call)\b", re.I)
_LABELS = {"inference": "Inference", "stratex": "Stratex", "vyralx": "VyralX"}


def _read_request(text: str) -> str:
    # Ignore only a narrow prohibition, not an affirmative write command.
    return re.sub(r"\b(?:do not|don't|never)\s+(?:change|modify|write|trade|publish)\s+(?:anything|any data|any orders)\b", "", text, flags=re.I)


def match_parallel_snapshot(text: str) -> list[str]:
    clean = _read_request(text)
    names = list(dict.fromkeys(m.group().lower() for m in _PEERS.finditer(clean)))
    if len(names) < 2 or any(name not in _METRICS for name in names):
        return []
    if not _READ.search(clean) or _MUTATE.search(clean) or _EXTERNAL.search(clean):
        return []
    return names if all(re.search(_METRICS[n], clean, re.I) for n in names) else []


def history_reply(text: str, messages: Any) -> tuple[str, bool] | None:
    if not (_HISTORY.search(text) and _HISTORY_CONTEXT.search(text) and _READ.search(text)) or _MUTATE.search(_read_request(text)) or _EXTERNAL.search(text):
        return None
    from friday.core.types import Role
    first = bool(re.search(r"\b(?:first|earliest)\b", text, re.I))
    if first and re.search(r"\b(?:live chat|live call|call|session|after enabling|since starting)\b", text, re.I):
        return ("I cannot verify the first word or message of this live session because its start boundary is not available in my conversation context. I won't substitute an older restored chat for the current session.", False)
    turns = [str(m.content).strip() for m in messages if getattr(m, "role", None) == Role.USER and str(getattr(m, "content", "")).strip()]
    if not turns:
        return "I don't have an earlier user message in the retained conversation context.", False
    chosen = turns[0 if first else -1]
    label = "earliest retained" if first else "most recent previous"
    if re.search(r"\bword\b", text, re.I):
        words = re.findall(r"\b[\w'-]+\b", chosen)
        if not words:
            return f"The {label} user message contains no identifiable word.", False
        return f"The {'first' if first else 'last'} word of your {label} user message is “{words[0 if first else -1]}”.", True
    clipped = chosen[:1000] + ("…" if len(chosen) > 1000 else "")
    return f"Your {label} user message in my available context was: “{clipped}”.", True


class PeerReadError(RuntimeError):
    """Safe, fixed-format status from an authenticated peer read."""


def _get_peer_json(peer: str, path: str) -> Any:
    from friday.ecosystem.fleet_client import FleetClient
    fleet = FleetClient()
    if peer == "inference":
        base, key = fleet.inference_url, fleet.inference_key
        headers = {"X-INFERENCE-API-KEY": key} if key else {}
    elif peer == "vyralx":
        base, key = fleet.vyralx_url, fleet.vyralx_key
        headers = {"X-API-Key": key} if key else {}
    else:
        raise ValueError("unsupported peer")
    if not base:
        raise ValueError("peer not configured")
    # New bounded connection: no event-loop-bound pool shared across workers.
    with httpx.Client(timeout=httpx.Timeout(15.0, connect=4.0), trust_env=False, follow_redirects=False) as client:
        response = client.get(base.rstrip("/") + path, headers=headers)
        if response.status_code != 200:
            raise PeerReadError(f"HTTP {response.status_code}")
        return response.json()


def _inference_snapshot() -> tuple[str, bool]:
    data = _get_peer_json("inference", "/v1/models")
    rows = data.get("data") if isinstance(data, dict) else None
    if not isinstance(rows, list) or any(not isinstance(r, dict) or not isinstance(r.get("id"), str) or not r["id"].strip() for r in rows):
        return "Unavailable: invalid model catalogue response.", False
    ids = {r["id"].strip() for r in rows if r["id"].strip() != "auto"}
    return (f"Confirmed model catalogue: {len(ids)} distinct model(s), excluding the auto alias. Configured catalogue, not proof that each provider can serve a request now.", True)


def _stratex_snapshot() -> tuple[str, bool]:
    from friday.tools.builtin.stratex_portfolio import StratexPortfolioTool
    # Never send the composite utterance to the execute endpoint.
    result = StratexPortfolioTool().execute(question="What is the demo portfolio balance, open positions and recorded closed trades?", kind="portfolio")
    meta = (result.metadata or {}).get("stratex") or {}
    if result.is_error:
        return "Live result unavailable. " + str(result.content)[:1800], False
    try:
        if isinstance(meta["balance"], bool):
            raise ValueError("boolean balance")
        balance = Decimal(str(meta["balance"]))
        count = meta["position_count"]
        if not balance.is_finite() or type(count) is not int or count < 0:
            raise ValueError("invalid values")
    except (KeyError, InvalidOperation, TypeError, ValueError):
        return "Unavailable: the portfolio response did not confirm balance and position count.", False
    source = "Fresh recorded snapshot" if meta.get("source") == "stratex_watch_snapshot" else "Confirmed portfolio response"
    age = meta.get("snapshot_age_seconds")
    if meta.get("source") == "stratex_watch_snapshot" and isinstance(age, (int, float)) and not isinstance(age, bool) and 0 <= age <= 60:
        source += f" ({age:.1f}s old)"
    ledger = next((line.strip() for line in str(result.content).splitlines() if "Ledger P&L" in line), "")
    summary = f"{source}: balance {balance:,.2f}; {count} open position(s), demo only."
    return (summary + ("\n" + ledger[:300] if ledger else ""), True)


def _timestamp(raw: Any) -> datetime:
    if not isinstance(raw, str):
        raise ValueError("invalid time")
    dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


def _vyralx_snapshot() -> tuple[str, bool]:
    # Summary endpoint can count several historical rows for the same video.
    rows = _get_peer_json("vyralx", "/api/analytics")
    if not isinstance(rows, list):
        return "Unavailable: invalid analytics response.", False
    latest: dict[str, tuple[datetime, int]] = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("youtube_video_id"), str) or not row["youtube_video_id"].strip() or type(row.get("view_count")) is not int or row["view_count"] < 0:
            return "Unavailable: invalid stored view snapshots.", False
        try:
            at = _timestamp(row.get("fetched_at"))
        except (ValueError, TypeError, OverflowError):
            return "Unavailable: invalid observation time in view snapshots.", False
        video, views = row["youtube_video_id"].strip(), row["view_count"]
        old = latest.get(video)
        if old and old[0] == at and old[1] != views:
            return "Unavailable: conflicting view counts at the same observation time.", False
        if old is None or at > old[0]:
            latest[video] = (at, views)
    if not latest:
        return "Unavailable: no recorded view snapshots; that is not zero channel views.", False
    earliest = min(v[0] for v in latest.values()).strftime("%Y-%m-%d %H:%M UTC")
    newest = max(v[0] for v in latest.values()).strftime("%Y-%m-%d %H:%M UTC")
    return (f"{sum(v[1] for v in latest.values()):,} recorded views across {len(latest)} tracked video(s), latest snapshot per video (observed {earliest} to {newest}). Stored snapshots only, not a verified live channel-wide total.", True)


def run_parallel_snapshot(names: list[str], *, timeout: float = 48.0) -> dict[str, tuple[str, bool]]:
    readers = {"inference": _inference_snapshot, "stratex": _stratex_snapshot, "vyralx": _vyralx_snapshot}
    pool = ThreadPoolExecutor(max_workers=len(names), thread_name_prefix="friday-snapshot")
    futures = {name: pool.submit(readers[name]) for name in names}
    try:
        done, _ = wait(futures.values(), timeout=timeout)
        results = {}
        for name, future in futures.items():
            if future not in done:
                future.cancel()
                results[name] = ("Unavailable: the read timed out; no result is confirmed.", False)
            else:
                try:
                    results[name] = future.result()
                except PeerReadError as exc:
                    results[name] = (f"Unavailable: peer read returned {exc}.", False)
                except Exception as exc:
                    results[name] = (f"Unavailable: {type(exc).__name__} from the read endpoint.", False)
        return results
    finally:
        pool.shutdown(wait=False, cancel_futures=True)


def maybe_answer_read_only_turn(agent: Any, clean_input: str, start_time: float) -> Any:
    from friday.agent.state import TaskState
    from friday.core.types import AgentResponse, Message, Role
    is_history = bool(_HISTORY.search(clean_input) and _HISTORY_CONTEXT.search(clean_input) and _READ.search(clean_input))
    history = None
    if is_history and not _MUTATE.search(_read_request(clean_input)) and not _EXTERNAL.search(clean_input):
        try:
            history = history_reply(clean_input, agent.memory.get_messages())
        except Exception:
            history = ("I cannot read the retained conversation context right now. I won't guess.", False)
    names = match_parallel_snapshot(clean_input) if history is None else []
    if history is None and not names:
        return None
    agent.state_machine.transition_to(TaskState.UNDERSTANDING, reason="Read-only request recognized")
    agent.state_machine.transition_to(TaskState.PLANNING, reason="Reading requested evidence only")
    if history is not None:
        content, success = history
        meta = {"conversation_history_lookup": True}
    else:
        agent.state_machine.transition_to(TaskState.EXECUTING, reason="Independent parallel specialist reads")
        results = run_parallel_snapshot(names)
        content = "\n".join(f"**{_LABELS[n]}:** {results[n][0]}" for n in names)
        success = all(ok for _, ok in results.values())
        meta = {"parallel_snapshot": True, "agent_results": {n: {"confirmed": results[n][1]} for n in names}, "partial_success": any(ok for _, ok in results.values()) and not success}
    agent.state_machine.transition_to(TaskState.VERIFYING, reason="Distinguishing confirmed and unavailable information")
    agent.state_machine.transition_to(TaskState.COMPLETED if success else TaskState.FAILED, reason="Read-only report served")
    try:
        agent.memory.add_message(Message(role=Role.USER, content=clean_input))
        agent.memory.add_message(Message(role=Role.ASSISTANT, content=content))
    except Exception:
        # A local cache outage must not hide a confirmed/partial response.
        meta["local_history_write_confirmed"] = False
    return AgentResponse(content=content, is_done=True, metadata={**meta, "fast_path": True, "success": success, "query_success": success, "task_state": agent.state_machine.current_state.value, "duration_seconds": time.perf_counter() - start_time})
