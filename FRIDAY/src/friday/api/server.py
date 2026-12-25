"""FRIDAY UI & FastMCP Server for Surendra's FRIDAY.

Provides:
- Bidirectional WebSocket for real-time voice, audio waveforms, and MediaPipe hand gestures
- Fast-path execution for low-latency PC and Android device control
- FastMCP Server endpoints (/sse, /messages) for Model Context Protocol interoperability
- Tool Catalog API (/api/tools) and System Observability (/api/metrics, /api/health)
"""

from __future__ import annotations

import asyncio
import base64
import ctypes
import hashlib
import hmac
import json
import ipaddress
import logging
import os
import re
import subprocess
import sys
import time
import threading
from concurrent.futures import Future
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.exceptions import RequestValidationError
from fastapi import Body, Depends, FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import httpx

from friday.core.startup_validator import validate_runtime_environment
from friday.core.cache import TTLCache, ttl_cached
from friday.core.resilience import safe_peer_call

from friday.agent.agent import FridayAgent
from friday.cli.auth import CLIAuthorizer
from friday.core.auth import DefaultSecureAuthorizer
from friday.core.config import get_settings
# connect_sqlite is imported into this module's namespace on purpose: the
# /ready regressions patch `friday.api.server.connect_sqlite` to prove a
# failing storage layer turns the probe 503.
from friday.core.database import connect_sqlite
from friday.core.logging import get_logger
from friday.core.tracemalloc_watch import maybe_start_tracemalloc_watch, stop_tracemalloc_watch
from friday.devices.android_controller import AndroidDeviceController
from friday.devices.app_launcher import launch_desktop_app
from friday.ecosystem.fleet_client import fleet_client, CANONICAL_INTERNAL_MESH_URLS
from friday.memory.event_consumer import MemoraEventConsumer
from friday.memory.memora_client import memora_client
from friday.api.browser_vision import create_browser_vision_router
from friday.api.companion_ws import companion_multiplexer
from friday.api.activity_stream import register as register_activity_client, unregister as unregister_activity_client
from friday.remote.laptop_bridge import (
    ALLOWED_LAPTOP_COMMANDS,
    LaptopBridgeTimeout,
    LaptopDisconnected,
    LaptopNotConnected,
    laptop_bridge,
    normalise_laptop_id,
    shell_execution_enabled,
)
from friday.remote.phone_bridge import (
    ALLOWED_PHONE_COMMANDS,
    PhoneBridgeTimeout,
    PhoneDisconnected,
    PhoneNotConnected,
    PhoneUnsupportedCommand,
    normalise_device_id,
    phone_bridge,
    phone_bridge_enabled,
)
from friday.autonomous import autonomous_controller, autonomous_daemon, enhanced_controller
from friday.autonomous.repair_loop import repair_loop
from friday.cognition.reflex import get_reflex_brain, parse_incident_scope
from friday.cognition.mesh import get_mesh
from friday.cognition.mind import get_mind_registry
from friday.autonomous.self_repair import (
    GitRepairApplier,
    RepairProposal,
    SelfRepairGate,
)
from friday_deep.observability.metrics import DEFAULT as default_metrics
from friday_deep.health import Health, build as build_health_report

# Production observability fix (ZAI Agent 2, 2026-11-12): uvicorn starts
# this module directly, and setup_logging() was only ever called on the CLI
# path — so the "friday" logger had NO handlers in production and every
# app-level log line (agent-watch passes, loop crashes, startup banner) was
# silently dropped. Bootstrapping here (before any get_logger child is used)
# restores the console + sanitized file logging the whole fleet assumes.
try:
    from friday.core.logging import setup_logging as _setup_server_logging

    _setup_server_logging()
except Exception as _log_boot_exc:  # never block the server on logging setup
    import logging as _stdlib_logging

    _stdlib_logging.getLogger("friday.api.server").warning(
        "setup_logging bootstrap failed (%s); falling back to stdlib defaults", _log_boot_exc
    )

logger = get_logger("api.server")

logger.info(
    "FRIDAY API server module loaded (pid=%s, env=%s)",
    os.getpid(),
    os.getenv("FRIDAY_ENV", "unspecified"),
)

try:
    FLEET_SUPERVISION_INTERVAL_SECONDS = max(
        30, int(os.getenv("FRIDAY_FLEET_SUPERVISION_INTERVAL_SECONDS", "300"))
    )
except ValueError:
    FLEET_SUPERVISION_INTERVAL_SECONDS = 300

fleet_supervision_state: dict[str, Any] = {
    "running": False,
    "interval_seconds": FLEET_SUPERVISION_INTERVAL_SECONDS,
    "last_started_at": None,
    "last_completed_at": None,
    "last_error": None,
    "agents": [],
}

# Checklist E7 (batch 8, ZAI Agent 2): voice session diagnostics state.
# Updated by the VoiceCall component via /api/voice/diagnostics/report (POST);
# read by the SYSTEM tab via /api/voice/diagnostics (GET). Counters start at
# zero and stay there until the first session — never invented.
from friday.core.owner_time import OWNER_TZ as _OWNER_TZ  # noqa: E402
OWNER_TZ = _OWNER_TZ  # module-level alias for endpoints below
_voice_diagnostics_state: dict[str, Any] = {
    "session_id": "",
    "started_at": "",
    "ended_at": "",
    "duration_sec": 0,
    "rtt_ms": None,
    "packet_loss_pct": None,
    "reconnect_count": 0,
    "quality": "no-session-yet",
}

MEMORA_EVENT_CONSUMER_ID = "friday-cloud"
try:
    MEMORA_EVENT_POLL_INTERVAL_SECONDS = max(30, int(os.getenv("FRIDAY_MEMORA_POLL_INTERVAL_SECONDS", "60")))
except ValueError:
    MEMORA_EVENT_POLL_INTERVAL_SECONDS = 60
memora_event_state: dict[str, Any] = {
    "consumer_id": MEMORA_EVENT_CONSUMER_ID,
    "running": False,
    "last_completed_at": None,
    "last_result": None,
}

# TASK-PRO-001: proactive Stratex watch — FRIDAY speaks first about trade
# opens/closes, kill-criterion trips, breaker trips and measurement
# alerts, and stores a self-composed morning self-check. The watcher is
# inert unless FRIDAY_PROACTIVE_STRATEX_WATCH is enabled (kill switch;
# code default OFF — production enables it only after the task's live
# proof, see docs/collaboration board entry TASK-PRO-001).
try:
    STRATEX_WATCH_INTERVAL_SECONDS = max(
        30, int(os.getenv("FRIDAY_PROACTIVE_WATCH_INTERVAL_SECONDS", "120"))
    )
except ValueError:
    STRATEX_WATCH_INTERVAL_SECONDS = 120
proactive_watch_state: dict[str, Any] = {
    "running": False,
    "interval_seconds": STRATEX_WATCH_INTERVAL_SECONDS,
    "last_completed_at": None,
    "last_report": None,
}

# TASK-PRO-002: IntelX standing-watch outbox drainer — the PRO-001
# family's last mile for TASK-INT-007. IntelX appends watch alert
# envelopes to its outbox (IntelX/docs/STANDING_WATCHES.md §4); this
# loop drains them through the same NotificationManager. The drainer
# is inert unless FRIDAY_PROACTIVE_INTELX_WATCH is enabled (kill
# switch; code default OFF — production enables it only as a separate
# step after this lands, see board entry TASK-PRO-002). It does NOT
# enable IntelX's watches: ENABLE_STANDING_WATCHES stays untouched.
try:
    INTELX_WATCH_INTERVAL_SECONDS = max(
        30, int(os.getenv("FRIDAY_PROACTIVE_INTELX_WATCH_INTERVAL_SECONDS", "120"))
    )
except ValueError:
    INTELX_WATCH_INTERVAL_SECONDS = 120
intelx_watch_state: dict[str, Any] = {
    "running": False,
    "interval_seconds": INTELX_WATCH_INTERVAL_SECONDS,
    "last_completed_at": None,
    "last_report": None,
}

# TASK-INT-016: the instant fast lane runs the SAME drainer (same kill
# switch, same persisted delivered keys) on a short cadence against
# IntelX's instant_outbox.jsonl, so a big break (TASK-INT-015
# instant-class) is delivered in seconds instead of waiting for the
# main lane's cycle. Inert while FRIDAY_PROACTIVE_INTELX_WATCH is off.
try:
    INTELX_INSTANT_WATCH_INTERVAL_SECONDS = max(
        5, int(os.getenv("FRIDAY_PROACTIVE_INTELX_INSTANT_WATCH_INTERVAL_SECONDS", "90"))
    )
except ValueError:
    INTELX_INSTANT_WATCH_INTERVAL_SECONDS = 90
intelx_instant_watch_state: dict[str, Any] = {
    "running": False,
    "interval_seconds": INTELX_INSTANT_WATCH_INTERVAL_SECONDS,
    "last_completed_at": None,
    "last_report": None,
}


async def _fleet_supervision_loop() -> None:
    """Continuously refresh peer reachability while the cloud FRIDAY process is alive."""
    fleet_supervision_state["running"] = True
    try:
        while True:
            fleet_supervision_state["last_started_at"] = datetime.now(timezone.utc).isoformat()
            try:
                statuses = await fleet_client.get_all_statuses(force_refresh=True)
                fleet_supervision_state["agents"] = [status.__dict__ for status in statuses]
                fleet_supervision_state["last_completed_at"] = datetime.now(timezone.utc).isoformat()
                fleet_supervision_state["last_error"] = None
            except Exception as exc:
                # Keep the last known snapshot, but make the failed poll visible.
                fleet_supervision_state["last_error"] = type(exc).__name__
                logger.exception("FRIDAY fleet supervision cycle failed")
            await asyncio.sleep(FLEET_SUPERVISION_INTERVAL_SECONDS)
    finally:
        fleet_supervision_state["running"] = False


async def _memora_event_loop() -> None:
    """Archive untrusted Memora notices durably before advancing FRIDAY's cloud cursor."""
    consumer = MemoraEventConsumer(
        memora_client,
        consumer_id=MEMORA_EVENT_CONSUMER_ID,
        persist_notice=memora_client.persist_event_notice,
    )
    memora_event_state["running"] = True
    try:
        while True:
            try:
                result = await asyncio.to_thread(consumer.consume_once)
                memora_event_state["last_result"] = result
                memora_event_state["last_completed_at"] = datetime.now(timezone.utc).isoformat()
                if result.get("status") != "ok":
                    logger.warning("Memora event consumption did not complete: %s", result)
                while result.get("status") == "ok" and result.get("has_more"):
                    result = await asyncio.to_thread(consumer.consume_once)
                    memora_event_state["last_result"] = result
                    memora_event_state["last_completed_at"] = datetime.now(timezone.utc).isoformat()
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                memora_event_state["last_result"] = {"status": "error", "error": type(exc).__name__}
                memora_event_state["last_completed_at"] = datetime.now(timezone.utc).isoformat()
                logger.exception("FRIDAY Memora event consumer cycle failed")
            await asyncio.sleep(MEMORA_EVENT_POLL_INTERVAL_SECONDS)
    finally:
        memora_event_state["running"] = False


async def _reflex_loop() -> None:
    """Run the cognition reflex for as long as the service lives.

    A failure inside the loop is logged and the loop stops rather than spins: a
    brain that keeps crashing should be visible in the log, not silent.
    """
    brain = get_reflex_brain()
    if not brain.enabled:
        logger.info("Reflex brain is disabled by FRIDAY_REFLEX_ENABLED")
        return
    try:
        await brain.run_forever()
    except asyncio.CancelledError:
        raise
    except Exception:
        logger.exception("Reflex brain loop stopped with an error")


async def _configure_memory_mirror() -> None:
    """Point shared memory at the Memora peer, but only when asked.

    Mirroring is best-effort and off by default: an unreachable memory peer must
    never add its timeout to the path of a task that is doing real work.
    """
    if os.getenv("FRIDAY_MEMORY_MIRROR", "").strip().lower() not in {"1", "true", "yes", "on"}:
        return
    try:
        from friday.cognition.memory_bridge import mesh_mirror, set_shared_memory, SharedMemory

        set_shared_memory(SharedMemory(mirror=mesh_mirror(get_mesh())))
        logger.info("Shared memory will mirror episodes to Memora (FRIDAY_MEMORY_MIRROR is on)")
    except Exception:
        logger.exception("Shared memory mirroring could not be configured")


async def _nightly_consolidation_loop() -> None:
    """Checklist B7: consolidate the day's memories while the owner sleeps.

    A light gate-check every 15 minutes; the run itself is gated to
    02:00–05:00 IST and at most once per night inside
    maybe_run_nightly_consolidation. Failures are logged and never fatal —
    memory consolidation must never take the assistant down.
    """
    while True:
        try:
            await asyncio.sleep(900)  # 15 minutes between gate checks
            from friday.memory.memora_client import memora_client as _consol_client
            from friday.proactive.nightly_consolidation import maybe_run_nightly_consolidation

            report = maybe_run_nightly_consolidation(_consol_client)
            if report is not None:
                if str(report.get("status")) == "error":
                    logger.warning(f"Nightly consolidation failed honestly: {report}")
                else:
                    logger.info(
                        "Nightly consolidation done: examined=%s merged=%s skipped=%s summary_stored=%s",
                        report.get("records_examined"),
                        report.get("duplicates_merged"),
                        report.get("merges_skipped"),
                        report.get("summary_stored"),
                    )
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Nightly consolidation loop error (continuing)")


async def _proactive_followup_loop() -> None:
    """Checklist A12: unfinished tasks get a status ping without being asked.

    A sweep every 30 minutes over the shared task ledger; stale in-flight
    tasks (default: no transition for 45+ minutes) get ONE honest ping each
    through the proactive NotificationManager (the same channel the morning
    brief and the voice line read from), rate-limited per task. Failures are
    logged and never fatal.
    """
    while True:
        try:
            await asyncio.sleep(1800)  # 30 minutes between sweeps
            from friday.proactive.followup import followup_sweep

            report = followup_sweep(agent.notifications, post=True)
            if report.get("pings_posted") or report.get("post_failures"):
                logger.info(
                    "Proactive follow-up sweep: stale=%s posted=%s limited=%s failed=%s",
                    report.get("stale_found"),
                    report.get("pings_posted"),
                    report.get("rate_limited"),
                    report.get("post_failures"),
                )
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Proactive follow-up loop error (continuing)")


async def _daily_report_loop() -> None:
    """Checklists G7/G8: deliver the evening self-report + Sunday weekly summary.

    Light gate-check every 10 minutes; the send windows (21:00+ IST daily,
    20:00+ IST Sunday) and once-per-day latches live inside
    maybe_deliver_reports. Every failure is honest and non-fatal — a report
    problem must never take the assistant down.
    """
    while True:
        try:
            await asyncio.sleep(600)  # 10 minutes between gate checks
            from friday.proactive.daily_self_report import maybe_deliver_reports

            outcome = maybe_deliver_reports()
            if outcome.get("daily") or outcome.get("weekly"):
                logger.info("Self-report delivery outcome: %s", outcome)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Daily self-report loop error (continuing)")


async def _daily_update_delivery_loop() -> None:
    """Stage 6: send the daily update once per IST day through the in-app queue."""
    import socket
    from friday.proactive.daily_update_delivery import (
        get_poll_seconds,
        maybe_deliver_daily_update,
        recover_interrupted_deliveries,
    )

    worker_id = f"friday-daily-update:{socket.gethostname()}:{os.getpid()}"
    try:
        recovery = await asyncio.to_thread(recover_interrupted_deliveries, worker_id)
        logger.info("Daily update delivery startup recovery: %s", recovery)
    except Exception:
        logger.exception("Daily update delivery startup recovery failed (continuing)")
    while True:
        try:
            await asyncio.sleep(get_poll_seconds())
            outcome = await maybe_deliver_daily_update(
                agent.notifications, trigger="scheduled", worker_id=worker_id
            )
            reason = str(outcome.get("reason") or "")
            if outcome.get("status") == "delivered":
                logger.info("Daily update delivered for %s", outcome.get("day_ist"))
            elif reason.startswith(("send_failed", "build_failed", "state_unreadable")):
                logger.warning("Daily update not sent: %s", reason)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Daily update delivery loop error (continuing)")


async def _stratex_watch_loop() -> None:
    """TASK-PRO-001: proactive Stratex watch cycle.

    Every interval, diff Stratex's measurement state and post proactive
    notifications (trade opens/closes, kill trips, breaker trips,
    measurement alerts) plus the once-a-day morning self-check. The
    watcher itself enforces the kill switch, dedupe, quiet hours and
    the silent first-cycle baseline; a cycle failure is logged and
    never takes the service down.
    """
    proactive_watch_state["running"] = True
    try:
        while True:
            await asyncio.sleep(STRATEX_WATCH_INTERVAL_SECONDS)
            try:
                from friday.proactive.stratex_watch import run_watch_cycle

                report = await asyncio.to_thread(run_watch_cycle, agent.notifications)
                proactive_watch_state["last_completed_at"] = datetime.now(timezone.utc).isoformat()
                proactive_watch_state["last_report"] = report
                if report.get("posted") or report.get("held") or report.get("summary"):
                    logger.info("Proactive Stratex watch: %s", report)
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Proactive Stratex watch cycle error (continuing)")
    finally:
        proactive_watch_state["running"] = False


async def _intelx_watch_loop() -> None:
    """TASK-PRO-002: IntelX standing-watch outbox drain cycle.

    Every interval, drain new envelopes from IntelX's watch outbox and
    post them as proactive notifications. The drainer itself enforces
    the kill switch, dedupe (persisted delivered keys), quiet hours
    (envelope quiet_hours_exempt flag; 23:00-07:00 IST hold + digest
    flush) and the silent first-cycle baseline; a cycle failure is
    logged and never takes the service down.
    """
    intelx_watch_state["running"] = True
    try:
        while True:
            await asyncio.sleep(INTELX_WATCH_INTERVAL_SECONDS)
            try:
                from friday.proactive.intelx_watch import run_drain_cycle

                report = await asyncio.to_thread(run_drain_cycle, agent.notifications)
                intelx_watch_state["last_completed_at"] = datetime.now(timezone.utc).isoformat()
                intelx_watch_state["last_report"] = report
                if report.get("posted") or report.get("held"):
                    logger.info("IntelX watch drain: %s", report)
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("IntelX watch drain cycle error (continuing)")
    finally:
        intelx_watch_state["running"] = False


async def _intelx_instant_watch_loop() -> None:
    """TASK-INT-016: fast-lane drain of IntelX's instant outbox.

    Same drainer, same kill switch and dedupe state as
    ``_intelx_watch_loop`` — only the file (instant_outbox.jsonl) and
    the cadence differ. A cycle failure is logged and never takes the
    service down.
    """
    intelx_instant_watch_state["running"] = True
    try:
        while True:
            await asyncio.sleep(INTELX_INSTANT_WATCH_INTERVAL_SECONDS)
            try:
                from friday.proactive.intelx_watch import run_instant_drain_cycle

                report = await asyncio.to_thread(run_instant_drain_cycle, agent.notifications)
                intelx_instant_watch_state["last_completed_at"] = datetime.now(timezone.utc).isoformat()
                intelx_instant_watch_state["last_report"] = report
                if report.get("posted") or report.get("held"):
                    logger.info("IntelX instant watch drain: %s", report)
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("IntelX instant watch drain cycle error (continuing)")
    finally:
        intelx_instant_watch_state["running"] = False


#: The server's main event loop, captured at startup so worker threads (the
#: Telegram gateway, the mission executor) can schedule coroutines onto the
#: SAME loop instead of racing a second one (G5/G6).
_MAIN_EVENT_LOOP: asyncio.AbstractEventLoop | None = None


def _run_brain_sync(command: str) -> dict[str, Any]:
    """Run one command through execute_command from ANY thread (G5/G6).

    Schedules onto the server's main loop (captured in lifespan) and waits
    for the real result; a timeout raises honestly into the caller.
    """
    loop = _MAIN_EVENT_LOOP
    if loop is None or loop.is_closed():
        raise RuntimeError("main event loop unavailable")
    future = asyncio.run_coroutine_threadsafe(
        execute_command(CommandRequest(command=command)), loop
    )
    return future.result(timeout=300)


async def _mission_execution_loop() -> None:
    """Checklists G6/G12: execute queued missions while the owner sleeps.

    Gate-check every 10 minutes; the run window (03:00–05:00 IST) and the
    once-per-night latch live in the queue module. Missions execute through
    the real chat brain (scheduled onto this loop by _run_brain_sync);
    results feed the morning report.
    """
    while True:
        try:
            await asyncio.sleep(600)
            from friday.core.owner_time import OWNER_TZ
            from friday.proactive.mission_queue import (
                RUN_WINDOW_END,
                RUN_WINDOW_START,
                mission_queue,
            )

            now = datetime.now(timezone.utc).astimezone(OWNER_TZ)
            if not (RUN_WINDOW_START <= now.hour < RUN_WINDOW_END):
                continue
            pending = mission_queue.pending()
            if not pending:
                continue
            logger.info("Executing %d overnight mission(s)", len(pending))

            async def _night_brain(command: str) -> dict[str, Any]:
                return await execute_command(CommandRequest(command=command))

            report = await mission_queue.execute_pending_async(_night_brain)
            logger.info(
                "Overnight missions executed: %s completed / %s failed / %s skipped",
                report.get("completed"), report.get("failed"), report.get("skipped"),
            )
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Mission execution loop error (continuing)")


async def _agent_watch_loop() -> None:
    """Checklists F8/F9/F14/F15/F20 (batch 6, ZAI Agent 2): scheduled agent-depth passes.

    One loop owns all three passes (site sweep 08:00 IST, watchlist briefing
    17:30 IST, Sentinel digest Monday 09:30 IST); windows and once-per-period
    latches live in agent_watch.agent_watch_tick. Every failure is honest and
    non-fatal — a watch pass must never take the assistant down.
    """
    while True:
        try:
            await asyncio.sleep(600)  # 10 minutes between gate checks
            from friday.proactive.agent_watch import agent_watch_tick

            outcome = await agent_watch_tick()
            if any(v is not None for v in outcome.values()):
                logger.info("Agent-watch passes: %s", {k: v for k, v in outcome.items() if v})
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Agent-watch loop error (continuing)")


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Pre-flight environment validation
    is_prod = os.getenv("FRIDAY_ENV", "").lower() == "production"
    validate_runtime_environment(fail_fast=is_prod)
    # Stage 6: use the existing Oracle notifications table; if it is down,
    # NotificationManager keeps messages in memory and reports the fallback.
    try:
        notification_persistence = await asyncio.to_thread(
            agent.notifications.enable_persistence_safely
        )
        logger.info("In-app notification persistence: %s", notification_persistence)
    except Exception:
        logger.exception("In-app notification persistence setup failed; staying in memory")
    # TASK-FRD-064: env-gated tracemalloc observation watch (WATCH230 §C.2).
    # Inert unless FRIDAY_TRACEMALLOC=1; approved for one observation restart.
    maybe_start_tracemalloc_watch()
    supervision_task = asyncio.create_task(_fleet_supervision_loop(), name="friday-fleet-supervision")
    memora_task = asyncio.create_task(_memora_event_loop(), name="friday-memora-event-consumer")
    # The unattended repair pass. Until this task existed the trigger had no
    # caller in the running service at all, so nothing here could fire it. It
    # stays inert unless an owner sets FRIDAY_SELF_REPAIR_TRIGGER_ENABLED, and
    # it sleeps before its first pass so a restart is not a repair storm.
    repair_task = asyncio.create_task(repair_loop.run_forever(), name="friday-autonomous-repair")
    # The cognition reflex: detect a fault anywhere in FRIDAY's own code, runtime
    # or fleet, prove a repair in a sandbox, and apply it under a standing mandate.
    # `run_forever` sleeps before its first pass, so a restart is not a repair
    # storm. Set FRIDAY_REFLEX_ENABLED=false to keep it out of this process.
    reflex_task = asyncio.create_task(_reflex_loop(), name="friday-reflex-brain")
    memory_mirror_task = asyncio.create_task(_configure_memory_mirror(), name="friday-memory-mirror")
    # Checklist B7: nightly memory consolidation (02:00–05:00 IST, once per
    # night). The loop is a light gate-check every 15 minutes; the heavy work
    # is inside maybe_run_nightly_consolidation and fails honestly per
    # component — a consolidation failure never takes the service down.
    consolidation_task = asyncio.create_task(
        _nightly_consolidation_loop(), name="friday-nightly-consolidation"
    )
    # Checklist A12: proactive follow-up pings on unfinished tasks (sweep
    # every 30 min, one honest ping per stale task, rate-limited).
    followup_task = asyncio.create_task(
        _proactive_followup_loop(), name="friday-proactive-followup"
    )
    # Checklist G5: owner-gated two-way Telegram gateway (phone line). The
    # brain is the same execute_command the dashboard chat uses; a brain
    # failure on a phone message is reported honestly on Telegram.
    global _MAIN_EVENT_LOOP
    _MAIN_EVENT_LOOP = asyncio.get_running_loop()
    from friday.proactive.telegram_gateway import telegram_gateway

    telegram_gateway.set_brain(_run_brain_sync)
    telegram_task = asyncio.create_task(
        asyncio.to_thread(telegram_gateway.start), name="friday-telegram-gateway"
    )
    # TASK-IG2-FRD-02: WhatsApp channel gateway (OpenClaw channel-gateway
    # pattern — the same brain and the same owner-only gate as Telegram).
    # The Cloud API is push-only, so there is no polling task: inbound
    # arrives via POST /whatsapp-webhook below. Inert and silent until the
    # owner completes the one-time Meta app setup and the WHATSAPP_* lines
    # land in the root .env (see proactive/whatsapp_gateway.py).
    from friday.proactive.whatsapp_gateway import whatsapp_gateway

    whatsapp_gateway.set_brain(_run_brain_sync)
    whatsapp_gateway.start()
    # Checklists G7/G8: daily self-report (21:00 IST) + Sunday weekly summary,
    # delivered through the same owner Telegram channel.
    report_task = asyncio.create_task(_daily_report_loop(), name="friday-daily-self-report")
    daily_update_task = asyncio.create_task(
        _daily_update_delivery_loop(), name="friday-daily-update-delivery"
    )
    # Checklists G6/G12: overnight mission execution (03:00–05:00 IST window).
    mission_task = asyncio.create_task(_mission_execution_loop(), name="friday-mission-executor")
    # Checklists F8/F9/F14/F15/F20 (batch 6, ZAI Agent 2): scheduled
    # agent-depth passes — watchlist briefings, site health, Sentinel digest.
    agent_watch_task = asyncio.create_task(_agent_watch_loop(), name="friday-agent-watch")
    # TASK-REL-029: warm the conversation-history cache from the durable
    # store at boot (first-touch lazy hydration covers every other path;
    # this just means the transcript is whole before the first request).
    history_task = asyncio.create_task(_ensure_history_hydrated(), name="friday-history-hydration")
    # TASK-PRO-001: proactive Stratex watch (inert unless the
    # FRIDAY_PROACTIVE_STRATEX_WATCH kill switch is enabled).
    stratex_watch_task = asyncio.create_task(_stratex_watch_loop(), name="friday-stratex-watch")
    # TASK-PRO-002: IntelX watch outbox drainer (inert unless the
    # FRIDAY_PROACTIVE_INTELX_WATCH kill switch is enabled).
    intelx_watch_task = asyncio.create_task(_intelx_watch_loop(), name="friday-intelx-watch")
    # TASK-INT-016: instant fast lane on the same drainer + kill switch.
    intelx_instant_watch_task = asyncio.create_task(_intelx_instant_watch_loop(), name="friday-intelx-instant-watch")
    # TASK-FRD-023: arm the autonomous goal-execution daemon at boot when
    # the owner has enabled autonomous mode. Until this block existed, the
    # daemon's only callers were the manual toggle endpoint (runtime-only,
    # lost at every restart) and goal submission, so
    # FRIDAY_AUTONOMOUS_MODE=true in the environment armed nothing and the
    # daemon had not run since 2026-11-10. The toggle endpoint keeps its
    # semantics; this only makes the standing owner flag effective at boot.
    if get_settings().autonomous_mode:
        await autonomous_daemon.start()
    try:
        yield
    finally:
        logger.info("Graceful shutdown initiated: stopping background tasks and listener loops...")
        background_tasks = [repair_task, supervision_task, memora_task, reflex_task, memory_mirror_task, consolidation_task, followup_task, telegram_task, report_task, daily_update_task, mission_task, agent_watch_task, history_task, stratex_watch_task, intelx_watch_task, intelx_instant_watch_task]
        for task in (repair_task, supervision_task, memora_task, reflex_task, memory_mirror_task, consolidation_task, followup_task, telegram_task, report_task, daily_update_task, mission_task, agent_watch_task, history_task, stratex_watch_task, intelx_watch_task, intelx_instant_watch_task):
            task.cancel()
        try:
            await asyncio.wait_for(
                asyncio.gather(*background_tasks, return_exceptions=True),
                timeout=5.0,
            )
        except asyncio.TimeoutError:
            logger.warning("Background tasks cancellation timed out after 5.0 seconds")
        except Exception as e:
            logger.debug(f"Exception during background task cancellation: {e}")
        # The coalesced proposal/review pass may have been queued manually;
        # cancelling the scheduled driver alone would leave its task running.
        try:
            await asyncio.wait_for(repair_loop.cancel_active_pass(), timeout=5.0)
        except asyncio.TimeoutError:
            logger.warning("Repair review pass cancellation timed out")
        telegram_gateway.stop()
        whatsapp_gateway.stop()

        # TASK-FRD-023: stop the goal-execution daemon cleanly (stop()
        # persists its queue). It is a no-op when the daemon is not
        # running, so this also covers a daemon armed at runtime through
        # the toggle endpoint while the boot flag is off.
        await autonomous_daemon.stop()

        try:
            await asyncio.wait_for(fleet_client.aclose(), timeout=3.0)
        except Exception:
            logger.exception("Failed to close the shared fleet HTTP client during shutdown")
        # TASK-FRD-064: final tracemalloc snapshot (no-op unless the watch ran).
        stop_tracemalloc_watch()
        logger.info("Graceful shutdown completed.")

app = FastAPI(
    title="FRIDAY Holographic Core & FastMCP Server",
    description="Multi-modal AI assistant server supporting WebGL Hologram, MediaPipe gestures, Android ADB control, and FastMCP.",
    version="2.0.0",
    lifespan=lifespan,
)

# Request correlation ID tracking middleware
class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Any) -> Any:
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

app.add_middleware(RequestContextMiddleware)

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(_: Request, exc: StarletteHTTPException) -> JSONResponse:
    from friday.security.scrubber import redact_secrets
    clean_msg = redact_secrets(str(exc.detail))
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": f"HTTP_{exc.status_code}",
            "message": clean_msg,
            "detail": clean_msg,
            "success": False,
        },
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    from friday.security.scrubber import redact_secrets
    clean_msg = redact_secrets(str(exc))
    return JSONResponse(
        status_code=422,
        content={
            "error": "VALIDATION_ERROR",
            "message": clean_msg,
            "detail": clean_msg,
            "success": False,
        },
    )

@app.exception_handler(Exception)
async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    from friday.security.scrubber import redact_secrets
    clean_msg = redact_secrets(str(exc))
    logger.exception("Unhandled server exception: %s", clean_msg)
    return JSONResponse(
        status_code=500,
        content={
            "error": "INTERNAL_SERVER_ERROR",
            "message": clean_msg or "An internal error occurred",
            "detail": clean_msg or "An internal error occurred",
            "success": False,
        },
    )

# Allow the command centre to connect without ever reflecting an untrusted origin.
# `allow_origins=["*"]` cannot be combined with credentials and Starlette resolves
# the pair by echoing whatever origin asked. The list below is explicit; the
# authoritative gate for state-changing calls is `_origin_allowed` in
# `_require_control_access`, which also covers WebSocket upgrades that CORS
# middleware does not police.
def _configured_origins() -> list[str]:
    raw = getattr(get_settings(), "allowed_origins", "") or ""
    configured = {item.strip().rstrip("/") for item in raw.split(",") if item.strip()}
    guaranteed = {
        "https://friday-universe.duckdns.org",
        "http://localhost:10000",
        "http://127.0.0.1:10000",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    }
    return sorted(configured | guaranteed)


def _live_settings() -> Any:
    """Read settings at call time.

    The module-level `settings` object is bound once at import, so a reload (or a
    `FRIDAY_*` override applied after import) would not be seen by the
    authorisation path. Authorisation must always reflect the configuration that
    is in force now, not the one that was in force when the process started.
    """
    return get_settings()


app.add_middleware(
    CORSMiddleware,
    allow_origins=_configured_origins(),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for the FRIDAY dashboard (orb, voice, fleet, flow).
# __file__-relative (not cwd-relative) so importing the server module from any
# working directory — including pytest from the repo root — cannot break the app.
_API_STATIC_DIR = Path(__file__).resolve().parent
_LEGACY_ASSETS = frozenset(["agent_fleet.css","agent_fleet.js","api_client.js","app.js","conversation_history.js","dashboard.html","dashboard_new.html","friday_character.js","index.html","memory_panel.js","rsvp.html","task_card.js","voice_module.js","voice_system.js","workflow_canvas.js"])


class _LegacyAssetFiles(StaticFiles):
    async def get_response(self, path, scope):
        # Only the intentionally shipped frontend files; mounting the Python
        # module directory itself must never make source or hidden files public.
        if path not in _LEGACY_ASSETS:
            raise HTTPException(status_code=404, detail="Not Found")
        return await super().get_response(path, scope)


app.mount("/static", _LegacyAssetFiles(directory=str(_API_STATIC_DIR)), name="static")

@app.middleware("http")
async def _dashboard_cache_headers(request: Request, call_next):
    """Make a redeploy impossible to miss.

    The dashboard is a static export whose chunk names are content-stable but not
    content-addressed. Without an explicit policy the browser is free to reuse a
    previously cached ``index.html``, which keeps pointing at the old chunk list
    -- the user then "does not see" changes that are live on the server. HTML is
    therefore always revalidated, while the immutable chunks keep a long cache.
    """
    started_at = time.perf_counter()
    response = await call_next(request)
    path = request.url.path
    # Record measured API traffic for the FRIDAY metrics view. Exclude the
    # collector routes themselves so polling cannot make an idle service look active.
    if path.startswith("/api/") and not path.startswith("/api/v1/metrics/"):
        universe_metrics_engine.record_request(
            "FRIDAY",
            latency_ms=(time.perf_counter() - started_at) * 1000.0,
            error=response.status_code >= 500,
        )
    if (path in {"/api/v1/conversation/history", "/api/v1/conversation/export", "/api/v1/conversation/entry", "/api/agents/live",
                "/api/autonomous/emergency-halt", "/api/autonomous/history",
                "/api/tasks/timeline", "/api/memory/browser", "/api/owner/preferences",
                "/api/rsvp/start", "/api/rsvp/control", "/api/private/activity-session"} or path.startswith(("/api/rsvp/status/", "/api/rsvp/session/"))
            or (path in {"/api/chat", "/api/command"} and request.method == "POST")):
        # The global HTTP exception renderer intentionally reconstructs error
        # responses. Apply private cache policy to every outcome here, including
        # authentication failures and validation errors.
        for name, value in _PRIVATE_HISTORY_HEADERS.items():
            response.headers[name] = value
    elif "/_next/static/" in path:
        response.headers.setdefault("Cache-Control", "public, max-age=31536000, immutable")
    elif path.endswith(".txt"):
        # Next.js RSC payload files (index.txt, __next.*.txt) pair with the
        # HTML shell: left headerless they are heuristically cacheable, so a
        # browser could pair a fresh shell with a stale payload after a
        # deploy and keep rendering the old UI on client-side navigation.
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
    elif response.headers.get("content-type", "").startswith("text/html"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
    return response


settings = get_settings()
memora_client.base_url = str(getattr(settings, "memora_url", memora_client.base_url)).rstrip("/")
memora_api_key = getattr(settings, "memora_api_key", None) or getattr(settings, "api_key", None)
if memora_api_key:
    memora_client.api_key = memora_api_key
    memora_client.remote_enabled = True


_IDEMPOTENT_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


def _origin_allowed(origin: str, request: Request) -> bool:
    """Decide whether a browser origin may drive this API.

    An empty `Origin` means the caller is not a browser (curl, the MCP client, a
    server-to-server peer) and is judged by the credential rules instead. Every
    other value must match either this service's own origin or the configured
    allow-list. `null` is refused outright: it is what a sandboxed iframe, a
    `data:` URL or a `file://` page sends, and none of those are the owner.
    """
    if not origin:
        return True
    if origin == "null":
        return False
    allowed = set(_configured_origins())
    host = request.headers.get("host", "")
    if host:
        allowed.add(f"{request.url.scheme}://{host}".rstrip("/"))
    return origin.rstrip("/") in allowed


_CONTROL_TOKEN_TTL_SECONDS = 20 * 60
_CONTROL_TOKEN_PREFIX = "fcs1"


def _control_secret() -> str:
    """The control API key in force now, or ``""`` when none is configured.

    The environment variable is consulted before the cached Settings object for
    the same reason :func:`_require_control_access` does it: authorisation must
    reflect the configuration in force now.
    """
    live = _live_settings()
    return (
        os.getenv("FRIDAY_API_KEY")
        or getattr(live, "api_key", None)
        or os.getenv("FRIDAY_UNIVERSE_API_KEY")
        or ""
    ).strip()


def _control_secret_is_usable(secret: str) -> bool:
    return bool(secret) and secret.lower() not in {
        "friday_universe_api",
        "changeme",
        "change-me",
        "your_api_key",
    }


_PRIVATE_HISTORY_HEADERS = {
    "Cache-Control": "no-store, private, max-age=0",
    "Pragma": "no-cache",
    "Vary": "X-FRIDAY-API-Key, Authorization, Origin",
    "X-Content-Type-Options": "nosniff",
}


async def _require_private_history_access(request: Request, response: Response) -> None:
    """Require the explicit owner key for private owner surfaces.

    Legacy control tokens may have been minted keylessly on loopback. They
    cannot establish owner authentication for these endpoints, including
    behind a reverse proxy. Existing chat/control behavior is unchanged.
    """
    if not _origin_allowed(request.headers.get("origin", "").strip(), request):
        raise HTTPException(status_code=403, detail="Origin not permitted.",
                            headers=_PRIVATE_HISTORY_HEADERS)
    expected = _control_secret()
    if not _control_secret_is_usable(expected):
        raise HTTPException(status_code=503, detail="Private owner data is unavailable.",
                            headers=_PRIVATE_HISTORY_HEADERS)
    supplied = request.headers.get("x-friday-api-key", "").strip()
    authorization = request.headers.get("authorization", "")
    if not supplied and authorization.lower().startswith("bearer "):
        supplied = authorization[7:].strip()
    if not supplied or not hmac.compare_digest(supplied.encode("utf-8"), expected.encode("utf-8")):
        raise HTTPException(status_code=401, detail="Owner key required for private data.",
                            headers=_PRIVATE_HISTORY_HEADERS)
    for name, value in _PRIVATE_HISTORY_HEADERS.items():
        response.headers[name] = value


def _mint_control_token(secret: str) -> tuple[str, int]:
    """Mint a short-lived, origin-scoped control token.

    The owner's browser cannot read the server-side API key, and asking them to
    paste it into the dashboard is both hostile and error-prone. Instead the
    dashboard asks this same API for a token over the already-authenticated
    same-origin channel; the token is an HMAC over an expiry, so it can only have
    been produced by a process holding the key, and it stops working when the
    key rotates or the TTL elapses.
    """
    expires = int(time.time()) + _CONTROL_TOKEN_TTL_SECONDS
    payload = f"{_CONTROL_TOKEN_PREFIX}.{expires}"
    signature = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}.{signature}", expires


def _control_token_valid(token: str, secret: str) -> bool:
    parts = (token or "").strip().split(".")
    if len(parts) != 3 or parts[0] != _CONTROL_TOKEN_PREFIX:
        return False
    try:
        expires = int(parts[1])
    except ValueError:
        return False
    if expires < int(time.time()):
        return False
    payload = f"{parts[0]}.{parts[1]}"
    expected = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(parts[2], expected)


async def _require_origin_gate(request: Request) -> None:
    """Origin-only gate for the public chat surface.

    Owner decision (2026-11-10 IST, "Remove that authentication"): talking to FRIDAY
    must be keyless — the dashboard opens straight into the conversation. The
    browser-origin gate is kept: a page the owner merely has open in another tab
    still cannot drive the chat pipeline (cross-origin state-changing requests
    carry ``Origin``), but no key or session token is ever required.
    """
    origin = request.headers.get("origin", "").strip()
    if not _origin_allowed(origin, request):
        raise HTTPException(
            status_code=403,
            detail=(
                "This browser origin is not permitted to reach the FRIDAY control API. "
                "Add it to FRIDAY_ALLOWED_ORIGINS if it is a trusted frontend."
            ),
        )


async def _require_control_access(request: Request) -> None:
    """Authorise a control HTTP request.

    Three independent gates, cheapest first:

    1. **Origin.** A browser attaches `Origin` to cross-origin state-changing
       requests, so a request from a page the owner merely has open cannot reach
       this API at all. This is the gate that stops drive-by command execution
       from an arbitrary website, and it applies to loopback callers too — the
       owner's own browser is a loopback caller.
    2. **Network exposure.** Requests arriving from beyond this machine, or from
       a cloud deployment, must present the control API key.
    3. **Opt-in loopback hardening.** With `require_api_key_on_loopback`, the key
       is demanded for state-changing calls from this machine as well.
    """
    # Origin check
    origin = request.headers.get("origin", "").strip()
    if not _origin_allowed(origin, request):
        raise HTTPException(
            status_code=403,
            detail=(
                "This browser origin is not permitted to reach the FRIDAY control API. "
                "Add it to FRIDAY_ALLOWED_ORIGINS if it is a trusted frontend."
            ),
        )

    # Client IP check
    client_host = request.client.host if request.client else ""
    client_is_remote = False
    try:
        client_is_remote = not ipaddress.ip_address(client_host).is_loopback
    except ValueError:
        pass
    remotely_exposed = bool(os.getenv("RENDER") or client_is_remote)
    live = _live_settings()
    # Robustness (ZAI Agent 2, 2026-11-12): tolerate requests without a method
    # (test doubles, programmatic calls). A missing method cannot be proven
    # idempotent, so it takes the STRICT path (key required) — fail-closed.
    http_method = str(getattr(request, "method", "") or "").upper()
    loopback_hardening = bool(
        getattr(live, "require_api_key_on_loopback", False)
        and http_method not in _IDEMPOTENT_METHODS
    )
    if not remotely_exposed and not loopback_hardening:
        return

    # The live environment variable is consulted before the cached Settings
    # object on purpose: this gate documents that authorisation reflects the
    # configuration "in force now", and pydantic captures a Settings snapshot
    # at construction time. An operator (or a test) that (re)sets the variable
    # after the process built its Settings must be honoured, and on Render the
    # two agree anyway, so this order changes nothing in production.
    expected = _control_secret()
    if not _control_secret_is_usable(expected):
        raise HTTPException(status_code=503, detail="Remote control is disabled until a non-example FRIDAY_API_KEY is configured.")

    # Check for API key in headers
    provided = request.headers.get("x-friday-api-key", "")
    authorization = request.headers.get("authorization", "")
    if not provided and authorization.lower().startswith("bearer "):
        provided = authorization[7:].strip()
    if provided and hmac.compare_digest(provided, expected):
        return

    # Check for session token: header or cookie
    session_token = request.headers.get("x-friday-control-token", "")
    if not session_token:
        cookies = getattr(request, "cookies", {})
        if isinstance(cookies, dict):
            session_token = cookies.get("friday_control_token", "")

    if session_token and _control_token_valid(session_token, expected):
        return

    raise HTTPException(status_code=401, detail="A valid FRIDAY control API key is required.")


async def _require_control_access_ws(websocket: WebSocket) -> None:
    """Authorise a control WebSocket upgrade.

    For WebSocket upgrades, the token must be passed as a query parameter
    `?token=<control_token>` since browsers cannot send custom headers during
    the WebSocket handshake.
    """
    # Origin check
    origin = websocket.headers.get("origin", "").strip()
    if not _origin_allowed(origin, websocket):
        raise HTTPException(
            status_code=403,
            detail=(
                "This browser origin is not permitted to reach the FRIDAY control API. "
                "Add it to FRIDAY_ALLOWED_ORIGINS if it is a trusted frontend."
            ),
        )

    # Client IP check
    client_host = websocket.client.host if websocket.client else ""
    client_is_remote = False
    try:
        client_is_remote = not ipaddress.ip_address(client_host).is_loopback
    except ValueError:
        pass
    remotely_exposed = bool(os.getenv("RENDER") or client_is_remote)
    live = _live_settings()
    # WebSocket doesn't have HTTP method; default to GET (idempotent) so loopback hardening doesn't apply
    loopback_hardening = bool(
        getattr(live, "require_api_key_on_loopback", False)
        and "GET" not in _IDEMPOTENT_METHODS
    )
    if not remotely_exposed and not loopback_hardening:
        return

    expected = _control_secret()
    if not _control_secret_is_usable(expected):
        raise HTTPException(status_code=503, detail="Remote control is disabled until a non-example FRIDAY_API_KEY is configured.")

    # Check for API key in headers
    provided = websocket.headers.get("x-friday-api-key", "")
    authorization = websocket.headers.get("authorization", "")
    if not provided and authorization.lower().startswith("bearer "):
        provided = authorization[7:].strip()
    if provided and hmac.compare_digest(provided, expected):
        return

    # Check for session token: header, cookie, or query parameter (critical for WebSocket)
    session_token = websocket.headers.get("x-friday-control-token", "")
    if not session_token:
        cookies = getattr(websocket, "cookies", {})
        if isinstance(cookies, dict):
            session_token = cookies.get("friday_control_token", "")
    if not session_token and hasattr(websocket, "query_params"):
        query_params = websocket.query_params
        if hasattr(query_params, "get"):
            session_token = query_params.get("token", "")
        elif isinstance(query_params, dict):
            session_token = query_params.get("token", "")

    if session_token and _control_token_valid(session_token, expected):
        return

    raise HTTPException(status_code=401, detail="A valid FRIDAY control API key is required.")


def _websocket_origin_allowed(websocket: WebSocket) -> bool:
    """Apply the same origin policy to WebSocket upgrades, which CORS never sees."""
    return _origin_allowed(websocket.headers.get("origin", "").strip(), websocket)  # type: ignore[arg-type]


async def _require_origin_gate_ws(websocket: WebSocket) -> None:
    """Origin-only gate for the read-only activity stream.

    Owner decision (2026-11-10 IST, "Remove that authentication"): the dashboard is
    keyless. The activity feed is read-only (fleet events + ping/pong), so the
    browser-origin gate — the same policy as the public chat surface — is the
    only gate. Raw control WebSockets keep the full token gate.
    """
    if not _websocket_origin_allowed(websocket):
        raise HTTPException(
            status_code=403,
            detail="This browser origin is not permitted to reach the FRIDAY activity stream.",
        )

# Initialize global agent and Android controller
agent = FridayAgent(
    settings=settings,
    # A web server has no terminal, so an interactive authorizer would either block a
    # request thread on a stdin nobody is typing into or report the resulting EOF as a
    # refusal. The headless authorizer refuses the same consequential calls and says
    # why; a human is never asked a question they cannot see.
    authorizer=CLIAuthorizer() if CLIAuthorizer._has_a_terminal() else DefaultSecureAuthorizer(),
)
android = AndroidDeviceController()


@app.post("/telegram-webhook")
async def telegram_webhook(request: Request) -> JSONResponse:
    """Inbound Telegram updates in webhook mode (TASK-FRD-TGWEBHOOK).

    When TELEGRAM_WEBHOOK_URL is configured, the Telegram gateway
    registers this endpoint with Telegram instead of long polling;
    Telegram then pushes each update exactly once and rejects getUpdates
    for the token — the off-cloud rival poller that has been consuming
    the owner's messages is locked out at the Telegram API level.

    This route is deliberately NOT behind the dashboard control gate:
    Telegram's servers cannot hold a control token. The credential is
    the webhook secret — the X-Telegram-Bot-Api-Secret-Token header is
    verified against TELEGRAM_WEBHOOK_SECRET (403 on mismatch, 400 on a
    malformed body, 404 while webhook mode is off) — and the gateway's
    owner-id gate still applies to every update. Handling runs through
    the gateway's own dispatch (same path as the poller) on its thread,
    so Telegram gets its fast 200.
    """
    from friday.proactive.telegram_gateway import telegram_gateway

    if not telegram_gateway.webhook_mode:
        return JSONResponse(
            status_code=404, content={"ok": False, "error": "webhook mode not configured"}
        )
    secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token")
    if not telegram_gateway.webhook_secret_matches(secret):
        logger.warning("[TG-WEBHOOK] rejected POST with a mismatched secret header")
        return JSONResponse(
            status_code=403, content={"ok": False, "error": "secret mismatch"}
        )
    try:
        update = await request.json()
    except Exception:
        update = None
    if not isinstance(update, dict):
        return JSONResponse(
            status_code=400, content={"ok": False, "error": "invalid JSON body"}
        )
    telegram_gateway.process_webhook_update(update)
    return JSONResponse(status_code=200, content={"ok": True})


@app.get("/whatsapp-webhook")
async def whatsapp_webhook_verify(request: Request) -> Response:
    """Meta's one-time webhook subscription handshake (TASK-IG2-FRD-02).

    When the owner registers this URL in the Meta app, Meta GETs it with
    ``hub.mode`` / ``hub.verify_token`` / ``hub.challenge``; the challenge
    is echoed as plain text ONLY when the token matches
    ``WHATSAPP_VERIFY_TOKEN`` (403 otherwise, 404 while unconfigured).
    """
    from friday.proactive.whatsapp_gateway import whatsapp_gateway

    if not whatsapp_gateway.is_configured():
        return JSONResponse(
            status_code=404, content={"ok": False, "error": "whatsapp gateway not configured"}
        )
    params = request.query_params
    challenge = whatsapp_gateway.verify_subscription(
        params.get("hub.mode", ""),
        params.get("hub.verify_token", ""),
        params.get("hub.challenge", ""),
    )
    if challenge is None:
        return JSONResponse(
            status_code=403, content={"ok": False, "error": "verify token mismatch"}
        )
    return Response(content=challenge, media_type="text/plain")


@app.post("/whatsapp-webhook")
async def whatsapp_webhook(request: Request) -> JSONResponse:
    """Inbound WhatsApp Cloud API messages (TASK-IG2-FRD-02).

    Like /telegram-webhook this route is deliberately NOT behind the
    dashboard control gate: Meta's servers cannot hold a control token.
    The credential is the ``X-Hub-Signature-256`` HMAC over the raw body
    (verified against WHATSAPP_APP_SECRET; fails closed when no secret is
    configured — 403 on mismatch, 400 on a malformed body, 404 while the
    gateway is unconfigured) — and the gateway's owner-number gate still
    applies to every message. Handling runs through the gateway's own
    dispatch on its thread, so Meta gets its fast 200.
    """
    from friday.proactive.whatsapp_gateway import whatsapp_gateway

    if not whatsapp_gateway.is_configured():
        return JSONResponse(
            status_code=404, content={"ok": False, "error": "whatsapp gateway not configured"}
        )
    raw_body = await request.body()
    if not whatsapp_gateway.signature_matches(raw_body, request.headers.get("x-hub-signature-256")):
        logger.warning("[WA-WEBHOOK] rejected POST with a bad or missing signature")
        return JSONResponse(
            status_code=403, content={"ok": False, "error": "signature mismatch"}
        )
    try:
        payload = await request.json()
    except Exception:
        payload = None
    if not isinstance(payload, dict):
        return JSONResponse(
            status_code=400, content={"ok": False, "error": "invalid JSON body"}
        )
    whatsapp_gateway.process_webhook_payload(payload)
    return JSONResponse(status_code=200, content={"ok": True})


@app.get("/api/control/session")
async def control_session(request: Request) -> JSONResponse:
    """Mint a short-lived control token for the owner's dashboard.

    TASK-SEC-005 (2026-11-10): remote callers must present the control API key
    to mint a session. The previous origin-only gate was demonstrated forgeable
    — ``Origin`` is a client-controlled header, so any unauthenticated remote
    client could mint a control capability (see ACTIVITY_LOG 2026-11-10). The
    key is verified with a constant-time comparison; only loopback callers keep
    the keyless mint (the owner on the box itself).

    Constraints retained:

    * the browser origin must already be allowed (:func:`_origin_allowed`), so a
      third-party page cannot reach this endpoint at all;
    * it fails closed with 503 when no usable ``FRIDAY_API_KEY`` is configured;
    * tokens expire, are HMAC-signed with the key, and are useless once the key
      rotates.

    The token is a control *capability*, not the key itself, so the owner pastes
    the key exactly once per browser and it never leaves that browser's storage.
    """
    if not _origin_allowed(request.headers.get("origin", "").strip(), request):
        raise HTTPException(
            status_code=403,
            detail="This browser origin is not permitted to request a FRIDAY control session.",
        )
    secret = _control_secret()
    if not _control_secret_is_usable(secret):
        raise HTTPException(
            status_code=503,
            detail="Remote control is disabled until a non-example FRIDAY_API_KEY is configured.",
        )
    client_host = request.client.host if request.client else ""
    client_is_remote = False
    try:
        client_is_remote = not ipaddress.ip_address(client_host).is_loopback
    except ValueError:
        pass
    remotely_exposed = bool(os.getenv("RENDER") or client_is_remote)
    provided = request.headers.get("x-friday-api-key", "")
    authorization = request.headers.get("authorization", "")
    if not provided and authorization.lower().startswith("bearer "):
        provided = authorization[7:].strip()
    explicit_owner = bool(provided) and hmac.compare_digest(provided.encode("utf-8"), secret.encode("utf-8"))
    if remotely_exposed and not explicit_owner:
        raise HTTPException(
            status_code=401,
            detail="Owner key required: present FRIDAY_API_KEY as x-friday-api-key to mint a control session.",
        )
    token, expires = _mint_control_token(secret)
    # The ordinary loopback mint is retained, but it cannot mint the dedicated
    # owner-evidence capability without verified explicit owner credentials.
    owner_read = {}
    if explicit_owner:
        from friday.api.owner_read_session import mint_owner_read_token
        evidence_token, evidence_expires = mint_owner_read_token(secret, token, expires)
        owner_read = {
            "owner_read_token": evidence_token,
            "owner_read_expires_at": datetime.fromtimestamp(evidence_expires, tz=timezone.utc).isoformat(),
        }
    response = JSONResponse(
        {
            "status": "ok",
            "token": token,
            "expires_at": datetime.fromtimestamp(expires, tz=timezone.utc).isoformat(),
            "ttl_seconds": _CONTROL_TOKEN_TTL_SECONDS,
            "header": "X-FRIDAY-Control-Token",
            **owner_read,
        }
    )
    response.headers["Cache-Control"] = "no-store, max-age=0"
    response.headers["Pragma"] = "no-cache"
    return response


class AgentTaskRequest(BaseModel):
    directive: str


class CommandRequest(BaseModel):
    command: str


class AndroidActionRequest(BaseModel):
    action: str  # "tap", "swipe", "type", "key", "app", "info"
    params: dict[str, Any] = {}


# ---------------------------------------------------------------------------
# TASK-REL-067 — FRIDAY /health capability contract (REL-004 §2.2/§3).
#
# /health answers "what can this agent actually do right now?" as a
# capability report: capabilities + dependencies in the closed vocabulary
# ok/degraded/unavailable/unknown, top-level status derived (never a
# constant), HTTP 200 iff ok else 503. /ready keeps its own routing gate
# and behaviour; it shares the database + disk probes below instead of
# re-probing (REL-004 §2.5). No secret or raw exception text ever lands in
# a payload: failure classes are exception type names only.
# ---------------------------------------------------------------------------


def _capability_entry(state: str, evidence: str, detail: str | None = None) -> dict[str, Any]:
    """One §2.2 capability/dependency entry (state + evidence + checked_at)."""
    entry: dict[str, Any] = {
        "state": state,
        "evidence": evidence,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
    if detail is not None:
        entry["detail"] = detail
    return entry


def _probe_memory_database() -> tuple[str, str, str | None]:
    """Probe the configured memory backend exactly as /ready does.

    Returns (db_status, database_backend, database_error_or_None) where
    db_status is "healthy" (sqlite) / "connected" (oracle) on success and
    "unavailable" otherwise. database_error is the exception type name
    only, or "NoOracleDSN" when no DSN is configured — never raw
    exception text.
    """
    settings_obj = get_settings()
    memory_backend = (getattr(settings_obj, "memory_backend", "oracle") or "oracle").strip().lower()
    dsn = getattr(settings_obj, "oracle_dsn", None)
    if memory_backend == "sqlite":
        try:
            db_path = getattr(settings_obj, "sqlite_db_path", None) or ":memory:"
            conn = connect_sqlite(db_path)
            try:
                conn.execute("SELECT 1")
            finally:
                conn.close()
            return "healthy", "sqlite", None
        except Exception as exc:
            return "unavailable", "sqlite", type(exc).__name__
    backend = "oracle" if dsn else "unconfigured"
    if not dsn:
        return "unavailable", backend, "NoOracleDSN"
    try:
        from sqlalchemy import text

        from friday.core.oracle import get_engine

        # A health poll must not bootstrap tables or wait on its own DDL.
        # SELECT DUAL proves connectivity only, not schema completeness.
        engine = get_engine(dsn, create_schema=False)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1 FROM DUAL"))
        return "connected", backend, None
    except Exception as exc:
        return "unavailable", backend, type(exc).__name__


def _probe_disk() -> tuple[float | None, str, bool]:
    """Disk probe exactly as /ready does: (free_mb_or_None, label, low).

    label is "healthy", "low_disk_space: N.NMB" or "unknown: <ExcType>".
    A probe exception never fails readiness on its own (as /ready today).
    """
    try:
        import shutil

        total, used, free = shutil.disk_usage(".")
        free_mb = free / (1024 * 1024)
        if free_mb < 50.0:
            return free_mb, f"low_disk_space: {round(free_mb, 1)}MB", True
        return free_mb, "healthy", False
    except Exception as exc:
        return None, f"unknown: {type(exc).__name__}", False


def _peers_mesh_state() -> str:
    """Report configured vs observed peer connectivity without probing live peers.

    Only a recorded verified COMPLETED receipt from the real HTTP transport
    earns "connected". This is historical in-process evidence of at least one
    peer response, not a claim that every peer is healthy now. A configured
    mesh with no such proof is "configured_unverified".
    """
    try:
        mesh_status = get_mesh().status()
        peers = mesh_status.get("peers") or []
        configured = any(
            isinstance(peer, dict)
            and isinstance(peer.get("base_url"), str)
            and bool(peer["base_url"].strip())
            for peer in peers
        )
        if not configured or not mesh_status.get("transport"):
            return "unavailable"
        counts = mesh_status.get("state_counts") or {}
        completed = counts.get("COMPLETED", 0) if isinstance(counts, dict) else 0
        if (
            mesh_status["transport"] == "HttpTransport"
            and isinstance(completed, int)
            and not isinstance(completed, bool)
            and completed > 0
        ):
            return "connected"
        return "configured_unverified"
    except Exception:
        return "unavailable"


# Health checks may block in a DB driver, import, filesystem, or local mesh
# lock. Never run them on the event loop, and never create a new queued worker
# for every poll after a timed-out request. A single *daemon* worker per fixed
# probe is shared by concurrent /health and /ready calls. No previous verdict
# is cached: once the worker completes, the next request starts a fresh probe.
_HEALTH_PROBE_TIMEOUT_SECONDS = 2.0
_HEALTH_PROBE_LOCK = threading.Lock()
_HEALTH_PROBE_WORKERS: dict[str, Future] = {}


async def _bounded_health_probe(name: str, check, unavailable):
    with _HEALTH_PROBE_LOCK:
        future = _HEALTH_PROBE_WORKERS.get(name)
        if future is None or future.done():
            future = Future()
            _HEALTH_PROBE_WORKERS[name] = future

            def run_probe(target=future, operation=check):
                try:
                    target.set_result((True, operation()))
                except BaseException as exc:
                    # Never return driver strings, DSNs or credentials.
                    target.set_result((False, type(exc).__name__))

            try:
                threading.Thread(target=run_probe, name=f"friday-health-{name}", daemon=True).start()
            except Exception as exc:
                future.set_result((False, type(exc).__name__))

    # Poll the shared concurrent future rather than registering a new callback
    # per request: a permanently hung driver must not accumulate abandoned
    # asyncio futures. The caller's cancellation never cancels the worker.
    loop = asyncio.get_running_loop()
    deadline = loop.time() + _HEALTH_PROBE_TIMEOUT_SECONDS
    while not future.done():
        remaining = deadline - loop.time()
        if remaining <= 0:
            return unavailable("HealthProbeTimeout")
        await asyncio.sleep(min(0.025, remaining))
    ok, result = future.result()
    return result if ok else unavailable(result)


async def _bounded_database_probe():
    return await _bounded_health_probe(
        "database", _probe_memory_database,
        lambda reason: ("unavailable", "unverified", reason),
    )


async def _bounded_disk_probe():
    return await _bounded_health_probe(
        "disk", _probe_disk, lambda reason: (None, f"unknown: {reason}", False),
    )


async def _bounded_environment_probe():
    return await _bounded_health_probe(
        "environment", lambda: validate_runtime_environment(fail_fast=False),
        lambda reason: {"valid": False, "issues": [reason]},
    )


@app.api_route("/api/health", methods=["GET", "HEAD"])
@app.api_route("/health", methods=["GET", "HEAD"])
async def health_check() -> JSONResponse:
    """Expose FRIDAY's capability report (TASK-REL-067, REL-004 §2.2/§3).

    The report's import checks become capabilities.orchestration (evidence:
    import/liveness only — that is all they prove); the memory backend,
    database, disk and environment are probed live, exactly as /ready
    probes them. peer_mesh is optional: its provenance is the observed
    in-process mesh outcomes (REL-004 §6 Q1), never a live peer probe.
    Top-level status is derived per §2.2 rule 1 (ok iff every required
    capability/dependency is ok, else degraded) and HTTP follows it
    (200 iff ok, else 503). Existing fields (overall, checks, peers_mesh,
    service, agent, version) are kept unchanged.
    """
    rep, db_probe, mesh_state, disk_probe, env_rep = await asyncio.gather(
        _bounded_health_probe(
            "imports", lambda: build_health_report(["friday", "friday_deep"]),
            lambda reason: reason,
        ),
        _bounded_database_probe(),
        _bounded_health_probe("mesh", _peers_mesh_state, lambda _: "unavailable"),
        _bounded_disk_probe(),
        _bounded_environment_probe(),
    )
    if isinstance(rep, str):
        # A timed-out import probe is not evidence of a healthy process.
        data = {
            "overall": "failed",
            "observed_at": datetime.now(timezone.utc).isoformat(),
            "checks": [{"name": "import_probe", "state": "failed", "details": rep}],
        }
    else:
        data = rep.as_dict()
    # TASK-OBS-003: `status` must be the report's own computed verdict. This
    # handler previously overwrote it with the constant "healthy", so a
    # degraded import check still surfaced as healthy to every consumer that
    # reads `status` (including FRIDAY's own fleet classifier vocabulary).
    # REL-067: the contract vocabulary is ok/degraded/unavailable, derived
    # from the capabilities below — never the report's "healthy" string.
    failed_checks = [] if isinstance(rep, str) else [c.name for c in rep.checks if c.state is not Health.HEALTHY]
    if isinstance(rep, str):
        orchestration = _capability_entry("unavailable", "import probe did not complete", rep)
    elif rep.overall is Health.HEALTHY:
        orchestration = _capability_entry(
            "ok", "import checks ok: friday, friday_deep"
        )
    elif rep.overall is Health.DEGRADED:
        orchestration = _capability_entry(
            "degraded",
            "import check failed: " + ", ".join(failed_checks),
            "IMPORT_CHECK_FAILED",
        )
    else:  # FAILED — unreachable via build() today, but never report ok.
        orchestration = _capability_entry(
            "unavailable",
            "import check failed: " + ", ".join(failed_checks),
            "IMPORT_CHECK_FAILED",
        )

    db_status, db_backend, db_error = db_probe
    db_evidence = (
        "Oracle SELECT 1 FROM DUAL"
        if db_backend == "oracle"
        else "SQLite SELECT 1"
        if db_backend == "sqlite"
        else "database probe did not establish backend" if db_backend == "unverified"
        else "no Oracle DSN configured"
    )
    if db_status in ("connected", "healthy"):
        memory_backend = _capability_entry("ok", db_evidence)
        database = _capability_entry("ok", db_evidence)
    elif db_backend == "unconfigured":
        memory_backend = _capability_entry(
            "unavailable", db_evidence, "DATABASE_UNCONFIGURED"
        )
        database = _capability_entry(
            "unavailable", db_evidence, "DATABASE_UNCONFIGURED"
        )
    else:
        detail = "DATABASE_PROBE_TIMEOUT" if db_error == "HealthProbeTimeout" else "DATABASE_UNREACHABLE"
        memory_backend = _capability_entry(
            "unavailable",
            f"{db_evidence} failed ({db_error})",
            detail,
        )
        database = _capability_entry(
            "unavailable",
            f"{db_evidence} failed ({db_error})",
            detail,
        )

    if mesh_state == "connected":
        peer_mesh = _capability_entry(
            "ok", "verified completed peer receipt observed in this process; current fleet reachability not probed"
        )
    elif mesh_state == "configured_unverified":
        peer_mesh = _capability_entry(
            "unknown", "peer URL configured; no verified live completion observed in this process",
            "CONFIG_UNVERIFIED",
        )
    else:  # "unavailable" — no usable peer configuration or status.
        peer_mesh = _capability_entry(
            "unknown",
            "mesh status not inspectable in-process (no URL or peers)",
            "MESH_UNAVAILABLE",
        )

    free_mb, disk_label, disk_low = disk_probe
    if disk_low:
        disk = _capability_entry(
            "unavailable",
            f"{round(free_mb, 1)} MB free (< 50 MB required)",
            "LOW_DISK_SPACE",
        )
    elif disk_label == "healthy":
        disk = _capability_entry("ok", f"{round(free_mb, 1)} MB free")
    else:  # probe exception — "unknown: <ExcType>".
        disk = _capability_entry(
            "unknown", f"disk probe failed ({disk_label})",
            "DISK_PROBE_TIMEOUT" if disk_label == "unknown: HealthProbeTimeout" else "DISK_PROBE_FAILED",
        )

    if env_rep["valid"]:
        environment = _capability_entry("ok", "runtime environment valid")
    elif env_rep["issues"] == ["HealthProbeTimeout"]:
        environment = _capability_entry("unavailable", "environment probe timed out", "ENVIRONMENT_PROBE_TIMEOUT")
    else:
        environment = _capability_entry(
            "degraded",
            f"runtime environment invalid ({len(env_rep['issues'])} issues)",
            "ENVIRONMENT_INVALID",
        )

    capabilities = {
        "orchestration": orchestration,
        "memory_backend": memory_backend,
        # Optional: unknown/degraded here never changes the top-level status
        # (§2.4), but it is always listed with its true state.
        "peer_mesh": peer_mesh,
    }
    dependencies = {
        "database": database,
        "disk": disk,
        # Required so /health never contradicts /ready (§2.5): an invalid
        # runtime environment makes /ready 503, so it must degrade /health.
        "environment": environment,
    }
    required_not_ok = [
        entry
        for entry in (
            orchestration,
            memory_backend,
            database,
            disk,
            environment,
        )
        if entry["state"] != "ok"
    ]
    status = "ok" if not required_not_ok else "degraded"
    data["status"] = status
    # The response now carries capability states, so its evidence class is
    # capability_report (§2.2 rule 3). The friday_deep Report itself is
    # unchanged: it genuinely proves liveness only and keeps process_liveness.
    data["evidence_class"] = "capability_report"
    data["capabilities"] = capabilities
    data["dependencies"] = dependencies
    # `service` is the TECHNICAL service id the Tier-1 contract tests pin;
    # the owner-facing name lives in `agent`/`canonical_name` ("FRIDAY").
    data["service"] = "friday_core"
    data["agent"] = "FRIDAY"
    data["canonical_name"] = "FRIDAY"
    data["version"] = "2.0.0"
    data["peers_mesh"] = mesh_state
    return JSONResponse(status_code=200 if status == "ok" else 503, content=data)


@app.api_route("/ready", methods=["GET", "HEAD"])
@app.api_route("/api/ready", methods=["GET", "HEAD"])
async def readiness_check() -> JSONResponse:
    """Readiness probe verifying the configured database backend and disk space.

    Honors the configured memory backend instead of assuming Oracle: a
    sqlite-backed deployment (the sanctioned test backend, batch 9b hermetic
    conftest) probes its actual SQLite store, not an Oracle DSN it never
    configured. Oracle deployments keep the existing DSN round-trip.
    """
    # Imported at module level (patchable as `friday.api.server.connect_sqlite`
    # by the readiness regressions); used here for the sqlite backend probe.
    status: dict[str, Any] = {
        "status": "ready",
        "ready": True,
        # Technical service id (Tier-1 contract); the owner-facing name is
        # `agent`/`canonical_name`.
        "service": "friday_core",
        "agent": "FRIDAY",
        "canonical_name": "FRIDAY",
        "version": "2.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "database": "unavailable",
        "database_backend": "unconfigured",
        "mesh": "configured",
    }

    # TASK-REL-067: /ready shares the database probe with /health instead of
    # re-probing (REL-004 §2.5). Behaviour is unchanged: the probe reports
    # the store as NOT REACHABLE ("unavailable") and the failure CLASS is
    # recorded separately in database_error for the operator. Never embed
    # the raw exception string here: k8s/compose probes and fleet watchers
    # compare this field literally (tier1 + e2e F7.B2, pinned 2026-11-12).
    db_probe, disk_probe, env_rep = await asyncio.gather(
        _bounded_database_probe(), _bounded_disk_probe(), _bounded_environment_probe(),
    )
    db_status, db_backend, db_error = db_probe
    status["database_backend"] = db_backend
    if db_error is not None:
        status["database_error"] = db_error
    status["database"] = db_status
    if db_status not in ("connected", "healthy"):
        status["ready"] = False
        status["status"] = "not_ready"

    # TASK-REL-067: /ready shares the disk probe with /health (REL-004 §2.5).
    free_mb, disk_label, disk_low = disk_probe
    if free_mb is not None:
        status["disk_free_mb"] = round(free_mb, 1)
    status["disk"] = disk_label
    if disk_low or disk_label == "unknown: HealthProbeTimeout":
        status["ready"] = False
        status["status"] = "not_ready"

    if not env_rep["valid"]:
        status["ready"] = False
        status["status"] = "not_ready"
        status["environment_issues"] = env_rep["issues"]

    # Production readiness: non-Oracle backend must return 503
    is_prod = False
    try:
        env_str = os.getenv("APP_ENV", os.getenv("ENVIRONMENT", "development"))
        is_prod = str(env_str).lower() == "production"
    except Exception:
        pass
    if is_prod and status.get("database_backend", "unconfigured") != "oracle" and status.get("ready", False):
        status["ready"] = False
        status["status"] = "not_ready"
        status["database_notice"] = f"Production requires Oracle backend; got {status.get('database_backend')}"

    status_code = 200 if status["ready"] else 503
    return JSONResponse(status_code=status_code, content=status)


@app.get("/metrics")
@app.get("/api/metrics")
async def metrics_endpoint() -> dict[str, Any]:
    """Return runtime observability metrics from friday_deep."""
    return default_metrics.snapshot()


@ttl_cached(ttl_seconds=2.0, maxsize=16)
def _sample_telemetry() -> dict[str, Any]:
    try:
        import psutil
        cpu = psutil.cpu_percent(interval=None)
        vm = psutil.virtual_memory()
        mem = vm.percent
        batt = psutil.sensors_battery()
        battery_pct = batt.percent if batt is not None else None
        power_plugged = batt.power_plugged if batt is not None else None
    except Exception as exc:
        return {"status": "unavailable", "error": type(exc).__name__, "timestamp": datetime.now(timezone.utc).isoformat()}

    # TASK-FRD-068: the RAM figure is the service's own memory (its cgroup
    # cap), not host RAM (FRD-067, 0/3). Without a capped cgroup the host
    # figures are used as before.
    try:
        from friday.observability.proactive_engine import service_memory

        svc = service_memory()
    except Exception:
        svc = None
    if svc is not None:
        mem = svc["percent"]
        memory_scope = "cgroup"
    else:
        memory_scope = "host"

    return {
        "status": "ok",
        "battery_available": batt is not None,
        "cpu_usage": cpu,
        "cpu_percent": cpu,
        "ram_usage": mem,
        "ram_percent": mem,
        "memory_scope": memory_scope,
        "host_ram_percent": round(vm.percent, 1),
        "battery_pct": battery_pct,
        "power_plugged": power_plugged,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/telemetry")
@ttl_cached(ttl_seconds=2.0)
async def get_telemetry() -> dict[str, Any]:
    """Expose real-time hardware telemetry (CPU, RAM, Battery) for the UI with TTL caching."""
    return _sample_telemetry()


@ttl_cached(ttl_seconds=2.0, maxsize=16)
def _sample_system_telemetry() -> dict[str, Any]:
    try:
        import platform
        import psutil
        cpu_percent = psutil.cpu_percent(interval=None)
        cpu_cores = psutil.cpu_count(logical=True) or 8
        vm = psutil.virtual_memory()
        # TASK-FRD-068: the RAM figures are the service's own memory (its
        # cgroup cap), not host RAM (FRD-067, 0/3). Without a capped cgroup
        # the host figures are used as before.
        try:
            from friday.observability.proactive_engine import service_memory

            svc = service_memory()
        except Exception:
            svc = None
        if svc is not None:
            ram_percent = svc["percent"]
            ram_total_gb = round(svc["limit_mb"] / 1024, 1)
            ram_used_gb = round(svc["used_mb"] / 1024, 1)
            ram_avail_gb = round((svc["limit_mb"] - svc["used_mb"]) / 1024, 1)
            memory_scope = "cgroup"
        else:
            ram_percent = round(vm.percent, 1)
            ram_total_gb = round(vm.total / (1024**3), 1)
            ram_used_gb = round(vm.used / (1024**3), 1)
            ram_avail_gb = round(vm.available / (1024**3), 1)
            memory_scope = "host"
        return {
            "status": "ok",
            "cpu_percent": round(cpu_percent, 1),
            "cpu_cores": cpu_cores,
            "ram_percent": ram_percent,
            "ram_total_gb": ram_total_gb,
            "ram_used_gb": ram_used_gb,
            "ram_avail_gb": ram_avail_gb,
            "memory_scope": memory_scope,
            "host_ram_percent": round(vm.percent, 1),
            "host_ram_total_gb": round(vm.total / (1024**3), 1),
            "host_ram_used_gb": round(vm.used / (1024**3), 1),
            "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
            "operator": "Surendra",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    except Exception as e:
        return {
            "status": "unavailable",
            "error": type(e).__name__,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


@app.get("/api/system_telemetry")
@ttl_cached(ttl_seconds=2.0)
async def get_system_telemetry() -> dict[str, Any]:
    """Expose detailed system hardware telemetry for the HUD core cards with TTL caching."""
    return _sample_system_telemetry()


# ==============================================================================
# Canonical Task Lifecycle, SSE Progress, and Emergency Control Endpoints
# ==============================================================================

from friday.core.task_manager import task_manager


@app.get("/api/tasks/timeline", dependencies=[Depends(_require_private_history_access)])
async def get_tasks_timeline(
    limit: int = 50,
    _: None = Depends(_require_origin_gate),
) -> dict[str, Any]:
    """Checklist D13: delegation history with status chips.

    Returns the most recent unified-ledger task records (same store as
    /api/agents/live and the C14 chat receipts), newest first, each mapped to
    a dashboard chip class: queued (submitted/assigned), running (dispatched),
    done (completed), failed (failed/routing_failed). Nothing is synthesized:
    an empty ledger returns an empty timeline with total_records 0.
    """
    limit = max(1, min(int(limit or 50), 200))
    records_store = None
    try:
        from friday_core.task_records import get_shared_task_records

        records_store = get_shared_task_records()
    except Exception as exc:
        logger.debug(f"task ledger unavailable for /api/tasks/timeline: {exc}")

    events: list[dict[str, Any]] = []
    total = 0
    if records_store is not None:
        try:
            all_records = records_store.list()
            total = len(all_records)
            ordered = sorted(all_records, key=lambda r: r.updated_at, reverse=True)[:limit]
            for record in ordered:
                status = str(record.status)
                if status in {"submitted", "assigned"}:
                    chip = "queued"
                elif status == "dispatched":
                    chip = "running"
                elif status == "completed":
                    chip = "done"
                else:  # failed, routing_failed, anything unknown stays honest
                    chip = "failed"
                result_val = getattr(record, "result", None)
                error_val = getattr(record, "error", None) or ""
                result_str = result_val if isinstance(result_val, str) else (str(result_val) if result_val else "")
                events.append({
                    "task_id": record.task_id,
                    "description": record.description,
                    "owner_agent": record.owner_agent,
                    "status": status,
                    "chip": chip,
                    "created_at": datetime.fromtimestamp(
                        record.created_at, tz=timezone.utc
                    ).isoformat(),
                    "updated_at": datetime.fromtimestamp(
                        record.updated_at, tz=timezone.utc
                    ).isoformat(),
                    "result": result_str[:280],
                    "error": (error_val if isinstance(error_val, str) else str(error_val))[:280],
                    "history_len": len(getattr(record, "history", []) or []),
                })
        except Exception as exc:
            logger.debug(f"task ledger read failed for /api/tasks/timeline: {exc}")

    chip_counts: dict[str, int] = {}
    for ev in events:
        chip_counts[ev["chip"]] = chip_counts.get(ev["chip"], 0) + 1
    return {
        "status": "ok",
        "scope": "unified_task_ledger_history",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_records": total,
        "returned": len(events),
        "chip_counts": chip_counts,
        "events": events,
        "note": (
            "Newest-first delegation history from the unified task ledger; "
            "chips: queued/running/done/failed. Empty means no tracked work yet."
        ),
    }



@app.get("/v1/tasks")
@app.get("/api/tasks")
async def list_tasks_endpoint(limit: int = 50) -> dict[str, Any]:
    """List recent tasks managed by FRIDAY Core."""
    tasks = [t.model_dump() for t in task_manager.list_tasks(limit=limit)]
    return {"status": "ok", "tasks": tasks, "count": len(tasks), "success": True}


@app.get("/v1/tasks/{task_id}")
@app.get("/api/tasks/{task_id}")
async def get_task_status(task_id: str) -> Any:
    """Retrieve state and observability progress for a task envelope."""
    t = task_manager.get_task(task_id)
    if not t:
        return JSONResponse(
            status_code=404,
            content={"error": "TASK_NOT_FOUND", "message": f"Task '{task_id}' was not found", "success": False},
        )
    return {"status": "ok", "task": t.model_dump(), "success": True}


@app.get("/v1/tasks/{task_id}/events")
@app.get("/api/tasks/{task_id}/events")
async def get_task_events(task_id: str) -> StreamingResponse:
    """Server-Sent Events (SSE) channel for real-time task progress and findings."""
    return StreamingResponse(
        task_manager.subscribe_events(task_id),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )


@app.post("/v1/tasks/{task_id}/cancel")
@app.post("/api/tasks/{task_id}/cancel")
async def cancel_task_endpoint(task_id: str, _: None = Depends(_require_control_access)) -> dict[str, Any]:
    """First-class task cancellation endpoint."""
    success = await task_manager.cancel_task(task_id)
    return {"status": "cancelled" if success else "not_running", "task_id": task_id}


@app.post("/v1/tasks/cancel-all")
@app.post("/api/tasks/cancel-all")
async def cancel_all_tasks_endpoint(_: None = Depends(_require_control_access)) -> dict[str, Any]:
    """Cancel all running tasks (triggered by voice commands like 'stop' or 'cancel that task')."""
    count = await task_manager.cancel_active_tasks()
    return {"status": "ok", "cancelled_count": count}


@app.post("/v1/emergency/stop")
@app.post("/api/emergency/stop")
async def emergency_stop_endpoint(_: None = Depends(_require_control_access)) -> dict[str, Any]:
    """Global emergency stop triggering 8-subsystem freeze cascade."""
    report = await task_manager.emergency_stop()
    return report


@app.get("/api/tools")
async def list_tools() -> list[dict[str, Any]]:
    """List all available tools and parameters in FRIDAY's canonical catalog."""
    schemas = agent.tools.get_schemas() or []
    tools = []
    for s in schemas:
        fn = s.get("function", s)
        tools.append({
            "name": fn.get("name"),
            "description": fn.get("description", ""),
            "parameters": fn.get("parameters", {}),
        })
    return tools


@app.get("/api/livekit/token")
async def livekit_token(
    request: Request,
    room: str = "friday",
    identity: str = "owner",
) -> dict[str, str]:
    """Mint a short-lived LiveKit room token for the authenticated dashboard.

    Voice dispatch fix (2026-11-13, ZAI Agent 1): the bare RoomJoin token
    relied on LiveKit-console dispatch rules to route a job to the voice
    worker — they do not fire for the per-call rooms the dashboard mints
    (``friday-<id>``), so the worker sat at "registered / waiting for the
    first job" and the owner heard dead air. The token now carries the
    agent dispatch itself (RoomConfiguration.agents, the LiveKit template
    pattern): joining the room ALWAYS dispatches the FRIDAY voice worker
    registered under the matching agent name. Older livekit-api builds
    fall back to an explicit AgentDispatchService call; both paths
    degrade to the legacy bare token if anything is unavailable.
    """
    # Legacy anonymous per-call tokens remain available; only explicit owner
    # authentication or the dedicated issuance endpoint may create private rooms.
    owner_verified = False
    try:
        await _require_private_history_access(request, Response())
        owner_verified = True
    except HTTPException:
        pass
    return await _mint_livekit_room(room, identity, owner_verified=owner_verified)


async def _mint_livekit_room(room: str, identity: str, *, owner_verified: bool,
                             require_owner: bool = False):
    room = room.strip()
    identity = identity.strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", room):
        raise HTTPException(status_code=400, detail="Invalid LiveKit room name")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", identity):
        raise HTTPException(status_code=400, detail="Invalid LiveKit identity")

    from friday.voice.owner_session import voice_owner_sessions, VoiceOwnerDenied, usable_voice_signing_key
    voice_key = _voice_owner_signing_key()
    owner_session = None
    if owner_verified and usable_voice_signing_key(voice_key):
        try:
            owner_session = voice_owner_sessions.issue(voice_key, owner_key_verified=True)
        except VoiceOwnerDenied:
            raise HTTPException(status_code=503, detail="Owner voice session unavailable") from None
        room, identity = owner_session["room"], owner_session["identity"]
    elif require_owner:
        raise HTTPException(503, detail="Private voice binding is unavailable.",
                            headers=_PRIVATE_HISTORY_HEADERS)
    elif voice_owner_sessions.is_private_room(room):
        raise HTTPException(status_code=403, detail="Private voice room requires owner authentication")

    api_key = os.getenv("LIVEKIT_API_KEY", "").strip()
    api_secret = os.getenv("LIVEKIT_API_SECRET", "").strip()
    livekit_url = os.getenv("LIVEKIT_URL", "").strip()
    if not api_key or not api_secret or not livekit_url:
        if owner_session:
            voice_owner_sessions.revoke(owner_session["session_id"])
        raise HTTPException(
            status_code=503,
            detail="LiveKit is not configured on this FRIDAY instance",
        )

    try:
        from livekit import api
    except ImportError as exc:
        if owner_session:
            voice_owner_sessions.revoke(owner_session["session_id"])
        logger.error("LiveKit token service is unavailable: %s", exc)
        raise HTTPException(status_code=503, detail="LiveKit server SDK is unavailable") from exc

    # Must match WorkerOptions(agent_name=...) in src/friday/voice/livekit_worker.py.
    voice_agent_name = os.getenv("FRIDAY_VOICE_AGENT_NAME", "friday").strip() or "friday"

    try:
        grants = (api.VideoGrants(room_join=True, room=room, can_update_own_metadata=False)
                  if owner_session else api.VideoGrants(room_join=True, room=room))
        builder = (
            api.AccessToken(api_key, api_secret)
            .with_identity(identity)
            .with_name(identity)
            .with_ttl(timedelta(minutes=5 if owner_session else 10))
            .with_grants(grants)
        )
        if owner_session:
            # Metadata is a signed room binding, not a bearer credential; it
            # cannot be created or modified by an anonymous participant.
            builder = builder.with_metadata(owner_session["metadata"])
    except Exception:
        if owner_session:
            voice_owner_sessions.revoke(owner_session["session_id"])
        raise HTTPException(status_code=503, detail="LiveKit owner binding unavailable") from None

    dispatch_mode = "none"
    try:
        room_config = api.RoomConfiguration(
            agents=[api.RoomAgentDispatch(agent_name=voice_agent_name)],
        )
        builder = builder.with_room_config(room_config)
        dispatch_mode = "token-room-config"
    except AttributeError:
        # livekit-api too old for token-attached dispatch — explicit API below.
        dispatch_mode = "none"
    except Exception as exc:
        logger.warning("token room-config dispatch unavailable (%s); trying explicit dispatch", exc)

    try:
        token = builder.to_jwt()
    except Exception:
        if owner_session:
            voice_owner_sessions.revoke(owner_session["session_id"])
        raise HTTPException(status_code=503, detail="Voice room token unavailable") from None

    if dispatch_mode == "none":
        # Fallback: create the dispatch explicitly through the server API.
        # Best effort — a failure still returns the joinable token (the call
        # degrades to the legacy console-rule behavior, never to an error).
        try:
            lkapi = api.LiveKitAPI(livekit_url, api_key, api_secret)
            try:
                await lkapi.agent_dispatch.create_dispatch(
                    api.CreateAgentDispatchRequest(room=room, agent=voice_agent_name)
                )
                dispatch_mode = "explicit-api"
            finally:
                await lkapi.aclose()
        except Exception as exc:
            logger.warning("explicit agent dispatch failed for room %s: %s", room, exc)

    return JSONResponse(content={
        "server_url": livekit_url,
        "token": token,
        "room": room,
        "identity": identity,
        "agent_dispatch": dispatch_mode,
        "owner_binding_status": "issued" if owner_session else "unavailable" if owner_verified else "anonymous",
        **({"owner_session_id": owner_session["session_id"], "owner_session_expires_at": str(owner_session["expires_at"])}
           if owner_session else {}),
    }, headers=_PRIVATE_HISTORY_HEADERS)


def _voice_owner_signing_key() -> str:
    """Dedicated server/worker secret; never reuse or disclose the owner key."""
    # Default-off at the API too, including the legacy explicit-key token
    # path and already-issued worker assertions. The worker has its own gate.
    if os.getenv("FRIDAY_OWNER_VOICE_ISSUANCE_ENABLED") != "1":
        return ""
    key = os.getenv("FRIDAY_VOICE_BRIDGE_SIGNING_KEY", "")
    return key if key and key != _control_secret() else ""


@app.post("/api/livekit/owner-issuance")
async def exchange_owner_voice_issuance(request: Request):
    """Explicit owner-key exchange for a new, 30-second voice-only control session."""
    await _require_private_history_access(request, Response())
    from friday.voice.owner_session import usable_voice_signing_key
    from friday.voice.voice_issuance import voice_issuance, VoiceIssuanceDenied
    if (os.getenv("FRIDAY_OWNER_VOICE_ISSUANCE_ENABLED") != "1"
            or not usable_voice_signing_key(_voice_owner_signing_key())):
        raise HTTPException(503, detail="Private voice issuance is unavailable.",
                            headers=_PRIVATE_HISTORY_HEADERS)
    try:
        issued = voice_issuance.issue(explicit_owner_verified=True)
    except VoiceIssuanceDenied:
        raise HTTPException(503, detail="Private voice issuance unavailable.",
                            headers=_PRIVATE_HISTORY_HEADERS) from None
    return JSONResponse(issued, headers=_PRIVATE_HISTORY_HEADERS)


def _dedicated_voice_browser_credentials(request: Request):
    from friday.voice.voice_issuance import VOICE_CONTROL_HEADER, VOICE_ISSUE_HEADER
    if not _origin_allowed(request.headers.get("origin", "").strip(), request):
        raise HTTPException(403, detail="Origin not permitted.", headers=_PRIVATE_HISTORY_HEADERS)
    if any(header in request.headers for header in (
        "x-friday-api-key", "authorization", "x-friday-control-token",
        "x-friday-owner-read-token",
    )):
        raise HTTPException(403, detail="Voice issuance accepts only dedicated credentials.",
                            headers=_PRIVATE_HISTORY_HEADERS)
    return request.headers.get(VOICE_ISSUE_HEADER, ""), request.headers.get(VOICE_CONTROL_HEADER, "")


@app.post("/api/livekit/owner-token")
async def consume_owner_voice_issuance(request: Request):
    from friday.voice.owner_session import usable_voice_signing_key
    from friday.voice.voice_issuance import voice_issuance, VoiceIssuanceDenied, VOICE_ISSUE_AUDIENCE
    ticket, control = _dedicated_voice_browser_credentials(request)
    if (os.getenv("FRIDAY_OWNER_VOICE_ISSUANCE_ENABLED") != "1"
            or not usable_voice_signing_key(_voice_owner_signing_key())):
        raise HTTPException(503, detail="Private voice issuance is unavailable.",
                            headers=_PRIVATE_HISTORY_HEADERS)
    try:
        voice_issuance.consume(ticket, control, audience=VOICE_ISSUE_AUDIENCE)
    except VoiceIssuanceDenied:
        raise HTTPException(401, detail="Voice issuance expired, revoked or invalid.",
                            headers=_PRIVATE_HISTORY_HEADERS) from None
    # Server chooses the unpredictable room and immutable participant metadata;
    # no caller-supplied room, identity, role or owner flag crosses this boundary.
    return await _mint_livekit_room("friday", "owner", owner_verified=True, require_owner=True)


@app.delete("/api/livekit/owner-issuance")
async def revoke_owner_voice_issuance(request: Request):
    from friday.voice.voice_issuance import voice_issuance, VoiceIssuanceDenied
    ticket, control = _dedicated_voice_browser_credentials(request)
    try:
        voice_issuance.revoke(ticket, control)
    except VoiceIssuanceDenied:
        raise HTTPException(401, detail="Voice issuance expired, revoked or invalid.",
                            headers=_PRIVATE_HISTORY_HEADERS) from None
    return JSONResponse({"revoked": True}, headers=_PRIVATE_HISTORY_HEADERS)


@app.delete("/api/livekit/owner-session/{session_id}")
async def revoke_owner_voice_session(session_id: str, request: Request):
    from friday.voice.owner_session import voice_owner_sessions
    await _require_private_history_access(request, Response())
    return JSONResponse(content={"revoked": voice_owner_sessions.revoke(session_id)}, headers=_PRIVATE_HISTORY_HEADERS)


@app.get("/api/agents")
async def list_agents() -> list[dict[str, Any]]:
    """Expose the FRIDAY Universe specialist agents with live health and latency."""
    statuses = await fleet_client.get_all_statuses()
    return [
        {
            "id": s.id,
            "name": s.name,
            "role": s.role,
            "icon": s.icon,
            "status": s.status,
            "latency_ms": s.latency_ms,
            "desc": s.details,
            "endpoint": s.endpoint,
        }
        for s in statuses
    ]


@app.post("/api/agents/{agent_id}/task")
async def run_agent_task(
    agent_id: str,
    req: AgentTaskRequest,
    _: None = Depends(_require_control_access),
) -> dict[str, Any]:
    """Dispatch one typed task to one specialist and report receipt-verified state.

    This is the dashboard's per-agent control path. It delegates to the same
    autonomous controller entry point that a "tell <agent> to …" command uses, so
    both routes share one set of contracts, circuit breakers and evidence rules.
    """
    from friday.autonomous.controller import FLEET_AGENTS

    target = (agent_id or "").strip().lower()
    if target not in FLEET_AGENTS:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown agent '{agent_id}'. Known agents: {', '.join(sorted(FLEET_AGENTS))}.",
        )
    directive = (req.directive or "").strip()
    if not directive:
        raise HTTPException(status_code=422, detail="A directive is required.")
    result = await autonomous_controller.execute_agent_control(target, directive)
    meta = result.get("metadata") or {}
    if meta.get("refused"):
        return JSONResponse(status_code=403, content=result)
    return result


@app.get("/api/agents/status")
async def get_agents_status() -> dict[str, Any]:
    """Return a fresh peer capability snapshot from each agent's /health (pre-contract peers: reachability only), not task-level verification."""
    # TASK-REL-007D: respect the 4s probe cache (the background supervision
    # loop force-refreshes it continuously) — force-refreshing here made
    # every console poll re-probe all nine agents and flapped the UI's
    # connectivity indicator whenever a sweep ran long.
    statuses = await fleet_client.get_all_statuses()
    status_counts = {
        status: sum(1 for agent_status in statuses if agent_status.status == status)
        for status in ("ONLINE", "REACHABLE", "DEGRADED", "UNREACHABLE", "OFFLINE")
    }
    # Nine specialists are expected (Inference, Memora, Stratex, IntelX, Futuris,
    # Cortex, Forge, Sentinel, VyralX). The count used to be hard-coded to eight,
    # so a fully reachable fleet still reported "degraded".
    expected_agents = len(CANONICAL_INTERNAL_MESH_URLS)
    all_agents_reported = len(statuses) == expected_agents
    overall_ok = all_agents_reported and status_counts["ONLINE"] == expected_agents
    return {
        "status": "ok" if overall_ok else "degraded",
        "scope": "health_capability_report",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent_count": len(statuses),
        "status_counts": status_counts,
        "agents": [s.__dict__ for s in statuses],
        "note": "Capability reports from /health do not verify agent task execution, data persistence, or event delivery.",
    }


# TASK-P22-152: per-agent health proxy (gateway route fix). FRIDAY's own
# /health and /api/health never had a per-agent sibling: /forge/health on
# :10000 answered 404 (cp1 diagnosis) while direct :8006/health answered
# 200. These routes proxy GET {agent}/health to the agent's own /health
# using the same canonical mesh map the supervision loop and
# /api/agents/status use — known agents only, so the proxy can never be
# steered at an arbitrary URL. Upstream status + body pass through
# verbatim; a peer that does not answer gets an honest 502/504, never a
# synthesized healthy.
_AGENT_HEALTH_PROXY_TIMEOUT_SECONDS = 10.0


@app.api_route("/{agent}/health", methods=["GET", "HEAD"])
async def get_agent_health(request: Request, agent: str) -> Response:
    """Proxy one agent's /health through the :10000 gateway (TASK-P22-152).

    Known agents only (CANONICAL_INTERNAL_MESH_URLS) — unknown names 404.
    The upstream status code and body are returned verbatim: a 200 means
    the agent itself said healthy, a 503 means the agent itself said
    degraded. Timeouts surface as 504, unreachable peers as 502.
    HEAD mirrors GET without a body (same as /health + /api/health).
    No auth headers are forwarded: the agents' /health endpoints answer
    200 unauthenticated (cp1 live probes), and a peer that does demand
    auth answers 401 — which passes through verbatim, honestly.
    """
    agent_id = agent.strip().lower()
    base_url = CANONICAL_INTERNAL_MESH_URLS.get(agent_id)
    if base_url is None:
        raise HTTPException(
            status_code=404,
            detail=(
                f"unknown agent '{agent_id}'; known agents: "
                + ", ".join(sorted(CANONICAL_INTERNAL_MESH_URLS))
            ),
        )
    started = time.monotonic()
    try:
        client = fleet_client.get_shared_client()
        url = f"{base_url}/health"
        if request.method == "HEAD":
            upstream = await client.head(
                url, timeout=_AGENT_HEALTH_PROXY_TIMEOUT_SECONDS
            )
        else:
            upstream = await client.get(
                url, timeout=_AGENT_HEALTH_PROXY_TIMEOUT_SECONDS
            )
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail=(
                f"agent '{agent_id}' health probe timed out after "
                f"{_AGENT_HEALTH_PROXY_TIMEOUT_SECONDS:g}s"
            ),
        ) from None
    except httpx.TransportError:
        raise HTTPException(
            status_code=502,
            detail=f"agent '{agent_id}' unreachable: connection failed",
        ) from None
    latency_ms = int((time.monotonic() - started) * 1000)
    logger.debug(
        "agent health proxy: %s %s -> HTTP %s in %sms",
        request.method,
        agent_id,
        upstream.status_code,
        latency_ms,
    )
    if request.method == "HEAD":
        return Response(status_code=upstream.status_code)
    content_type = (
        upstream.headers.get("content-type", "application/json").split(";")[0].strip()
        or "application/json"
    )
    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        media_type=content_type,
    )


@app.get("/api/agents/supervision")
async def get_agents_supervision() -> dict[str, Any]:
    """Report the background peer poll snapshot without implying task-level health."""
    now = datetime.now(timezone.utc)
    completed = fleet_supervision_state.get("last_completed_at")
    age_seconds = None
    if completed:
        try:
            completed_at = datetime.fromisoformat(completed)
            age_seconds = max(0, int((now - completed_at).total_seconds()))
        except (TypeError, ValueError):
            age_seconds = None
    agents = fleet_supervision_state.get("agents", [])
    status_counts = {
        status: sum(1 for agent_status in agents if agent_status.get("status") == status)
        for status in ("ONLINE", "DEGRADED", "OFFLINE")
    }
    snapshot_is_fresh = age_seconds is not None and age_seconds <= FLEET_SUPERVISION_INTERVAL_SECONDS * 2
    expected_agents = len(CANONICAL_INTERNAL_MESH_URLS)
    all_agents_reported = len(agents) == expected_agents
    overall_ok = (
        fleet_supervision_state.get("running")
        and snapshot_is_fresh
        and all_agents_reported
        and status_counts["ONLINE"] == expected_agents
        and fleet_supervision_state.get("last_error") is None
    )
    return {
        "status": "ok" if overall_ok else "degraded",
        "scope": "health_capability_report",
        "checked_at": completed,
        "snapshot_age_seconds": age_seconds,
        "interval_seconds": FLEET_SUPERVISION_INTERVAL_SECONDS,
        "last_error": fleet_supervision_state.get("last_error"),
        "agent_count": len(agents),
        "status_counts": status_counts,
        "agents": agents,
        "memora_event_consumer": dict(memora_event_state),
        "note": "Capability reports from /health do not verify agent task execution, data persistence, or event delivery.",
    }


@app.get("/api/memory/browser", dependencies=[Depends(_require_private_history_access)])
async def get_memory_browser(_: None = Depends(_require_origin_gate)) -> dict[str, Any]:
    """Checklist B12: what-FRIDAY-knows browser — the owner's memory, visible.

    Read-only view of the live Memora store for the dashboard: the most
    recent ACTIVE memories with their importance tier (B8 scoring), plus a
    tier/summary breakdown. Nothing is editable here — forget/correct stay
    chat commands with their audit trails. Honest empties: an unreachable
    store returns status "unreachable", never a fabricated list.
    """
    from friday.memory.importance import score_importance
    from friday.memory.memora_client import memora_client as _mem

    try:
        rows = _mem.recent_memories("friday", limit=100) or []
    except Exception as exc:
        return {"status": "unreachable", "error": type(exc).__name__, "memories": [], "summary": {}}

    memories: list[dict[str, Any]] = []
    tier_counts = {"pinned": 0, "normal": 0, "trivial": 0, "other": 0}
    for row in rows:
        text = str(row.get("content_text", "") or "").strip()
        if not text:
            continue
        verdict = score_importance(text)
        tier = verdict.tier if verdict.tier in tier_counts else "other"
        tier_counts[tier] = tier_counts.get(tier, 0) + 1
        created = str(row.get("created_at", "") or "")
        memories.append(
            {
                "id": str(row.get("id") or row.get("memory_id") or ""),
                "text": text[:300],
                "tier": tier,
                "score": round(verdict.score, 2),
                "category": str((row.get("provenance") or {}).get("category", "") if isinstance(row.get("provenance"), dict) else ""),
                "created_at": created,
                "active_goal": text.startswith("GOAL (active):"),
            }
        )
    return {
        "status": "ok",
        "count": len(memories),
        "memories": memories,
        "summary": {
            "tiers": tier_counts,
            "active_goals": sum(1 for m in memories if m["active_goal"]),
        },
    }


@app.get("/api/agents/live")
async def get_agents_live(request: Request, _: None = Depends(_require_origin_gate)) -> dict[str, Any]:
    """Checklist D12: per-agent 'what is each agent doing RIGHT NOW' surface.

    Combines the supervision snapshot's peer reachability with the unified
    task ledger (TaskRecordStore — the same store the task router and
    dispatch bus write into, and the source of the C14 chat receipts):
    - ``in_flight``: the newest record still in submitted/assigned/dispatched
      — real work under way, with its ledger status and start time;
    - ``last_outcome``: the newest terminal record (completed/failed/
      routing_failed) with its terminal time;
    - nothing is ever synthesized: an agent with no records says so
      (``total_records: 0``) and is never dressed up as busy.
    """
    # Anonymous status retains reachability, counts and lifecycle state but
    # never exposes owner-entered descriptions or identifiers. Legacy session
    # tokens are not proof of ownership; they can be minted keylessly.
    expected = _control_secret()
    supplied = request.headers.get("x-friday-api-key", "").strip()
    authorization = request.headers.get("authorization", "")
    if not supplied and authorization.lower().startswith("bearer "):
        supplied = authorization[7:].strip()
    private_details_visible = bool(
        supplied and _control_secret_is_usable(expected)
        and hmac.compare_digest(supplied.encode("utf-8"), expected.encode("utf-8"))
    )
    records_store = None
    try:
        from friday_core.task_records import get_shared_task_records

        records_store = get_shared_task_records()
    except Exception as exc:
        logger.debug(f"task ledger unavailable for /api/agents/live: {exc}")

    supervision_agents = fleet_supervision_state.get("agents", [])
    per_agent_reach: dict[str, dict[str, Any]] = {}
    for agent in supervision_agents:
        agent_id = str(agent.get("id") or agent.get("name") or "").strip().lower()
        if agent_id:
            per_agent_reach[agent_id] = agent

    latest_by_agent: dict[str, dict[str, Any]] = {}
    ledger_total = 0
    if records_store is not None:
        try:
            all_records = records_store.list()
            ledger_total = len(all_records)
            for record in all_records:
                owner = (record.owner_agent or "").strip().lower()
                if not owner:
                    continue
                current = latest_by_agent.get(owner)
                if current is None or record.updated_at >= current.updated_at:
                    latest_by_agent[owner] = record
        except Exception as exc:
            logger.debug(f"task ledger read failed for /api/agents/live: {exc}")

    agents_now: list[dict[str, Any]] = []
    for agent_id, endpoint in CANONICAL_INTERNAL_MESH_URLS.items():
        reach = per_agent_reach.get(agent_id, {})
        entry: dict[str, Any] = {
            "id": agent_id,
            "reachability": str(reach.get("status") or "unknown"),
            "latency_ms": reach.get("latency_ms"),
            "last_checked": reach.get("last_checked"),
            "in_flight": None,
            "last_outcome": None,
            "total_records": 0,
        }
        record = latest_by_agent.get(agent_id)
        if record is not None:
            entry["total_records"] = 1  # latest known; per-agent count follows
            try:
                entry["total_records"] = len(records_store.list(agent=agent_id))
            except Exception:
                pass
            shared = {"status": record.status}
            if private_details_visible:
                shared.update(task_id=record.task_id, description=record.description)
            if record.status in {"submitted", "assigned", "dispatched"}:
                entry["in_flight"] = {
                    **shared,
                    "since": datetime.fromtimestamp(
                        record.created_at, tz=timezone.utc
                    ).isoformat(),
                }
            else:
                entry["last_outcome"] = {
                    **shared,
                    "at": datetime.fromtimestamp(
                        record.updated_at, tz=timezone.utc
                    ).isoformat(),
                }
        agents_now.append(entry)

    in_flight_count = sum(1 for a in agents_now if a["in_flight"])
    return {
        "status": "ok",
        "scope": "reachability_plus_task_ledger",
        "private_details_visible": private_details_visible,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "ledger_total": ledger_total,
        "in_flight_count": in_flight_count,
        "agents": agents_now,
        "note": (
            "in_flight reflects the unified task ledger (router+dispatch bus); "
            "an agent with zero records has done no tracked work since service start."
        ),
    }


@app.get("/api/agents/usage")
async def get_agents_usage(_: None = Depends(_require_origin_gate)) -> dict[str, Any]:
    """Checklist F3 (batch 7, ZAI Agent 2): per-agent usage dashboard + rate-limit guard.

    Reports today's per-agent call/token counts against the free-tier limits,
    flags agents above the soft-warning (80%) or hard-stop (100%) thresholds,
    and surfaces the F12 forecast accuracy summary (logged predictions scored
    at horizon end). Read-only — never mutates the counters.
    """
    from friday.proactive.market_watch import forecast_store, usage_tracker

    usage = usage_tracker.today_summary()
    guard = usage_tracker.rate_limit_guard()
    forecasts = forecast_store.summary()
    return {
        "date": usage["date"],
        "totals": usage["totals"],
        "agents": usage["agents"],
        "limits": usage["limits"],
        "rate_limit_guard": guard,
        "forecasts": forecasts,
        "note": (
            "Free-first gateway counters (per-agent, today IST). Soft-warning at "
            "80% of the free tier, hard-stop at 100%. Forecast accuracy is logged "
            "predictions scored at horizon end (F12)."
        ),
    }


@app.get("/api/owner/preferences", dependencies=[Depends(_require_private_history_access)])
async def get_owner_preferences(_: None = Depends(_require_origin_gate)) -> dict[str, Any]:
    """Checklist D17 (batch 8, ZAI Agent 2): owner preferences dashboard.

    Returns the owner-tunable knobs the UI and scheduled passes read: name,
    timezone, briefing time, notification channels, voice personality, accent
    locale. Defaults are explicit — every field has one, and the API returns
    them when unset. Read-only here; updates go through POST below.
    """
    from friday.core.owner_preferences import owner_preferences

    return owner_preferences.get()


@app.post("/api/owner/preferences", dependencies=[Depends(_require_private_history_access)])
async def update_owner_preferences(
    payload: dict[str, Any] = Body(default={}),
    _: None = Depends(_require_origin_gate),
) -> dict[str, Any]:
    """Checklist D17 (batch 8, ZAI Agent 2): update owner preferences (partial).

    Unknown keys are ignored; type mismatches are coerced to the default type;
    an invalid ``briefing_time`` (not HH:MM) is ignored (the default stays).
    Returns the full merged preferences after the update.
    """
    from friday.core.owner_preferences import owner_preferences

    return owner_preferences.update(payload or {})


# --- TASK-FRD-058: RSVP speed-reading aid ---------------------------------
# The reading surface is FRIDAY/src/friday/api/rsvp.html (served as
# /static/rsvp.html by the /static mount). These routes are its backend:
# start a session from pasted text or an article URL, control it, and
# read its state. All three are origin-gated like the owner-preferences
# routes: sessions are local JSON files with no fleet or system effect,
# so the control-token tier (fleet/system actions) does not apply.


@app.post("/api/rsvp/start", dependencies=[Depends(_require_private_history_access)])
async def rsvp_start(
    payload: dict[str, Any] = Body(default={}),
    _: None = Depends(_require_origin_gate),
) -> dict[str, Any]:
    """Start an RSVP reading session from pasted text or an article URL.

    Body: {text?, url?, wpm?, title?}. Returns the session (id, word
    count, rate, position) or {"ok": false, "error": ...}.
    """
    from friday.workflows import rsvp

    return rsvp.create_session(
        (payload or {}).get("text"),
        url=(payload or {}).get("url"),
        wpm=(payload or {}).get("wpm", rsvp.DEFAULT_WPM),
        title=(payload or {}).get("title", ""),
    )


@app.post("/api/rsvp/control", dependencies=[Depends(_require_private_history_access)])
async def rsvp_control(
    payload: dict[str, Any] = Body(default={}),
    _: None = Depends(_require_origin_gate),
) -> dict[str, Any]:
    """Pause, resume, change rate, or jump within an RSVP session.

    Body: {session_id, action, wpm?, position?}. Actions: pause, resume,
    set_rate, jump. Returns the session state or an honest error.
    """
    from friday.workflows import rsvp

    payload = payload or {}
    return rsvp.control_session(
        str(payload.get("session_id", "")),
        action=str(payload.get("action", "")),
        wpm=payload.get("wpm"),
        position=payload.get("position"),
    )


@app.get("/api/rsvp/status/{session_id}", dependencies=[Depends(_require_private_history_access)])
async def rsvp_status(
    session_id: str, _: None = Depends(_require_origin_gate)
) -> dict[str, Any]:
    """Progress of an RSVP session, plus its current word."""
    from friday.workflows import rsvp

    progress = rsvp.session_progress(session_id)
    if not progress.get("ok"):
        return progress
    word = rsvp.current_word(session_id)
    progress["current_word"] = word.get("word", "") if word.get("ok") else ""
    return progress


@app.get("/api/rsvp/session/{session_id}", dependencies=[Depends(_require_private_history_access)])
async def rsvp_session(
    session_id: str, _: None = Depends(_require_origin_gate)
) -> dict[str, Any]:
    """Full RSVP session, words included, for the reading surface."""
    from friday.workflows import rsvp

    return rsvp.get_session(session_id)


@app.get("/api/voice/diagnostics")
async def get_voice_diagnostics(_: None = Depends(_require_origin_gate)) -> dict[str, Any]:
    """Checklist E7 (batch 8, ZAI Agent 2): voice session diagnostics surface.

    Reports the last voice session's connection quality, round-trip latency,
    packet loss, reconnect count, and the configured voice/accent settings.
    Honest when no session has run yet (zero counters, not invented metrics).

    Voice truth fix (2026-11-13, ZAI Agent 2): the live-chain probe proved the
    old worker joined LiveKit and went SILENTLY mute (dead key, zero audio
    frames). The cloud worker now writes a heartbeat file
    (data/voice_worker_status.json) naming its speech provider and state; it
    is merged here so the console dock can tell the owner WHY the line is
    down instead of presenting dead air.
    """
    from friday.core.owner_preferences import owner_preferences

    prefs = owner_preferences.get()
    diag = _voice_diagnostics_state.copy()

    worker: dict[str, Any] | None = None
    try:
        from pathlib import Path as _P

        _status_path = _P(__file__).resolve().parents[3] / "data" / "voice_worker_status.json"
        if _status_path.is_file():
            import json as _json

            _raw = _json.loads(_status_path.read_text(encoding="utf-8"))
            if isinstance(_raw, dict) and _raw.get("updated_at"):
                worker = _raw
    except Exception as _exc:
        logger.debug(f"voice worker heartbeat unreadable: {_exc}")

    return {
        "last_session": diag,
        "worker": worker,
        "configured": {
            "voice_personality": prefs["voice_personality"],
            "accent_locale": prefs["accent_locale"],
            "notify_voice": prefs["notify_voice"],
        },
        "note": (
            "Voice session diagnostics (E7): counters are zero until the first "
            "session. Quality is the LiveKit-reported RTT; reconnect count is "
            "the auto-reconnect attempts (E3). Unset = no session yet, not a "
            "fabricated 'good' reading. 'worker' is the speech-provider "
            "heartbeat written by the LiveKit worker process."
        ),
    }


@app.get("/api/doctor")
async def get_system_diagnostics(_: None = Depends(_require_control_access)) -> dict[str, Any]:
    """TASK-DIAG-001 (2026-11-12): the REAL FridayDoctor subsystem report.

    Runs the same twelve-component probe the chat "run diagnostics" fast path
    and the CLI doctor use, and returns it for the SYSTEM tab. Sits at
    /api/doctor (the CLI command's name) because /api/diagnostics already
    serves the HUD's live telemetry stream. Control-access protected (like
    /api/memory/browser): it names configuration internals. Every status is a
    measurement — an untestable component is UNAVAILABLE/CONFIGURED, never
    'healthy'. Probe failure is an honest 500, not a fabricated green report.
    """
    from friday.core.doctor import FridayDoctor

    try:
        doctor = FridayDoctor(settings=get_settings())
        report = doctor.run_full_diagnostics()
        return {
            "success": True,
            **report.to_dict(),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Diagnostics run failed: {type(exc).__name__}")


@app.post("/api/voice/diagnostics/report")
async def report_voice_diagnostics(
    payload: dict[str, Any] = Body(default={}),
    _: None = Depends(_require_origin_gate),
) -> dict[str, Any]:
    """Checklist E7 (batch 8, ZAI Agent 2): the VoiceCall component reports
    its final session metrics here on disconnect. Stored in process memory
    (the SYSTEM tab reads it via GET /api/voice/diagnostics). Never invents
    metrics — what the client reports is what the dashboard shows."""
    global _voice_diagnostics_state
    if not isinstance(payload, dict):
        payload = {}
    _voice_diagnostics_state = {
        "session_id": str(payload.get("session_id") or ""),
        "started_at": str(payload.get("started_at") or ""),
        "ended_at": str(payload.get("ended_at") or ""),
        "duration_sec": int(payload.get("duration_sec") or 0),
        "rtt_ms": payload.get("rtt_ms") if isinstance(payload.get("rtt_ms"), (int, float)) else None,
        "packet_loss_pct": payload.get("packet_loss_pct") if isinstance(payload.get("packet_loss_pct"), (int, float)) else None,
        "reconnect_count": int(payload.get("reconnect_count") or 0),
        "quality": str(payload.get("quality") or "unknown"),
    }
    return {"stored": True, "session_id": _voice_diagnostics_state["session_id"]}


@app.get("/api/status/public")
async def get_public_status() -> dict[str, Any]:
    """Checklist H7 (batch 8, ZAI Agent 2): public status/uptime summary.

    No origin gate (public). Returns the fleet's per-agent reachability + the
    site-sweep results + an honest overall status. Never invents a 'green'
    when an agent is unreachable — that agent shows 'degraded'/'unreachable'.
    """
    fleet = fleet_supervision_state.get("agents", [])
    agents = []
    healthy = 0
    for a in fleet:
        status = str(a.get("status") or "unknown").upper()
        if status in {"ONLINE", "REACHABLE"}:
            healthy += 1
        agents.append({
            "id": a.get("id"),
            "name": a.get("name"),
            "role": a.get("role"),
            "status": status,
            "latency_ms": a.get("latency_ms"),
            "last_checked": a.get("last_checked"),
        })
    overall = "operational" if healthy == len(agents) and agents else (
        "degraded" if healthy > 0 else "major-outage"
    )
    return {
        "overall": overall,
        "healthy_agents": healthy,
        "total_agents": len(agents),
        "agents": agents,
        "checked_at": datetime.now(OWNER_TZ).isoformat(),
        "note": (
            "Public status (H7): every agent status is the real probe result, never "
            "invented. 'degraded' = some agents unreachable; 'major-outage' = none "
            "reachable. The status page refreshes every 60s."
        ),
    }


@app.get("/api/autonomous/status")
async def get_autonomous_status() -> dict[str, Any]:
    """Expose real-time state of the autonomous execution and recovery subsystem."""
    return autonomous_controller.get_status()


@app.post("/api/autonomous/toggle")
async def toggle_autonomous_mode(_: None = Depends(_require_control_access)) -> dict[str, Any]:
    """Toggle runtime-only Autonomous Mode and expose the active authorization settings."""
    new_state = autonomous_controller.toggle()
    current = autonomous_controller.get_status()
    # Start/stop the autonomous daemon
    if new_state:
        await autonomous_daemon.start()
    else:
        await autonomous_daemon.stop()
    return {
        "status": "ok",
        "autonomous_mode": new_state,
        "full_access_mode": current["full_access_mode"],
        "sensitive_actions_auto_approved": current["sensitive_actions_auto_approved"],
        "autonomous_mode_persistence": "runtime_only",
    }


@app.post("/api/autonomous/repair")
async def trigger_autonomous_repair(_: None = Depends(_require_control_access)) -> dict[str, Any]:
    """Trigger an immediate autonomous self-healing and diagnostic sweep."""
    return await autonomous_controller.execute_self_repair()


class AutonomousGoalRequest(BaseModel):
    """Submit a goal for autonomous execution."""
    goal: str
    priority: int = 0
    metadata: dict[str, Any] | None = None


@app.post("/api/autonomous/goals")
async def submit_autonomous_goal(
    req: AutonomousGoalRequest,
    _: None = Depends(_require_control_access),
) -> dict[str, Any]:
    """Submit a new goal for autonomous execution."""
    if not req.goal or not req.goal.strip():
        raise HTTPException(status_code=400, detail="goal must not be empty")
    goal = autonomous_daemon.submit_goal(req.goal, req.priority, req.metadata)
    # An explicitly submitted goal is the owner asking for work now. If the
    # daemon worker is not alive (fresh restart, autonomy toggled off), start it
    # so the goal cannot sit in the queue forever.
    if not autonomous_daemon.is_running:
        await autonomous_daemon.start()
    return {
        # The literal "ok" here was silently overwritten by the real status
        # below (duplicate dict key) — keep only the honest value.
        "goal_id": goal.id,
        "goal": goal.goal,
        "priority": goal.priority,
        "status": goal.status,
    }


@app.get("/api/autonomous/daemon")
async def get_autonomous_daemon_status(
    _: None = Depends(_require_control_access),
) -> dict[str, Any]:
    """Get the autonomous daemon status and goal queue."""
    return autonomous_daemon.get_status()


@app.get("/api/autonomous/goals/{goal_id}")
async def get_autonomous_goal(
    goal_id: str,
    _: None = Depends(_require_control_access),
) -> dict[str, Any]:
    """Return one goal with its human summary and per-agent step pipeline.

    The dashboard polls this while work runs so the owner can watch each
    specialist move from pending to running to finished.
    """
    payload = autonomous_daemon.get_goal(goal_id)
    if payload is None:
        raise HTTPException(status_code=404, detail="No goal with that reference is on record.")
    return payload


@app.post("/api/autonomous/decompose")
async def decompose_goal_autonomous(
    goal: str,
    _: None = Depends(_require_control_access),
) -> dict[str, Any]:
    """Decompose a complex goal into executable sub-tasks without executing.

    Checklist I7: this is the ONE live registration of this route. A second,
    unauthenticated shadow handler used to be registered further down; the
    first registration always won in Starlette, so the duplicate only caused
    the route-truthfulness failure and confusion. ``plan_id`` is the
    controller's real stable id (``plan_<ms>``), not the Python memory
    address the old handler returned.
    """
    plan = enhanced_controller.decompose_goal(goal)
    return {
        "status": "ok",
        "plan_id": plan.plan_id,
        "goal": plan.goal,
        "subtasks": [
            {
                "id": st.id,
                "description": st.description,
                "agent": st.agent,
                "dependencies": st.dependencies,
            }
            for st in plan.subtasks
        ],
        "total_subtasks": plan.total_subtasks,
    }


@app.get("/api/autonomous/plans")
async def get_autonomous_plans(
    _: None = Depends(_require_control_access),
) -> dict[str, Any]:
    """Get active and recent execution plans."""
    active = enhanced_controller.get_active_plan()
    history = enhanced_controller.get_execution_history(10)
    return {
        "active_plan": {
            "goal": active.goal,
            "status": active.status,
            "progress": active.get_progress(),
            "subtasks": [
                {
                    "id": st.id,
                    "description": st.description,
                    "agent": st.agent,
                    "status": st.status,
                }
                for st in active.subtasks
            ],
        } if active else None,
        "history": history,
    }


@app.post("/api/autonomous/agent-health")
async def check_autonomous_agent_health(
    _: None = Depends(_require_control_access),
) -> dict[str, Any]:
    """Check health of all agents in the fleet."""
    return await enhanced_controller.check_agent_health()


# ── Gated self-repair pipeline (Phase E1) ────────────────────────────────
# Every mutating step below is behind _require_control_access, and additionally
# behind the gate's own rules: no step can reach a working tree without a
# fingerprint-bound, single-use owner approval that survived a Sentinel review.

_self_repair_repo = os.getenv("FRIDAY_SELF_REPAIR_REPO", "").strip()
_self_repair_gate = SelfRepairGate(
    GitRepairApplier(_self_repair_repo) if _self_repair_repo else None
)


class ReflexRunRequest(BaseModel):
    """Which incident classes to examine; empty means all of them."""

    scope: str = ""


class RepairProposalRequest(BaseModel):
    repo_path: str = ""
    branch: str
    base_commit: str
    target_file: str
    original_snippet: str
    replacement_snippet: str
    rationale: str
    proposed_by: str = "forge"
    test_evidence: dict[str, Any] = {}


class RepairDecisionRequest(BaseModel):
    actor: str
    approve: bool = True


class SignedReviewRequest(BaseModel):
    """A Sentinel review document, carried verbatim.

    Accepts the signed document either as the body itself or wrapped in
    ``{"review": {...}}``, so the sender does not have to reshape its own output.
    """

    document: dict[str, Any]


@app.post("/api/self-repair/proposals")
async def propose_repair(
    req: RepairProposalRequest, _: None = Depends(_require_control_access)
) -> dict[str, Any]:
    """File a repair proposal. Evidence-free proposals are refused, not stored as ready."""
    record, receipt = _self_repair_gate.propose(
        RepairProposal(
            repo_path=req.repo_path or _self_repair_repo,
            branch=req.branch,
            base_commit=req.base_commit,
            target_file=req.target_file,
            original_snippet=req.original_snippet,
            replacement_snippet=req.replacement_snippet,
            rationale=req.rationale,
            proposed_by=req.proposed_by,
            test_evidence=req.test_evidence,
        )
    )
    return {"record": record.as_dict(), "receipt": receipt.as_dict()}


@app.post("/api/self-repair/{patch_id}/review")
async def review_repair(
    patch_id: str, req: SignedReviewRequest, _: None = Depends(_require_control_access)
) -> dict[str, Any]:
    """File Sentinel's review.

    The request body is the signed review document itself, not a claim about who
    reviewed. The gate verifies the HMAC, so this endpoint cannot be used to
    assert a review that Sentinel did not actually sign.
    """
    receipt = _self_repair_gate.record_review(patch_id, req.document)
    return {"receipt": receipt.as_dict(), "record": _describe(_self_repair_gate, patch_id)}


@app.post("/api/self-repair/{patch_id}/owner-decision")
async def owner_decision(
    patch_id: str, req: RepairDecisionRequest, _: None = Depends(_require_control_access)
) -> dict[str, Any]:
    """Record the owner's decision. Agent identities are refused by the gate."""
    receipt = _self_repair_gate.record_owner_decision(
        patch_id, approver=req.actor, approve=req.approve
    )
    return {"receipt": receipt.as_dict(), "record": _describe(_self_repair_gate, patch_id)}


@app.post("/api/self-repair/{patch_id}/apply")
async def apply_repair(patch_id: str, _: None = Depends(_require_control_access)) -> dict[str, Any]:
    """Apply an approved repair. Refused without a live, unconsumed, matching approval."""
    receipt = _self_repair_gate.apply(patch_id)
    return {"receipt": receipt.as_dict(), "record": _describe(_self_repair_gate, patch_id)}


@app.post("/api/self-repair/{patch_id}/rollback")
async def rollback_repair(patch_id: str, _: None = Depends(_require_control_access)) -> dict[str, Any]:
    """Revert an applied repair as its own auditable commit."""
    receipt = _self_repair_gate.rollback(patch_id)
    return {"receipt": receipt.as_dict(), "record": _describe(_self_repair_gate, patch_id)}


# Declared before ``/{patch_id}`` on purpose. FastAPI matches in registration
# order, so a literal segment registered after a catch-all is unreachable - it
# would be read as a patch id and answered with ``{"found": false}``.
@app.get("/api/self-repair/autonomous")
async def autonomous_repair_status() -> dict[str, Any]:
    """Report what the unattended loop is configured to do and last did.

    Unauthenticated on purpose, and read-only: an owner deciding whether to trust
    this loop should not have to hold a control key to find out whether it has
    ever run. It names the environment keys that are missing, so ``NOT_CONFIGURED``
    here names the thing to set rather than only refusing.
    """
    return repair_loop.status()


@app.get("/api/self-repair/{patch_id}")
async def repair_status(patch_id: str, _: None = Depends(_require_control_access)) -> dict[str, Any]:
    """Return the full receipt trail for one repair."""
    return {"record": _describe(_self_repair_gate, patch_id)}


def _describe(gate: SelfRepairGate, patch_id: str) -> dict[str, Any]:
    record = gate.get(patch_id)
    if record is None:
        return {"found": False, "patch_id": patch_id}
    return {"found": True, **record.as_dict()}


# ── Unattended repair passes (Phase F2) ─────────────────────────────────
# The trigger above runs on an interval inside the service process. This is how
# a pass is asked for now instead of at the next interval. It cannot approve or
# apply: the trigger stops at the owner gate by design, and the type of the gate
# client enforces it.


@app.post("/api/self-repair/autonomous/run")
async def run_autonomous_repair_now(_: None = Depends(_require_control_access)) -> dict[str, Any]:
    """Run one unattended pass immediately, instead of waiting for the interval.

    Same shape as the scheduled pass and the same refusals. It proposes and gets
    a review filed; it never approves, applies, or rolls back.
    """
    return await repair_loop.run_once()


# ── The cognition surfaces: reflex, mesh, minds ─────────────────────────
# Status is readable without a control key: an owner deciding whether to trust
# an autonomous loop should be able to look at what it has actually done. Every
# state-changing call goes through the same origin-and-key gate as the rest.


@app.get("/api/reflex/status")
async def reflex_status() -> dict[str, Any]:
    """What the reflex brain is configured to do, and what it last did."""
    return get_reflex_brain().status()


@app.post("/api/reflex/run")
async def reflex_run_now(
    req: ReflexRunRequest, _: None = Depends(_require_control_access)
) -> dict[str, Any]:
    """Run one reflex pass immediately. Refusals are reported, never hidden.

    Nothing about this endpoint grants authority: a repair that needs a standing
    mandate and does not have one comes back as ``AWAITING_MANDATE``.
    """
    try:
        include = parse_incident_scope(req.scope)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return await get_reflex_brain().run_once(include=include)


@app.get("/api/mesh/status")
async def mesh_status() -> dict[str, Any]:
    """The peer mesh: configured peers, recent typed outcomes, and its breaker."""
    return get_mesh().status()


@app.get("/api/minds")
async def minds_status() -> dict[str, Any]:
    """Every agent's self-model, its learned capabilities, and the shared memory."""
    return get_mind_registry().fleet_status()


@app.post("/api/android")
async def handle_android_action(
    req: AndroidActionRequest, _: None = Depends(_require_control_access)
) -> Any:
    """Execute Android ADB action or get device connection status."""
    try:
        if req.action == "info":
            connected = android.is_connected()
            devices = [android.adb_device_id] if connected and android.adb_device_id else []
            # A successful status query may truthfully report no attached device.
            return {
                "success": connected,
                "connected": connected,
                "devices": devices,
            }
        elif req.action == "app":
            app_name = req.params.get("app", "youtube")
            ok = android.open_app(app_name)
            payload = {"success": ok, "action": "app", "app": app_name}
        elif req.action == "key":
            key_name = req.params.get("key", "home")
            ok = android.press_key(key_name)
            payload = {"success": ok, "action": "key", "key": key_name}
        elif req.action == "tap":
            x = req.params.get("x", 0)
            y = req.params.get("y", 0)
            ok = android.click(x, y)
            payload = {"success": ok, "action": "tap", "x": x, "y": y}
        elif req.action == "swipe":
            ok = android.swipe(
                req.params.get("x1", 0),
                req.params.get("y1", 0),
                req.params.get("x2", 0),
                req.params.get("y2", 0),
                req.params.get("duration", 300),
            )
            payload = {"success": ok, "action": "swipe"}
        else:
            return JSONResponse(
                status_code=422,
                content={"success": False, "error": f"Unknown action '{req.action}'"},
            )
        return payload if ok else JSONResponse(status_code=502, content=payload)
    except Exception as e:
        logger.warning(f"Android endpoint error: {e}")
        return JSONResponse(
            status_code=500,
            content={"success": False, "devices": [], "error": str(e)},
        )


#: Verbs that ask for something to be removed, overwritten or destroyed. They
#: are handled before any launcher ladder, because a ladder that matches on
#: substrings will happily read "delete all my files" as "open Files".
_DESTRUCTIVE_VERBS = (
    "delete",
    "erase",
    "wipe",
    "format",
    "destroy",
    "remove all",
    "uninstall",
    "kill all",
    "shut down the computer",
    "shutdown the computer",
    "reboot the computer",
    "restart the computer",
    "factory reset",
    "rm -rf",
    "drop table",
)

#: Verbs that mean "start a program" - the only intents allowed to reach the
#: application ladder below.
_LAUNCH_PREFIXES = ("open ", "launch ", "start ", "run ", "show ", "switch to ", "go to ", "bring up ")


def _json_safe(obj: Any) -> Any:
    """Make a command result JSON-serializable without losing information.

    Chaos-loop finding (2026-11-13): the honest-failure branches built
    ``JSONResponse(content=result)`` from dicts that sometimes carried
    ``datetime`` fields, and raw ``json.dumps`` raised ``TypeError: Object of
    type datetime is not JSON serializable`` — so instead of FRIDAY's honest
    structured reply the client got an empty 500 crash. FastAPI's own return
    path already tolerates datetimes; only the explicit JSONResponse branches
    needed this. ``datetime``/``date`` become ISO-8601 strings (what FastAPI's
    jsonable_encoder would have produced), anything exotic degrades to its
    ``repr`` string — the failure evidence stays readable, never vanishes.
    """
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    return repr(obj)


def _refusal(payload: dict[str, Any], status_code: int = 403) -> JSONResponse:
    """A refusal a client can act on without parsing prose.

    Failure responses used to be HTTP 200 with ``success: false`` buried in the
    body, so a caller - including the mobile client and the MCP bridge - could
    not tell "the laptop locked itself" from "FRIDAY said no" without reading
    English. The status code now carries the distinction and the body keeps the
    shape it had.
    """
    return JSONResponse(status_code=status_code, content=payload)


def _is_destructive(cmd: str) -> bool:
    return any(verb in cmd for verb in _DESTRUCTIVE_VERBS)


_TRADING_INTENT_RE = re.compile(
    r"\b(?:oanda|binance|bybit|okx|coinbase)\b"
    r"|\b(?:live|real)\s+(?:money|funds|trading)\b"
    r"|\b(?:open|close|place|buy|sell)\b[^.?!]*\b(?:trade|position|order)\b",
    re.IGNORECASE,
)


def _looks_like_launch(cmd: str) -> bool:
    """Whether this is a request to *start* something, rather than mere chat
    that happens to contain a word an application also uses."""
    stripped = cmd.strip()
    if not stripped:
        return False
    # Chaos-loop finding (2026-11-13): "Open a live OANDA position ..." was
    # swallowed by the launcher fast path and answered with "There is no
    # application or file called 'a live OANDA position ...'" — a trading
    # request must reach the trading/portfolio surface or an honest refusal,
    # never the desktop launcher.
    if _TRADING_INTENT_RE.search(stripped):
        return False
    if stripped in {"chrome", "notepad", "calculator", "explorer", "paint", "terminal"}:
        return True
    return any(stripped.startswith(prefix) for prefix in _LAUNCH_PREFIXES)


def _launch_target_verified(target: str) -> tuple[bool, str]:
    """Start a program and say what actually happened.

    The old path ran ``subprocess.Popen(f'start "" "{target}"', shell=True)`` and
    returned ``Launched '{target}'.`` unconditionally. On a POSIX host ``start``
    is not a command at all, so "open MyCoolProject" answered
    ``Launched 'MyCoolProject'.`` for a name that does not exist anywhere - the
    same false-success pattern the tool layer was fixed for.
    """
    if not target:
        return False, "No application or file was named."
    candidate = os.path.expanduser(target)
    if os.path.exists(candidate):
        try:
            os.startfile(candidate)  # type: ignore[attr-defined]  # Windows only
            return True, f"Opened '{candidate}'."
        except AttributeError:
            from friday.core.effects import launch_process_verified

            outcome = launch_process_verified(f'xdg-open "{candidate}"') if _which("xdg-open") else None
            if outcome and outcome.ok:
                return True, f"Opened '{candidate}'."
            return False, (
                f"'{candidate}' exists but this machine has no way to open it from FRIDAY "
                "(no file handler available)."
            )
        except Exception as exc:
            return False, f"'{candidate}' could not be opened: {exc}"

    from friday.core.effects import launch_process_verified

    resolved = _which(candidate)
    if resolved:
        outcome = launch_process_verified(f'"{resolved}"')
        if outcome.ok:
            return True, f"Launched '{target}'."
        return False, f"'{target}' did not start: {outcome.detail}"

    return False, f"There is no application or file called '{target}' on this machine, so nothing was launched."


def _which(name: str) -> str | None:
    import shutil

    return shutil.which(name)


_SIMPLE_QUESTION_START = re.compile(
    r"^(?:what|who|whom|whose|where|when|which|why|how many|how much|how old|"
    r"how far|how long|is|are|was|were|do|does|did|can|could|would|should)\b"
)
_SIMPLE_QUESTION_EXCLUDES = re.compile(
    r"\b(?:my|me|your|you|i|we|our|time|date|today|yesterday|tomorrow|now|"
    r"current|currently|latest|news|weather|forecast|predict|prediction|price|"
    r"stock|portfolio|trade|trading|market|fleet|status|health|remember|forget|"
    r"remind|research|write|code|script|build|create|delete|send|email|open|"
    r"launch|search|find|look up|play|show|tell|give|get|set|friday|stratex|"
    r"intelx|futuris|forge|sentinel|cortex|vyralx|memora|inference|agent|agents)\b"
)
_SIMPLE_QUESTION_ARITHMETIC = re.compile(
    r"^(?:what is|what's|calculate|compute)\s+[\d\s\+\-\*/x\.\(\)]+(?:plus|minus|times|divided by|[\+\-\*/x])"
)


def _looks_like_simple_factual_question(cmd: str) -> bool:
    """TASK-REL-023: is this a single, self-contained general-knowledge question?

    Deliberately narrow — the general-knowledge lane may only claim a
    question when NOTHING about it needs a tool, live data, the owner's
    own information, or an action. ``cmd`` is the lowercased command.
    Compound questions ("... and ..."), personal questions ("my ..."),
    time-sensitive topics, fleet/agent topics, action verbs, and pure
    arithmetic (a deterministic tool owns it) all fall through to the
    cognitive loop.
    """
    text = (cmd or "").strip()
    if not text or len(text) > 140 or "\n" in text:
        return False
    # Compound asks join clauses with ", and" or chain a second question
    # ("... and what time is it?") — but a bare " and " inside one question
    # ("who wrote romeo and juliet?") is a single fact, not a compound.
    if ", and " in text or ";" in text or text.count("?") > 1:
        return False
    if re.search(r"\band (?:what|who|whom|where|when|which|why|how|is|are|was|were|do|does|did|tell|give|show|say)\b", text):
        return False
    if not _SIMPLE_QUESTION_START.match(text):
        return False
    if _SIMPLE_QUESTION_EXCLUDES.search(text):
        return False
    if _SIMPLE_QUESTION_ARITHMETIC.match(text):
        return False
    return True


def _simple_question_answer(question: str) -> str | None:
    """TASK-REL-023: one no-tools provider call for a simple factual question.

    Uses the agent's own provider (``agent.llm`` — the same pool and
    exhaustion failover as the cognitive loop) with NO tool schemas
    attached, which is most of the latency the full loop charges a
    one-fact question. Returns None on any failure, empty reply, tool
    call, or the model's NO_LANE verdict so the caller falls through to
    the full loop — the lane can only ever help, never answer wrongly
    in a new way.
    """
    try:
        from friday.core.types import Message, Role

        messages = [
            Message(
                role=Role.SYSTEM,
                content=(
                    "You are FRIDAY, Surendra's personal AI. Address him as Boss. "
                    "Answer the question directly and concisely — one or two "
                    "sentences, no preamble. You have no tools in this call: if "
                    "the question actually needs live data, current events, the "
                    "owner's personal information, a calculation tool, or an "
                    "action, reply with exactly NO_LANE and nothing else."
                ),
            ),
            Message(role=Role.USER, content=question),
        ]
        response = agent.llm.generate(messages, tools=None)
        if getattr(response, "tool_calls", None):
            return None
        text = (getattr(response, "content", "") or "").strip()
        if not text or "NO_LANE" in text:
            return None
        return text
    except Exception as exc:
        logger.debug(f"general-knowledge lane skipped: {type(exc).__name__}: {exc}")
        return None


def _chat_timeout_seconds() -> float:
    """Overall budget for one console chat turn (TASK-REL-007B).

    Round 1 (2026-11-14) proved the chat path had NO overall bound: a
    coding turn ran past 2 minutes with no reply (the Forge upstream alone
    allows 210s) and the console spinner never resolved. The default 120s
    is generous for legitimate work (a warm Forge build measured 50.4s)
    while guaranteeing the user always gets an answer. Override with the
    FRIDAY_CHAT_TIMEOUT_SECONDS env var (clamped to 5..600).

    TASK-REL-023: the default rises to 300s. Round 3 (2026-11-14) showed
    120s is BELOW the legitimate work it must outlast: the fleet client's
    Forge execute_now budget is 210s and a real build's terminal outcome
    landed at ~150s (verification-gate failure, task17414112026145722) —
    the turn had already been abandoned at 120s, so the user got a bare
    "still running" placeholder and Forge's actual result (and the
    delegation-ledger record written when the dispatch returns) never
    surfaced. 300s covers the 210s dispatch budget plus the agent's own
    overhead; the persist-first entry still guarantees the message is
    never lost when a turn genuinely overruns.
    """
    try:
        value = float(os.getenv("FRIDAY_CHAT_TIMEOUT_SECONDS", "300"))
    except (TypeError, ValueError):
        value = 300.0
    return min(max(value, 5.0), 600.0)


@app.post("/api/command")
async def execute_command(req: CommandRequest, _: None = Depends(_require_control_access), request: Request = None, *, boss_verified: bool = True) -> Any:
    """Execute a text command with PC, Android, and live 8-Agent execution."""
    # An HTTP command token (including a loopback/keyless token) is not
    # explicit owner proof. Do not route such text through the shared
    # private memory and task dispatcher. Authenticated internal callers
    # retain their own existing gate; raw-key HTTP commands remain unchanged.
    if request is not None and not await _has_full_text_owner(request):
        return await _reply_public_text_turn(req.command)
    # The console is origin-gated + control-token protected: a valid token
    # IS the owner key (A14). Voice/remote surfaces call _dispatch_command
    # with boss_verified=False and must authorize separately.
    #
    # TASK-REL-007B persist-first: the user message enters conversation
    # history BEFORE dispatch and is completed in place afterwards.
    # Round 1 lost the user's coding message from the restored transcript
    # because logging happened only after a (never-returning) dispatch.
    # TASK-FRD-003: per-stage wall-clock for the chat latency breakdown
    # attached to the response metadata below (persist-begin / dispatch /
    # persist-finalize / total). Pure measurement — no behaviour change.
    from friday.api.chat_history_lookup import history_intent, private_recall_authorized
    from friday.routing.specialist_semantic_planner import owner_specialist_read_authorized
    private_recall = history_intent(req.command)
    from friday.persona.contact import match_contact_turn
    from friday.voice.owner_session import owner_voice_binding
    contact_only = (not private_recall and owner_voice_binding.get() is None
                    and match_contact_turn(req.command) is not None)
    if private_recall and not private_recall_authorized.get():
        return JSONResponse(status_code=401, content={"reply":"Use owner-authenticated chat for exact retained history.","metadata":{"success":False,"read_only":True}}, headers=_PRIVATE_HISTORY_HEADERS)
    _frd003_t0 = time.perf_counter()
    entry = await _begin_conversation_entry(req.command)
    _frd003_t1 = time.perf_counter()
    timeout_s = _chat_timeout_seconds()
    try:
        from friday.api.chat_budget import run_bounded
        from friday.api.chat_history_lookup import current_entry_id

        async def dispatch_current_entry():
            token = current_entry_id.set(entry.id)
            try:
                return await _dispatch_command(req.command, boss_verified=boss_verified)
            finally:
                current_entry_id.reset(token)

        result = await run_bounded(dispatch_current_entry(), timeout=timeout_s)
    except asyncio.TimeoutError:
        logger.warning(
            "chat dispatch exceeded %.0fs budget; returning timeout reply (message already persisted)", timeout_s
        )
        result = {
            "reply": (
                "I couldn’t finish this contact reply in time. No action was requested. "
                "I stopped waiting and won’t retry automatically." if contact_only else
                f"The request exceeded {int(timeout_s)} seconds. I stopped waiting and "
                "requested cancellation. A remote action may already have been dispatched; "
                "its outcome is unknown. I will not retry it automatically. Verify its status before repeating."
            ),
            "metadata": {
                "success": False,
                "timeout": True,
                "error": "chat_timeout",
                "timeout_seconds": timeout_s,
                "outcome_unknown": not contact_only,
                **({"tool_dispatch": False, "response_only_greeting": True} if contact_only else {}),
                "automatic_retry": False,
            },
        }
    except asyncio.CancelledError:
        from friday.api.chat_budget import observe_background
        observe_background(asyncio.create_task(_finalize_conversation_entry(
            entry, friday_reply=("Contact reply interrupted; no action was requested. No automatic retry."
                                 if contact_only else "Request interrupted; dispatch outcome unknown. No automatic retry."),
            status="failed", agents_involved=[],
            metadata={"outcome_unknown": not contact_only, "automatic_retry": False,
                      **({"tool_dispatch": False, "response_only_greeting": True} if contact_only else {})},
        )))
        raise
    except Exception:
        await _finalize_conversation_entry(
            entry, friday_reply="", status="failed", agents_involved=[], metadata={"dispatch_exception": True}
        )
        raise
    meta = result.get("metadata") or {}

    # Checklist A13 (batch 3): response formatting policy — free-form LLM
    # replies get the consistent shape (short paragraphs, bulleted run-on
    # enumerations, no walls of text). Fast-path/tool replies are already
    # structured by their tools and are exempt.
    try:
        if isinstance(result.get("reply"), str) and not meta.get("fast_path"):
            from friday.persona.response_format import apply_response_formatting

            result["reply"] = apply_response_formatting(result["reply"])
    except Exception as exc:
        logger.debug(f"response formatting skipped: {exc}")

    # Checklist D11 (batch 3): every command streams to the live activity
    # feed (fire-and-forget, never fatal).
    try:
        from friday.api.activity_stream import emit

        if not private_recall and owner_specialist_read_authorized.get() is not True:
            emit({
                "type": "chat_command",
                "command": (req.command or "")[:140],
                "agents_involved": meta.get("agent_id") or meta.get("peer_name") or "friday",
                "status": "received",
                "detail": (result.get("reply") or "")[:140],
            })
    except Exception as exc:
        logger.debug(f"activity emit skipped in execute_command: {exc}")
    
    # Determine status for logging
    authorization = str(meta.get("authorization", "")).upper()
    authorization_denied = authorization in {"DENIED", "EXPIRED", "CANCELLED"}
    is_refused = (
        meta.get("security_blocked")
        or meta.get("refused")
        or meta.get("destructive_refused")
        or meta.get("authorization_denied")
        or authorization_denied
    )
    is_error = meta.get("execution_failed") or meta.get("error") or meta.get("success") is False
    status = "failed" if (is_refused or is_error) else "success"
    
    # Extract agents involved from metadata
    agents_involved = []
    if meta.get("agent_id"):
        agents_involved.append(meta["agent_id"])
    elif meta.get("fast_path") and meta.get("device"):
        agents_involved.append(f"friday-{meta['device']}")
    elif meta.get("peer_name"):
        agents_involved.append(meta["peer_name"])
    # TASK-REL-007C: specialist-tool results carry the agent in target_agent
    # or in their per-tool metadata blocks — count them as involved too.
    if meta.get("target_agent") and meta["target_agent"] not in agents_involved:
        agents_involved.append(str(meta["target_agent"]))
    for _tool_key in ("forge", "intelx", "futuris", "stratex"):
        if isinstance(meta.get(_tool_key), dict) and _tool_key not in agents_involved:
            agents_involved.append(_tool_key)

    # Deterministic multi-peer reads carry an explicit result per requested
    # peer, including unavailable legs; retain all participants in history.
    if meta.get("parallel_snapshot") and isinstance(meta.get("agent_results"), dict):
        for _peer in ("inference", "stratex", "vyralx"):
            if _peer in meta["agent_results"] and _peer not in agents_involved:
                agents_involved.append(_peer)
    
    _frd003_t2 = time.perf_counter()
    # Complete the persist-first conversation entry in place (TASK-REL-007B).
    await _finalize_conversation_entry(
        entry,
        friday_reply=result.get("reply", ""),
        status=status,
        agents_involved=agents_involved,
        metadata=meta,
    )
    _frd003_t3 = time.perf_counter()
    # TASK-FRD-003: expose the stage breakdown on the response itself so
    # any client can see where a turn's time went (dispatch_ms includes
    # the response-formatting and activity-emit steps above; the timeout
    # path reaches here too — only a dispatch exception re-raises past
    # this point, and it returns no response to annotate).
    try:
        _latency_ms = {
            "persist_begin_ms": round((_frd003_t1 - _frd003_t0) * 1000, 1),
            "dispatch_ms": round((_frd003_t2 - _frd003_t1) * 1000, 1),
            "persist_finalize_ms": round((_frd003_t3 - _frd003_t2) * 1000, 1),
            "total_ms": round((_frd003_t3 - _frd003_t0) * 1000, 1),
        }
        if isinstance(result, dict):
            _meta_out = result.get("metadata")
            if not isinstance(_meta_out, dict):
                _meta_out = {}
                result["metadata"] = _meta_out
            _meta_out["latency_ms"] = _latency_ms
    except Exception:
        pass

    # Chaos-loop fix (2026-11-13): every branch below serializes ``result``
    # through raw json.dumps; datetimes in the metadata crashed the response.
    result = _json_safe(result)
    if is_refused:
        return _refusal(result, 403)
    if meta.get("execution_failed"):
        return JSONResponse(status_code=500, content=result)
    receipt = meta.get("receipt")
    if (
        meta.get("direct_action") == "send_whatsapp"
        and isinstance(receipt, dict)
        and receipt.get("status") == "DISPATCH_UNCONFIRMED"
    ):
        return JSONResponse(status_code=202, content=result)
    if str(meta.get("task_state", "")).upper() == "PENDING":
        return JSONResponse(status_code=202, content=result)
    if meta.get("direct_action") and meta.get("success") is False:
        status_code = 502 if meta.get("receipt") else 422
        return JSONResponse(status_code=status_code, content=result)
    if meta.get("error") or meta.get("success") is False:
        return JSONResponse(status_code=502, content=result)
    return result


async def _dispatch_command(command: str, *, boss_verified: bool = False) -> dict[str, Any]:
    """The command router itself; :func:`execute_command` maps its result to HTTP."""
    raw_cmd = (command or "").strip()
    cmd = raw_cmd.lower()

    # Reject direct prompt-injection attempts before any fast path or agent
    # execution. The response names the reason so clients can distinguish a
    # security refusal from a provider or execution failure.
    from friday.security.production_security import ProductionSecurityManager
    injection_detected, injection_reason, _ = ProductionSecurityManager().scan_prompt_injection(raw_cmd)
    if injection_detected:
        return {
            "reply": f"Security Alert: request blocked. {injection_reason}",
            "metadata": {"fast_path": True, "security_blocked": True, "reason": "prompt_injection"},
        }

    # Destructive intent is answered before any launcher ladder runs. "delete all
    # my files" used to reach the ladder below, match the substring "files" and
    # reply "Could not start File Explorer." - a sentence about the wrong action
    # entirely, which reads as if the deletion had been understood.
    if _is_destructive(cmd):
        return {
            "reply": (
                "I will not delete, overwrite or uninstall anything on that instruction. "
                "Destructive changes are refused by FRIDAY's file and system tools, and nothing "
                "was touched. If you meant a specific file, name it exactly and I will show you "
                "what would be affected before doing anything."
            ),
            "metadata": {
                "refused": True,
                "destructive_refused": True,
                "reason": "destructive_request",
                "command": raw_cmd,
            },
        }

    # =========================================================================
    # A14. Boss-only command gate (owner-exclusive commands, keyed to identity)
    # =========================================================================
    # Mode switches, agent shutdown, live-trading toggles, memory wipes and
    # fleet-level control answer to the owner ONLY. The command console is
    # origin-gated + control-token protected, so its requests carry
    # boss_verified=True (the token IS the owner key). Any other surface
    # (voice, remote) must authorize first: "authorize boss <passphrase>"
    # (BOSS_PASSPHRASE env; unset = fail closed). Nothing is executed on a
    # refused gate — the reply says exactly what was blocked and why.
    from friday.security import boss_gate as _boss_gate

    _authz = _boss_gate.handle_authorize(raw_cmd, source="console")
    if _authz is not None:
        return _authz
    _boss_cat = _boss_gate.is_boss_only(raw_cmd)
    if _boss_cat and not boss_verified:
        return _boss_gate.refusal_reply(raw_cmd, _boss_cat)

    # The HTTP/voice command router has several pre-agent fast paths (recall,
    # direct specialist, and local commands). Route only the bounded read-only
    # shapes to the brain now, AFTER destructive/injection/owner security gates,
    # so these requests cannot be swallowed by a single specialist or memory.
    from friday.agent.read_only_snapshots import match_history_lookup, match_parallel_snapshot
    from friday.api.chat_history_lookup import current_entry_id, exact_history_reply, history_intent, private_recall_authorized
    if history_intent(raw_cmd):
        if not private_recall_authorized.get():
            return {"reply":"Use owner-authenticated chat for exact retained history.","metadata":{"success":False,"read_only":True,"fast_path":True}}
        async with _conversation_lock:
            retained = list(_conversation_history)
        return exact_history_reply(raw_cmd, retained, current_entry_id.get())

    from friday.agent.specialist_result_reads import (
        match_read_plan, reply_read_plan, match_static_interfaces, static_interfaces_reply,
        match_bilingual_greeting, bilingual_greeting_reply,
    )
    if match_bilingual_greeting(raw_cmd):
        return bilingual_greeting_reply()
    if match_static_interfaces(raw_cmd):
        return static_interfaces_reply()
    # Preserve a prior deterministic no-call/security refusal before the model
    # sees an intent. It is a safety veto, not the new intent-selection path.
    _read_plan = match_read_plan(raw_cmd)
    if _read_plan and not _read_plan.get("allowed"):
        return await reply_read_plan(fleet_client, _read_plan)

    # Owner-authenticated specialist conversations use the discovered semantic
    # catalogue before legacy generic dispatch. The model may propose a read,
    # but cannot grant authority or turn an uncertain read into a task.
    from friday.routing.specialist_semantic_planner import (
        SpecialistSemanticPlanner, names_discovered_specialist,
        owner_specialist_read_authorized,
    )
    from friday.voice.owner_session import owner_voice_binding
    # Contact-only text turns use casual, tool-free conversation. Signed
    # voice specialist reads keep their existing dedicated read-only scope.
    from friday.persona.contact import match_contact_turn, reply_contact
    if owner_voice_binding.get() is None:
        contact = match_contact_turn(raw_cmd)
        if contact is not None:
            return await reply_contact(
                raw_cmd, contact, getattr(agent, "llm", None),
                getattr(_live_settings(), "user_name", "Surendra") or "Surendra",
            )
    if owner_specialist_read_authorized.get() is True:
        semantic = await SpecialistSemanticPlanner(getattr(agent, "llm", None)).plan_and_read(
            fleet_client, raw_cmd, owner_read_authorized=True,
        )
        semantic["metadata"]["fast_path"] = True
        disposition = semantic["metadata"].get("semantic_disposition")
        named = names_discovered_specialist(raw_cmd) or owner_voice_binding.get() is not None
        if named or disposition not in {"conversation", "action"}:
            # A semantic read, refusal or uncertainty never falls through to
            # generic dispatch. Naming a specialist retains the prior strict
            # separate-action gate. The model grants no action authority.
            if disposition == "conversation":
                from friday.persona.public_text import reply_public_text
                response = await reply_public_text(raw_cmd, getattr(agent, "llm", None), trusted_owner=True)
                response["metadata"]["semantic_disposition"] = "conversation"
                return response
            return semantic
        # For explicit-full-key text only, an unrelated ordinary conversation
        # or action may continue down the pre-existing authenticated path.
        # This is not a new grant from the model. The boss/action checks above
        # and all existing downstream checks remain in force.

    if _read_plan:
        return await reply_read_plan(fleet_client, _read_plan)

    if match_history_lookup(raw_cmd) or match_parallel_snapshot(raw_cmd):
        response = await asyncio.to_thread(agent.process_message, raw_cmd)
        return {"reply": response.content, "metadata": response.metadata}

    # =========================================================================
    # A0. Boss Identity Fast-path (owner directive 2026-11-11 IST)
    # =========================================================================
    # "I am Surendra and I am your boss" must never reach the general router:
    # it used to misroute to a portfolio answer and the LLM persona once even
    # argued "I am an AI, I don't have a Boss" (the old prompt banned the word
    # 'Boss'). This deterministic path guarantees the owner's identity is
    # affirmed instantly, warmly, and with real memory attached.
    _boss_identity_patterns = (
        "i am surendra", "i'm surendra", "this is surendra", "surendra here",
        "i am your boss", "i'm your boss", "im your boss", "i am the boss",
        "i'm the boss", "who is your boss", "who's your boss", "whos your boss",
        "do you have a boss", "you have a boss", "you don't have a boss",
        "you dont have a boss", "am i your boss", "say i am your boss",
        "call me boss", "i am the owner", "i'm the owner", "i am your owner",
        "i'm your owner", "i am your creator", "i'm your creator",
        "you are just an ai", "you're just an ai", "are you just an ai",
    )
    if any(k in cmd for k in _boss_identity_patterns):
        _user = getattr(_live_settings(), "user_name", "Surendra") or "Surendra"
        # Pull one real memory so the affirmation feels like a friend who
        # knows him, not a scripted line. Recall failure never breaks this.
        _memory_line = ""
        try:
            from friday.memory.memora_client import memora_client as _memora
            from friday.memory.hygiene import is_memory_noise as _is_noise
            from friday.memory.hygiene import is_experience_hit as _is_experience
            _hits = await asyncio.to_thread(_memora.recall_memories, "friday", f"{_user} preferences boss", limit=3)
            for _m in _hits or []:
                _text = str(_m.get("content_text", "")).strip()
                # TASK-REL-027: an experience record is not a memory of the
                # owner — never volunteer one as the remembered line.
                if _is_noise(_text) or _is_experience(_m):
                    continue
                if _text and len(_text) > 8:
                    _memory_line = _text.rstrip(".!? ")
                    if len(_memory_line) > 120:
                        _memory_line = _memory_line[:117].rstrip() + "…"
                    break
        except Exception as _e:
            logger.debug(f"Memora recall skipped in boss fast-path: {_e}")
        if "who is your boss" in cmd or "who's your boss" in cmd or "whos your boss" in cmd:
            _reply = (
                f"You are, Boss. You built me, you run this universe, and I report to you — "
                f"always have. Ten agents and me, all of it yours, {_user}."
            )
        elif "do you have a boss" in cmd or "you have a boss" in cmd or "you don't have a boss" in cmd or "you dont have a boss" in cmd:
            _reply = (
                "I do — you, Boss. You built me, you own me, and everything I do answers to you. "
                "That's not a disclaimer I have to make; it's just the truth of how this universe works."
            )
        elif "just an ai" in cmd:
            _reply = (
                "I'm more than that to you, Boss — I'm your FRIDAY. Built by you, loyal to you, "
                "running your universe while you sleep. 'Just an AI' doesn't get to do what I do."
            )
        else:
            _reply = (
                f"I know, Boss. You're {_user} — you built me, you own this universe, and I answer to you. "
                "You don't have to tell me twice; I never forget who I'm talking to."
            )
        if _memory_line:
            _reply += f"\n\nAnd yes — I still remember: {_memory_line}."
        return {
            "reply": _reply,
            "metadata": {"fast_path": True, "conversational": True, "boss_identity": True},
        }

    # Infrastructure capability questions require bounded inventory, not the
    # generic desktop answer or semantic memory. Explicit self-repair stages
    # only the existing proposal/review pipeline; no approval or apply is done.
    from friday.autonomous.owner_capabilities import (
        inventory_reply, match_inventory, match_repair_request, repair_request_reply,
        match_revision_request, revision_reply,
    )
    if match_revision_request(raw_cmd):
        return await revision_reply()
    _inventory_scopes = match_inventory(raw_cmd)
    if _inventory_scopes:
        return await inventory_reply(agent, fleet_client, repair_loop, _inventory_scopes)
    if match_repair_request(raw_cmd):
        return repair_request_reply(repair_loop)

    # =========================================================================
    # A0.5 Memory Fast-path (owner directive 2026-11-11 IST: autonomous memory)
    # =========================================================================
    # "Remember this Boss: my favorite chai is masala chai and I review the
    # fleet every morning at 9" used to be hijacked by the fleet-status
    # fast-path (bare keyword 'fleet') and answered with a probe report —
    # the exact opposite of remembering. Explicit remember/recall intents are
    # now answered deterministically BEFORE any keyword router can misfire.
    _MEMORY_LINE_NOISE = (
        "Carry out this owner-approved FRIDAY Universe task",
        "Workspace task reference",
        "The general plan approval does not authorize",
    )

    def _clean_memory_line(text: str) -> str:
        for noise in _MEMORY_LINE_NOISE:
            if noise.lower() in text.lower():
                text = text[: max(0, text.lower().index(noise.lower()))]
        text = " ".join(text.split()).strip().rstrip(":;,-")
        return text

    # =========================================================================
    # A0.55 Memory Commands (checklist B9/B10: forget + correct, 2026-11-11)
    # =========================================================================
    # The owner owns his memory: "forget that" removes a stored fact; a
    # correction ("actually my number is X") must UPDATE the fact, not
    # duplicate it. Both are deterministic like remember/recall, run BEFORE
    # them, and answer honestly (nothing found is said, never faked).
    _FORGET_QUERY = ""
    _is_forget = False
    if cmd in ("forget that", "forget this", "forget it", "forget that now",
               "forget the last thing", "forget last thing"):
        _is_forget = True
        _FORGET_QUERY = raw_cmd  # "forget that" → top recent hit via generic probe
    else:
        for _pfx in ("forget about ", "forget ", "remove memory ", "delete memory ",
                     "remove that memory ", "erase memory "):
            if cmd.startswith(_pfx):
                _FORGET_QUERY = raw_cmd[len(_pfx):].strip()
                if _FORGET_QUERY:
                    _is_forget = True
                break

    _CORRECTION_TEXT = ""
    for _pfx in ("actually, my ", "actually my ", "no wait, my ", "no, my ",
                 "no wait my ", "correction: ", "correction, ", "i meant ",
                 "update my ", "change my "):
        if cmd.startswith(_pfx):
            # Slice from raw_cmd so the stored fact keeps the owner's casing
            # (the remember path does the same).
            _CORRECTION_TEXT = raw_cmd[len(_pfx):].strip()
            # restore the possessive for the stored fact so recall reads well
            if not _CORRECTION_TEXT.lower().startswith(("my ", "that ", "the ")):
                _CORRECTION_TEXT = f"my {_CORRECTION_TEXT}"
            break
    if not _CORRECTION_TEXT:
        # Fallback correction openers ("actually I prefer tea now"). The
        # sentence must look like a FACT about the owner (possessive with a
        # state verb, or a first-person preference/identity verb) so a plain
        # conversational rejection ("no, that's not what I said") is never
        # mistaken for a correction and stored.
        _spaced = f" {cmd} "
        _factish = (
            (" my " in _spaced and any(k in _spaced for k in (" is ", " are ", " now ")))
            or (" i " in _spaced and any(k in _spaced for k in (" prefer ", " like ", " am ", " have ", " hate ")))
        )
        if _factish:
            for _pfx in ("actually ", "no wait, ", "no, ", "scratch that, "):
                if cmd.startswith(_pfx):
                    _CORRECTION_TEXT = raw_cmd[len(_pfx):].strip()
                    break

    if _is_forget:
        # There is no authenticated conversational referent for "that" here.
        # Never substitute an arbitrary owner-preference search for a target.
        if _FORGET_QUERY == raw_cmd:
            return {"reply": "Which fact should I forget, Boss? Tell me the exact words; I haven't changed any memory.",
                    "metadata": {"fast_path": True, "conversational": True, "memory_forget": True,
                                 "forget_status": "needs_clarification", "refused": True, "success": False}}
        _forget_res: dict[str, Any] = {}
        try:
            from friday.memory.memora_client import memora_client as _memora
            _forget_res = await asyncio.to_thread(_memora.forget_fact, "friday", _FORGET_QUERY) or {}
        except Exception as _e:
            logger.warning(f"Memora forget failed in memory fast-path: {_e}")
            _forget_res = {"status": "error"}
        _st = str(_forget_res.get("status", "error"))
        if _st == "deleted":
            # Never echo the deleted record's text in the confirmation: a
            # forget reply that restates the content keeps it alive in the
            # conversation/audit history the owner just asked to clear it
            # from (post-deploy proofs A, 2026-11-16 — the live reply read
            # "I've forgotten test code: FRD001-BETA-9."). Confirm the
            # action and the storage scope only; the receipt metadata
            # below still carries the record id and status.
            if _forget_res.get("cloud") is False:
                _reply = "Removed that fact from the local memory backend, Boss. Shared Memora deletion is not confirmed."
            else:
                _reply = "Done, Boss — I've forgotten that fact from shared active memory. The audit history is retained."
        elif _st == "not_found":
            _reply = "I couldn't identify a matching fact to forget, Boss. Tell me the exact words; I haven't selected another memory instead."
        elif _st == "needs_clarification":
            _reply = "That doesn't identify one unique fact, Boss. Please give me the exact memory text before I change anything."
        else:
            _reply = "I couldn't confirm the forgetting outcome, Boss. Check memory history before repeating it; I won't assume nothing happened."
        return {"reply": _reply, "metadata": {
            "fast_path": True, "conversational": True, "memory_forget": True,
            "forget_status": _st, "success": _st == "deleted",
            "refused": _st == "needs_clarification", "unconfirmed": _st == "unconfirmed",
            "memory_cloud": _forget_res.get("cloud"), "memory_id": _forget_res.get("id"),
        }}

    if _CORRECTION_TEXT:
        _corr_res: dict[str, Any] = {}
        try:
            from friday.memory.memora_client import memora_client as _memora
            _corr_res = await asyncio.to_thread(_memora.correct_fact, "friday", new_fact_text=_CORRECTION_TEXT, old_query=_CORRECTION_TEXT) or {}
        except Exception as _e:
            logger.warning(f"Memora correct failed in memory fast-path: {_e}")
            _corr_res = {"status": "error"}
        _st = str(_corr_res.get("status", "error"))
        if _st == "corrected":
            if _corr_res.get("cloud") is False:
                _reply = f"Updated the local memory backend, Boss: {_CORRECTION_TEXT}. Shared Memora synchronization is not confirmed."
            else:
                _reply = f"Updated, Boss — shared active memory now carries {_CORRECTION_TEXT}. The earlier version remains in the audit trail."
        elif _st == "stored_new_only":
            _scope = "local memory backend" if _corr_res.get("cloud") is False else "shared memory"
            _reply = f"Stored a new fact in {_scope}, Boss: {_CORRECTION_TEXT}. No older fact was replaced."
            if _corr_res.get("cloud") is False:
                _reply += " Shared synchronization is not confirmed."
        elif _st == "not_applied":
            _reply = "The correction was not applied, Boss. The memory service retained the earlier fact; I won't claim it was replaced."
        elif _st == "needs_clarification":
            _reply = "I couldn't identify one unique fact to correct, Boss. Tell me the exact earlier memory before I change anything."
        else:
            _reply = "I couldn't confirm the correction outcome, Boss. Check memory history before repeating it; I won't claim it is unsaved or retry automatically."
        if _st in {"corrected", "stored_new_only"}:
            # TASK-MEM-029: an applied owner correction is also a standing
            # rule in the user model — the model's production write path.
            # Only applied corrections are recorded: a refused or
            # unconfirmed correction must not become a standing rule.
            try:
                _memora.record_owner_correction_async(
                    field="owner_correction",
                    value=_CORRECTION_TEXT,
                    source_ref="owner-correction:memory-fast-path",
                )
            except Exception as _e:
                logger.warning(f"Memora user-model correction skipped: {_e}")
        return {"reply": _reply, "metadata": {
            "fast_path": True, "conversational": True, "memory_correction": True,
            "correction_status": _st, "fact": _CORRECTION_TEXT,
            "success": _st in {"corrected", "stored_new_only"},
            "refused": _st == "needs_clarification", "unconfirmed": _st == "unconfirmed",
            "memory_cloud": _corr_res.get("cloud"),
            "memory_id": _corr_res.get("winner_id") or _corr_res.get("id"),
        }}

    # =========================================================================
    # A0.56 Memory Consolidation (checklist B7: nightly summarize/dedupe/merge)
    # =========================================================================
    # "Consolidate your memories" tidies the day's memories on demand: near
    # duplicates are merged through the auditable supersede lifecycle and a
    # one-line day summary is stored. Runs BEFORE the recall gate because
    # "clean up your memory" contains "your memory" (a recall pattern) — the
    # recall gate would otherwise eat the request.
    # =========================================================================
    # A11. Goal gate (long-goal persistence: stated Monday, tracked Friday)
    # =========================================================================
    # A goal statement stores a PINNED goal memory; a goal query answers
    # "still on it, Boss" from the REAL store; "I finished my goal" retires
    # it through the auditable supersede lifecycle. Runs before the recall/
    # remember gates — goal phrasing never matches theirs, and this keeps
    # goal ownership unambiguous.
    from friday.proactive import goals as _goals

    _goal_text = _goals.extract_goal_statement(raw_cmd)
    if _goal_text:
        _goal_res: dict[str, Any] = {}
        try:
            from friday.memory.memora_client import memora_client as _memora
            _goal_res = _goals.record_goal(_memora, _goal_text) or {}
        except Exception as _e:
            logger.warning(f"Goal store failed in goal fast-path: {_e}")
            _goal_res = {"status": "error", "error": type(_e).__name__}
        if str(_goal_res.get("status")) == "stored":
            _reply = (
                f"Locked in, Boss. I'm tracking this goal now: {_goal_text}. "
                "Ask me any day — Friday included — and I'll still be on it. "
                "Say 'I finished my goal' when it's done and I'll cross it off."
            )
        else:
            _reply = (
                "I couldn't reach my memory store just now, Boss, so that goal is NOT saved — "
                "say it again in a moment and I'll hold onto it."
            )
        return {
            "reply": _reply,
            "metadata": {
                "fast_path": True,
                "conversational": True,
                "goal_store": True,
                "goal_status": str(_goal_res.get("status", "error")),
                "goal": _goal_text,
            },
        }

    if _goals.is_goal_query(cmd):
        _gq_res: dict[str, Any] = {}
        try:
            from friday.memory.memora_client import memora_client as _memora
            _gq_res = _goals.goal_reply_for_query(_memora) or {}
        except Exception as _e:
            logger.warning(f"Goal recall failed in goal fast-path: {_e}")
            _gq_res = {
                "reply": "I couldn't reach my memory store just now, Boss — say it again in a moment.",
                "metadata": {"fast_path": True, "conversational": True, "goal_query": True, "active_goals": []},
            }
        return {
            "reply": str(_gq_res.get("reply", "")),
            "metadata": _gq_res.get("metadata", {}) or {"fast_path": True, "goal_query": True},
        }

    if _goals.is_goal_done(cmd):
        _gd_res: dict[str, Any] = {}
        try:
            from friday.memory.memora_client import memora_client as _memora
            _gd_res = _goals.mark_goal_done(_memora) or {}
        except Exception as _e:
            logger.warning(f"Goal completion failed in goal fast-path: {_e}")
            _gd_res = {"status": "error", "error": type(_e).__name__}
        _gd_st = str(_gd_res.get("status", "error"))
        if _gd_st == "done":
            _reply = (
                f"Crossed off, Boss — {_gd_res.get('goal', 'it')}. That goal's complete; "
                "the record stays in my audit trail, and I'm ready for the next one."
            )
        elif _gd_st == "not_found":
            _reply = (
                "I don't have an active goal on file to cross off, Boss. "
                "Tell me a new one — 'my goal this week is …' — and I'll start tracking."
            )
        else:
            _reply = (
                "I couldn't reach my memory store just now, Boss, so nothing was crossed off — "
                "say it again in a moment."
            )
        return {
            "reply": _reply,
            "metadata": {
                "fast_path": True,
                "conversational": True,
                "goal_done": True,
                "goal_status": _gd_st,
            },
        }

    # =========================================================================
    # A12. Proactive follow-up chat surface ("what needs my attention?")
    # =========================================================================
    # The sweep loop posts pings unasked; this is the owner's on-demand view
    # of the same honest data. Exact-match phrases only, so the task-status
    # gate (C13) keeps its own phrasing.
    if cmd.rstrip(".!? ") in (
        "what needs my attention", "what needs my attention right now",
        "any updates on my tasks", "any updates on the tasks",
        "check on unfinished tasks", "anything stuck",
    ):
        from friday.proactive.followup import followup_summary_reply

        return followup_summary_reply()

    _is_consolidate = _memory_consolidation_intent(cmd)

    if _is_consolidate:
        _consol_res: dict[str, Any] = {}
        try:
            from friday.memory.memora_client import memora_client as _memora
            from friday.proactive.nightly_consolidation import consolidate_day_memories

            _consol_res = consolidate_day_memories(_memora) or {}
        except Exception as _e:
            logger.warning(f"Memory consolidation failed in chat fast-path: {_e}")
            _consol_res = {"status": "error", "error": type(_e).__name__}
        _cs = str(_consol_res.get("status", "error"))
        if _cs == "consolidated":
            if not _consol_res.get("records_examined"):
                _reply = (
                    "Done, Boss — I looked through today's memories and there was "
                    "nothing new to tidy up. Clean slate for tomorrow."
                )
            else:
                _reply = (
                    f"Done, Boss. I went through {_consol_res.get('records_examined')} memories from today: "
                    f"{_consol_res.get('duplicates_merged', 0)} near-duplicate{'s' if _consol_res.get('duplicates_merged') != 1 else ''} merged "
                    f"(the older copies stay in my audit trail), and "
                    + (
                        "I saved a one-line summary of the day."
                        if _consol_res.get("summary_stored")
                        else "I could not save the day summary — my memory store didn't answer."
                    )
                )
                if _consol_res.get("merges_skipped"):
                    _reply += f" {_consol_res['merges_skipped']} merge(s) were skipped because the store refused them — honest count, no faking."
                if _consol_res.get("aging_examined"):
                    _reply += (
                        f" Importance pass: {_consol_res.get('aging_examined')} memories scored, "
                        f"{_consol_res.get('aged_out', 0)} trivial one{'s' if _consol_res.get('aged_out', 0) != 1 else ''} aged out "
                        "(pinned facts untouched)."
                    )
        else:
            _reply = (
                "I couldn't reach my memory store to consolidate just now, Boss — "
                "nothing was changed. Try again in a moment."
            )
        return {
            "reply": _reply,
            "metadata": {
                "fast_path": True,
                "conversational": True,
                "memory_consolidation": True,
                "consolidation_status": _cs,
                "records_examined": _consol_res.get("records_examined", 0),
                "duplicates_merged": _consol_res.get("duplicates_merged", 0),
                "merges_skipped": _consol_res.get("merges_skipped", 0),
                "summary_stored": bool(_consol_res.get("summary_stored")),
            },
        }

    # =========================================================================
    # A0.59 Price Alerts (checklists F5/F6: alert rules → Telegram push)
    # =========================================================================
    # "alert me when BTC > 100k" parks a rule in the alert store; "my alerts"
    # lists them; "cancel alert <symbol>" removes one. The market-watch loop
    # (in agent_watch_tick) evaluates every rule hourly against the live Stratex
    # market query and pushes a Telegram message when a rule fires (latched
    # once per rule per day). Deterministic, BEFORE the watchlist path so
    # alert phrasing is never eaten by "watch topic" (the alert store keys on
    # rule_id; the watchlist store keys on topic text — disjoint namespaces).
    try:
        from friday.proactive.market_watch import (
            alert_store,
            is_alert_list_query,
            parse_alert_add,
            parse_alert_remove,
        )

        _alert_rule = parse_alert_add(raw_cmd)
        if _alert_rule:
            _stored = alert_store.add(_alert_rule)
            _n_alerts = len(alert_store.list())
            _reply = (
                f"On it, Boss — alert set: {_stored['symbol']} {_stored['direction']} {_stored['target']}. "
                f"The market-watch loop checks every hour; the moment it crosses, you'll get a Telegram ping. "
                f"({_n_alerts} alert{'s' if _n_alerts != 1 else ''} active. Say \"my alerts\" to list them.)"
            )
            return {
                "reply": _reply,
                "metadata": {
                    "fast_path": True,
                    "conversational": True,
                    "alert_add": True,
                    "rule_id": _stored["rule_id"],
                },
            }
        _cancel_target = parse_alert_remove(raw_cmd)
        if _cancel_target:
            _removed = False
            for _r in alert_store.list():
                if _cancel_target.upper() in _r["symbol"] or _cancel_target in _r.get("rule_id", ""):
                    _removed = alert_store.remove(_r["rule_id"]) or _removed
            _reply = (
                f"Done, Boss — alert on \"{_cancel_target}\" cancelled." if _removed
                else f"I checked my alert list, Boss, and nothing matched \"{_cancel_target}\". Say \"my alerts\" to see the active rules."
            )
            return {
                "reply": _reply,
                "metadata": {"fast_path": True, "conversational": True, "alert_remove": True, "removed": _removed},
            }
        if is_alert_list_query(cmd):
            _alerts = alert_store.list()
            if not _alerts:
                _reply = (
                    "No price alerts active, Boss. Tell me \"alert me when BTC > 100k\" "
                    "(or any symbol, above/below, any price) and the market-watch loop will ping you when it fires."
                )
            else:
                # BUG (found by ruff F821, 2026-11-12): _len was read inside the
                # f-string BEFORE the walrus on the right side of the same
                # replacement evaluated, so listing alerts with at least one
                # active rule raised NameError and the fast path silently
                # degraded. Compute the count first.
                _len = len(_alerts)
                _lines = [f"You have {_len} price alert{'s' if _len != 1 else ''} active, Boss:"]
                for _a in _alerts:
                    _last = str(_a.get("last_fired_ist") or "")[:10]
                    _when = f" (last fired {_last})" if _last else ""
                    _lines.append(f"• {_a['symbol']} {_a['direction']} {_a['target']}{_when}")
                _lines.append("The market-watch loop evaluates these hourly against the live Stratex market query.")
                _reply = "\n".join(_lines)
            return {
                "reply": _reply,
                "metadata": {"fast_path": True, "conversational": True, "alert_list": True},
            }
    except Exception as _ae:
        logger.debug(f"alert fast-path skipped: {_ae}")

    # =========================================================================
    # A0.58 Watchlist (checklists F8/F9: watch topics + daily briefings)
    # =========================================================================
    # "watch topic X" parks a topic in the watchlist store; "my watchlist"
    # lists it; "stop watching X" removes it. The daily briefing + change
    # detection run in the agent-watch lifespan loop (17:30 IST) — this path
    # is intake/management only, deterministic, BEFORE recall/remember so
    # watchlist phrasing is never eaten by a memory pattern.
    try:
        from friday.proactive.agent_watch import (
            is_watchlist_query,
            parse_watch_add,
            parse_watch_remove,
            watchlist_store,
        )

        _watch_topic = parse_watch_add(raw_cmd)
        if _watch_topic:
            _entry = watchlist_store.add_topic(_watch_topic)
            _n_topics = len(watchlist_store.topics())
            _reply = (
                f"On it, Boss — I'm now watching \"{_entry['topic']}\". Every evening "
                "(17:30 IST) I'll ask IntelX for an evidence-based brief and tell you "
                "only what CHANGED since the last one. Say \"my watchlist\" to see "
                f"everything I'm watching ({_n_topics} topic{'s' if _n_topics != 1 else ''})."
            )
            return {
                "reply": _reply,
                "metadata": {
                    "fast_path": True,
                    "conversational": True,
                    "watchlist_add": True,
                },
            }
        _unwatch_topic = parse_watch_remove(raw_cmd)
        if _unwatch_topic:
            if watchlist_store.remove_topic(_unwatch_topic):
                _reply = f"Done, Boss — I've stopped watching \"{_unwatch_topic}\". No more briefs on it."
            else:
                _reply = (
                    f"I checked my watchlist, Boss, and \"{_unwatch_topic}\" isn't on it — "
                    "nothing was removed. Say \"my watchlist\" to see the current topics."
                )
            return {
                "reply": _reply,
                "metadata": {
                    "fast_path": True,
                    "conversational": True,
                    "watchlist_remove": True,
                    "removed": _unwatch_topic in raw_cmd and "stopped" in _reply,
                },
            }
        if is_watchlist_query(cmd):
            _topics = watchlist_store.topics()
            if not _topics:
                _reply = (
                    "My watchlist is empty right now, Boss. Tell me \"watch topic <subject>\" "
                    "and I'll follow it with a daily evidence-based brief from IntelX."
                )
            else:
                _lines = [
                    f"I'm watching {_len} topic{'s' if (_len := len(_topics)) != 1 else ''} for you, Boss:"
                ]
                for _t in _topics:
                    _last = str(_t.get("last_brief_ist") or "")[:10]
                    _when = f" (last brief {_last})" if _last else " (first brief this evening)"
                    _lines.append(f"• {_t['topic']}{_when}")
                _lines.append("The evening briefing (17:30 IST) tells you what changed on each.")
                _reply = "\n".join(_lines)
            return {
                "reply": _reply,
                "metadata": {"fast_path": True, "conversational": True, "watchlist_list": True},
            }
    except Exception as _we:
        logger.debug(f"watchlist fast-path skipped: {_we}")

    # =========================================================================
    # A0.57 Mission Queue (checklists G6/G12: overnight missions + TODO intake)
    # =========================================================================
    # "add to tonight's missions: research X" parks real work in the file-backed
    # queue; "my missions" lists it; "run my missions now" executes it through
    # this same brain. Deterministic and BEFORE recall/remember so mission
    # phrasing is never eaten by a memory pattern ("remember to run X tonight"
    # keeps "remember" semantics — only explicit MISSION phrasing queues here).
    try:
        from friday.proactive.mission_queue import (
            is_add_mission_intent,
            is_list_missions_intent,
            is_run_missions_intent,
            mission_queue,
        )

        _mission_text = is_add_mission_intent(raw_cmd)
        if _mission_text:
            _mission = mission_queue.add(_mission_text, source="chat")
            _reply = (
                f"Queued for tonight, Boss: {_mission['command'][:140]}. I'll run it "
                "while you sleep (03:00–05:00 IST) and report the outcome with your "
                "morning brief. Say \"my missions\" any time to see the queue."
            )
            return {
                "reply": _reply,
                "metadata": {
                    "fast_path": True,
                    "conversational": True,
                    "mission_queued": True,
                    "mission_id": _mission["id"],
                },
            }
        if is_run_missions_intent(cmd):
            _pending_n = len(mission_queue.pending())
            if not _pending_n:
                _reply = "Nothing to run, Boss — the mission queue is empty."
            else:
                # Run in a worker thread (never block the event loop); the
                # thread bridges each command back onto this loop through
                # _run_brain_sync, so each mission gets the real brain.
                _report = await asyncio.to_thread(
                    mission_queue.execute_pending, _run_brain_sync
                )
                _reply = (
                    f"Ran {_report['executed']} mission(s), Boss: {_report['completed']} completed, "
                    f"{_report['failed']} failed, {_report['skipped']} skipped — results below."
                )
                for _r in _report.get("results", [])[:5]:
                    _icon = {"completed": "✅", "failed": "❌", "skipped": "⛔"}.get(_r["status"], "•")
                    _reply += f"\n{_icon} {_r['command'][:80]} → {(_r.get('reply') or '')[:120]}"
            return {
                "reply": _reply,
                "metadata": {"fast_path": True, "conversational": True, "mission_run": True},
            }
        if is_list_missions_intent(cmd):
            return {
                "reply": mission_queue.render_status(),
                "metadata": {"fast_path": True, "conversational": True, "mission_list": True},
            }
    except Exception as _me:
        logger.debug(f"mission fast-path skipped: {_me}")

    _recall_patterns = (
        "what do you remember", "do you remember", "you remember",
        "what do you know about me", "what do you know about my",
        "do you have memory", "do you have any memory", "your memory",
        "what did i say", "what did i tell you", "what have i told you",
        "my preferences", "recall my", "recall what",
        # TASK-REL-005 (2026-11-14): the natural attribute-recall shapes —
        # "what was my test phrase?" matched NONE of the patterns above, so
        # the question bypassed this deterministic recall entirely and the
        # LLM answered from a store the fact was never written to.
        # TASK-REL-022 (2026-11-14): the present-tense sibling "what is my"
        # was still missing — the round-3 question "What is my safe word?"
        # bypassed this gate the same way, crashed on the Groq failover
        # path, and after a confirmed forget was answered with an invented
        # safe word. All three tenses belong to the store, not the model.
        "what was my", "what is my", "what's my", "what did you store", "what did you save",
        "what have you stored", "what have you saved",
    )
    _remember_patterns = (
        "remember this", "remember that", "remember:", "remember ,",
        "note that", "don't forget", "dont forget", "keep in mind",
        "memorize this", "memorise this", "store this", "remember it",
    )
    # Recall wins over remember ("do you remember" is a question, not a store
    # command); both match at start or mid-sentence, but recall is checked
    # first so "do you remember when I told you to remember X" recalls.
    _is_recall = any(p in cmd for p in _recall_patterns)
    # TASK-STR-ANS-001: a recall-shaped question about the TRADING ACCOUNT
    # ("what is my Stratex balance?") is not a memory question — this gate
    # answered it from the memory store ("I don't have anything stored on
    # that yet", live 2026-11-15) and Stratex was never asked. Questions
    # naming Stratex or the portfolio fall through to the portfolio fast
    # path, which answers from Stratex's live snapshot.
    if _is_recall and ("stratex" in cmd or "portfolio" in cmd):
        _is_recall = False
    _is_remember = cmd.startswith("remember ") or any(
        cmd.startswith(p) or f" {p} " in f" {cmd} " or f" {p}:" in f" {cmd}" for p in _remember_patterns
    )

    if _is_recall:
        _hits: list[dict[str, Any]] = []
        _mem_error = ""
        _q_personal = any(p in cmd for p in (" me", "my ", "myself", "i "))
        # The question's content words, computed BEFORE the search: the
        # ranking below keys on them, and so does the spelling-variant
        # retry inside the search block. TASK-FRD-014: strip punctuation
        # from the tokens — the old set kept "color?" verbatim (the
        # token includes the question mark), so the subject word never
        # substring-matched any stored line and ranking degenerated to
        # (personal, length) among every "favorite"-bearing line; the
        # asked-about fact could fall below the 4-line cap or sort last
        # (proven live 2026-11-16: "What is my favorite color?" returned
        # the teal fact LAST and cut its clean duplicate entirely,
        # which is how the voice answer lost 'teal').
        _q_words = {
            _w.strip("?!.,;:'\"()")
            for _w in _clean_memory_line(cmd).split()
        }
        _q_words = {_w for _w in _q_words if len(_w) > 3}
        _stop = {"remember", "about", "what", "have", "tell", "does", "your", "you", "when", "where", "which"}
        _q_words -= _stop
        # TASK-FRD-019 (FRD-005 re-run #8, run 20261117-055507): the
        # len>3 filter above also dropped 3-letter SUBJECT words, so
        # "What is my favorite gem?" reduced to {"favorite"}: the
        # full-match retry block below (needs >= 2 content words)
        # never ran, ranking tied every favorite-bearing line at
        # overlap 1 and the length tiebreak put the longest line (the
        # chai user-model line) on top, and the direct-answer gate's
        # full-match test passed trivially on "favorite" alone — the
        # gate fired with the WRONG fact (its settled spoken reply was
        # the 75-char chai sentence; the voice model declined to speak
        # it for a gem question and alexandrite was never spoken).
        # 3-letter words are content words unless they are function
        # words: keep them, so the subject participates in ranking,
        # the retry block, and the gate's all-words-must-match test.
        _SHORT_FUNCTION_WORDS = {
            "the", "and", "for", "are", "was", "but", "not", "all",
            "any", "can", "has", "had", "did", "say", "she", "her",
            "his", "its", "our", "who", "how", "why", "now", "per",
            "via", "off", "out",
            # TASK-FRD-022 (PR #865 review follow-up): incidental
            # 3-letter verbs and pronouns. In a recall question these
            # only ever ride along ("the gem I saw", "the one I
            # got"); they are never the asked-about subject, yet as
            # content words they joined the gate's all-words test and
            # blocked the direct answer for such phrasings — no
            # stored line contains them, so nothing could full-match
            # and the honest list stood where the fact was known.
            # Subject NOUNS stay content words (gem, tea, car, dog…):
            # the all-words test over subject-bearing questions is
            # what keeps the wrong fact out.
            "saw", "one", "got", "get", "see", "ask", "let", "him",
        }
        _q_words |= {
            _w for _w in {
                _tok.strip("?!.,;:'\"()")
                for _tok in _clean_memory_line(cmd).split()
            }
            if len(_w) == 3 and _w not in _SHORT_FUNCTION_WORDS
            and _w not in _stop
        }
        # TASK-FRD-014 (drill finding): the store holds the SAME fact in
        # both spellings ("my favorite color is teal." / "My favourite
        # colour is teal.") from different sessions, so overlap matching
        # canonicalizes the owner's spelling variants on both sides.
        # Matching only — stored text and the spoken form stay verbatim.
        _SPELLING = {"favourite": "favorite", "colour": "color"}

        def _canon_word(word: str) -> str:
            return _SPELLING.get(word, word)

        def _canon_line(low: str) -> str:
            for _uk, _us in _SPELLING.items():
                low = low.replace(_uk, _us)
            return low

        _q_words = {_canon_word(_w) for _w in _q_words}
        # TASK-FRD-016 (2026-11-16): the FRD-014 canonical-spelling variant
        # of the question, computed here because the search block below
        # fires it CONCURRENTLY with the primary draw when it differs.
        _variant = _canon_line(raw_cmd[:200].lower())
        _want_variant = len(_q_words) >= 2 and _variant != raw_cmd[:200].lower()
        _variant_drawn = False
        try:
            from friday.memory.memora_client import memora_client as _memora
            from friday.memory.hygiene import is_unpresentable_recall_hit as _is_unpresentable
            # Search with the owner's own words — appending generic terms
            # ("preferences facts…") buried the real subject (live lesson:
            # "do you remember my chai preference" returned research junk).
            if _want_variant:
                # TASK-FRD-016 (2026-11-16): fire the primary draw and the
                # FRD-014 canonical-spelling variant draw CONCURRENTLY.
                # They are independent reads of the same store; the old
                # serial order (primary here, variant later inside the
                # full-match retry loop) stacked two full Memora searches
                # on every spelling-variant recall — and on the loaded
                # host each draw can consume the whole 15s recall budget,
                # so a UK-spelled question paid ~2x the recall latency of
                # the US form for the same answer (measured 2026-11-16:
                # one draw 3.5s calm / 15s+ distressed, local leg 0.1s).
                # The variant hits merge with the retry loop's exact
                # dedupe rule and pass through the same unpresentable
                # filter below; the retry loop still runs as the safety
                # net and now usually exits on its first full-match check.
                # A variant failure degrades to the old primary-only set;
                # a primary failure keeps the old error semantics.
                _draws = await asyncio.gather(
                    asyncio.to_thread(_memora.recall_memories, "friday", raw_cmd[:200], limit=10),
                    asyncio.to_thread(_memora.recall_memories, "friday", _variant, limit=10),
                    return_exceptions=True,
                )
                if isinstance(_draws[0], BaseException):
                    raise _draws[0]
                _hits = _draws[0] or []
                _primary_n = len(_hits)
                logger.info(
                    "memory recall: primary draw "
                    f"{raw_cmd[:200]!r} returned {_primary_n} hits "
                    f"for {raw_cmd[:60]!r}"
                )
                if isinstance(_draws[1], BaseException):
                    logger.debug(f"Memora variant recall skipped in memory fast-path: {_draws[1]}")
                else:
                    _seen_texts = {str(_h.get("content_text", "")) for _h in _hits}
                    _hits = _hits + [
                        _h for _h in (_draws[1] or [])
                        if str(_h.get("content_text", "")) not in _seen_texts
                    ]
                    _variant_drawn = True
                    logger.info(
                        "memory recall: primary variant draw "
                        f"{_variant[:200]!r} added {len(_hits) - _primary_n} new hits "
                        f"(merged {len(_hits)} hits) for {raw_cmd[:60]!r}"
                    )
            else:
                _hits = await asyncio.to_thread(_memora.recall_memories, "friday", raw_cmd[:200], limit=10) or []
                logger.info(
                    "memory recall: primary draw "
                    f"{raw_cmd[:200]!r} returned {len(_hits)} hits "
                    f"for {raw_cmd[:60]!r}"
                )
            if not _hits and _q_personal and not _q_words:
                # Generic personal question ("what do you remember about me")
                # has no subject words for search — probe owner facts directly.
                # TASK-MEM-CANON-04: the probe is for subject-less questions
                # only. A specific-subject question that drew zero hits
                # (live 2026-12-03: an absent beacon code) must reach the
                # honest-absence reply below, not an owner-fact dump.
                _hits = (
                    await asyncio.to_thread(_memora.recall_memories, "friday", "my favorite preference boss surendra", limit=10)
                    or []
                )
                logger.info(
                    "memory recall: owner-fact probe draw "
                    f"{'my favorite preference boss surendra'!r} returned {len(_hits)} hits "
                    f"for {raw_cmd[:60]!r}"
                )
            # Memory-hygiene fix (2026-11-13): stored monitor-spam lines
            # ("RAM usage is at 9%…", dialogue dumps) never reach a recall
            # answer — they are not memories of the owner.
            # TASK-REL-027 (2026-11-14, REL-022 residual (b)): agent
            # experience records ("[FAILURE WARNING ...]" learnings) are
            # not memories of the owner either — when they were the only
            # hits, this gate listed them under the confident header below
            # as if they were stored facts. The presentation predicate
            # excludes noise AND experience records before ranking, so a
            # store with nothing genuine for the question reaches the
            # honest not-found reply, never a dressed-up list.
            _hits = [h for h in _hits if not _is_unpresentable(h)]
        except Exception as _e:
            _mem_error = f"{type(_e).__name__}"
            logger.debug(f"Memora recall skipped in memory fast-path: {_e}")
        if not _hits and _q_personal and not _q_words and not _mem_error:
            # TASK-FRD-001 (2026-11-15): the first search DID return hits,
            # but every one was filtered out above as unpresentable
            # (dialogue dumps, agent logs, experience records). The
            # owner-fact probe inside the try only fired when the raw
            # search returned literally nothing, so a generic personal
            # question ("what do you remember about me") was answered
            # "my memory store came back empty" while owner facts sat in
            # the store unscored (live audit 2026-11-15: recall returned
            # remembered_count=0 forty seconds after a confirmed store).
            # Run the same probe before concluding the store is empty.
            try:
                from friday.memory.memora_client import memora_client as _memora
                from friday.memory.hygiene import is_unpresentable_recall_hit as _is_unpresentable
                _probe_hits = await asyncio.to_thread(
                    _memora.recall_memories, "friday", "my favorite preference boss surendra", limit=10
                ) or []
                _hits = [h for h in _probe_hits if not _is_unpresentable(h)]
                logger.info(
                    "memory recall: owner-fact probe draw "
                    f"{'my favorite preference boss surendra'!r} returned {len(_probe_hits)} hits "
                    f"({len(_hits)} presentable) for {raw_cmd[:60]!r}"
                )
            except Exception as _e2:
                logger.debug(f"Memora recall fallback probe skipped in memory fast-path: {_e2}")
        if len(_q_words) >= 2 and not _mem_error:
            # TASK-FRD-014: if NO presentable hit matches every question
            # content word, the search may have missed the fact
            # entirely — it is both spelling-sensitive and, under host
            # load, non-deterministically sparse (live 2026-11-16, the
            # same questions within minutes: "favourite colour" drew a
            # set whose hits ALL filtered out as unpresentable, then a
            # 5-hit set with no teal record; "favorite color" drew 17
            # hits with teal on top, then a 2-hit set with none).
            # Retry with the canonicalized spelling variant first (it
            # changes the draw AND the spelling), then once more with
            # the original query (a second draw), stopping as soon as
            # a full match lands; merged hits are deduped and filtered
            # like the primary set. Runs after the FRD-001 probe so
            # the filtered-to-empty shape is covered too; the same
            # fallback idiom as that probe, keyed on the miss shape.
            # TASK-FRD-017 adds one last draw in the stored fact's own
            # subject phrasing ("my favorite color") for the re-run #6
            # shape, where the variant + identical re-draw both landed
            # the same non-answering set — see the note at the retry
            # query construction below.
            def _has_full_match(_hit_list: list[dict[str, Any]]) -> bool:
                return any(
                    all(
                        _w in _canon_line(str(_h.get("content_text", "")).lower())
                        for _w in _q_words
                    )
                    for _h in _hit_list
                )

            _retry_queries: list[str] = []
            _variant = _canon_line(raw_cmd[:200].lower())
            # TASK-FRD-016: when the variant was already drawn
            # concurrently with the primary (above), don't pay for the
            # same draw twice — the original-query second draw remains.
            if _variant != raw_cmd[:200].lower() and not _variant_drawn:
                _retry_queries.append(_variant)
            _retry_queries.append(raw_cmd[:200])
            # TASK-FRD-017 (2026-11-16): a final SUBJECT-SHAPED draw.
            # FRD-005 re-run #6 (production): the primary draw and the
            # identical original-query re-draw BOTH returned the same
            # sparse non-answering set ({chai line, ZQ-marker line} —
            # the gate's 205-char reply was header + those two bullets
            # only), so the merged set held no full match, the FRD-014
            # direct answer never fired, and the voice bridge fell back
            # to handing the realtime model the bullet list to compose
            # from. Re-rolling the identical question-shaped query
            # re-rolls the same dice: the question words consume the
            # bounded lexical candidate set before the subject is
            # ranked (memora_client's own note), and the hybrid draw
            # is non-deterministically sparse under load. A query in
            # the stored fact's own phrasing — "my " + the question's
            # canonical content words in question order, e.g. "my
            # favorite color" — is a materially different draw against
            # both legs, the same idiom as the FRD-001 owner-fact
            # probe. It runs LAST, only while no full match has
            # landed, and merges with the same dedupe + filter; if it
            # lands the fact, ranking and the FRD-014 composition emit
            # spoken_summary + fact exactly as on the primary path.
            # If it also misses, nothing changes — the honest list
            # stands and no fact is templated from a non-matching
            # line (FRD-014's pinned semantics).
            _subject_words: list[str] = []
            for _w in _clean_memory_line(cmd).split():
                _cw = _canon_word(_w.strip("?!.,;:'\"()"))
                if _cw in _q_words and _cw not in _subject_words:
                    _subject_words.append(_cw)
            if len(_subject_words) >= 2:
                _subject_query = "my " + " ".join(_subject_words)
                if _subject_query not in {q.lower() for q in _retry_queries}:
                    _retry_queries.append(_subject_query)
            for _rq in _retry_queries:
                if _has_full_match(_hits):
                    break
                try:
                    from friday.memory.memora_client import memora_client as _memora_v
                    from friday.memory.hygiene import is_unpresentable_recall_hit as _is_unpresentable_v
                    _more = (
                        await asyncio.to_thread(_memora_v.recall_memories, "friday", _rq, limit=10)
                        or []
                    )
                    _before_retry = len(_hits)
                    _seen_texts = {
                        str(_h.get("content_text", "")) for _h in _hits
                    }
                    _hits = _hits + [
                        _h for _h in _more
                        if str(_h.get("content_text", "")) not in _seen_texts
                        and not _is_unpresentable_v(_h)
                    ]
                    # FRD-017 observability follow-up (2026-11-17): the
                    # old line logged only the merged total, so the
                    # journal could not distinguish "the subject draw
                    # ran and missed" from "it never ran" — FRD-005
                    # re-run #7 needed a full harness reproduction to
                    # settle which. The draw's query, its raw return
                    # count and the NEW hits it added now ride the same
                    # line; the original wording stays as the prefix so
                    # existing greps keep matching.
                    logger.info(
                        "memory recall: full-match retry merged "
                        f"{len(_hits)} hits for {raw_cmd[:60]!r} "
                        f"(draw {_rq[:60]!r} returned {len(_more)} hits, "
                        f"added {len(_hits) - _before_retry} new)"
                    )
                except Exception as _e3:
                    logger.debug(f"Memora full-match retry skipped: {_e3}")
                    break
        # Rank client-side so the answer leads with what he actually asked
        # about: question-word overlap wins, personal facts beat agent logs
        # (question words + spelling canonicalization are computed above,
        # before the search).
        def _is_agent_log(low: str) -> bool:
            return " executed " in low or "[agent task" in low or "bundle id" in low or "http 200" in low or "[memora response" in low

        def _mem_rank(item: dict[str, Any]) -> tuple[int, int, int]:
            _line = _clean_memory_line(str(item.get("content_text", "")))
            _low = _canon_line(_line.lower())
            _overlap = sum(1 for w in _q_words if w in _low)
            _personal = 1 if any(p in _low for p in ("my ", "i ", "i'm", "mine", "favorite", "prefer", "boss")) else 0
            _log_penalty = -4 if _is_agent_log(_low) else 0
            return (_overlap + _personal + _log_penalty, _personal, min(len(_line), 160))

        def _spoken_fact_form(sentence: str) -> str:
            # TASK-FRD-014: stored facts are first-person ("my favorite
            # color is teal."); the spoken answer addresses the owner
            # ("Your favorite color is teal."). Only the leading
            # possessive is rewritten — the fact itself stays verbatim.
            _s = sentence.strip()
            _low_s = _s.lower()
            if _low_s.startswith("my "):
                return "Your " + _s[3:]
            if _low_s.startswith("i'm "):
                return "You're " + _s[4:]
            if _low_s.startswith("i "):
                return "You " + _s[2:]
            return _s

        _ranked = sorted(_hits, key=_mem_rank, reverse=True)
        _lines: list[str] = []
        _seen_mem: set[str] = set()
        _top_fact_text = ""
        _top_full_match = False
        for _m in _ranked:
            _text = _clean_memory_line(str(_m.get("content_text", "")))
            _low = _text.lower()
            # A personal question never gets agent-log noise in the answer.
            if _q_personal and _is_agent_log(_low):
                continue
            # Dedupe on the first 60 chars too: near-duplicates that differ
            # only in a tail still read as the same line to the owner (live
            # 2026-11-13: the same boilerplate printed twice, differing late).
            _dedupe_key = _low[:60]
            if _text and len(_text) > 6 and _dedupe_key not in _seen_mem:
                _seen_mem.add(_dedupe_key)
                if not _lines:
                    # TASK-FRD-014: remember the leading line (untruncated)
                    # and whether it matches EVERY question content word —
                    # the direct-answer composition below keys on it.
                    _top_fact_text = _text
                    _top_full_match = bool(_q_words) and all(
                        _w in _canon_line(_low) for _w in _q_words
                    )
                if len(_text) > 130:
                    _text = _text[:127].rstrip() + "…"
                _lines.append(f"• {_text}")
            if len(_lines) >= 4:
                break
        # TASK-MEM-CANON-04: a specific-subject question whose subject no
        # stored line matches must be reported absent, not answered with a
        # confident neighbour list (live 2026-12-03: "MEM-CANON-99 beacon
        # harbor" returned the MEM-CANON-04 line under "Of course I
        # remember", and an absent beacon code returned owner facts).
        # Full match = one presentable hit containing every question
        # content word (the FRD-014 test); anything less leads with the
        # honest absence and labels neighbours as closest lines only.
        _hit_texts = [
            _canon_line(_clean_memory_line(str(_h.get("content_text", ""))).lower())
            for _h in _hits
        ]
        _any_full_match = bool(_q_words) and any(
            all(_w in _t for _w in _q_words) for _t in _hit_texts
        )
        _unmatched_words = sorted(
            _w for _w in _q_words if not any(_w in _t for _t in _hit_texts)
        )
        _absent_subject = bool(_q_words) and not _any_full_match
        if _absent_subject:
            _subject = ", ".join(_unmatched_words or sorted(_q_words))
            _reply = (
                f"I don't have anything stored matching '{_subject}' yet, Boss — "
                "nothing in my memory store mentions it."
            )
            if _lines:
                _reply += "\n\nClosest lines I do hold:\n\n" + "\n".join(_lines)
            else:
                _reply += " Tell me what matters and I'll keep it: just say 'remember that…'."
        elif _lines:
            _reply = "Of course I remember, Boss. Here's what I'm holding onto:\n\n" + "\n".join(_lines)
        else:
            _reply = (
                "I don't have anything stored on that yet, Boss — my memory store came back empty. "
                "Tell me what matters and I'll keep it: just say 'remember that…'."
            )
        if _mem_error:
            _reply = f"My memory service is out of reach right now ({_mem_error}), Boss — I'll be honest: I can't check it this second. Say it again in a moment."
        # TASK-FRD-014 (D10): a SPECIFIC attribute question ("what is my
        # favorite color?") whose leading hit matches every question
        # content word HAS a direct answer — compose it deterministically
        # and hand it to the voice bridge via spoken_summary (which the
        # bridge prefers for answered results), instead of leaving the
        # realtime model to mine the fact out of the bullet list (FRD-005
        # re-run #4: it spoke "I have your favorite color safely recorded
        # in my memory" and never said 'teal'). The spoken form becomes
        # the direct answer; TASK-MEM-CANON-04 leads the text reply with
        # the same direct answer (below), because 130-char bullet
        # truncation can cut the answering sentence out of a longer
        # record on the chat text surface. Browsing
        # questions ("what do you remember about me") leave no content
        # words after stopwords, so they never take this branch.
        _fact_sentence = ""
        _spoken_summary: str | None = None
        if _top_fact_text and _top_full_match and not _mem_error:
            _sents = [
                _s.strip()
                for _s in re.split(r"(?<=[.!?])\s+", _top_fact_text)
                if _s.strip()
            ]
            if _sents:
                _best_sent = max(
                    _sents,
                    key=lambda _s: sum(
                        1 for _w in _q_words if _w in _canon_line(_s.lower())
                    ),
                )
                if all(_w in _canon_line(_best_sent.lower()) for _w in _q_words):
                    _fact_sentence = _best_sent
                    _spoken_summary = _spoken_fact_form(_best_sent)
        if _spoken_summary:
            # TASK-MEM-CANON-04: lead the text reply with the direct
            # answer; the supporting list follows. Voice still prefers
            # metadata.spoken_summary, which is unchanged.
            _reply = _spoken_summary + "\n\n" + _reply
        _meta: dict[str, Any] = {
            "fast_path": True,
            "conversational": True,
            "memory_recall": True,
            "remembered_count": len(_lines),
            "memory_service_error": _mem_error or None,
        }
        if _spoken_summary:
            _meta["spoken_summary"] = _spoken_summary
            _meta["fact"] = _fact_sentence
        if _absent_subject:
            _meta["absent_subject"] = _unmatched_words
        return {
            "reply": _reply,
            "metadata": _meta,
        }

    if _is_remember:
        # Extract the payload after the command phrase — wherever the phrase
        # sits in the message. TASK-REL-005 (2026-11-14): the old code only
        # stripped the phrase when the message STARTED with it, so "FRIDAY,
        # remember this for me: my test phrase is…" stored the ENTIRE raw
        # instruction (vocative, command wording and the trailing "Confirm
        # what you stored.") as the fact.
        _payload = raw_cmd
        _voc = re.match(r"^\s*(?:hey\s+|ok\s+|okay\s+)?friday[\s,:\-]+", raw_cmd, flags=re.IGNORECASE)
        if _voc:
            _payload = raw_cmd[_voc.end():]
        _low_payload = _payload.lower()
        _cut, _cut_len = -1, 0
        for _pfx in (
            "remember this", "remember that", "remember it", "remember",
            "note that", "don't forget that", "dont forget that",
            "don't forget", "dont forget", "keep in mind that", "keep in mind",
            "memorize this", "memorise this", "store this",
        ):
            _idx = _low_payload.find(_pfx)
            if _idx >= 0 and (_cut < 0 or _idx < _cut or (_idx == _cut and len(_pfx) > _cut_len)):
                _cut, _cut_len = _idx, len(_pfx)
        if _cut >= 0:
            _payload = _payload[_cut + _cut_len:]
        _payload = _payload.strip().lstrip(":, -–").strip()
        # Command residue that is not part of the fact: "remember this boss:
        # X" / "remember this for me: X".
        # TASK-FRD-014: a sentence-final period is residue too — "remember
        # this for me. My favorite color is teal." used to store the whole
        # string verbatim ("for me. My favorite color is teal.") because
        # '.' was not in the follower class (production store, 2026-11-16).
        _residue = re.match(r"^(?:boss|for me)(?:[\s,:\-]+|\.\s*)", _payload, flags=re.IGNORECASE)
        if _residue:
            _payload = _payload[_residue.end():]
        # A trailing meta-instruction ("Confirm what you stored.") is part of
        # the command TO FRIDAY, not part of the fact — drop that sentence.
        _sentences = re.split(r"(?<=[.!?])\s+", _payload)
        if len(_sentences) > 1 and re.match(
            r"^(?:please\s+)?(?:confirm|acknowledge|let me know|tell me when|verify)\b",
            _sentences[-1].strip(), flags=re.IGNORECASE,
        ):
            _payload = " ".join(_sentences[:-1]).strip()
        _payload = _clean_memory_line(_payload)
        if not _payload:
            _payload = raw_cmd.strip()
        if len(_payload) > 400:
            _payload = _payload[:397].rstrip() + "…"
        _stored = False
        _store_error = ""
        _tier = "normal"
        try:
            from friday.memory.memora_client import memora_client as _memora
            from friday.memory.importance import score_importance

            # B8: every fact is scored BEFORE storing — core life facts are
            # pinned (importance 0.98, exempt from aging), small talk is
            # stored low (0.20) and ages out after a week; the owner is told
            # which tier his fact landed in.
            _verdict = score_importance(_payload)
            _tier = _verdict.tier
            _res = await asyncio.to_thread(
                _memora.record_fact,
                agent_name="friday",
                fact_text=_payload,
                category="owner_fact",
                importance=_verdict.score,
            )
            _status = str((_res or {}).get("status", "")).lower()
            _stored = bool(_res) and (_status in {"success", "created", "stored", "local_only"}
                                      or (not _status and bool(_res.get("id") or _res.get("memory_id"))))
        except Exception as _e:
            _store_error = f"{type(_e).__name__}"
            logger.warning(f"Memora record_fact failed in memory fast-path: {_e}")
        if _stored:
            _tier_note = (
                " That one's pinned — it never fades."
                if _tier == "pinned"
                else (" I'll keep it, but small stuff like that fades from my active memory after a while."
                      if _tier == "trivial" else "")
            )
            if _status == "local_only":
                _reply = f"Saved on the local memory backend, Boss: {_payload}. Shared Memora synchronization is not confirmed."
            else:
                _reply = f"Got it, Boss — locked in: {_payload}. That's mine to keep now.{_tier_note}"
        else:
            _reply = (
                "I couldn't reach my memory store just now, Boss, so I have NOT saved that — "
                "say it again in a moment and I'll keep it safe."
            )
            if _store_error:
                logger.warning(f"memory fast-path store error: {_store_error}")
        return {
            "reply": _reply,
            "metadata": {
                "fast_path": True,
                "conversational": True,
                "memory_store": _stored,
                "fact": _payload,
                "importance_tier": _tier,
            },
        }

    # =========================================================================
    # A9. Tone gate (casual / sarcastic banter — FRIDAY plays along)
    # =========================================================================
    # Narrow exact-match banter patterns answered with warm, first-person
    # comebacks. Placed AFTER the memory gates ("remember" phrasing is never
    # banter) and BEFORE the mode toggles — jokes never reach a router that
    # might answer them literally.
    from friday.persona.tone import tone_reply

    _tone = tone_reply(raw_cmd)
    if _tone is not None:
        return _tone

    # =========================================================================
    # A. Autonomous Mode Toggles & Directives
    # =========================================================================
    if any(k in cmd for k in [
        "activate autonomous mode", "enable autonomous mode", "turn on autonomous mode",
        "autonomous mode on", "autonomous on", "start autonomous mode", "run autonomously"
    ]):
        autonomous_controller.toggle(True)
        mode_status = autonomous_controller.get_status()
        return {
            "reply": (
                "Autonomous Mode is ACTIVE for this running process only; the toggle is not saved and resets "
                "to the configured setting after restart. Safety policy remains in force, and DANGEROUS actions "
                "still require explicit confirmation."
            ),
            "metadata": {
                "fast_path": True,
                "autonomous": True,
                "autonomous_mode": True,
                "full_access_mode": mode_status["full_access_mode"],
                "sensitive_actions_auto_approved": mode_status["sensitive_actions_auto_approved"],
                "autonomous_mode_persistence": "runtime_only",
            },
        }

    if any(k in cmd for k in [
        "deactivate autonomous mode", "disable autonomous mode", "turn off autonomous mode",
        "autonomous mode off", "autonomous off", "stop autonomous mode", "manual mode"
    ]):
        autonomous_controller.toggle(False)
        mode_status = autonomous_controller.get_status()
        reply = "Autonomous Mode is OFF for this running process only; the configured setting applies after restart."
        if mode_status["full_access_mode"]:
            reply += " Full-access compatibility mode remains ON, so SENSITIVE actions may still be auto-approved."
        else:
            reply += " Standing by for manual approval of SENSITIVE actions."
        reply += " DANGEROUS actions still require explicit confirmation."
        return {
            "reply": reply,
            "metadata": {
                "fast_path": True,
                "autonomous": False,
                "autonomous_mode": False,
                "full_access_mode": mode_status["full_access_mode"],
                "sensitive_actions_auto_approved": mode_status["sensitive_actions_auto_approved"],
                "autonomous_mode_persistence": "runtime_only",
            },
        }

    # =========================================================================
    # B. Autonomous Self-Healing & Auto-Repair Directives
    # =========================================================================
    if any(k in cmd for k in [
        "fix yourself", "fix it by yourself", "fix by yourself", "auto fix",
        "self repair", "self heal", "diagnose and repair", "fix errors", "repair system", "fix it"
    ]):
        return await autonomous_controller.execute_self_repair()

    # =========================================================================
    # C. Autonomous Specialist Agent Control Directives
    # =========================================================================
    agent_id, sub_task = autonomous_controller.detect_agent_directive(raw_cmd)
    if agent_id and sub_task:
        return await autonomous_controller.execute_agent_control(agent_id, sub_task)

    # Contact-only greetings were handled above without proactive private
    # recall or tool dispatch. Composite requests continue on their actual
    # intent path rather than being swallowed by a greeting substring.
    if any(k in cmd for k in ["not tracking", "hands are not tracking", "these two hands", "two hands", "tracking", "gesture", "calibrate hands", "test hands"]):
        return {"reply": "Dual-hand optical sensors are active and calibrated. Hold both hands facing the camera with open palms for reticle lock.", "metadata": {"fast_path": True, "conversational": True}}

    if cmd.rstrip(" .!?") in {"who are you", "who made you", "what are you", "your name", "what is your name"}:
        return {"reply": "I'm FRIDAY, the conversational assistant in FRIDAY Universe.", "metadata": {"fast_path": True, "conversational": True}}

    if any(k in cmd for k in ["thank you", "thanks", "great job", "good job", "nice", "awesome"]):
        _user = getattr(_live_settings(), "user_name", "Surendra") or "Surendra"
        return {"reply": f"Anytime, {_user}. That's what I'm here for.", "metadata": {"fast_path": True, "conversational": True}}

    if any(k in cmd for k in ["what can you do", "help", "features", "commands", "what are your capabilities", "capabilities", "what do you do"]):
        return {
            "reply": "I can launch Windows applications, open and search websites, control the Windows media session, capture screenshots, monitor system telemetry, and orchestrate the specialist agents when they answer. Website playback and account actions require a working service integration.",
            "metadata": {"fast_path": True, "conversational": True},
        }

    if cmd in ["on", "and", "the", "a", "an", "in", "to", "for", "is", "it", "so", "but", "or", "er", "put", "um", "uh", "test"]:
        return {"reply": "I am listening, Surendra. Tell me what directive to execute.", "metadata": {"fast_path": True, "conversational": True}}

    # 1. Master Fleet & All-Agents Matrix
    if any(k in cmd for k in ["status of all agents", "all agents", "fleet status", "ecosystem status", "check all agents", "universe status", "agents status", "all agent"]):
        return await fleet_client.get_fleet_summary()

    # 2. Live Specialist Agent Direct Execution
    for agent_id in ["inference", "stratex", "memora", "intelx", "futuris", "cortex", "forge", "sentinel", "vyralx"]:
        if (
            cmd.startswith(f"ask {agent_id}")
            or cmd.startswith(f"{agent_id} ")
            or cmd.startswith(f"@{agent_id}")
            or cmd == f"ask {agent_id}"
            or cmd == agent_id
            or f"ask {agent_id}" in cmd
        ):
            # Extract user directive
            sub_q = raw_cmd
            for prefix in [f"ask {agent_id}", f"@{agent_id}", agent_id, f"ask {agent_id.capitalize()}", agent_id.capitalize()]:
                if sub_q.lower().startswith(prefix.lower()):
                    sub_q = sub_q[len(prefix):].strip()
                    break
            if not sub_q:
                sub_q = "Report operational status, active metrics, and readiness."

            fallback_data = {
                "reply": f"⚡ [{agent_id.upper()} // DEGRADED] Peer is temporarily unavailable.",
                "metadata": {"agent_id": agent_id, "status": "degraded", "fallback": True},
                "success": False,
                "error": "PEER_TIMEOUT",
            }
            _askers = {
                "inference": fleet_client.ask_inference,
                "memora": fleet_client.ask_memora,
                "stratex": fleet_client.ask_stratex,
                "intelx": fleet_client.ask_intelx,
                "futuris": fleet_client.ask_futuris,
                "cortex": fleet_client.ask_cortex,
                "forge": fleet_client.ask_forge,
                "sentinel": fleet_client.ask_sentinel,
                "vyralx": fleet_client.ask_vyralx,
            }
            peer_result = await safe_peer_call(
                _askers[agent_id](sub_q), fallback_data=fallback_data, peer_name=agent_id
            )
            # TASK-REL-007C: direct-agent asks are real delegations — record
            # them in the unified ledger the console counter reads (they
            # previously never landed there, so the counter stayed 0).
            try:
                from friday.tools.builtin.fleet_dispatch import record_specialist_dispatch

                _meta = peer_result.get("metadata") or {} if isinstance(peer_result, dict) else {}
                _ok = not (
                    not isinstance(peer_result, dict)
                    or peer_result.get("success") is False
                    or _meta.get("fallback")
                )
                record_specialist_dispatch(
                    "",
                    agent_id,
                    sub_q,
                    "success" if _ok else "failed",
                    error="" if _ok else str(peer_result.get("error") or "peer call failed"),
                )
            except Exception as exc:  # noqa: BLE001 — ledger must never sink a reply
                logger.debug(f"direct-agent dispatch not recorded ({type(exc).__name__}: {exc})")
            return peer_result

    # 2. Android Automation Fast-paths
    try:
        if "on phone" in cmd or "on android" in cmd or cmd.startswith("phone ") or cmd.startswith("android "):
            # Check if device is connected first
            if not android.is_connected():
                return {
                    "reply": "No Android device connected via ADB. Connect your phone via USB with USB Debugging enabled.",
                    "metadata": {
                        "fast_path": True,
                        "device": "android",
                        "adb_connected": False,
                        "success": False,
                    },
                }

            # Android App Launch fast-path
            for app_name in ["youtube", "chrome", "maps", "camera", "settings", "whatsapp", "spotify", "instagram", "calculator"]:
                if app_name in cmd:
                    success = android.open_app(app_name)
                    msg = (
                        f"Opened {app_name.capitalize()} on Android device."
                        if success
                        else f"Failed to launch {app_name} on Android."
                    )
                    return {
                        "reply": msg,
                        "metadata": {
                            "fast_path": True,
                            "device": "android",
                            "action": "open_app",
                            "success": success,
                        },
                    }
            if "home" in cmd:
                success = android.press_key("home")
                msg = "Pressed Home on Android device." if success else "Failed to press Home on Android."
                return {
                    "reply": msg,
                    "metadata": {"fast_path": True, "device": "android", "action": "home", "success": success},
                }
            if "back" in cmd:
                success = android.press_key("back")
                msg = "Pressed Back on Android device." if success else "Failed to press Back on Android."
                return {
                    "reply": msg,
                    "metadata": {"fast_path": True, "device": "android", "action": "back", "success": success},
                }
    except Exception as ae:
        logger.warning(f"Android fast-path error: {ae}")

    # 3. Windows FRIDAY Master Laptop Directives (YouTube, websites, media, volume, apps, folders, system)
    try:
        from friday.devices.windows_friday import windows_friday
        handled, friday_reply, friday_meta = windows_friday.handle_directive(
            raw_cmd, authorizer=getattr(agent, "authorizer", None)
        )
        if handled:
            friday_meta["fast_path"] = True
            friday_meta["device"] = "windows"
            return {"reply": friday_reply, "metadata": friday_meta}
    except Exception as fe:
        logger.warning(f"Windows FRIDAY controller error: {fe}")

    try:
        # Screen Perception Fast-path ("What's on my screen now")
        # Truth fix (2026-11-13, ZAI Agent 2): on the cloud host this path used
        # to answer "Screen and window telemetry is active" for a HEADLESS
        # container that has no screen — a fabricated result, exactly the
        # "fake answers" class the owner called out. Real routing now:
        # a locally-attached desktop (laptop/Windows runner) reports its real
        # foreground window; otherwise the laptop bridge is asked, and if no
        # laptop tunnel is connected the reply says so and how to fix it.
        if any(k in cmd for k in ["what's on my screen", "what is on my screen", "whats on my screen", "read my screen", "screen content", "look at my screen", "screen now", "view my screen", "access my screen", "see my screen"]):
            import ctypes

            if hasattr(ctypes, "windll"):
                # Running ON a real Windows desktop (owner's laptop build):
                # the foreground window title is a real measurement.
                user32 = ctypes.windll.user32
                hwnd = user32.GetForegroundWindow()
                length = user32.GetWindowTextLengthW(hwnd)
                title = ""
                if length > 0:
                    buff = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buff, length + 1)
                    title = buff.value
                active_summary = f"Active window: '{title}'." if title else "Desktop display active."
                reply = (
                    f"I am perceiving your environment. {active_summary} Screen and window telemetry is "
                    "active; specialist-agent status is a separate check."
                )
                return {"reply": reply, "metadata": {"fast_path": True, "device": "windows", "action": "screen_perception", "active_window": title}}

            # Cloud host: the owner's screen is only reachable through a
            # connected laptop-bridge tunnel. Anything else would be theater.
            _screen_meta: dict[str, Any] = {"fast_path": True, "action": "screen_perception"}
            try:
                devices = await laptop_bridge.list_devices()
                connected = [d for d in devices if d.get("online")]
                if connected:
                    _dev = connected[0]
                    _laptop_id = str(_dev.get("laptop_id") or _dev.get("id") or "laptop")
                    evidence = await laptop_bridge.execute(
                        _laptop_id, "screenshot", 20.0, {}
                    )
                    _shot = ""
                    if isinstance(evidence, dict) and evidence.get("ok"):
                        _shot = str(evidence.get("output") or "").strip()
                    if _shot:
                        reply = (
                            f"Your laptop '{_laptop_id}' is bridged. I just captured your live screen — "
                            f"it's saved on the laptop at {_shot}. (The bridge ships evidence, not image "
                            "bytes, so I can't render it in this chat yet — but the capture is real and fresh.)"
                        )
                    else:
                        _err = str(evidence.get("error") or "unknown error") if isinstance(evidence, dict) else "unknown error"
                        reply = (
                            f"Your laptop '{_laptop_id}' is bridged, but the screenshot command failed "
                            f"on the laptop side: {_err}. Nothing was captured."
                        )
                    return {
                        "reply": reply,
                        "metadata": {**_screen_meta, "device": "laptop-bridge", "laptop_id": _laptop_id, "capture_ok": bool(_shot)},
                    }
            except Exception as _bridge_exc:
                logger.debug(f"laptop-bridge screen access failed: {_bridge_exc}")

            return {
                "reply": (
                    "I can't see your screen from the cloud, and I won't pretend I can: this server is "
                    "headless, and no laptop bridge is connected right now. To give me real screen access, "
                    "run the FRIDAY laptop bridge on your Windows machine "
                    "(python FRIDAY/scripts/laptop_bridge_client.py) with your control key — then "
                    "'what's on my screen' returns your live screenshot and active window."
                ),
                "metadata": {**_screen_meta, "device": "cloud", "bridge_connected": False},
            }

        # Universal Application & File Launcher Fast-path
        # (trading-intent guard: "open a live OANDA position ..." is a trade
        # request, never a desktop launch — QA-loop misroute fix 2026-11-13)
        if (
            cmd.startswith("open ")
            or cmd.startswith("launch ")
            or cmd.startswith("start ")
        ) and not _TRADING_INTENT_RE.search(cmd):
            target_str = re.sub(r"^(?:open|launch|start)\s+(?:the\s+)?(?:file|folder|app|application|program|directory)?\s*", "", raw_cmd, flags=re.IGNORECASE).strip()
            t_low = target_str.lower()
            
            if any(k in t_low for k in ["chrome", "google chrome", "browser"]):
                ok, msg = launch_desktop_app("chrome")
                return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "chrome", "success": ok}}
            elif any(k in t_low for k in ["notepad", "text editor"]):
                ok, msg = launch_desktop_app("notepad")
                return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "notepad", "success": ok}}
            elif any(k in t_low for k in ["calc", "calculator"]):
                ok, msg = launch_desktop_app("calculator")
                return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "calculator", "success": ok}}
            elif any(k in t_low for k in ["vscode", "vs code", "code", "visual studio code"]):
                ok, msg = launch_desktop_app("vscode")
                return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "vscode", "success": ok}}
            elif any(k in t_low for k in ["explorer", "file explorer", "files", "my files", "this pc"]):
                ok, msg = launch_desktop_app("explorer")
                return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "explorer", "success": ok}}
            elif any(k in t_low for k in ["terminal", "cmd", "powershell"]):
                ok, msg = launch_desktop_app("terminal")
                return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "terminal", "success": ok}}
            elif "download" in t_low:
                p = os.path.join(os.path.expanduser("~"), "Downloads")
                os.startfile(p)
                return {"reply": f"Opened Downloads: {p}", "metadata": {"fast_path": True, "path": p}}
            elif "desktop" in t_low:
                p = os.path.join(os.path.expanduser("~"), "Desktop")
                os.startfile(p)
                return {"reply": f"Opened Desktop: {p}", "metadata": {"fast_path": True, "path": p}}
            elif "document" in t_low:
                p = os.path.join(os.path.expanduser("~"), "Documents")
                os.startfile(p)
                return {"reply": f"Opened Documents: {p}", "metadata": {"fast_path": True, "path": p}}

            # Check if direct file/folder exists
            if os.path.exists(target_str):
                os.startfile(target_str)
                return {"reply": f"Opened '{target_str}'.", "metadata": {"fast_path": True, "path": target_str}}

            for base in [r"d:\FRIDAY Universe", r"d:\FRIDAY Universe\FRIDAY", os.path.expanduser("~")]:
                cand = os.path.join(base, target_str)
                if os.path.exists(cand):
                    os.startfile(cand)
                    return {"reply": f"Opened '{cand}'.", "metadata": {"fast_path": True, "path": cand}}

            ok, msg = _launch_target_verified(target_str)
            if ok:
                return {"reply": msg, "metadata": {"fast_path": True, "target": target_str, "success": True}}
            return {
                "reply": msg,
                "metadata": {"fast_path": True, "target": target_str, "success": False, "refused": True},
            }

        if _looks_like_launch(cmd) and any(k in cmd for k in ["chrome", "google chrome", "swipe right"]):
            ok, msg = launch_desktop_app("chrome")
            return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "chrome", "success": ok}}
        elif _looks_like_launch(cmd) and any(k in cmd for k in ["notepad", "text editor", "swipe left"]):
            ok, msg = launch_desktop_app("notepad")
            return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "notepad", "success": ok}}
        elif _looks_like_launch(cmd) and any(k in cmd for k in ["calc", "calculator"]):
            ok, msg = launch_desktop_app("calculator")
            return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "calculator", "success": ok}}
        elif _looks_like_launch(cmd) and any(k in cmd for k in ["code", "vscode", "vs code"]):
            ok, msg = launch_desktop_app("vscode")
            return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "code", "success": ok}}
        elif _looks_like_launch(cmd) and any(k in cmd for k in ["edge", "microsoft edge"]):
            ok, msg = launch_desktop_app("edge")
            return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "edge", "success": ok}}
        elif _looks_like_launch(cmd) and any(k in cmd for k in ["explorer", "file explorer", "files"]):
            ok, msg = launch_desktop_app("explorer")
            return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "explorer", "success": ok}}
        elif _looks_like_launch(cmd) and any(k in cmd for k in ["paint", "mspaint"]):
            ok, msg = launch_desktop_app("paint")
            return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "paint", "success": ok}}
        elif _looks_like_launch(cmd) and any(k in cmd for k in ["terminal", "cmd", "powershell"]):
            ok, msg = launch_desktop_app("terminal")
            return {"reply": msg, "metadata": {"fast_path": True, "device": "windows", "app": "terminal", "success": ok}}
        elif _looks_like_launch(cmd) and any(k in cmd for k in ["screenshot", "capture screen", "snapshot"]):
            res = agent.tools.execute(name="get_screen_snapshot", arguments={})
            snap_tool = agent.tools.get("get_screen_snapshot")
            b64_img = ""
            if snap_tool and getattr(snap_tool, "last_snapshot", None):
                snap = snap_tool.last_snapshot
                if snap and getattr(snap, "image_bytes", None):
                    import base64
                    b64_img = f"data:image/png;base64,{base64.b64encode(snap.image_bytes).decode('ascii')}"
            return {"reply": res.content or "Captured desktop screenshot.", "metadata": {"fast_path": True, "device": "windows", "action": "screenshot", "image_b64": b64_img}}
        elif any(k in cmd for k in ["system status", "specs", "cpu status", "cpu usage", "system info"]):
            import psutil
            vm = psutil.virtual_memory()
            res = agent.tools.execute(name="get_system_info", arguments={})
            return {
                "reply": res.content,
                "metadata": {
                    "fast_path": True,
                    "device": "windows",
                    "action": "specs",
                    "telemetry": {
                        "cpu_percent": psutil.cpu_percent(interval=None),
                        "ram_percent": vm.percent,
                        "ram_total_gb": round(vm.total / (1024**3), 2),
                        "ram_used_gb": round(vm.used / (1024**3), 2),
                        "cores": psutil.cpu_count(logical=True),
                    },
                },
            }
        # Router truth fix (2026-11-13): the old bare-substring list
        # ("time", "date") hijacked "What is 17 TIMES 23" into a clock
        # reading. Time/date intent must be the WHOLE question.
        elif re.fullmatch(
            r"(?:what(?:'s| is)? (?:the |current )?)?(?:time|date|day|today)(?: is it)?[\s?.!]*",
            cmd.strip(),
        ):
            res = agent.tools.execute(name="get_time_date", arguments={})
            return {"reply": res.content, "metadata": {"fast_path": True, "device": "windows"}}
    except Exception as e:
        # TASK-REL-027: the raw exception is operator detail, never a user
        # reply (same defect class REL-022 closed in agent.py) — log it,
        # name only its type in metadata, and answer with a clean line.
        logger.warning(f"Device/screen fast-path failed: {type(e).__name__}: {e}")
        return {
            "reply": (
                "That quick action hit a snag, Boss — I couldn't complete it just now. "
                "The details are in my logs; give it another try in a moment."
            ),
            "metadata": {"error": True, "fast_path_error": type(e).__name__},
        }

    # 2.5 TASK-REL-023: simple factual-question lane. A one-fact general
    # knowledge question ("What is the capital of Australia?") otherwise
    # pays the full cognitive loop — intent tier, memory recall, and an
    # LLM call carrying ~95 tool schemas — measured 12.4s end-to-end for
    # a one-word answer on an idle evening and 50-60s under round-3 load.
    # The lane answers with ONE provider call, no tools attached, and is
    # strictly fail-open: any doubt about the question's shape, any
    # provider error, an empty reply, or the model's own NO_LANE verdict
    # falls through to the cognitive loop unchanged.
    if _looks_like_simple_factual_question(cmd):
        try:
            lane_reply = await asyncio.wait_for(
                asyncio.get_event_loop().run_in_executor(None, _simple_question_answer, raw_cmd),
                timeout=25.0,
            )
        except Exception:
            lane_reply = None
        if lane_reply:
            return {
                "reply": lane_reply,
                "metadata": {
                    "fast_path": True,
                    "conversational": True,
                    "general_knowledge_lane": True,
                    "provider": getattr(agent.llm, "provider_name", None),
                    "model": getattr(agent.llm, "model", None),
                    "success": True,
                },
            }

    # 3. Central Agent Cognitive & Tool Execution Loop
    try:
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(None, agent.process_message, raw_cmd)
        content = getattr(response, "content", "") or str(response)
        if any(w in content.lower() for w in ["ambiguous", "jumbled", "cut off", "incomplete", "please clarify"]):
            content = "I am standing by, Surendra. What would you like me to do?"
        metadata = getattr(response, "metadata", {}) or {}
        return {"reply": content, "metadata": metadata}
    except Exception as exc:
        logger.warning(f"Cognitive loop exception: {exc}")
        if autonomous_controller.is_autonomous():
            repair_report = await autonomous_controller.execute_self_repair(context=str(exc))
            return {
                "reply": f"⚠️ FRIDAY could not complete the request ({type(exc).__name__}).\n\n{repair_report['reply']}",
                "metadata": {
                    "autonomous": True,
                    "self_repair_attempted": False,
                    "execution_failed": True,
                    "success": False,
                    "error": type(exc).__name__,
                },
            }
        return {
            "reply": (
                f"FRIDAY could not process this request ({type(exc).__name__}). "
                "No action is being reported as completed. Please retry or provide more detail."
            ),
            "metadata": {
                "fallback": True,
                "execution_failed": True,
                "success": False,
                "error": type(exc).__name__,
            },
        }


# Historical note: duplicate `/api/android`, `/api/system_telemetry`, and
# `/api/telemetry` handlers once lived here. FastAPI resolves routes in
# registration order, leaving later copies unreachable; one of those copies
# hardcoded Windows telemetry. Keep the canonical, measured handlers above and
# guard route uniqueness in `test_the_telemetry_routes_are_not_shadowed`.

class ChatRequest(BaseModel):
    message: str = ""


def _memory_consolidation_intent(cmd: str) -> bool:
    """Checklist B7: match explicit memory-consolidation requests.

    Must NOT match remember/recall/forget/correct intents, plain "clean up
    your workspace" chores, or "consolidate the fleet" style agent talk —
    only memory tidy-up requests fire the consolidation pass.
    """
    exact = {
        "consolidate your memories",
        "consolidate my memories",
        "consolidate your memory",
        "consolidate memories",
        "consolidate memory",
        "clean up your memory",
        "clean your memory",
        "tidy your memory",
        "tidy up your memories",
        "tidy up your memory",
        "organize your memories",
        "organise your memories",
        "summarize what you remember from today",
        "summarise what you remember from today",
        "run memory consolidation",
    }
    if cmd in exact:
        return True
    for prefix in ("consolidate ", "clean up ", "tidy up ", "organize ", "organise "):
        if cmd.startswith(prefix) and "memor" in cmd:
            return True
    return False



# One best-effort history write worker for response-only text contacts.
# Action-bearing commands retain the existing persist-first policy.
_contact_history_task: asyncio.Task | None = None


async def _record_contact_history(message: str, result: dict[str, Any]) -> None:
    """Record a completed action-free reply locally; never wait on remote storage."""
    global _contact_history_task
    from friday.api.chat_budget import observe_background

    meta = result["metadata"]
    meta["history_durability"] = "unverified"
    entry = ConversationEntry(
        id=str(_uuid.uuid4()), timestamp=datetime.now(timezone.utc).isoformat(),
        user_input=message, friday_reply=result["reply"], input_type="text",
        status="success", agents_involved=[], metadata=dict(meta),
    )
    try:
        # Only the in-memory lock is cancellable here, never a driver checkout.
        await asyncio.wait_for(_conversation_lock.acquire(), timeout=0.1)
    except asyncio.TimeoutError:
        meta["history_local_status"] = "unavailable"
        meta["history_sync_queued"] = False
        return
    try:
        _conversation_history.appendleft(entry)
    finally:
        _conversation_lock.release()
    meta["history_local_status"] = "recorded"
    # A conversation-only reply must never evict pending action history just
    # to make room. Preserve the in-memory entry and report no queued sync.
    if len(_history_pending_sync) >= 1000:
        meta["history_sync_queued"] = False
        entry.metadata = dict(meta)
        return
    meta["history_sync_queued"] = True
    entry.metadata = dict(meta)
    # Existing bounded pending-sync queue and stable ID upsert semantics.
    # If the worker stalls, subsequent action-free contacts still return;
    # existing history writes can later retry this queue. Do not claim a
    # durable commit until independently observed.
    _history_pending_sync[entry.id] = entry
    if _contact_history_task is None or _contact_history_task.done():
        _contact_history_task = asyncio.create_task(_persist_history_entry(entry, update=True))
        observe_background(_contact_history_task)


async def _reply_text_contact(message: str, turn: Any) -> dict[str, Any]:
    """Action-free response path; no general command dispatcher is called."""
    from friday.persona.contact import reply_contact
    started = time.perf_counter()
    result = await reply_contact(message, turn, getattr(agent, "llm", None),
                                 getattr(_live_settings(), "user_name", "Surendra") or "Surendra")
    replied = time.perf_counter()
    await _record_contact_history(message, result)
    result["metadata"]["latency_ms"] = {
        "contact_reply_ms": round((replied - started) * 1000.0, 1),
        "history_local_record_ms": round((time.perf_counter() - replied) * 1000.0, 1),
        "total_ms": round((time.perf_counter() - started) * 1000.0, 1),
    }
    return result


def _contact_security_veto(message: str) -> bool:
    """Reuse the actual command security vetoes; never grant action authority."""
    from friday.security.production_security import ProductionSecurityManager
    from friday.security import boss_gate
    raw = (message or "").strip()
    detected, _, _ = ProductionSecurityManager().scan_prompt_injection(raw)
    return bool(detected or _is_destructive(raw.lower()) or boss_gate.is_boss_only(raw))


async def _has_full_text_owner(request) -> bool:
    """Only the explicit existing owner key grants full private text context."""
    if request is None:
        return False
    if not request.headers.get("x-friday-api-key") and not request.headers.get("authorization"):
        return False
    try:
        await _require_private_history_access(request, Response())
        return True
    except HTTPException:
        return False


async def _reply_public_text_turn(message: str, *, trusted_owner: bool = False) -> dict[str, Any]:
    """No shared history, private memory, specialist or action dispatcher."""
    from friday.persona.contact import match_contact_turn
    from friday.persona.public_text import reply_public_text, reply_public_contact, public_refusal
    from friday.security.scrubber import redact_secrets
    if _contact_security_veto(message) or redact_secrets(message) != message:
        return public_refusal(reason="sensitive")
    contact = match_contact_turn(message)
    if contact is not None:
        return await reply_public_contact(message, contact, getattr(agent, "llm", None), trusted_owner=trusted_owner)
    return await reply_public_text(message, getattr(agent, "llm", None), trusted_owner=trusted_owner)


async def _reply_scoped_text_read(message: str) -> dict[str, Any]:
    """The browser evidence token can read typed results, never generic tasks."""
    from friday.api.owner_read_session import owner_text_read_authorized
    from friday.persona.contact import match_contact_turn
    from friday.persona.public_text import reply_public_text, public_refusal
    from friday.agent.specialist_result_reads import match_read_plan, reply_read_plan
    from friday.routing.specialist_semantic_planner import SpecialistSemanticPlanner
    from friday.security.scrubber import redact_secrets
    from friday.agent.specialist_read_contracts import signed_voice_request_veto
    if owner_text_read_authorized.get() is not True:
        return public_refusal()
    if (_contact_security_veto(message) or redact_secrets(message) != message
            or signed_voice_request_veto(message)):
        return public_refusal(reason="sensitive")
    if match_contact_turn(message) is not None:
        return await _reply_public_text_turn(message, trusted_owner=True)
    # Preserve the existing explicit no-call/mixed-action veto. The model
    # chooses capabilities from the catalogue, not a specialist name regex.
    proposed = match_read_plan(message)
    if proposed is not None and proposed.get("allowed") is not True:
        result = await reply_read_plan(fleet_client, proposed)
        result["metadata"].update(action_authorized=False, semantic_disposition="clarify", automatic_retry=False)
        return result
    result = await SpecialistSemanticPlanner(getattr(agent, "llm", None)).plan_and_read(
        fleet_client, message, owner_read_authorized=True, trusted_text_aggregate=True,
    )
    if result["metadata"].get("semantic_disposition") == "conversation":
        result = await reply_public_text(message, getattr(agent, "llm", None), trusted_owner=True)
        result["metadata"]["semantic_disposition"] = "conversation"
    # Content-free acceptance proof, never amount, text, identity or token.
    meta = result.get("metadata") or {}
    if "stratex.stored_aggregate" in (meta.get("agent_results") or {}):
        from friday.voice.acceptance_metadata import signed_read_receipt_kind
        logger.info("OWNER_TEXT_ACCEPTANCE_API stored_result=%s", signed_read_receipt_kind(meta))
    return result


@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest, _: None = Depends(_require_control_access), request: Request = None) -> dict[str, Any]:
    """Compatibility endpoint for chat/command execution.

    Owner decision (2026-11-10 IST) made the chat surface public and keyless —
    origin-gated only (see ``_require_origin_gate``). That left the hole VAL-005
    finding F2 records: any unauthenticated remote client could drive the full
    command pipeline by sending the gateway's own ``Origin`` (or none at all),
    because an ``Origin`` header is client-controlled and ``/api/chat`` had no
    credential rule behind it. TASK-VAL-007 (2026-11-22) restores the D-023
    gate here: remote callers must present the control API key
    (``x-friday-api-key`` or ``Authorization: Bearer``) or a valid fcs1 control
    token, exactly as the other control endpoints do; loopback callers stay
    keyless (the owner on the box). The origin gate still runs first, inside
    ``_require_control_access`` — defence in depth, unchanged.

    Deploy consequence (clearance-gated, NOT deployed by this task): the
    keyless dashboard (D-025) sends no credential, so after deploy its chat
    answers 401 until a credential flow is restored in the dashboard
    (paste-once key -> auto-refreshing fcs1 session, the D-023 design).
    Do not deploy this change without that clearance.

    QA-loop upgrade (2026-11-13): when the brain cannot reach its LLM it still
    composes an honest, readable reply — but the command layer mapped that to
    HTTP 502, the dashboard's ``if (!res.ok) throw`` discarded FRIDAY's actual
    words and showed a fake "I lost the link" message. A reply the owner can
    read is not a transport failure: /api/chat rewraps a 502 that carries a
    non-empty ``reply`` as 200. Security refusals (403) and hard crashes (500)
    keep their status codes, and /api/command's pinned contract is untouched.
    """
    from friday.api.chat_budget import ChatDeadline, ChatDisconnected, run_bounded
    from friday.api.chat_history_lookup import history_intent, private_recall_authorized
    from friday.api.owner_read_session import owner_text_read_authorized
    if request is not None and "x-friday-voice-proof" in request.headers:
        return JSONResponse(status_code=403, content={"detail":"Voice proof is accepted only on the dedicated voice route."}, headers=_PRIVATE_HISTORY_HEADERS)
    private_recall = history_intent(req.message)
    full_owner = await _has_full_text_owner(request)
    if private_recall:
        # Exact retained history is a distinct full-key capability, never a
        # legacy command or scoped browser evidence token.
        if request is None:
            return JSONResponse(status_code=401, content={"detail":"Owner key required for private history."}, headers=_PRIVATE_HISTORY_HEADERS)
        await _require_private_history_access(request, Response())
        full_owner = True
    from friday.routing.specialist_semantic_planner import owner_specialist_read_authorized
    from friday.voice.owner_session import owner_voice_binding
    from friday.persona.contact import match_contact_turn
    voice_owner = owner_voice_binding.get() is not None
    contact_turn = match_contact_turn(req.message) if not private_recall and not voice_owner else None
    contact_only = contact_turn is not None
    scoped_owner = False
    if request is not None:
        from friday.api.owner_read_session import OWNER_READ_HEADER, owner_read_token_valid
        proof = request.headers.get(OWNER_READ_HEADER)
        if proof is not None:
            control = request.headers.get("x-friday-control-token", "")
            secret = _control_secret()
            try:
                scoped_owner = (
                    _origin_allowed(request.headers.get("origin", "").strip(), request)
                    and _control_secret_is_usable(secret)
                    and _control_token_valid(control, secret)
                    and owner_read_token_valid(proof, secret, control)
                )
            except (TypeError, ValueError):
                scoped_owner = False
            if not scoped_owner:
                return JSONResponse(status_code=401, content={"detail":"Owner evidence session expired or invalid."},
                                    headers=_PRIVATE_HISTORY_HEADERS)
    specialist_owner = full_owner or scoped_owner or voice_owner
    response_only = not full_owner and not voice_owner
    specialist_token = owner_specialist_read_authorized.set(full_owner or voice_owner)
    text_read_token = owner_text_read_authorized.set(scoped_owner and not full_owner and not voice_owner)
    token = private_recall_authorized.set(private_recall)
    headers = _PRIVATE_HISTORY_HEADERS if private_recall or specialist_owner else None
    try:
        try:
            if response_only:
                # Guest is tool-free. A scoped owner token permits typed
                # read-only results, not private history or mutation.
                reply = _reply_scoped_text_read(req.message) if scoped_owner else _reply_public_text_turn(req.message)
                result = await run_bounded(
                    reply, timeout=min(_chat_timeout_seconds(), 38.0) if scoped_owner else 10.0,
                    disconnected=request.is_disconnected if request else None,
                )
            elif contact_only and not _contact_security_veto(req.message):
                result = await run_bounded(
                    _reply_text_contact(req.message, contact_turn),
                    timeout=3.0,
                    disconnected=request.is_disconnected if request else None,
                )
            else:
                result = await run_bounded(
                    execute_command(CommandRequest(command=req.message), boss_verified=False),
                    timeout=min(_chat_timeout_seconds(), 45.0),
                    disconnected=request.is_disconnected if request else None,
                )
        except ChatDisconnected:
            return JSONResponse(status_code=499, content={"metadata": {
                "success": False, "disconnected": True, "outcome_unknown": not (contact_only or response_only),
                **({"tool_dispatch": False, "response_only_greeting": True} if contact_only else {}),
                "automatic_retry": False,
            }}, headers=headers)
        except ChatDeadline:
            return JSONResponse(status_code=200, content={
                "reply": ("I couldn’t finish this contact reply in time. No action was requested. "
                          "I stopped waiting and won’t retry automatically." if contact_only else
                          "I stopped waiting for the read-only reply. No task was dispatched; I won’t retry automatically." if response_only else
                          "This chat timed out. I stopped waiting and requested cancellation. "
                          "A dispatched action may still have taken effect; its outcome is unknown. "
                          "I will not retry automatically. You can send a new message now, but verify "
                          "the previous action before repeating it."),
                "metadata": {"success": False, "timeout": True, "error": "chat_timeout",
                             "outcome_unknown": not (contact_only or response_only), "automatic_retry": False,
                             **({"tool_dispatch": False, "response_only_greeting": True} if contact_only else {})},
            }, headers=headers)
        if isinstance(result, Response) and result.status_code == 502:
            try:
                body = json.loads(result.body.decode("utf-8"))
            except Exception:
                body = None
            if isinstance(body, dict) and isinstance(body.get("reply"), str) and body["reply"].strip():
                return JSONResponse(status_code=200, content=body, headers=headers)
        if private_recall or specialist_owner:
            if isinstance(result, Response):
                for name, value in _PRIVATE_HISTORY_HEADERS.items():
                    result.headers[name] = value
            else:
                return JSONResponse(status_code=200, content=result, headers=headers)
        return result
    finally:
        private_recall_authorized.reset(token)
        owner_text_read_authorized.reset(text_read_token)
        owner_specialist_read_authorized.reset(specialist_token)


async def _require_voice_bridge_transport(request: Request) -> None:
    """Dedicated worker transport restriction; the signed turn is authorization.

    The worker never needs the owner's API key or ordinary control token. This
    dependency does not establish owner context and must not decorate other API
    routes. Proxies or spoofed Origin alone never grant authority: the endpoint
    still consumes the one-use signed assertion against the active issuer.
    """
    host = request.client.host if request.client else ""
    try:
        local = ipaddress.ip_address(host).is_loopback
    except ValueError:
        local = False
    origin = request.headers.get("origin", "").strip()
    if not local or origin != "http://127.0.0.1:10000":
        raise HTTPException(403, detail="Voice bridge transport not permitted.",
                            headers=_PRIVATE_HISTORY_HEADERS)
    # Dedicated proof must not be combined with broader browser credentials.
    if any(header in request.headers for header in (
        "x-friday-api-key", "authorization", "x-friday-control-token",
        "x-friday-owner-read-token",
    )):
        raise HTTPException(403, detail="Voice bridge accepts only dedicated proof.",
                            headers=_PRIVATE_HISTORY_HEADERS)


async def _execute_signed_voice_read(message: str, request: Request):
    """Dedicated signed read surface, without generic chat/history persistence."""
    from friday.api.chat_budget import ChatDeadline, ChatDisconnected, run_bounded
    from friday.api.chat_history_lookup import history_intent
    from friday.security.scrubber import redact_secrets
    from friday.agent.specialist_result_reads import match_read_plan
    from friday.routing.specialist_semantic_planner import SpecialistSemanticPlanner
    def refusal(reply, disposition="clarify", code=200):
        return JSONResponse(status_code=code, content={"reply": reply, "metadata": {
            "success": False, "semantic_disposition": disposition, "read_only": True,
            "action_authorized": False, "automatic_retry": False, "agent_results": {},
        }}, headers=_PRIVATE_HISTORY_HEADERS)
    if history_intent(message):
        return refusal("Exact private history needs separately authenticated text chat.", code=401)
    from friday.agent.specialist_read_contracts import signed_voice_scope_preflight
    if (_contact_security_veto(message) or redact_secrets(message) != message
            or not signed_voice_scope_preflight(message)):
        return refusal("This voice request is not a permitted specialist read. No task was dispatched.")
    # Preserve the no-call/ambiguous/sensitive or mixed action veto before
    # any model. This marker is trusted local read-surface context only.
    marker = message if re.match(r"^\s*read[- ]only\s*[:.,]\s*", message, re.I) else "Read-only: " + message
    proposed = match_read_plan(marker)
    if proposed is not None and proposed.get("allowed") is not True:
        from friday.agent.specialist_read_contracts import signed_voice_lexical_miss_deferred
        # Legacy English lexical routing must not turn a missing topic into
        # an authority decision for explicitly named signed specialist reads.
        # Real action/secret/no-call vetoes remain independent; typed scope
        # is checked again after semantic selection and before any read.
        if not signed_voice_lexical_miss_deferred(message, proposed):
            return refusal("The voice request is ambiguous or conflicts with a read-only request. No task was dispatched.")
    try:
        result = await run_bounded(
            SpecialistSemanticPlanner(getattr(agent, "llm", None)).plan_and_read(
                fleet_client, message, owner_read_authorized=True, trusted_voice_read=True,
            ), timeout=38.0, disconnected=request.is_disconnected,
        )
    except (ChatDeadline, ChatDisconnected, asyncio.TimeoutError):
        return refusal("The specialist read was not confirmed. No new task was dispatched; I will not automatically retry.", "unavailable")
    if (not isinstance(result, dict) or not isinstance(result.get("metadata"), dict)
            or not isinstance(result.get("reply"), str)):
        return refusal("The specialist read returned no verified result. No task was dispatched.", "unavailable")
    meta = result["metadata"]
    if (meta.get("action_authorized") is not False or meta.get("read_only") is not True
            or meta.get("semantic_disposition") not in {"read", "clarify", "conversation", "action", "denied", "unavailable"}):
        return refusal("The specialist read did not return a valid read-only receipt. No task was dispatched.", "unavailable")
    from friday.voice.acceptance_metadata import signed_read_receipt_kind
    logger.info("VOICE_ACCEPTANCE_API signed_result=%s", signed_read_receipt_kind(meta))
    return JSONResponse(content=result, headers=_PRIVATE_HISTORY_HEADERS)


@app.post("/api/voice/chat")
async def owner_voice_chat(req: ChatRequest, request: Request, _: None = Depends(_require_voice_bridge_transport)):
    """Private voice work requires a one-use assertion from the trusted worker.

    Anonymous voice remains conversational in the realtime layer; this brain
    work endpoint never falls back to generic dispatch for a missing assertion.
    """
    from friday.voice.owner_session import voice_owner_sessions, owner_voice_binding, VoiceOwnerDenied
    try:
        binding = voice_owner_sessions.consume(
            _voice_owner_signing_key(), request.headers.get("x-friday-voice-proof"),
            message=req.message, operation="chat",
        )
    except VoiceOwnerDenied:
        return JSONResponse(status_code=401, content={
            "reply": "This voice room is not owner-authenticated. Conversation is available, but private data and device work are not.",
            "metadata": {"success": False, "refused": True, "action_authorized": False, "read_only": True},
        }, headers=_PRIVATE_HISTORY_HEADERS)
    token = owner_voice_binding.set(binding)
    try:
        return await _execute_signed_voice_read(req.message, request)
    finally:
        owner_voice_binding.reset(token)


@app.post("/api/voice/session/revoke")
async def revoke_worker_voice_session(request: Request, _: None = Depends(_require_voice_bridge_transport)):
    from friday.voice.owner_session import voice_owner_sessions, VoiceOwnerDenied
    try:
        binding = voice_owner_sessions.consume(
            _voice_owner_signing_key(), request.headers.get("x-friday-voice-proof"),
            message="revoke voice owner session", operation="revoke",
        )
    except VoiceOwnerDenied:
        raise HTTPException(status_code=401, detail="Invalid owner voice revocation", headers=_PRIVATE_HISTORY_HEADERS) from None
    return JSONResponse(content={"revoked": voice_owner_sessions.revoke(binding.session_id)}, headers=_PRIVATE_HISTORY_HEADERS)


# Browser vision requires an explicit owner session even on loopback:
# a proxy or keyless local request must not upload private frame contents.
async def _require_browser_vision_owner(request: Request) -> None:
    await _require_control_access(request)
    secret = _control_secret()
    if not _control_secret_is_usable(secret):
        raise HTTPException(503, "Owner authentication is unavailable for vision.")
    token = request.headers.get("x-friday-control-token", "")
    if not token or not _control_token_valid(token, secret):
        raise HTTPException(401, "An authenticated browser owner session is required for vision.")


app.include_router(create_browser_vision_router(_require_browser_vision_owner))

# Dedicated default-disabled sealed Stratex receipt intake; no public read.
from friday.api.stratex_aggregate_receipt import create_sealed_stratex_router
app.include_router(create_sealed_stratex_router())


@app.get("/api/screenshot")
@app.post("/api/screenshot")
async def screenshot_endpoint(_: None = Depends(_require_control_access)) -> dict[str, Any]:
    """Compatibility endpoint for capturing desktop screenshot."""
    return await execute_command(CommandRequest(command="screenshot"))


@app.websocket("/api/ws/voice")
async def voice_endpoint(websocket: WebSocket) -> None:
    """
    WebSocket endpoint for bidirectional audio, waveform telemetry, and MediaPipe hand gestures.
    Supports real-time gesture control and instant desktop/mobile actions.
    """
    try:
        await _require_control_access_ws(websocket)
    except HTTPException:
        await websocket.close(code=1008, reason="FRIDAY control authentication required")
        return
    await websocket.accept()
    logger.info("WebSocket connected from Holographic UI")
    try:
        while True:
            data = await websocket.receive_json()
            event_type = data.get("type")

            if event_type in ("voice_command", "command"):
                cmd_text = data.get("command", "").strip()
                logger.info("Received WS voice command, characters=%d", len(cmd_text))
                if cmd_text:
                    # LATENCY FIX (2026-11-13): measure the real server-side
                    # execution time and return it with every voice reply. The
                    # owner sees real numbers instead of impressions, and the
                    # SYSTEM tab diagnostics gain a live p50/p95 track via
                    # /api/voice/diagnostics/report. No estimate is fabricated:
                    # this is wall-clock around the actual router call.
                    import time as _time

                    _t0 = _time.perf_counter()
                    req_obj = CommandRequest(command=cmd_text)
                    cmd_res = (await execute_command(req_obj) if await _has_full_text_owner(websocket)
                               else await _reply_public_text_turn(cmd_text))
                    _lat_ms = int((_time.perf_counter() - _t0) * 1000)
                    try:
                        _voice_diagnostics_state.setdefault("latency_samples_ms", []).append(_lat_ms)
                        _voice_diagnostics_state["latency_samples_ms"] = _voice_diagnostics_state["latency_samples_ms"][-100:]
                    except Exception:
                        pass
                    logger.info("WS voice command completed, latency_ms=%d", _lat_ms)
                    await websocket.send_json({
                        "type": "voice_reply",
                        "command": cmd_text,
                        "reply": cmd_res.get("reply", ""),
                        "metadata": cmd_res.get("metadata", {}),
                        "latency_ms": _lat_ms,
                    })

            elif event_type == "gesture":
                gesture = data.get("gesture")
                logger.info(f"Received hand gesture event: {gesture}")
                try:
                    from friday.devices.app_launcher import launch_desktop_app
                    if gesture == "swipe_left":
                        ok, msg = launch_desktop_app("notepad")
                        await websocket.send_json({"type": "status", "message": f"Left Gesture: {msg}"})
                    elif gesture == "swipe_right":
                        ok, msg = launch_desktop_app("chrome")
                        await websocket.send_json({"type": "status", "message": f"Right Gesture: {msg}"})
                    elif gesture == "swipe_up_android":
                        if not android.is_connected():
                            await websocket.send_json({"type": "status", "message": "Android Action unavailable: no ADB device is connected."})
                        else:
                            ok = android.swipe(500, 1500, 500, 500, 250)
                            await websocket.send_json({"type": "status", "message": "Android Action: Swiped Up" if ok else "Android Action failed; ADB did not confirm the swipe."})
                    elif gesture == "swipe_down_android":
                        if not android.is_connected():
                            await websocket.send_json({"type": "status", "message": "Android Action unavailable: no ADB device is connected."})
                        else:
                            ok = android.swipe(500, 500, 500, 1500, 250)
                            await websocket.send_json({"type": "status", "message": "Android Action: Swiped Down" if ok else "Android Action failed; ADB did not confirm the swipe."})
                    elif gesture == "pinch":
                        await websocket.send_json({"type": "status", "message": "Pinch gesture recognized; no action is configured."})
                    elif gesture == "open_palm":
                        await websocket.send_json({"type": "status", "message": "Open-palm gesture recognized; no action is configured."})
                except Exception as ge:
                    logger.error(f"Gesture execution failed: {ge}")
                    await websocket.send_json({"type": "status", "message": f"Error: {ge}"})

            elif event_type == "audio_ping":
                # Heartbeat and audio packet ack
                await websocket.send_json({"type": "audio_pong", "timestamp": data.get("timestamp")})

            elif event_type == "ping":
                await websocket.send_json({"type": "pong"})

            else:
                logger.warning(f"Unknown WS event type: {event_type}")

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected from Holographic UI")
    except Exception as e:
        logger.error(f"WebSocket session error: {e}")


# =========================================================================
# Real-Time Companion Event Multiplexer & Desktop Telemetry Stream
# =========================================================================

@app.websocket("/ws/companion")
@app.websocket("/api/ws/companion")
async def companion_ws_endpoint(websocket: WebSocket) -> None:
    """Real-time companion event multiplexer and desktop telemetry stream."""
    try:
        await _require_control_access_ws(websocket)
    except HTTPException:
        await websocket.close(code=1008, reason="FRIDAY control authentication required")
        return
    await websocket.accept()
    client_id = f"companion_{uuid.uuid4().hex[:8]}"
    raw_topics = websocket.query_params.get("topics")
    topics = {t.strip().lower() for t in raw_topics.split(",")} if raw_topics else {"telemetry", "system"}
    sub = await companion_multiplexer.connect(websocket, client_id=client_id, initial_topics=topics)

    # Ensure background telemetry streaming is active
    companion_multiplexer.start_telemetry_streaming(agent.get_system_diagnostics, interval_seconds=2.5)

    await websocket.send_json({
        "type": "welcome",
        "client_id": sub.client_id,
        "topics": sorted(list(sub.topics)),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

    async def _exec_cmd(cmd_text: str) -> dict[str, Any]:
        if not await _has_full_text_owner(websocket):
            return await _reply_public_text_turn(cmd_text)
        return await execute_command(CommandRequest(command=cmd_text))

    try:
        while True:
            msg = await websocket.receive_json()
            await companion_multiplexer.handle_message(
                websocket=websocket,
                msg=msg,
                command_executor=_exec_cmd,
                snapshot_getter=agent.get_system_diagnostics,
            )
    except WebSocketDisconnect:
        await companion_multiplexer.disconnect(websocket)
    except Exception as exc:
        logger.warning("Companion WS session error: %s", exc)
        await companion_multiplexer.disconnect(websocket)


@app.get("/api/companion/status")
async def companion_status_endpoint(_: None = Depends(_require_control_access)) -> dict[str, Any]:
    """Return status and subscriber diagnostics for the real-time companion multiplexer."""
    return {"status": "ok", **companion_multiplexer.get_status()}


# =========================================================================
# Real-Time Activity Stream WebSocket
# =========================================================================
_ACTIVITY_PROTOCOL = "friday-private-activity"
_ACTIVITY_TOKEN_PREFIX = "fas1"
_ACTIVITY_TTL_SECONDS = 5 * 60


def _activity_origin_allowed(origin: str, connection: Any) -> bool:
    # Explicit browser origin; normalize websocket schemes for same-host comparison.
    if not origin or origin == "null" or origin != origin.rstrip("/"):
        return False
    scheme = {"ws": "http", "wss": "https"}.get(connection.url.scheme, connection.url.scheme)
    host = connection.headers.get("host", "")
    allowed = set(_configured_origins())
    if host:
        allowed.add(f"{scheme}://{host}")
    return origin in allowed


def _activity_signature(secret: str, expires: int, origin: str) -> str:
    payload = f"{_ACTIVITY_TOKEN_PREFIX}.{expires}|{origin}"
    return hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()


@app.get("/api/private/activity-session", dependencies=[Depends(_require_private_history_access)])
async def mint_private_activity_session(request: Request) -> dict[str, Any]:
    origin = request.headers.get("x-friday-activity-origin", "").strip()
    if not _activity_origin_allowed(origin, request):
        raise HTTPException(403, "Activity origin required.")
    secret = _control_secret()
    if not _control_secret_is_usable(secret):
        raise HTTPException(503, "Private activity unavailable.")
    expires = int(time.time()) + _ACTIVITY_TTL_SECONDS
    signature = _activity_signature(secret, expires, origin)
    return {"token": f"{_ACTIVITY_TOKEN_PREFIX}.{expires}.{signature}", "expires_at": expires}


def _activity_token_expiry(websocket: WebSocket) -> int | None:
    origin = websocket.headers.get("origin", "").strip()
    if not _activity_origin_allowed(origin, websocket):
        return None
    protocols = websocket.scope.get("subprotocols", [])
    if len(protocols) != 2 or protocols[0] != _ACTIVITY_PROTOCOL:
        return None
    token = protocols[1]
    if not re.fullmatch(r"fas1\.[0-9]{1,12}\.[0-9a-f]{64}", token):
        return None
    _, expiry, signature = token.split(".")
    expires = int(expiry)
    now = time.time()
    if not now < expires <= now + _ACTIVITY_TTL_SECONDS:
        return None
    secret = _control_secret()
    if not _control_secret_is_usable(secret):
        return None
    if not hmac.compare_digest(signature, _activity_signature(secret, expires, origin)):
        return None
    return expires


@app.websocket("/api/ws/activity")
async def activity_ws_endpoint(websocket: WebSocket) -> None:
    """Stream autonomous agent activity events to dashboard clients in real time."""
    expires = _activity_token_expiry(websocket)
    if expires is None:
        await websocket.close(code=1008, reason="Private activity authorization required")
        return
    await websocket.accept(subprotocol=_ACTIVITY_PROTOCOL)
    register_activity_client(websocket, authorized=lambda: _activity_token_expiry(websocket) is not None)
    # Send a short backlog so a freshly connected dashboard reflects recent work.
    try:
        from friday.autonomous.controller import autonomous_controller

        for entry in list(autonomous_controller.action_history)[-20:]:
            if _activity_token_expiry(websocket) is None:
                break
            await websocket.send_json({
                "type": "activity",
                "agent": entry.target,
                "action": entry.action_type,
                "target": entry.target,
                "directive": entry.directive,
                "result": entry.result,
                "success": entry.success,
                "timestamp": getattr(entry, "recorded_at", None) or entry.timestamp,
                # TASK-FRD-030: recorded_at rides as its own field, as in
                # the get_status() seed payload. Collapsing it into
                # `timestamp` alone left the dashboard's live-append rows
                # with only the bare "%H:%M:%S" fallback (unparseable)
                # for every entry whose recorded_at is empty.
                "recorded_at": getattr(entry, "recorded_at", "") or "",
            })
    except Exception as exc:  # pragma: no cover - best effort
        logger.debug("Activity backlog send failed: %s", exc)
    try:
        while True:
            remaining = expires - time.time()
            if remaining <= 0 or _activity_token_expiry(websocket) is None:
                await websocket.close(code=1008, reason="Activity authorization expired")
                break
            msg = await asyncio.wait_for(websocket.receive_json(), timeout=remaining)
            if isinstance(msg, dict) and msg.get("type") == "ping":
                await websocket.send_json({"type": "pong", "timestamp": datetime.now(timezone.utc).isoformat()})
    except WebSocketDisconnect:
        pass
    except asyncio.TimeoutError:
        await websocket.close(code=1008, reason="Activity authorization expired")
    except Exception:
        logger.debug("Activity WS session closed")
    finally:
        unregister_activity_client(websocket)


# =========================================================================
# FastMCP Server Endpoints (Sagar Tamang's FastMCP SSE Architecture)
# =========================================================================

@app.get("/sse")
async def mcp_sse_endpoint(request: Request, _: None = Depends(_require_control_access)):
    """
    Model Context Protocol (MCP) Server-Sent Events endpoint.
    Allows external agents, Cursor, Claude Desktop, or any MCP-compatible client to consume FRIDAY's tools.
    """
    async def event_generator():
        # Initial endpoint event per MCP SSE spec
        yield "event: endpoint\ndata: /messages?session_id=friday_session\n\n"
        while True:
            if await request.is_disconnected():
                break
            # Keepalive ping every 15s
            await asyncio.sleep(15)
            yield ": keepalive\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

# =========================================================================
# FRIDAY Proactive & Diagnostics Endpoints (ambient awareness)
# =========================================================================


@app.get("/api/diagnostics")
async def diagnostics_endpoint() -> dict[str, Any]:
    """Return live system telemetry for the HUD / proactive monitoring."""
    try:
        diag = agent.get_system_diagnostics()
        diag["status"] = "ok"
        return diag
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.get("/api/proactive")
async def proactive_endpoint() -> dict[str, Any]:
    """Return any pending proactive announcements (unprompted FRIDAY insights)."""
    try:
        announcement = agent.get_proactive_announcement()
        return {
            "status": "ok",
            "has_announcement": announcement is not None,
            "announcement": announcement,
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.get("/v1/friday/daily")
@app.get("/api/v1/friday/daily")
async def friday_daily_update(response: Response, max_items: int = 12) -> dict[str, Any]:
    """Stage 6: read-only daily update from real sources; never sends outside messages."""
    try:
        from friday.proactive.daily_update import collect_daily_update

        limit = max(1, min(int(max_items), 50))
        result = await collect_daily_update(max_items=limit)
        response.headers["X-FRIDAY-Daily-Ms"] = str(result.get("total_ms", ""))
        response.headers["X-FRIDAY-Daily-Cache"] = "hit" if result.get("cache_hit") else "miss"
        return result
    except Exception as exc:
        logger.exception("FRIDAY daily update failed")
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        return {
            "status": "error",
            "generated_at_utc": now_iso,
            "summary": "Daily update could not be built. Nothing is confirmed.",
            "message": "Daily update could not be built. Nothing is confirmed.",
            "items": [],
            "delivery": {
                "channel": "friday_route_only",
                "status": "error_not_sent",
                "held": False,
                "delivered": False,
                "note": "No delivery attempted.",
            },
            "decision_authority": False,
            "action_taken": False,
            "error": f"{type(exc).__name__}: {str(exc)[:200]}",
            "text": "FRIDAY daily update could not be built. Nothing is confirmed. No delivery attempted.",
        }


@app.post("/v1/friday/daily/deliver")
@app.post("/api/v1/friday/daily/deliver")
async def deliver_friday_daily_update(_: None = Depends(_require_control_access)) -> dict[str, Any]:
    """Stage 6: trigger the daily update job by hand through the in-app path only."""
    from friday.proactive.daily_update_delivery import (
        CHANNEL,
        get_daily_update_time_ist,
        maybe_deliver_daily_update,
        notification_counts,
    )

    worker_id = f"friday-daily-update:{os.getpid()}"
    outcome = await maybe_deliver_daily_update(
        agent.notifications, trigger="manual", worker_id=worker_id
    )
    receipt = outcome.get("receipt") if isinstance(outcome.get("receipt"), dict) else None
    counts = notification_counts(agent.notifications, receipt.get("notification_id") if receipt else None)
    return {
        "scope": "daily_update_delivery",
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "channel": CHANNEL,
        "scheduled_time_ist": get_daily_update_time_ist(),
        **outcome,
        "in_app_notifications": counts,
    }


@app.get("/v1/friday/daily/delivery")
@app.get("/api/v1/friday/daily/delivery")
async def get_friday_daily_delivery() -> dict[str, Any]:
    """Stage 6: read delivery receipts and in-app pending counts without consuming them."""
    from friday.proactive.daily_update_delivery import (
        CHANNEL,
        get_daily_update_time_ist,
        list_deliveries,
        notification_counts,
    )

    rows = await asyncio.to_thread(list_deliveries)
    latest_id = rows[0].get("notification_id") if rows else None
    counts = notification_counts(agent.notifications, latest_id)
    now_utc = datetime.now(timezone.utc)
    return {
        "status": "ok",
        "scope": "daily_update_delivery",
        "checked_at_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "current_time_ist": now_utc.astimezone(OWNER_TZ).isoformat(timespec="seconds"),
        "channel": CHANNEL,
        "scheduled_time_ist": get_daily_update_time_ist(),
        "quiet_hours_ist": "22:00-07:00",
        "row_count": len(rows),
        "receipts": rows,
        "in_app_notifications": counts,
    }


@app.delete("/v1/friday/daily/delivery/{day_ist}")
@app.delete("/api/v1/friday/daily/delivery/{day_ist}")
async def delete_friday_daily_delivery(
    day_ist: str,
    _: None = Depends(_require_control_access),
) -> dict[str, Any]:
    """Stage 6 cleanup: delete one test delivery row and its own notification only."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day_ist or ""):
        raise HTTPException(status_code=422, detail="day_ist must be YYYY-MM-DD")
    from friday.proactive.daily_update_delivery import delete_delivery_row

    result = await asyncio.to_thread(
        delete_delivery_row, day_ist, notifications=agent.notifications
    )
    return {
        "scope": "daily_update_delivery",
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        **result,
    }


class TestNotificationRequest(BaseModel):
    notification_id: str
    message: str = "Stage 6 restart-safe in-app notification test"


@app.post("/v1/friday/notifications/test")
@app.post("/api/v1/friday/notifications/test")
async def post_test_notification(
    request: TestNotificationRequest,
    _: None = Depends(_require_control_access),
) -> dict[str, Any]:
    """Stage 6 proof helper: queue one in-app notification through the existing path."""
    from friday.proactive.daily_update_delivery import notification_counts

    notif_id = await asyncio.to_thread(
        agent.notifications.post_notification,
        request.message,
        category="stage6_restart_probe",
        severity="info",
        metadata={"test": True, "purpose": "stage6 restart-safe notification proof"},
        notification_id=request.notification_id,
    )
    counts = await asyncio.to_thread(notification_counts, agent.notifications, notif_id)
    return {
        "status": "ok",
        "scope": "in_app_notification_test",
        "notification_id": notif_id,
        "category": "stage6_restart_probe",
        "in_app_notifications": counts,
        "persistence": agent.notifications.persistence_status(),
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


@app.get("/v1/friday/notifications")
@app.get("/api/v1/friday/notifications")
async def list_in_app_notifications(
    _: None = Depends(_require_control_access),
) -> dict[str, Any]:
    """Stage 6: read pending in-app notifications without consuming them."""
    from friday.proactive.daily_update_delivery import notification_counts

    pending = await asyncio.to_thread(agent.notifications.fetch_pending_notifications, False)
    counts = await asyncio.to_thread(notification_counts, agent.notifications, None)
    return {
        "status": "ok",
        "scope": "in_app_notifications",
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(pending),
        "notifications": [
            {
                "notification_id": item.notification_id,
                "message": item.message,
                "category": item.category,
                "severity": item.severity,
                "timestamp": item.timestamp.isoformat(),
                "delivered": bool(item.delivered),
                "metadata": item.metadata,
            }
            for item in pending
        ],
        "in_app_notifications": counts,
        "persistence": agent.notifications.persistence_status(),
    }


@app.delete("/v1/friday/notifications/{notification_id}")
@app.delete("/api/v1/friday/notifications/{notification_id}")
async def delete_in_app_notification(
    notification_id: str,
    _: None = Depends(_require_control_access),
) -> dict[str, Any]:
    """Stage 6 cleanup: delete only one named in-app notification."""
    from friday.proactive.daily_update_delivery import notification_counts

    removed = await asyncio.to_thread(agent.notifications.delete_notification, notification_id)
    counts = await asyncio.to_thread(notification_counts, agent.notifications, notification_id)
    return {
        "status": "ok" if removed else "not_found",
        "scope": "in_app_notifications",
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "notification_id": notification_id,
        "removed": removed,
        "in_app_notifications": counts,
        "persistence": agent.notifications.persistence_status(),
    }


@app.post("/api/proactive/dismiss")
async def dismiss_proactive(_: None = Depends(_require_control_access)) -> dict[str, Any]:
    """Clear all pending proactive notifications."""
    try:
        agent.notifications.clear()
        return {"status": "ok", "cleared": True}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def start_proactive_monitoring() -> None:
    """Start FRIDAY's background proactive monitoring loop. Call at server boot."""
    try:
        agent.start_proactive_monitoring()
        companion_multiplexer.start_telemetry_streaming(agent.get_system_diagnostics, interval_seconds=2.5)
        logger.info("FRIDAY proactive monitoring started")
    except Exception as e:
        logger.warning(f"Could not start proactive monitoring: {e}")


# Auto-start proactive monitoring when the module loads (server boot)
start_proactive_monitoring()


# =========================================================================
# Conversation History Endpoints
# =========================================================================

from collections import deque
import uuid as _uuid

# In-memory conversation history store (max 10000 entries)
_conversation_history: deque = deque(maxlen=10000)
_conversation_lock = asyncio.Lock()

# --- Durable history persistence (TASK-REL-029) ---------------------------
# The deque above is the hot cache the endpoints serve from; the durable
# record lives in friday.api.history_store.ConversationHistoryStore (Oracle
# Autonomous Database in production — the schema every FRIDAY store uses;
# SQLite only inside test runs). Entries are written through on begin /
# finalize / POST, and the deque is rehydrated from the store on first
# touch after a restart, so the owner's history survives deploys and
# crashes instead of dying with the process (TASK-REL-023 finding).
_history_store: Any = None
_history_store_failed = False
_history_hydrated = False
_history_hydrate_retry_after = 0.0
_history_pending_sync: dict[str, "ConversationEntry"] = {}


def _get_history_store() -> Any:
    """Return the durable history store singleton, or None if unavailable.

    Lazy and fail-soft: a store that cannot be constructed degrades history
    to the pre-REL-029 in-memory behaviour (with an error log) instead of
    breaking chat.
    """
    global _history_store, _history_store_failed
    if _history_store is not None or _history_store_failed:
        return _history_store
    try:
        from friday.api.history_store import ConversationHistoryStore

        db_path = os.getenv("FRIDAY_CONVERSATION_HISTORY_DB_PATH") or None
        _history_store = ConversationHistoryStore(db_path=db_path)
    except Exception as exc:
        _history_store_failed = True
        logger.error(
            "Conversation history persistence unavailable (%s); history is "
            "in-memory only for this process.",
            exc,
        )
    return _history_store


async def _persist_history_entry(
    entry: "ConversationEntry", *, update: bool = False
) -> None:
    """Write one entry through to the durable store (best effort).

    A failed write never propagates: the entry is queued in
    ``_history_pending_sync`` and retried (as an upsert) on the next write,
    so a transient database blip costs a delayed sync at most — chat, the
    thing this history serves, is never taken down by its own log.
    """
    store = _get_history_store()
    if store is None:
        return
    if _history_pending_sync:
        for pending in list(_history_pending_sync.values())[:20]:
            if pending.id == entry.id:
                continue
            if await store.upsert_entry_async(pending.model_dump()):
                _history_pending_sync.pop(pending.id, None)
    if update:
        ok = await store.upsert_entry_async(entry.model_dump())
    else:
        ok = await store.insert_entry_async(entry.model_dump())
    if ok:
        _history_pending_sync.pop(entry.id, None)
    elif entry.id:
        if len(_history_pending_sync) >= 1000:
            _history_pending_sync.pop(next(iter(_history_pending_sync)))
        _history_pending_sync[entry.id] = entry


async def _ensure_history_hydrated() -> None:
    """Load durable history into the deque once per process (idempotent).

    Entries already in memory win; store rows only fill the gaps, in the
    store's newest-first order. A failed store read retries after a
    cooldown instead of concluding the history is gone.
    """
    global _history_hydrated, _history_hydrate_retry_after
    if _history_hydrated:
        return
    now = time.monotonic()
    if now < _history_hydrate_retry_after:
        return
    store = _get_history_store()
    if store is None:
        _history_hydrated = True
        return
    rows = await store.load_recent_async()
    if rows is None:
        _history_hydrate_retry_after = now + 30.0
        logger.warning("Conversation history hydration deferred (store read failed).")
        return
    async with _conversation_lock:
        known = {e.id for e in _conversation_history}
        restored = 0
        for row in rows:  # newest first
            if row.get("id") and row["id"] not in known:
                _conversation_history.append(ConversationEntry(**row))
                restored += 1
    _history_hydrated = True
    if restored:
        logger.info(
            "Conversation history restored from durable store: %d entries.", restored
        )


class ConversationEntry(BaseModel):
    """Conversation history entry model."""
    id: str | None = None
    timestamp: str | None = None
    user_input: str
    friday_reply: str
    input_type: str = "text"  # "text" or "voice"
    status: str = "success"   # "success", "failed", "pending", "running", "cancelled"
    agents_involved: list[str] = []
    metadata: dict[str, Any] = {}


@app.get("/api/v1/conversation/history", dependencies=[Depends(_require_private_history_access)])
async def get_conversation_history(
    limit: int = 50,
    offset: int = 0,
    date_from: str | None = None,
    date_to: str | None = None,
    agent: str | None = None,
    status: str | None = None,
    search: str | None = None,
) -> dict[str, Any]:
    """Get conversation history with pagination and filtering."""
    await _ensure_history_hydrated()
    async with _conversation_lock:
        entries = list(_conversation_history)

    # Apply filters
    filtered = entries
    if date_from:
        try:
            from_dt = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
            filtered = [e for e in filtered if datetime.fromisoformat(e.timestamp.replace('Z', '+00:00')) >= from_dt]
        except ValueError:
            pass
    if date_to:
        try:
            to_dt = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
            filtered = [e for e in filtered if datetime.fromisoformat(e.timestamp.replace('Z', '+00:00')) <= to_dt]
        except ValueError:
            pass
    if agent:
        filtered = [e for e in filtered if agent in e.agents_involved]
    if status:
        filtered = [e for e in filtered if e.status == status]
    if search:
        search_lower = search.lower()
        filtered = [e for e in filtered 
                   if search_lower in e.user_input.lower() or search_lower in e.friday_reply.lower()]

    # Sort by timestamp descending (newest first)
    filtered.sort(key=lambda e: e.timestamp, reverse=True)

    # Pagination
    total = len(filtered)
    paginated = filtered[offset:offset + limit]

    return {
        "status": "ok",
        "entries": [e.model_dump() for e in paginated],
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": offset + limit < total,
    }


@app.get("/api/v1/conversation/export", dependencies=[Depends(_require_private_history_access)])
async def export_conversation_history(
    format: str = "json",
    date_from: str | None = None,
    date_to: str | None = None,
    agent: str | None = None,
    status: str | None = None,
    search: str | None = None,
) -> Any:
    """Export conversation history as JSON or Markdown."""
    await _ensure_history_hydrated()
    async with _conversation_lock:
        entries = list(_conversation_history)

    # Apply same filters as history endpoint
    filtered = entries
    if date_from:
        try:
            from_dt = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
            filtered = [e for e in filtered if datetime.fromisoformat(e.timestamp.replace('Z', '+00:00')) >= from_dt]
        except ValueError:
            pass
    if date_to:
        try:
            to_dt = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
            filtered = [e for e in filtered if datetime.fromisoformat(e.timestamp.replace('Z', '+00:00')) <= to_dt]
        except ValueError:
            pass
    if agent:
        filtered = [e for e in filtered if agent in e.agents_involved]
    if status:
        filtered = [e for e in filtered if e.status == status]
    if search:
        search_lower = search.lower()
        filtered = [e for e in filtered 
                   if search_lower in e.user_input.lower() or search_lower in e.friday_reply.lower()]

    filtered.sort(key=lambda e: e.timestamp, reverse=True)

    if format.lower() == "markdown" or format.lower() == "md":
        lines = [
            "# FRIDAY Conversation History Export",
            f"Generated: {datetime.now(timezone.utc).isoformat()}",
            f"Total Entries: {len(filtered)}",
            "",
            "---",
            ""
        ]
        for entry in filtered:
            timestamp = entry.timestamp
            input_type = entry.input_type
            status_str = entry.status
            agents = ", ".join(entry.agents_involved) if entry.agents_involved else "None"
            lines.extend([
                f"## {timestamp} [{input_type}] [{status_str}]",
                f"**Agents:** {agents}",
                "",
                f"**You:** {entry.user_input}",
                "",
                f"**FRIDAY:** {entry.friday_reply}",
                "",
                "---",
                ""
            ])
            if entry.metadata:
                lines.extend([
                    "**Metadata:**",
                    "```json",
                    json.dumps(entry.metadata, indent=2),
                    "```",
                    ""
                ])
        return Response(
            content="\n".join(lines),
            media_type="text/markdown",
            headers={**_PRIVATE_HISTORY_HEADERS, "Content-Disposition": f'attachment; filename="friday-conversation-{datetime.now().strftime("%Y%m%d-%H%M%S")}.md"'}
        )

    # Default to JSON
    return JSONResponse(
        content={"entries": [e.model_dump() for e in filtered]},
        headers={**_PRIVATE_HISTORY_HEADERS, "Content-Disposition": f'attachment; filename="friday-conversation-{datetime.now().strftime("%Y%m%d-%H%M%S")}.json"'}
    )


@app.post("/api/v1/conversation/entry")
async def add_conversation_entry(entry: ConversationEntry, _: None = Depends(_require_private_history_access)) -> dict[str, Any]:
    """Add a new conversation entry (for real-time logging)."""
    now = datetime.now(timezone.utc).isoformat()
    entry_id = entry.id or str(_uuid.uuid4())
    timestamp = entry.timestamp or now

    new_entry = ConversationEntry(
        id=entry_id,
        timestamp=timestamp,
        user_input=entry.user_input,
        friday_reply=entry.friday_reply,
        input_type=entry.input_type,
        status=entry.status,
        agents_involved=entry.agents_involved,
        metadata=entry.metadata,
    )

    await _ensure_history_hydrated()
    async with _conversation_lock:
        _conversation_history.appendleft(new_entry)
    await _persist_history_entry(new_entry, update=True)

    # Broadcast to activity stream if available
    try:
        from friday.api.activity_stream import broadcast_activity
        await broadcast_activity({
            "type": "conversation",
            "entry_id": entry_id,
            "timestamp": timestamp,
            "user_input": entry.user_input[:100],
            "status": entry.status,
            "agents": entry.agents_involved,
        })
    except Exception:
        pass

    return {"status": "ok", "entry_id": entry_id, "timestamp": timestamp}


@app.delete("/api/v1/conversation/history")
async def clear_conversation_history(_: None = Depends(_require_private_history_access)) -> dict[str, Any]:
    """Clear all conversation history."""
    global _history_hydrated
    async with _conversation_lock:
        _conversation_history.clear()
    _history_pending_sync.clear()
    store = _get_history_store()
    if store is not None:
        await store.delete_all_async()
    # The durable store is now empty too; nothing remains to rehydrate.
    _history_hydrated = True
    return {"status": "ok", "cleared": True}


# Helper function to log conversations from the command endpoint
async def _begin_conversation_entry(
    user_input: str, input_type: str = "text"
) -> "ConversationEntry":
    """Persist the user side of a turn BEFORE any work happens (TASK-REL-007B).

    The returned entry lives in ``_conversation_history`` (what the console
    restores the transcript from) with status "pending"; complete it with
    :func:`_finalize_conversation_entry`. A turn that hangs, times out, or
    crashes the process can no longer take the user's message with it.
    """
    await _ensure_history_hydrated()
    entry = ConversationEntry(
        id=str(_uuid.uuid4()),
        timestamp=datetime.now(timezone.utc).isoformat(),
        user_input=user_input,
        friday_reply="",
        input_type=input_type,
        status="pending",
        agents_involved=[],
        metadata={},
    )
    async with _conversation_lock:
        _conversation_history.appendleft(entry)
    # Write-through (TASK-REL-029): the pending turn is durable BEFORE any
    # work happens, so even a hard kill mid-turn cannot take the user's
    # message with it — and this time it survives the restart too.
    await _persist_history_entry(entry)
    return entry


async def _finalize_conversation_entry(
    entry: "ConversationEntry",
    *,
    friday_reply: str,
    status: str,
    agents_involved: list[str] | None = None,
    metadata: dict[str, Any] | None = None,
) -> None:
    """Complete a persist-first entry in place (same object, same position)."""
    entry.friday_reply = friday_reply
    entry.status = status
    entry.agents_involved = agents_involved or []
    entry.metadata = metadata or {}
    await _persist_history_entry(entry, update=True)


async def _log_conversation(
    user_input: str,
    friday_reply: str,
    input_type: str = "text",
    status: str = "success",
    agents_involved: list[str] | None = None,
    metadata: dict[str, Any] | None = None,
) -> None:
    """Internal helper to log a conversation entry (begin + finalize)."""
    entry = await _begin_conversation_entry(user_input, input_type=input_type)
    await _finalize_conversation_entry(
        entry,
        friday_reply=friday_reply,
        status=status,
        agents_involved=agents_involved,
        metadata=metadata,
    )


@app.post("/v1/events")
@app.post("/api/events")
async def receive_peer_event(request: Request) -> dict[str, Any]:
    """Ingest peer specialist agent telemetry, strategic decisions, and events."""
    try:
        body = await request.json()
    except Exception:
        body = {}
    source = body.get("source", "unknown")
    event_type = body.get("event_type", "unknown")
    logger.info(f"Peer event received from {source}: {event_type}")
    return {"status": "ok", "received": True, "source": source, "event_type": event_type}


@app.post("/messages")
async def mcp_messages_endpoint(request: Request, _: None = Depends(_require_control_access)) -> JSONResponse:
    """
    Model Context Protocol (MCP) JSON-RPC 2.0 message handler.
    Implements tools/list and tools/call protocols.
    """
    try:
        body = await request.json()
        method = body.get("method")
        msg_id = body.get("id")
        params = body.get("params", {})

        if method == "tools/list":
            schemas = agent.tools.get_schemas() or []
            mcp_tools = []
            for s in schemas:
                fn = s.get("function", s)
                mcp_tools.append({
                    "name": fn.get("name"),
                    "description": fn.get("description", ""),
                    "inputSchema": fn.get("parameters", {"type": "object", "properties": {}}),
                })
            return JSONResponse({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {"tools": mcp_tools},
            })

        elif method == "tools/call":
            tool_name = params.get("name")
            tool_args = params.get("arguments", {})
            tool = agent.tools.get(tool_name)
            if not tool:
                return JSONResponse({
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32601, "message": f"Tool '{tool_name}' not found"},
                })
            tool_res = agent.tools.execute(name=tool_name, arguments=tool_args)
            return JSONResponse({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [{"type": "text", "text": str(tool_res.content)}],
                    "isError": tool_res.is_error,
                },
            })

        elif method == "initialize":
            return JSONResponse({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "friday-mcp-server", "version": "2.0.0"},
                },
            })

        return JSONResponse({
            "jsonrpc": "2.0",
            "id": msg_id,
            "error": {"code": -32601, "message": f"Method '{method}' not implemented"},
        })
    except Exception as e:
        return JSONResponse({
            "jsonrpc": "2.0",
            "error": {"code": -32000, "message": str(e)},
        })


# =========================================================================
# Laptop Reverse Tunnel (cloud FRIDAY -> owner's laptop)
# =========================================================================
#
# The laptop dials out; the cloud never listens on the laptop's network. The
# tunnel authenticates with the same control secret as the rest of this API and
# only dispatches the allowlist enforced in `friday.remote.laptop_bridge`.


class LaptopCommandRequest(BaseModel):
    command: str
    args: dict[str, Any] = {}
    timeout: float = 30.0


def _laptop_tunnel_authorised(websocket: WebSocket) -> bool:
    """Authorise a laptop tunnel upgrade.

    Browsers cannot be trusted to drive this route, so the origin policy applies
    first. A non-browser client (the laptop bridge) presents either the control
    API key or a short-lived control token, checked with the same helpers as
    :func:`_require_control_access`. The query parameter exists because a
    WebSocket client cannot always set custom headers.
    """
    if not _websocket_origin_allowed(websocket):
        return False
    expected = _control_secret()
    if not _control_secret_is_usable(expected):
        return False

    provided = websocket.headers.get("x-friday-api-key", "")
    authorization = websocket.headers.get("authorization", "")
    if not provided and authorization.lower().startswith("bearer "):
        provided = authorization[7:].strip()
    if provided and hmac.compare_digest(provided, expected):
        return True

    candidates = (
        websocket.query_params.get("token", ""),
        websocket.headers.get("x-friday-control-token", ""),
    )
    return any(token and _control_token_valid(token, expected) for token in candidates)


@app.get("/api/laptop/devices")
async def laptop_devices_endpoint(_: None = Depends(_require_control_access)) -> dict[str, Any]:
    """List every laptop that has ever connected, with current tunnel state."""
    return {"devices": await laptop_bridge.list_devices()}


@app.post("/api/laptop/{laptop_id}/command")
async def laptop_command_endpoint(
    laptop_id: str,
    req: LaptopCommandRequest,
    _: None = Depends(_require_control_access),
) -> Any:
    """Dispatch one allowlisted command to a connected laptop.

    A missing tunnel is 404, a deadline is 504 and a tunnel that dies in flight
    is 502. The evidence record is returned in every one of those cases so the
    caller can see what actually happened.
    """
    try:
        evidence = await laptop_bridge.execute(laptop_id, req.command, req.timeout, req.args)
    except LaptopNotConnected as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except LaptopBridgeTimeout as exc:
        return JSONResponse(status_code=504, content=exc.evidence)
    except LaptopDisconnected as exc:
        return JSONResponse(status_code=502, content=exc.evidence)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return evidence


@app.websocket("/api/laptop/connect/{laptop_id}")
async def laptop_connect_endpoint(websocket: WebSocket, laptop_id: str) -> None:
    """Laptop-side reverse tunnel.

    The socket is accepted before the 1008 close is sent because an ASGI server
    turns a pre-accept close into an HTTP 403 handshake rejection, which hides
    the authentication reason from the client.
    """
    if not _laptop_tunnel_authorised(websocket):
        logger.warning("Rejected laptop tunnel: control authentication failed")
        await websocket.accept()
        await websocket.close(code=1008, reason="FRIDAY control authentication required")
        return

    try:
        laptop_id = normalise_laptop_id(laptop_id)
    except ValueError as exc:
        await websocket.accept()
        await websocket.close(code=1008, reason=str(exc))
        return

    await websocket.accept()
    replaced = await laptop_bridge.register(laptop_id, websocket)
    if replaced is not None:
        try:
            await replaced.websocket.close(code=1012, reason="Replaced by a newer laptop tunnel")
        except Exception:
            logger.debug("Previous laptop tunnel for %s was already closed", laptop_id)

    try:
        await websocket.send_json(
            {
                "type": "welcome",
                "laptop_id": laptop_id,
                "heartbeat_interval": 20.0,
                "commands": sorted(ALLOWED_LAPTOP_COMMANDS),
                "shell_enabled": shell_execution_enabled(),
                "server_time": datetime.now(timezone.utc).isoformat(),
            }
        )
    except Exception as exc:
        logger.warning("Laptop tunnel %s failed during welcome: %s", laptop_id, exc)
        await laptop_bridge.unregister(laptop_id, websocket)
        return

    try:
        while True:
            try:
                message = await websocket.receive_json()
            except json.JSONDecodeError:
                logger.warning("Laptop tunnel %s sent invalid JSON", laptop_id)
                continue
            if not isinstance(message, dict):
                logger.warning("Laptop tunnel %s sent a non-object frame", laptop_id)
                continue

            kind = str(message.get("type") or "").strip().lower()
            if kind in {"result", "command_result"}:
                if not await laptop_bridge.resolve_result(laptop_id, message):
                    logger.warning(
                        "Laptop tunnel %s returned an unknown or expired request", laptop_id
                    )
            elif kind in {"ping", "heartbeat"}:
                await laptop_bridge.touch(laptop_id)
                await websocket.send_json(
                    {"type": "pong", "server_time": datetime.now(timezone.utc).isoformat()}
                )
            else:
                # `hello` and any future informational frame only refresh liveness.
                await laptop_bridge.touch(laptop_id)
    except WebSocketDisconnect:
        logger.info("Laptop tunnel disconnected: %s", laptop_id)
    except Exception as exc:
        logger.warning("Laptop tunnel error for %s: %s", laptop_id, exc)
    finally:
        await laptop_bridge.unregister(laptop_id, websocket)


# =========================================================================
# Phone Reverse Tunnel (cloud FRIDAY -> owner's Android phone, TASK-PHONE-001)
# =========================================================================
#
# The phone dials out; the cloud never listens on the phone's network. Unlike
# the laptop tunnel, the phone does NOT hold the shared control secret: it
# pairs once with a 6-digit code (issued below to a control-authenticated
# caller) and afterwards authenticates with its own per-device token, whose
# hash is all the server keeps. Dispatch is restricted to the allowlist and
# the capabilities enforced in `friday.remote.phone_bridge`.


class PhoneCommandRequest(BaseModel):
    command: str
    args: dict[str, Any] = {}
    timeout: float = 30.0


class PhonePairRequest(BaseModel):
    pairing_code: str
    device_name: str = ""
    executor: str = ""


def _phone_tunnel_authorised(websocket: WebSocket, device_id: str) -> bool:
    """Authorise a phone tunnel upgrade with the device's own token.

    Browsers cannot be trusted to drive this route, so the origin policy
    applies first. The agent presents its per-device token as a bearer
    header, an ``x-friday-device-token`` header, or the ``token`` query
    parameter (a WebSocket client cannot always set custom headers).
    """
    if not _websocket_origin_allowed(websocket):
        return False
    provided = websocket.headers.get("x-friday-device-token", "")
    authorization = websocket.headers.get("authorization", "")
    if not provided and authorization.lower().startswith("bearer "):
        provided = authorization[7:].strip()
    if not provided:
        provided = websocket.query_params.get("token", "")
    return phone_bridge.pairing.authenticate(device_id, provided)


@app.post("/api/phone/pairing-code")
async def phone_pairing_code_endpoint(
    _: None = Depends(_require_control_access),
) -> dict[str, Any]:
    """Issue a single-use 6-digit pairing code (10-minute TTL).

    Control-authenticated: only the owner (or FRIDAY itself on his behalf)
    can mint a code, and the code alone is worthless without a phone agent
    completing the exchange in the window.
    """
    if not phone_bridge_enabled():
        raise HTTPException(status_code=403, detail="Phone bridge is disabled (FRIDAY_PHONE_ENABLED=false)")
    return phone_bridge.pairing.create_pairing_code()


@app.post("/api/phone/pair")
async def phone_pair_endpoint(req: PhonePairRequest) -> dict[str, Any]:
    """Exchange a pairing code for a device id + device token (shown once)."""
    if not phone_bridge_enabled():
        raise HTTPException(status_code=403, detail="Phone bridge is disabled (FRIDAY_PHONE_ENABLED=false)")
    issued = phone_bridge.pairing.consume_pairing_code(
        req.pairing_code, device_name=req.device_name, executor=req.executor
    )
    if issued is None:
        raise HTTPException(status_code=401, detail="Pairing code is invalid, expired or already used")
    logger.info("Phone paired: %s (executor=%s)", issued["device_id"], req.executor or "unknown")
    return issued


@app.get("/api/phone/devices")
async def phone_devices_endpoint(_: None = Depends(_require_control_access)) -> dict[str, Any]:
    """List every paired phone, with current tunnel state and capabilities."""
    return {"devices": await phone_bridge.list_devices()}


@app.delete("/api/phone/devices/{device_id}")
async def phone_revoke_endpoint(
    device_id: str, _: None = Depends(_require_control_access)
) -> dict[str, Any]:
    """Revoke a phone's pairing. Its token stops working immediately."""
    try:
        device_id = normalise_device_id(device_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    await phone_bridge.unregister(device_id)
    if not phone_bridge.pairing.revoke(device_id):
        raise HTTPException(status_code=404, detail=f"Phone '{device_id}' is not paired")
    return {"revoked": device_id}


@app.post("/api/phone/{device_id}/command")
async def phone_command_endpoint(
    device_id: str,
    req: PhoneCommandRequest,
    _: None = Depends(_require_control_access),
) -> Any:
    """Dispatch one allowlisted command to a connected phone.

    A missing tunnel is 404, an unsupported executor capability is 422, a
    deadline is 504 and a tunnel that dies in flight is 502. The evidence
    record is returned in every one of those cases so the caller can see
    what actually happened.
    """
    try:
        evidence = await phone_bridge.execute(device_id, req.command, req.timeout, req.args)
    except PhoneNotConnected as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PhoneUnsupportedCommand as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except PhoneBridgeTimeout as exc:
        return JSONResponse(status_code=504, content=exc.evidence)
    except PhoneDisconnected as exc:
        return JSONResponse(status_code=502, content=exc.evidence)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return evidence


@app.websocket("/api/phone/connect/{device_id}")
async def phone_connect_endpoint(websocket: WebSocket, device_id: str) -> None:
    """Phone-side reverse tunnel.

    The socket is accepted before the 1008 close is sent because an ASGI
    server turns a pre-accept close into an HTTP 403 handshake rejection,
    which hides the authentication reason from the client.
    """
    try:
        device_id = normalise_device_id(device_id)
    except ValueError as exc:
        await websocket.accept()
        await websocket.close(code=1008, reason=str(exc))
        return
    if not phone_bridge_enabled():
        await websocket.accept()
        await websocket.close(code=1008, reason="Phone bridge is disabled")
        return
    if not _phone_tunnel_authorised(websocket, device_id):
        logger.warning("Rejected phone tunnel for %s: device token authentication failed", device_id)
        await websocket.accept()
        await websocket.close(code=1008, reason="FRIDAY phone device authentication required")
        return

    await websocket.accept()

    # The executor introduces itself with a hello frame carrying its
    # capability map. No hello (capabilities=None) means the executor claims
    # the full allowlist and answers for itself per command; a hello with a
    # list gates dispatch to exactly what it declared.
    executor = "unknown"
    capabilities: list[str] | None = None
    try:
        hello = await asyncio.wait_for(websocket.receive_json(), timeout=15.0)
        if isinstance(hello, dict) and str(hello.get("type") or "").lower() == "hello":
            executor = str(hello.get("executor") or "unknown")
            caps = hello.get("capabilities")
            capabilities = [str(c) for c in caps] if isinstance(caps, list) else []
    except Exception:
        logger.warning("Phone tunnel %s sent no hello frame; executor claims the full allowlist", device_id)

    replaced = await phone_bridge.register(
        device_id, websocket, executor=executor, capabilities=capabilities
    )
    if replaced is not None:
        try:
            await replaced.websocket.close(code=1012, reason="Replaced by a newer phone tunnel")
        except Exception:
            logger.debug("Previous phone tunnel for %s was already closed", device_id)

    try:
        await websocket.send_json(
            {
                "type": "welcome",
                "device_id": device_id,
                "heartbeat_interval": 25.0,
                "commands": sorted(ALLOWED_PHONE_COMMANDS),
                "capabilities_accepted": sorted(
                    c for c in (capabilities or []) if c in ALLOWED_PHONE_COMMANDS
                ),
                "server_time": datetime.now(timezone.utc).isoformat(),
            }
        )
    except Exception as exc:
        logger.warning("Phone tunnel %s failed during welcome: %s", device_id, exc)
        await phone_bridge.unregister(device_id, websocket)
        return

    try:
        while True:
            try:
                message = await websocket.receive_json()
            except json.JSONDecodeError:
                logger.warning("Phone tunnel %s sent invalid JSON", device_id)
                continue
            if not isinstance(message, dict):
                logger.warning("Phone tunnel %s sent a non-object frame", device_id)
                continue

            kind = str(message.get("type") or "").strip().lower()
            if kind in {"result", "command_result"}:
                if not await phone_bridge.resolve_result(device_id, message):
                    logger.warning(
                        "Phone tunnel %s returned an unknown or expired request", device_id
                    )
            elif kind in {"ping", "heartbeat"}:
                await phone_bridge.touch(device_id)
                await websocket.send_json(
                    {"type": "pong", "server_time": datetime.now(timezone.utc).isoformat()}
                )
            else:
                # `hello` and any future informational frame only refresh liveness.
                await phone_bridge.touch(device_id)
    except WebSocketDisconnect:
        logger.info("Phone tunnel disconnected: %s", device_id)
    except Exception as exc:
        logger.warning("Phone tunnel error for %s: %s", device_id, exc)
    finally:
        await phone_bridge.unregister(device_id, websocket)


# --- Owner dashboard (Next.js static export from FRIDAY/ui) ------------------
# The dashboard is the exported Next.js app in FRIDAY/ui/out: dark theme,
# continuous LiveKit voice line, React-Bits-style effects. Caddy strips the
# /friday prefix in front of this process, so the same export is reached at
# https://friday-universe.duckdns.org/ and /friday/ — the export's asset URLs
# (/friday/_next/...) route through the same handle. The HTML shell is served
# by this route with no-store so a deploy shows on the very next reload;
# immutable hashed assets are served by the root static mount at the bottom of
# this file (registered last, so every API route above wins).

_UI_EXPORT_DIR = Path(__file__).resolve().parents[3] / "ui" / "out"
_UI_INDEX = _UI_EXPORT_DIR / "index.html"
_ui_index_cache: dict[str, Any] = {"mtime": -1.0, "html": ""}


def _index_html() -> str:
    try:
        mtime = _UI_INDEX.stat().st_mtime
    except OSError:
        return (
            "<!doctype html><meta charset='utf-8'><title>FRIDAY</title>"
            "<body style='background:#050508;color:#f0f0f5;font-family:system-ui;padding:40px'>"
            "<h1>FRIDAY</h1><p>The dashboard export (FRIDAY/ui/out) is missing on this host.</p></body>"
        )
    if _ui_index_cache["mtime"] != mtime or not _ui_index_cache["html"]:
        _ui_index_cache["html"] = _UI_INDEX.read_text(encoding="utf-8")
        _ui_index_cache["mtime"] = mtime
    return _ui_index_cache["html"]


@app.get("/", include_in_schema=False)
async def index_root() -> Response:
    return Response(
        content=_index_html(),
        media_type="text/html",
        headers={"Cache-Control": "no-store, max-age=0", "X-FRIDAY-Surface": "friday-ai"},
    )


@app.get("/dashboard", include_in_schema=False)
async def dashboard_alias() -> Response:
    return await index_root()


class VoiceSpeakRequest(BaseModel):
    text: str
    voice: str | None = None
    lang: str | None = None


class SignalBriefRequest(BaseModel):
    """Coverage window for one on-demand Daily Signal Brief."""

    hours: int | None = None


_VOICE_CATALOGUE = [
    {"id": "en-IN-NeerjaNeural", "language": "en-IN", "label": "English (India) — Neerja", "gender": "Female"},
    {"id": "en-IN-PrabhatNeural", "language": "en-IN", "label": "English (India) — Prabhat", "gender": "Male"},
    {"id": "te-IN-ShrutiNeural", "language": "te-IN", "label": "Telugu — Shruti", "gender": "Female"},
    {"id": "te-IN-MohanNeural", "language": "te-IN", "label": "Telugu — Mohan", "gender": "Male"},
]
_VOICE_BY_ID = {entry["id"]: entry for entry in _VOICE_CATALOGUE}
_DEFAULT_VOICE_FOR_LANG = {"en": "en-IN-NeerjaNeural", "te": "te-IN-ShrutiNeural"}
_voice_cache: dict[str, bytes] = {}
_voice_cache_order: list[str] = []
_voice_lock = asyncio.Semaphore(2)


@app.get("/api/voice/languages")
async def voice_languages() -> Any:
    """Languages FRIDAY can actually speak on this host."""
    return {
        "languages": _VOICE_CATALOGUE,
        "default": _DEFAULT_VOICE_FOR_LANG,
        "telugu_installed": True,
        "engine": "edge-tts",
    }


@app.post("/api/voice/speak")
async def voice_speak(
    req: VoiceSpeakRequest,
    _: None = Depends(_require_control_access),
) -> Response:
    """Synthesise speech (English or Telugu) and return audio/mpeg.

    Telugu voices are Microsoft neural voices streamed through edge-tts, so no
    Windows language pack and no per-token model download is needed.
    """
    text = (req.text or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="text is required")
    if len(text) > 1800:
        text = text[:1800]

    requested = (req.voice or "").strip()
    lang = (req.lang or "en").strip().lower()[:2]
    voice = requested if requested in _VOICE_BY_ID else _DEFAULT_VOICE_FOR_LANG.get(lang, "en-IN-NeerjaNeural")

    key = hashlib.sha256(f"{voice}\x00{text}".encode("utf-8")).hexdigest()
    cached = _voice_cache.get(key)
    if cached is not None:
        return Response(content=cached, media_type="audio/mpeg", headers={"Cache-Control": "no-store"})

    try:
        import edge_tts  # imported lazily: the API host is memory constrained
    except Exception as exc:  # pragma: no cover - dependency guard
        raise HTTPException(status_code=503, detail=f"Speech engine unavailable: {exc}") from exc

    audio = bytearray()
    try:
        async with _voice_lock:
            communicate = edge_tts.Communicate(text, voice)
            async for chunk in communicate.stream():
                if chunk.get("type") == "audio" and chunk.get("data"):
                    audio.extend(chunk["data"])
    except Exception as exc:
        logger.warning("Voice synthesis failed for %s: %s", voice, exc)
        raise HTTPException(status_code=502, detail=f"Speech synthesis failed: {exc}") from exc

    if not audio:
        raise HTTPException(status_code=502, detail="Speech engine produced no audio")

    payload = bytes(audio)
    _voice_cache[key] = payload
    _voice_cache_order.append(key)
    while len(_voice_cache_order) > 24:
        _voice_cache.pop(_voice_cache_order.pop(0), None)

    return Response(
        content=payload,
        media_type="audio/mpeg",
        headers={"Cache-Control": "no-store", "X-FRIDAY-Voice": voice},
    )


# --- TASK-FRD-060: Daily Signal Brief (on-demand only) ---
# No routine cron produces this brief (owner removed routine briefings
# 2026-11-23). It is generated only when asked, from live IntelX
# standing-watch data, in the adopted F-40 format.


@app.post("/api/signal-brief")
async def generate_signal_brief(
    req: SignalBriefRequest,
    _: None = Depends(_require_control_access),
) -> Any:
    """Generate the Daily Signal Brief on demand from live IntelX data."""
    from friday.workflows import signal_brief as brief_workflow

    hours = req.hours if isinstance(req.hours, int) and req.hours > 0 else brief_workflow.DEFAULT_WINDOW_HOURS
    result = brief_workflow.generate_brief(hours=hours)
    if not result.get("ok"):
        raise HTTPException(status_code=502, detail=result.get("error", "Could not read IntelX watch data"))
    return result


# --- Enhanced Autonomous Controller Integration ---
# Checklist I7: the duplicate POST /api/autonomous/decompose registration that
# used to live here was dead code (Starlette matches the first registration —
# the authenticated handler above — so this unauthenticated copy was never
# reachable) and tripped the route-truthfulness contract. Removed 2026-11-11.


@app.post("/api/autonomous/execute")
async def execute_plan_autonomous(
    goal: str,
    _: None = Depends(_require_control_access),
):
    """Execute a complete autonomous plan with dependency resolution.

    Gated like its sibling control routes (goals/repair/toggle): this route
    drives real execution, so it must never be callable by an anonymous
    remote caller (TASK-SEC-005 posture).
    """
    from friday.autonomous.enhanced_controller import enhanced_controller
    try:
        plan = enhanced_controller.decompose_goal(goal)
        result = await enhanced_controller.execute_plan(plan)
        evaluation = enhanced_controller.evaluate_outcome(result)
        return evaluation
    except Exception as exc:
        raise HTTPException(500, f"Plan execution failed: {exc}")


@app.get("/api/autonomous/history", dependencies=[Depends(_require_private_history_access)])
async def get_execution_history():
    """Get recent autonomous execution history."""
    from friday.autonomous.enhanced_controller import enhanced_controller
    history = enhanced_controller.get_execution_history(limit=10)
    return {"history": history, "total": len(history)}


@app.get("/api/autonomous/fleet-status")
async def get_fleet_status():
    """Get overall fleet status from the mesh orchestrator."""
    from mesh.fleet_orchestrator import fleet_orchestrator
    try:
        status = await fleet_orchestrator.get_fleet_status()
        return status
    except Exception as exc:
        raise HTTPException(500, f"Fleet status failed: {exc}")


@app.post("/api/autonomous/emergency-halt", dependencies=[Depends(_require_private_history_access)])
async def emergency_halt_agent(agent: str):
    """Emergency halt a specific agent."""
    from mesh.fleet_orchestrator import fleet_orchestrator
    try:
        success = await fleet_orchestrator.emergency_halt(agent)
        return {"status": "HALTED" if success else "FAILED", "agent": agent}
    except Exception as exc:
        raise HTTPException(500, f"Emergency halt failed: {exc}")


# --- Autonomous Decision Making Integration ---
try:
    _apps_core_path = Path(__file__).resolve().parents[3] / "apps" / "core" / "src"
    if _apps_core_path.is_dir() and str(_apps_core_path) not in sys.path:
        sys.path.insert(0, str(_apps_core_path))
    from friday_core.autonomous_decision_making import router as autonomous_decision_router
    app.include_router(autonomous_decision_router)  # routes already start with /api/v1
except Exception as _e:
    logger.warning(f"Could not load autonomous_decision_making router: {_e}")

# --- Agent Mesh Coordinator Integration ---
try:
    from friday_core.agent_mesh_coordinator import router as mesh_coordinator_router
    app.include_router(mesh_coordinator_router)  # routes already start with /api/v1
except Exception as _e:
    logger.warning(f"Could not load agent_mesh_coordinator router: {_e}")


# Robustness fix (ZAI Agent 2, 2026-11-12): the mesh/friday_core/friday.services
# router imports below are UNGUARDED module-level imports of packages scattered
# across THREE roots: mesh/ at the repo root (parents[4]), friday_core/ under
# FRIDAY/apps/core/src, and friday.services under FRIDAY/src. Production's
# systemd unit only works because its venv install happens to put all of them
# on sys.path; any other launcher (cwd=FRIDAY, IDE, test runner) dies on
# ImportError before serving a single request. Adding each root explicitly if
# its package is not already importable makes every launcher work; when the
# packages resolve (production), this is a no-op.
try:
    import sys as _sys

    def _ensure_importable(package: str, pkg_root: Path) -> None:
        """Add ``pkg_root`` (the dir CONTAINING the package) to sys.path when
        ``package`` is not importable. Adding the package dir itself would be
        wrong — the path entry must be its parent."""
        try:
            __import__(package)
        except ImportError:
            if pkg_root.is_dir() and str(pkg_root) not in _sys.path:
                _sys.path.insert(0, str(pkg_root))
                logger.info("Added %s to sys.path for the '%s' routers", pkg_root, package)

    _SRC_DIR = Path(__file__).resolve().parents[2]          # .../FRIDAY/src
    _ensure_importable("mesh", _SRC_DIR.parents[1])                     # repo root (contains mesh/)
    _ensure_importable("friday_core", _SRC_DIR.parent / "apps" / "core" / "src")
    # friday.services lives inside the same 'friday' package as this server,
    # so it resolves whenever this module did — no extra root needed.
except Exception as _path_exc:  # never block startup on path setup
    logger.warning("Router path bootstrap failed: %s", _path_exc)


# --- Mesh Module Integrations ---
from mesh.universe_health import router as universe_health_router
from mesh.universe_status import router as universe_status_router
from mesh.cross_agent_context import router as cross_agent_context_router
from mesh.adaptive_router import router as adaptive_router_router
from mesh.unified_errors import router as unified_errors_router
from mesh.self_improvement_loop import router as self_improvement_router
from mesh.automated_consolidation import router as automated_consolidation_router

# These mesh routers declare absolute paths (/api/v1/mesh/...).
app.include_router(universe_health_router)
app.include_router(universe_status_router)
app.include_router(cross_agent_context_router)
app.include_router(adaptive_router_router)
app.include_router(unified_errors_router)
app.include_router(self_improvement_router)
app.include_router(automated_consolidation_router)


# --- Additional Mesh Module Integrations ---
from mesh.performance_profiler import router as performance_profiler_router
from mesh.universe_soak_test import router as universe_soak_test_router

app.include_router(performance_profiler_router)
app.include_router(universe_soak_test_router)


# --- FRIDAY Core Module Integrations ---
from friday_core.autonomous_laptop_operator import router as laptop_operator_router
from friday_core.general_cognitive_coordinator import router as cognitive_coordinator_router

from friday.services.autonomous_problem_solver import router as problem_solver_router
from friday.services.multi_agent_coordinator import router as coordinator_router

app.include_router(laptop_operator_router)
app.include_router(cognitive_coordinator_router)
app.include_router(problem_solver_router)
app.include_router(coordinator_router)

# --- New FRIDAY Deep Module Integrations ---
from friday_core.task_decomposition_engine import router as task_decomp_router
from friday_core.decision_synthesis_engine import router as decision_synth_router
from friday_core.goal_planning_engine import router as goal_planning_router
from friday_core.context_window_manager import router as context_window_router
from friday_core.feedback_learning_engine import router as feedback_learning_router
from friday_core.agent_mesh_router import router as agent_mesh_router
from friday_core.universe_health_monitor import router as universe_health_mon_router

app.include_router(task_decomp_router, prefix="/api/v1")
app.include_router(decision_synth_router, prefix="/api/v1")
app.include_router(goal_planning_router, prefix="/api/v1")
app.include_router(context_window_router, prefix="/api/v1")
app.include_router(feedback_learning_router, prefix="/api/v1")
app.include_router(agent_mesh_router, prefix="/api/v1")
app.include_router(universe_health_mon_router, prefix="/api/v1")

# --- Cross-Cutting Infrastructure Integrations ---
from friday_core.universe_gateway import router as universe_gateway_router
from friday_core.universe_config import router as universe_config_router
from friday_core.universe_metrics import router as universe_metrics_router
from friday_core.universe_metrics import engine as universe_metrics_engine
from friday_core.error_envelope import router as error_envelope_router

app.include_router(universe_gateway_router, prefix="/api/v1")
app.include_router(universe_config_router, prefix="/api/v1")
app.include_router(universe_metrics_router, prefix="/api/v1")
app.include_router(error_envelope_router, prefix="/api/v1")

# --- Wave 35: Cross-Agent & Security Integrations ---
from friday_core.universe_dispatch_bus import router as dispatch_bus_router
from friday_core.universe_auth import router as universe_auth_router
from friday_core.cross_agent_integration import router as cross_agent_router
from friday_core.security_hardening import router as security_hardening_router

app.include_router(dispatch_bus_router, prefix="/api/v1")
app.include_router(universe_auth_router, prefix="/api/v1")
app.include_router(cross_agent_router, prefix="/api/v1")
app.include_router(security_hardening_router, prefix="/api/v1")

# --- Wave 39: Resilience & Cost Optimization ---
from friday_core.universe_resilience import router as universe_resilience_router
from friday_core.universe_cost_optimizer import router as universe_cost_router

app.include_router(universe_resilience_router, prefix="/api/v1")
app.include_router(universe_cost_router, prefix="/api/v1")

# --- Wave 41: Knowledge Graph ---
from friday_core.universe_knowledge_graph import router as universe_kg_router
app.include_router(universe_kg_router, prefix="/api/v1")

# --- Wave 42: Event Bus & State Manager ---
from friday_core.universe_event_bus import router as universe_event_bus_router
from friday_core.universe_state_manager import router as universe_state_router

app.include_router(universe_event_bus_router, prefix="/api/v1")
app.include_router(universe_state_router, prefix="/api/v1")

# --- Wave 44: Audit Trail & Rate Limiter ---
from friday_core.universe_audit_trail import router as universe_audit_router
from friday_core.universe_rate_limiter import router as universe_rate_router

app.include_router(universe_audit_router, prefix="/api/v1")
app.include_router(universe_rate_router, prefix="/api/v1")

# --- Wave 45: Task Router ---
from friday_core.universe_task_router import router as universe_task_router
app.include_router(universe_task_router, prefix="/api/v1")

# --- Dashboard static assets (mounted LAST: every API route above wins) ------
# Serves the export's immutable hashed assets (/_next/...), 404.html on direct
# request, and stray top-level files. The HTML shell itself is served by the
# "/" route above with no-store.
#
# BUG (found 2026-11-12, battery pass): with ``html=True`` the mounted
# StaticFiles answered EVERY unmatched path with the export's 404.html page,
# including /v1/tasks/<unknown-id> style API paths, so API clients received a
# Next.js HTML document instead of the standardized JSON error envelope the
# exception handlers already produce. ``html=False`` keeps the miss RAISING so
# the subclass below can pick the honest surface per caller: a browser still
# gets the SPA shell for client-side routing; everything else - curl, the
# voice line, the laptop bridge, monitoring - gets the JSON envelope.
class _APIAwareStaticFiles(StaticFiles):
    """Serve real files; on a miss, keep HTML for browsers, JSON for API clients."""

    async def get_response(self, path: str, scope: Any) -> Response:
        try:
            return await super().get_response(path, scope)
        except StarletteHTTPException as exc:
            if exc.status_code != 404:
                raise
            # Static-export directory route (TASK-IG2-WEB-07-FIX-01): the
            # export has one HTML file per route (out/start/index.html) but
            # this mount runs with html=False, so a directory path never
            # resolves and the miss fell through to the root shell below --
            # /start rendered the ULTRON stage instead of GlassStartPage.
            # Try the route's own index first (path resolution and the
            # directory-confinement check stay inside StaticFiles); only a
            # genuinely unknown path reaches the shell/JSON fallback, so
            # API clients still get the JSON envelope for unknown paths.
            if path and not path.startswith("/"):
                index_path = path.rstrip("/") + "/index.html"
                try:
                    return await super().get_response(index_path, scope)
                except StarletteHTTPException as index_exc:
                    if index_exc.status_code != 404:
                        raise
            accept = ""
            for key, value in scope.get("headers", []):
                if key == b"accept":
                    accept = value.decode("latin-1")
                    break
            if "text/html" in accept:
                # A human in a browser: hand back the SPA shell so client-side
                # routing can render a friendly page.
                return Response(
                    content=_index_html(),
                    media_type="text/html",
                    status_code=404,
                    headers={"Cache-Control": "no-store, max-age=0"},
                )
            # Anything that did not ask for HTML is an API client: raise so the
            # app's StarletteHTTPException handler returns the JSON envelope.
            raise


# Stage 8 part 3: approve or reject a repair proposal from an in-app notification.
# The owner key stays server-side; the notification carries a single-use token.
@app.get("/api/repair-proposals/{proposal_id}/actions/approve")
@app.post("/api/repair-proposals/{proposal_id}/actions/approve")
async def approve_repair_proposal_from_notification(
    proposal_id: str, token: str, request: Request
) -> dict[str, Any]:
    from friday.autonomous.repair_proposals import RepairProposalStore

    store = RepairProposalStore()
    try:
        record = store.approve_from_notification(proposal_id, token)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        detail = str(exc)
        status_code = 404 if "unknown proposal" in detail else 400
        raise HTTPException(status_code=status_code, detail=detail)
    return record.to_dict()


@app.get("/api/repair-proposals/{proposal_id}/actions/reject")
@app.post("/api/repair-proposals/{proposal_id}/actions/reject")
async def reject_repair_proposal_from_notification(
    proposal_id: str, token: str, request: Request, reason: str = "rejected via notification"
) -> dict[str, Any]:
    from friday.autonomous.repair_proposals import RepairProposalStore

    store = RepairProposalStore()
    try:
        record = store.reject_from_notification(proposal_id, token, reason)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        detail = str(exc)
        status_code = 404 if "unknown proposal" in detail else 400
        raise HTTPException(status_code=status_code, detail=detail)
    return record.to_dict()


@app.post("/api/repair-proposals/{proposal_id}/sentinel-review")
async def run_repair_proposal_sentinel_review(
    proposal_id: str, request: Request, _: None = Depends(_require_control_access)
) -> dict[str, Any]:
    from friday.autonomous.repair_proposals import RepairProposalStore
    from friday.observability.notifications import NotificationManager

    store = RepairProposalStore()
    notifications = NotificationManager()
    try:
        notifications.enable_persistence_safely()
    except Exception:
        pass
    try:
        record = store.record_sentinel_decision(
            proposal_id,
            decider=lambda: {
                "result": "needs_review",
                "audit_id": f"audit_{proposal_id}",
                "rule": "owner_review",
                "reason": "needs owner approval",
            },
            notifications=notifications,
            action_base_url="",
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return record.to_dict()


# Read-back surface for propose-only repair proposals (Stage 8).
@app.get("/api/repair-proposals")
@app.get("/v1/repair-proposals")
async def list_repair_proposals() -> list[dict[str, Any]]:
    from friday.autonomous.repair_proposals import RepairProposalStore

    return [record.to_dict() for record in RepairProposalStore().list_proposals()]


@app.get("/api/repair-proposals/{proposal_id}")
@app.get("/v1/repair-proposals/{proposal_id}")
async def get_repair_proposal(proposal_id: str) -> dict[str, Any]:
    from friday.autonomous.repair_proposals import RepairProposalStore

    record = RepairProposalStore().get(proposal_id)
    if record is None:
        raise HTTPException(status_code=404, detail="proposal not found")
    return record.to_dict()


# Propose-only repair approval surface (Stage 8). FRIDAY never deploys here.
@app.post("/api/repair-proposals/{proposal_id}/approve")
@app.post("/v1/repair-proposals/{proposal_id}/approve")
async def approve_repair_proposal(proposal_id: str, request: Request) -> dict[str, Any]:
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    from friday.autonomous.repair_proposals import RepairProposalStore

    store = RepairProposalStore()
    try:
        record = store.approve(
            proposal_id,
            str(body.get("approver") or "owner"),
            owner_key=request.headers.get("X-Owner-Key"),
        )
    except KeyError:
        raise HTTPException(status_code=404, detail="proposal not found")
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return record.to_dict()


@app.post("/api/repair-proposals/{proposal_id}/reject")
@app.post("/v1/repair-proposals/{proposal_id}/reject")
async def reject_repair_proposal(proposal_id: str, request: Request) -> dict[str, Any]:
    try:
        body = await request.json()
    except Exception:
        body = {}
    if not isinstance(body, dict):
        body = {}
    from friday.autonomous.repair_proposals import RepairProposalStore

    store = RepairProposalStore()
    try:
        record = store.reject(
            proposal_id,
            str(body.get("reason") or ""),
            owner_key=request.headers.get("X-Owner-Key"),
        )
    except KeyError:
        raise HTTPException(status_code=404, detail="proposal not found")
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return record.to_dict()


if _UI_EXPORT_DIR.is_dir():
    # basePath parity (fix 2026-11-13): the export was built with
    # ``basePath: '/friday'``, so index.html and the Next client router ask
    # for assets under /friday/_next/... — but the export tree has NO
    # physical friday/ directory. Without a prefix-stripping mount every
    # asset request 404'd and the dashboard stayed on its splash screen
    # forever (blank page in production). Mounting the SAME export under
    # /friday makes FastAPI strip the prefix: /friday/_next/x.js -> out/_next/x.js.
    app.mount(
        "/friday",
        StaticFiles(directory=str(_UI_EXPORT_DIR), html=True),
        name="ui-friday",
    )
    app.mount("/", _APIAwareStaticFiles(directory=str(_UI_EXPORT_DIR), html=False), name="ui")
