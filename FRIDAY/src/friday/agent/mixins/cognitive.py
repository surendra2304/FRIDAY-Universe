import logging
import os
import random
import re
import subprocess
import time
import warnings
from collections.abc import Callable
from typing import Any
from urllib.parse import quote_plus
import uuid
from datetime import datetime
from friday.agent.checkpoint import TaskCheckpoint, TaskCheckpointStore
from friday.agent.cognitive import CognitiveIntelligenceEngine, CognitivePhase


from friday.agent.prompts import build_system_message
from friday.agent.state import ReasoningStateMachine, TaskState
from friday.agents.base_agent import AgentTask, BaseAgent
from friday.routing.intent_classifier import CLARITY_CONFIDENCE as CLARITY_MIN
from friday.routing.intent_classifier import STEER_CONFIDENCE as STEER_MIN

from friday.agents.registry import AgentRegistry

from friday.core.auth import BaseAuthorizer, DefaultSecureAuthorizer
from friday.core.config import Settings, get_settings
from friday.core.logging import get_logger
from friday.core.types import (
    AgentResponse,
    AuthorizationDecision,
    AuthorizationRequest,
    MemorySearchResult,
    Message,
    Role,
    SafetyLevel,
    ToolCall,
    ToolResult,
    TrustLevel,
)
from friday.llm.base import BaseLLMProvider
from friday.llm.factory import create_llm_provider
from friday.memory.base import BaseMemory
from friday.memory.factory import create_memory
from friday.memory.policies import should_retrieve_memory
from friday.memory.task_context import ActiveTaskContext
from friday.observability.notifications import NotificationManager
from friday.routing.capability_router import CapabilityRouter
from friday.tools.builtin import (
    AIUniverseTool,
    CalculatorTool,
    CloseApplicationTool,
    ControlLightTool,
    ControlPlugTool,
    CreateGitBranchTool,
    CreateGitHubIssueTool,
    ExecuteCommandTool,
    FetchWebpageContentTool,
    FetchWebpageTool,
    FileListingTool,
    FileOperationsTool,
    FileReaderTool,
    FindOnScreenTool,
    GetActiveAppContextTool,
    GetAIUniverseStatusTool,
    GetSystemResourcesTool,
    GetTodaysEventsTool,
    GitCommitTool,
    GitPushTool,
    GitStatusTool,
    HealthCheckTool,
    KillProcessTool,
    LaunchApplicationTool,
    ListGitHubIssuesTool,
    ManageVolumeTool,
    ManageWindowsTool,
    MemorySearchTool,
    OpenApplicationTool,
    ProposeComputerActionTool,
    ReadActiveWindowTextTool,
    ReadOwnCodebaseTool,
    ReadScreenTextTool,
    ReplaceFileContentTool,
    RunTestsTool,
    ScreenPredictionTool,
    ScreenSnapshotTool,
    SendEmailTool,
    SynthesizeInformationTool,
    SystemControlTool,
    SystemInfoTool,
    SystemPowerControlTool,
    TimeDateTool,
    ToggleBluetoothTool,
    ToggleDarkModeTool,
    ToggleWifiTool,
    TypeTextTool,
    WebSearchTool,
    WriteCodeFileTool,
)
from friday.tools.registry import ToolRegistry
from friday.vision.actions import ActionType
from friday.vision.computer_control import ComputerActionExecutor
from friday.vision.detector import DeterministicActionDetector
from friday.vision.intent_detector import ActionIntent, IntentDetector
from friday.vision.windows_input_driver import (
    WindowsNativeInputDriver,
    check_desktop_interactivity,
)


logger = logging.getLogger(__name__)

def strip_thought_tags(text: str) -> str:
    """Strip <thought>...</thought> scratchpad tags for clean user presentation."""
    if not text:
        return ""
    cleaned = re.sub(r"<thought>.*?</thought>", "", text, flags=re.DOTALL).strip()
    if cleaned:
        return cleaned
    match = re.search(r"<thought>(.*?)</thought>", text, flags=re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()

class CognitiveMixin:
    task_context: dict | None = None
    def process_message(
            self,
            user_input: str,
            channel: str = "chat",
        ) -> AgentResponse:
            """Process a user message through reasoning, safety validation, and sequential/parallel tool execution.

            ``channel`` (TASK-REL-044) names the surface the turn arrived
            on — "chat" for the HTTP surfaces, "voice" for the LiveKit /
            Gemini Live session — and rides the per-turn route context
            the LLM escalation layer reads. Voice turns never
            complexity-escalate; everything else about the pipeline is
            channel-blind.
            """
            start_time = time.perf_counter()
            clean_input = self.normalize_wake_phrase(user_input)

            # Initialize fresh state machine for this turn/request
            self.state_machine = ReasoningStateMachine()
            # TASK-REL-039: fresh replay guards for this turn. The property
            # setters bind the new sets to this turn's execution context —
            # the previous code CLEARED the singleton's shared sets here,
            # which wiped the replay guards of any turn still in flight
            # (its already-executed tools could then execute a second time).
            self._processed_tool_ids = set()
            self._processed_tool_signatures = set()

            if not clean_input:
                self.state_machine.transition_to(TaskState.UNDERSTANDING, reason="Received empty turn")
                self.state_machine.transition_to(TaskState.PLANNING, reason="Synthesizing greeting prompt")
                self.state_machine.transition_to(TaskState.VERIFYING, reason="Validating greeting response")
                self.state_machine.transition_to(TaskState.COMPLETED, reason="Greeting ready")
                return AgentResponse(
                    content=(
                        f"I'm listening. How can I assist you today, {self.settings.user_name}?"
                        if getattr(self.settings, "persona", "friday") != "friday"
                        else f"{self.settings.user_name}. I'm listening and at your command. What would you like done?"
                    ),
                    is_done=True,
                    metadata={
                        "task_state": self.state_machine.current_state.value,
                        "state_history": [r.to_dict() for r in self.state_machine.history],
                        # Contract fix (ZAI Agent 2, 2026-11-12): every response
                        # path carries `success` — the greeting fast-path was the
                        # only one without it, so callers keying on it crashed.
                        "success": True,
                        "duration_seconds": time.perf_counter() - start_time,
                    }
                )

            logger.info(f"Processing user turn: '{clean_input[:60]}...'")

            # Greeting fast-path: simple greetings bypass the cognitive loop
            # (which would otherwise ask for clarification), capability routing,
            # and the tool-calling state machine entirely.
            greeting_response = self._greeting_fast_path(clean_input)
            if greeting_response is not None:
                if hasattr(self, "notifications") and self.notifications:
                    # TASK-VOI-002: the morning brief is composed (once per
                    # morning, from real data) and pushed here so the owner
                    # hears/ssees it on his first greeting of the day.
                    try:
                        from friday.proactive.morning_brief import maybe_deliver_morning_brief

                        maybe_deliver_morning_brief(self.notifications)
                    except Exception as brief_exc:
                        logger.debug(f"morning brief delivery skipped: {brief_exc}")
                    proactive = self.notifications.pop_notifications_summary()
                    if proactive:
                        from friday.persona.friday import proactive_style
                        persona = getattr(self.settings, "persona", "friday") or "friday"
                        proactive = proactive_style(persona, proactive, self.settings.user_name)
                        greeting_response.content = f"{proactive}\n\n{greeting_response.content}"
                return greeting_response

            conversational_response = self._conversational_fast_path(clean_input)
            if conversational_response is not None:
                return conversational_response

            # Resolve compound peer reads and local history before single-agent
            # fast paths or model/web routing can consume the request.
            from friday.agent.read_only_snapshots import maybe_answer_read_only_turn

            read_only_response = maybe_answer_read_only_turn(self, clean_input, start_time)
            if read_only_response is not None:
                return read_only_response

            # Checklist C12 (batch 3): multi-agent pipelines — chained
            # dispatch ("research X, then draft the script about it") runs
            # BEFORE every single-intent fast path so a chained instruction
            # is never eaten by its first stage's dispatcher.
            pipeline_response = self._pipeline_fast_path(clean_input, start_time)
            if pipeline_response is not None:
                return pipeline_response

            # TASK-ORCH-008 (C13): task-status questions read the real ledger —
            # BEFORE delegation so "what happened to that IntelX task?" is a
            # lookup, not a fresh dispatch to IntelX.
            task_status_response = self._task_status_fast_path(clean_input, start_time)
            if task_status_response is not None:
                return task_status_response

            # TASK-ORCH-007: explicit delegation phrasings dispatch straight to
            # the named agent — BEFORE the fleet-status path so "send this task
            # to Sentinel: check the fleet" is a dispatch, not a status probe.
            delegation_response = self._delegation_fast_path(clean_input, start_time)
            if delegation_response is not None:
                return delegation_response

            # Checklist F19/C8: security questions get Sentinel's real
            # posture/findings — BEFORE the fleet-status path so "check the
            # fleet's security posture" is a security lookup, not a fleet
            # health probe.
            security_response = self._security_fast_path(clean_input, start_time)
            if security_response is not None:
                return security_response

            # Checklist F10/C10: forecast requests reach Futuris's real
            # pipeline — BEFORE the fleet-status path so "predict the fleet
            # load" is a forecast, not a fleet-health ping; never the LLM's
            # invented numbers.
            forecast_response = self._forecast_fast_path(clean_input, start_time)
            if forecast_response is not None:
                return forecast_response

            # Checklist C7/C9/C11 (batch 3): first-class chat delegations —
            # video scripts (VyralX), web-ops monitoring (Cortex, read-only),
            # Memora cloud-memory ops. Real agent engines, never the LLM's
            # imagination; BEFORE fleet-status so "cortex status" is a
            # web-ops monitor, not a generic fleet ping.
            batch3_response = self._batch3_delegation_fast_path(clean_input, start_time)
            if batch3_response is not None:
                return batch3_response

            # TASK-DIAG-001 (2026-11-12): self-diagnostics run the REAL
            # FridayDoctor probe — BEFORE the fleet-status path so "run
            # diagnostics" reports FRIDAY's own subsystems, not the fleet's.
            diagnostics_response = self._diagnostics_fast_path(clean_input, start_time)
            if diagnostics_response is not None:
                return diagnostics_response

            # TASK-API-002: fleet-health questions get a real probe, not an
            # LLM guess — "how's the fleet?" answers with live agent status.
            fleet_response = self._fleet_status_fast_path(clean_input, start_time)
            if fleet_response is not None:
                return fleet_response

            # TASK-INT-002: explicit research requests dispatch straight to
            # IntelX — "research X and give me the highlights" gets its
            # evidence-based brief, no misroute possible.
            research_response = self._research_dispatch_fast_path(clean_input, start_time)
            if research_response is not None:
                return research_response

            # TASK-STR-002: portfolio/position questions get Stratex's real
            # snapshot — "how's my portfolio?" answers with live demo data.
            portfolio_response = self._portfolio_fast_path(clean_input, start_time)
            if portfolio_response is not None:
                return portfolio_response

            direct_desktop_response = self._direct_desktop_action_fast_path(clean_input, start_time)
            if direct_desktop_response is not None:
                return direct_desktop_response

            deterministic_response = self._deterministic_action_fast_path(clean_input, start_time)
            if deterministic_response is not None:
                return deterministic_response

            # TASK-REL-040: clock/date questions are answered by the real
            # clock (get_time_date), never by the model — the router calls
            # them LOCAL_COMPUTATION but that route had no deterministic
            # executor, so the LLM loop returned "not able to look up"
            # non-answers that were then recalled as context. Placed after
            # every dispatch/status path above: a pure clock ask is none
            # of theirs, and this gate claims nothing else.
            time_response = self._time_fast_path(clean_input, start_time)
            if time_response is not None:
                return time_response

            # Multi-turn context resolution: Handle affirmative or negative responses to previous turn
            low_input = clean_input.lower().strip().rstrip(".!? ")
            affirmative_words = {
                "yes", "y", "yeah", "yep", "yup", "sure", "ok", "okay", "proceed",
                "send", "send it", "confirm", "confirmed", "do it", "go ahead",
                "approve", "approved", "please do", "sounds good", "let's do it",
                "execute", "run it"
            }
            negation_words = {
                "no", "n", "nope", "cancel", "stop", "abort", "don't", "dont",
                "do not", "never mind", "nevermind", "discard"
            }

            recent_messages = self.memory.get_messages()
            last_assistant_msg = next((m for m in reversed(recent_messages) if m.role == Role.ASSISTANT), None)

            effective_goal = clean_input
            is_confirmation_turn = False

            if last_assistant_msg and last_assistant_msg.content:
                last_text = last_assistant_msg.content
                has_pending_prompt = (
                    bool(re.search(
                        r"\b(?:would you like me to|should i|shall i|do you want me to|may i)\b.{0,160}\?"
                        r"|\b(?:reply|say)\s+(?:yes|confirm)\b",
                        last_text,
                        flags=re.IGNORECASE | re.DOTALL,
                    ))
                )

                if low_input in negation_words and has_pending_prompt:
                    # Graceful instant cancellation
                    cancel_reply = "Understood. I have cancelled the pending action."
                    self.state_machine.transition_to(TaskState.UNDERSTANDING, reason="Action cancellation received")
                    self.state_machine.transition_to(TaskState.PLANNING, reason="Synthesizing cancellation confirmation")
                    self.state_machine.transition_to(TaskState.VERIFYING, reason="Validating cancellation response")
                    self.state_machine.transition_to(TaskState.COMPLETED, reason="Cancellation complete")

                    self.memory.add_message(Message(role=Role.USER, content=clean_input))
                    self.memory.add_message(Message(role=Role.ASSISTANT, content=cancel_reply))
                    try:
                        from friday.memory.memora_client import memora_client
                        memora_client.record_interaction_async(
                            user_input=clean_input,
                            agent_output=cancel_reply,
                            agent_name="friday",
                            event_type="dialogue",
                            tags=["cancellation"],
                        )
                    except Exception as e:
                        logger.debug(f"Memora cancellation record skipped: {e}")

                    return AgentResponse(
                        content=cancel_reply,
                        is_done=True,
                        metadata={
                            "duration_seconds": time.perf_counter() - start_time,
                            "task_state": self.state_machine.current_state.value,
                            "action_cancelled": True,
                        },
                    )

                if low_input in affirmative_words and has_pending_prompt:
                    is_confirmation_turn = True
                    # Check if previous message was an email draft
                    m_to = re.search(r"(?:To|to):\s*([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)", last_text)
                    m_subj = re.search(r"(?:Subject|subject):\s*([^\n]+)", last_text)
                    if m_to and m_subj:
                        to_addr = m_to.group(1).strip()
                        subject_str = m_subj.group(1).strip()
                        effective_goal = (
                            f"The user confirmed '{clean_input}' to send the drafted email to '{to_addr}' "
                            f"with subject '{subject_str}'. Execute the send_email tool now to deliver this email."
                        )
                    else:
                        effective_goal = (
                            f"The user replied '{clean_input}' confirming the action from your previous message: "
                            f"'{last_text[:120]}'. Execute the confirmed action now using the appropriate tools."
                        )

            # 1. State: UNDERSTANDING (evaluating cognitive confidence, information sufficiency & capability routing)
            self.state_machine.transition_to(TaskState.UNDERSTANDING, reason="Interpreting user turn and retrieving memories")

            # TASK-INTENT-001: optional LLM intent mid-tier. Fires ONLY when
            # the deterministic keyword tables give a weak signal (no table
            # matched, or >=2 matched — score-arithmetic ambiguity), so a
            # single clear table hit never pays for a model call. Fail-open:
            # any timeout/error/low-confidence yields None and everything
            # below proceeds byte-identical to the pre-tier behaviour.
            intent_result = None
            # TASK-FRD-003: per-stage timings for the chat latency breakdown
            # (forwarded in the final response metadata below).
            intent_classify_seconds = 0.0
            try:
                from friday.routing.intent_classifier import get_intent_classifier

                classifier = get_intent_classifier()
                if (
                    classifier is not None
                    and classifier.signal_is_weak(clean_input, self.capability_router)
                ):
                    _intent_t0 = time.perf_counter()
                    intent_result = classifier.classify(
                        clean_input, recent_messages=recent_messages
                    )
                    intent_classify_seconds = round(time.perf_counter() - _intent_t0, 3)
            except Exception as e:  # never let the mid-tier break a turn
                logger.debug(f"Intent mid-tier skipped: {type(e).__name__}: {e}")
                intent_result = None

            # Evaluate cognitive loop & confidence (CLARIFY prompt bypassed if this is a confirmed action turn)
            cognitive_decision = self.cognitive_engine.evaluate_request(clean_input)

            # TASK-INTENT-001 (continued): fold a strong classifier verdict
            # into understanding confidence. Upgrade-only — the classifier can
            # add certainty (rescuing the deterministic 0.3 ambiguous-pattern
            # score with real understanding) but never downgrade it.
            if intent_result is not None and not is_confirmation_turn:
                try:
                    det_confidence = cognitive_decision.confidence.understanding_confidence
                    if (
                        intent_result.confidence >= CLARITY_MIN
                        and intent_result.confidence > det_confidence
                    ):
                        cognitive_decision.confidence.understanding_confidence = intent_result.confidence
                        cognitive_decision.confidence.reasons.append(
                            f"LLM intent tier classified this as '{intent_result.intent}' "
                            f"(confidence {intent_result.confidence:.2f})"
                        )
                except Exception:
                    pass
            if not is_confirmation_turn:
                if cognitive_decision.current_phase == CognitivePhase.CLARIFY and cognitive_decision.clarification_prompt:
                    logger.info(
                        f"Cognitive loop triggered CLARIFY (confidence: {cognitive_decision.confidence.understanding_confidence:.2f})"
                    )
                    self.state_machine.transition_to(TaskState.PLANNING, reason="Synthesizing clarification prompt")
                    self.state_machine.transition_to(TaskState.VERIFYING, reason="Validating clarification response")
                    self.state_machine.transition_to(TaskState.COMPLETED, reason="Clarification ready")

                    user_msg = Message(role=Role.USER, content=clean_input)
                    self.memory.add_message(user_msg)
                    clarify_msg = Message(role=Role.ASSISTANT, content=cognitive_decision.clarification_prompt)
                    self.memory.add_message(clarify_msg)

                    return AgentResponse(
                        content=cognitive_decision.clarification_prompt,
                        is_done=True,
                        metadata={
                            "duration_seconds": time.perf_counter() - start_time,
                            "task_state": self.state_machine.current_state.value,
                            "state_history": [r.to_dict() for r in self.state_machine.history],
                            "cognitive_phase": cognitive_decision.current_phase.value,
                            "confidence": cognitive_decision.confidence.to_dict(),
                            "lacks_information": cognitive_decision.lacks_information,
                        },
                    )

            # Evaluate capability routing
            routing_decision = self.capability_router.route_request(
                user_input=effective_goal,
                context={"has_working_context": bool(self.task_context) or is_confirmation_turn},
            )
            logger.info(f"Capability routed to: {routing_decision.selected_capability.value}")

            # State: PLANNING & EXECUTING (Delegating to authoritative ExecutionGateway / FridayOrchestrator)
            self.state_machine.transition_to(TaskState.PLANNING, reason="Planning the requested action")

            # Every cognitive execution turn gets an isolated working context.
            # Observations are added only from actual tool receipts below.
            if not is_confirmation_turn or self.task_context is None:
                self.task_context = ActiveTaskContext(goal=effective_goal)
            self.task_context.set_state(TaskState.PLANNING)
            
            recalled = []
            _recall_t0 = time.perf_counter()
            if hasattr(self, "_retrieve_relevant_memories"):
                recalled = self._retrieve_relevant_memories(effective_goal)
            elif should_retrieve_memory(effective_goal):
                recalled = self.memory.search(effective_goal, limit=5)
            local_recall_seconds = round(time.perf_counter() - _recall_t0, 3)
            
            context = {
                "has_working_context": bool(self.task_context) or is_confirmation_turn,
                # Tool authorization must be grounded in what the user asked on
                # this turn, never an older media request recalled from memory.
                "current_user_request": clean_input,
                "recalled_memories": [
                    r.to_dict() if hasattr(r, "to_dict") else (r.model_dump() if hasattr(r, "model_dump") else dict(r))
                    for r in recalled
                ] if recalled else [],
                "routed_capability": routing_decision.selected_capability.value,
            }

            # TASK-INTENT-001: when the mid-tier is highly confident about the
            # intent, steer the generic tool loop toward the expected tools —
            # this is the actual misroute fix (required_tools on the
            # deterministic router is telemetry-only; the loop never saw it).
            # The hint rides on the execution goal only: effective_goal stays
            # clean for memory recall, and Memora records clean_input, so the
            # steering text never pollutes long-term memory.
            exec_goal = effective_goal
            if intent_result is not None and intent_result.required_tools and intent_result.confidence >= STEER_MIN:
                exec_goal = (
                    f"{effective_goal}\n\n"
                    f"[intent routing hint: this request looks like '{intent_result.intent}' — "
                    f"prefer the tool(s) {', '.join(intent_result.required_tools)} when executing]"
                )
            if intent_result is not None:
                context["intent_classification"] = intent_result.to_dict()

            # TASK-REL-044: bind the per-turn route context the LLM
            # escalation layer reads (owner routing policy: chat on
            # FRIDAY's own keys, complex tasks escalate to Inference).
            # Classified HERE, where the turn's real signals converge —
            # the capability-router verdict, the intent tier's verdict
            # and its required tools, and the goal text itself. Advisory
            # only: a binding failure must never break the turn.
            try:
                from friday.llm.escalation import (
                    TurnRouteContext,
                    bind_turn_route_context,
                    classify_turn_complexity,
                )

                bind_turn_route_context(
                    TurnRouteContext(
                        channel=channel,
                        goal=clean_input,
                        task_kinds=classify_turn_complexity(
                            clean_input,
                            routed_capability=routing_decision.selected_capability.value,
                            intent=getattr(intent_result, "intent", None),
                            required_tools=list(
                                getattr(intent_result, "required_tools", []) or []
                            ),
                        ),
                        routed_capability=routing_decision.selected_capability.value,
                        intent=getattr(intent_result, "intent", None),
                    )
                )
            except Exception as _route_exc:  # never break a turn on routing telemetry
                logger.debug(f"route context binding skipped: {_route_exc}")

            exec_res = self.execute_complex_task(goal=exec_goal, context=context)
            
            if exec_res.tool_calls or exec_res.tool_results:
                self.state_machine.transition_to(TaskState.EXECUTING, reason="Executing authorized tools")
            self.state_machine.transition_to(TaskState.VERIFYING, reason="Verifying action or response")
            
            if exec_res.metadata.get("is_successful", True):
                self.state_machine.transition_to(TaskState.COMPLETED, reason="Orchestrator execution successful")
            else:
                self.state_machine.fail(reason=exec_res.content or "LLM generation failed")
                
            final_content = exec_res.content

            # Notification-pollution fix (2026-11-13, ZAI Agent 2, measured
            # live): pending monitor alerts used to be PREPENDED to the
            # answer text — the owner asked for 17*23 and got 17 CPU-heat
            # lines before the math — and then that glued blob was recorded
            # into Memora, so even long-term "memory" filled with alert
            # spam (the 'not remembering me' experience). The answer text is
            # now kept clean; the pending notice travels in metadata for
            # surfaces that want a lead-in banner, and Memora records only
            # the assistant's real answer.
            proactive_notice: str | None = None
            if hasattr(self, "notifications") and self.notifications:
                proactive_notice = self.notifications.pop_notifications_summary()
            memory_record_content = (final_content or "").strip()

            # Persist turns and intermediate tool traces in conversation memory
            user_msg = Message(role=Role.USER, content=clean_input)
            self.memory.add_message(user_msg)

            # Record turn and extract long-term facts/preferences into Memora.
            # Only the CLEAN assistant answer is recorded — never the glued
            # proactive-notice blob (pollution fix 2026-11-13).
            try:
                from friday.memory.memora_client import memora_client
                memora_client.record_interaction_async(
                    user_input=clean_input,
                    agent_output=memory_record_content,
                    agent_name="friday",
                    event_type="dialogue"
                )
            except Exception as e:
                logger.debug(f"Memora auto-record skipped: {e}")

            all_tool_calls = exec_res.tool_calls
            if exec_res.tool_results:
                if not all_tool_calls:
                    all_tool_calls = []
                    for idx, tr in enumerate(exec_res.tool_results):
                        all_tool_calls.append(ToolCall(id=tr.tool_call_id or f"call_{idx}", name=tr.name, arguments={}))
                for tc, tr in zip(all_tool_calls, exec_res.tool_results):
                    if getattr(self, "tool_callback", None):
                        try:
                            self.tool_callback(tc, tr)
                        except Exception:
                            pass
                assistant_tc_msg = Message(role=Role.ASSISTANT, content="", tool_calls=all_tool_calls)
                self.memory.add_message(assistant_tc_msg)
                for tr in exec_res.tool_results:
                    if self.task_context is not None:
                        self.task_context.add_observation(
                            step_id=tr.tool_call_id or f"tool_{tr.name}",
                            content=tr.content,
                            source_tool=tr.name,
                        )
                    self.memory.add_message(Message(role=Role.TOOL, content=tr.content, name=tr.name, tool_call_id=tr.tool_call_id or "call_0"))

            final_msg = Message(role=Role.ASSISTANT, content=final_content)
            self.memory.add_message(final_msg)

            duration = time.perf_counter() - start_time
            authorization_denied = any(
                str((result.metadata or {}).get("authorization", "")).upper()
                in {"DENIED", "EXPIRED", "CANCELLED"}
                for result in (exec_res.tool_results or [])
            )
            task_succeeded = (
                self.state_machine.current_state == TaskState.COMPLETED
                and not authorization_denied
            )
            logger.info(f"Turn processed successfully in {duration:.2f}s [Final State: {self.state_machine.current_state.value}]")

            return AgentResponse(
                content=final_content,
                tool_calls=all_tool_calls,
                tool_results=exec_res.tool_results,
                is_done=True,
                metadata={
                    "iterations": exec_res.metadata.get("iterations", exec_res.metadata.get("total_tasks", 1) or 1),
                    "request_count": exec_res.metadata.get("iterations", exec_res.metadata.get("total_tasks", 1) or 1),
                    "duration_seconds": duration,
                    # TASK-FRD-003: stage timings (seconds) for this turn —
                    # intent mid-tier, local recall, and the Memora context
                    # legs inside execute_complex_task (parallel since
                    # FRD-003; "latency" carries wall + per-leg seconds).
                    "intent_classify_seconds": intent_classify_seconds,
                    "local_recall_seconds": local_recall_seconds,
                    "latency": exec_res.metadata.get("latency"),
                    "success": task_succeeded,
                    "authorization_denied": authorization_denied,
                    "provider": self.llm.provider_name,
                    "model": self.llm.model,
                    "cost_mode": getattr(self.settings, "cost_mode", "free_first"),
                    "task_state": self.state_machine.current_state.value,
                    "state_history": [r.to_dict() for r in self.state_machine.history],
                    "failure_reason": self.state_machine.failure_reason,
                    "cognitive_phase": cognitive_decision.current_phase.value,
                    "confidence": cognitive_decision.confidence.to_dict(),
                    "routed_capability": routing_decision.selected_capability.value,
                    "goal_orchestration": exec_res.metadata.get("goal_orchestration", False),
                    "graph_id": exec_res.metadata.get("graph_id"),
                    "total_tasks": exec_res.metadata.get("total_tasks"),
                    "completed_tasks": exec_res.metadata.get("completed_tasks"),
                    "recalled_memories": context["recalled_memories"],
                    # TASK-P22-538 trace surfacing (S3 re-proof 2026-12-04):
                    # the drafting recall gate records memora_drafting_recall
                    # in exec_res.metadata, but this whitelist rebuild
                    # dropped it, so the chat surface carried the grounded
                    # fact with no AC-02 trace. Forward it when the gate
                    # performed (absent on non-drafting turns, unchanged).
                    **(
                        {
                            "memora_drafting_recall": exec_res.metadata[
                                "memora_drafting_recall"
                            ]
                        }
                        if "memora_drafting_recall" in exec_res.metadata
                        else {}
                    ),
                    # Pending monitor alerts travel OUT of the reply text so
                    # UIs can render them as a dismissible banner (pollution
                    # fix 2026-11-13). None = nothing pending.
                    "proactive_notice": proactive_notice,
                },
            )
