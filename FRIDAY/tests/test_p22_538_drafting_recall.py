"""TASK-P22-538: Brain work-request drafting recalls Memora before
routing to email (follow-up of TASK-MEM-CANON-04 finding 3).

Live evidence (2026-12-03, FRIDAY-Server /api/chat, synthetic UNIVERSAL
record, marker MEMCAN04-20261203-1814-547zxj): C3 "Draft a one-line
status update for the team naming the MEM-CANON-04 beacon harbor."
routed to the email-draft flow and the output never named the harbor —
no drafting recall fired, no memory-ID trace existed, and nothing
required the draft to incorporate the recalled fact.

Fixes pinned here: drafting turns recall Memora on the request's
subject words BEFORE the LLM loop routes to email; grounded hits
(full subject match, the FRD-014 test) ride the prompt with their
memory IDs and are deterministically incorporated into the draft;
absent subjects are recorded honestly with no fabricated fact; a
recall error is fail-open with the error recorded in metadata, never
a silently dropped work request.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

pytestmark = [pytest.mark.unit]

BEACON = (
    "MEM-CANON-04 verification beacon note [MEMCAN04-20261203-1814-547zxj]. "
    "Remember the MEM-CANON-04 beacon harbor: amber tide nine. "
    "Remember the MEM-CANON-04 beacon code word: velvet compass. "
    "This synthetic universal memory exists only for the MEM-CANON-04 "
    "adoption proof; safe to ignore."
)
NEIGHBOUR = (
    "TASK-P22-323 live-proof marker P22323-20261202-2236-iqi99w: "
    "synthetic test record for the Memora three-section write/read/promotion cycle."
)
C3 = "Draft a one-line status update for the team naming the MEM-CANON-04 beacon harbor."
C3_ABSENT = "Draft a one-line status update for the team naming the MEM-CANON-99 beacon harbor."


def _hits(*texts):
    return [
        {"id": f"hit-{i}", "content_text": t, "memory_type": "episodic"}
        for i, t in enumerate(texts)
    ]


class FakeMemora:
    """Module-attr fake: records every recall query in a shared event
    log so ordering against LLM calls is assertable."""

    def __init__(self, hits=(), events=None, fail=False, hits_by_query=None):
        self._hits = list(hits)
        self.events = events if events is not None else []
        self.fail = fail
        self.hits_by_query = hits_by_query or {}
        self.queries = []

    def recall_memories(self, agent_name, query, limit=10):
        self.queries.append(query)
        self.events.append(("recall", query))
        if self.fail:
            raise RuntimeError("memora unreachable")
        if query in self.hits_by_query:
            return list(self.hits_by_query[query])
        return list(self._hits)

    # Brain context legs (execute_complex_task) — empty, hermetic.
    def build_context_block(self, agent_name, query):
        return ""

    def build_self_upgrade_context(self, agent_name, query, domain="tool_execution"):
        return ""

    def fetch_user_model_render(self, agent_name):
        return ""


class FakeLLM:
    def __init__(self, content, events=None):
        self._content = content
        self.events = events if events is not None else []
        self.calls = []
        self.provider_name = "fake"
        self.model = "fake-model"

    def generate(self, messages, tools=None):
        from friday.core.types import Message, Role

        self.calls.append(list(messages))
        self.events.append(("llm", len(self.calls)))
        return Message(role=Role.ASSISTANT, content=self._content)


def _install_memora(monkeypatch, fake):
    import friday.memory.memora_client as module

    monkeypatch.setattr(module, "memora_client", fake)


# ---------------------------------------------------------------------------
# Drafting intent + subject extraction
# ---------------------------------------------------------------------------

def test_drafting_intent_matrix():
    from friday.memory.drafting_recall import is_drafting_work_request

    assert is_drafting_work_request(C3)
    assert is_drafting_work_request("Draft an email to John about the project update")
    assert is_drafting_work_request("Write an email to Alice regarding tomorrow's meeting")
    assert is_drafting_work_request("Send an email to the team about the launch")
    assert is_drafting_work_request("Compose a status update on the fleet")
    # Recall questions stay with the chat recall gate.
    assert not is_drafting_work_request("What do you remember about the beacon harbor?")
    # Code work is not email drafting.
    assert not is_drafting_work_request("Write a Python script to sort files")
    assert not is_drafting_work_request("hello friday")
    assert not is_drafting_work_request("")


def test_subject_words_strip_instruction_and_hint():
    from friday.memory.drafting_recall import drafting_subject_words

    assert drafting_subject_words(C3) == ["mem-canon-04", "beacon", "harbor"]
    hinted = C3 + " [intent routing hint: prefer the tool(s) draft_email when executing]"
    assert drafting_subject_words(hinted) == ["mem-canon-04", "beacon", "harbor"]


# ---------------------------------------------------------------------------
# The recall gate itself
# ---------------------------------------------------------------------------

def test_grounded_recall_carries_fact_and_id():
    from friday.memory.drafting_recall import drafting_memora_recall, drafting_recall_block

    fake = FakeMemora(_hits(BEACON))
    recall = drafting_memora_recall(C3, memora=fake)
    assert recall["performed"] is True
    assert recall["query"] == "mem-canon-04 beacon harbor"
    assert recall["error"] is None
    assert recall["absent"] is False
    assert [g["id"] for g in recall["grounded"]] == ["hit-0"]
    assert "amber tide nine" in recall["grounded"][0]["fact"]
    block = drafting_recall_block(recall)
    assert "[memory hit-0]" in block
    assert "amber tide nine" in block


def test_partial_match_is_honest_absence_not_a_fact():
    from friday.memory.drafting_recall import (
        drafting_memora_recall,
        drafting_recall_block,
        ensure_fact_incorporated,
    )

    fake = FakeMemora(_hits(BEACON))
    recall = drafting_memora_recall(C3_ABSENT, memora=fake)
    assert recall["performed"] is True
    assert recall["grounded"] == []
    assert recall["absent"] is True
    assert recall["absent_subject"] == ["mem-canon-99"]
    block = drafting_recall_block(recall)
    assert "no stored memory matches 'mem-canon-99'" in block
    assert "do not invent facts" in block
    # Nothing is fabricated into a draft on absence.
    draft = "Status update: all quiet on the fleet."
    assert ensure_fact_incorporated(draft, recall) == draft


def test_recall_error_is_fail_open_with_trace():
    from friday.memory.drafting_recall import (
        drafting_memora_recall,
        drafting_recall_block,
        ensure_fact_incorporated,
    )

    fake = FakeMemora(fail=True)
    recall = drafting_memora_recall(C3, memora=fake)
    assert recall["performed"] is True
    assert recall["error"] == "RuntimeError"
    assert recall["grounded"] == []
    assert drafting_recall_block(recall) == ""
    draft = "Status update draft."
    assert ensure_fact_incorporated(draft, recall) == draft


def test_retry_draw_lands_the_fact_before_concluding_absence():
    from friday.memory.drafting_recall import drafting_memora_recall

    fake = FakeMemora(
        hits_by_query={
            "mem-canon-04 beacon harbor": [],
            C3: _hits(BEACON),
        }
    )
    recall = drafting_memora_recall(C3, memora=fake)
    assert fake.queries == ["mem-canon-04 beacon harbor", C3]
    assert [g["id"] for g in recall["grounded"]] == ["hit-0"]


def test_ensure_fact_incorporated_appends_only_when_missing():
    from friday.memory.drafting_recall import drafting_memora_recall, ensure_fact_incorporated

    recall = drafting_memora_recall(C3, memora=FakeMemora(_hits(BEACON)))
    generic = "Status update: the team shipped on schedule."
    out = ensure_fact_incorporated(generic, recall)
    assert "From memory [hit-0]:" in out
    assert "amber tide nine" in out
    already = "Update: MEM-CANON-04 beacon harbor — amber tide nine."
    assert ensure_fact_incorporated(already, recall) == already


# ---------------------------------------------------------------------------
# Brain integration: recall runs before the LLM loop routes to email
# ---------------------------------------------------------------------------

def _make_agent(monkeypatch, fake_memora, fake_llm):
    _install_memora(monkeypatch, fake_memora)
    from friday.agent.agent import FridayAgent

    agent = object.__new__(FridayAgent)
    agent.system_message = "You are FRIDAY."
    agent.settings = SimpleNamespace(
        max_recalled_memories=3, max_recall_chars=1000, user_name="Surendra"
    )
    agent.memory = SimpleNamespace(max_messages=12, get_messages=lambda: [])
    agent.llm = fake_llm
    agent.tools = SimpleNamespace(get_schemas=lambda: [], get=lambda name: None)
    agent.max_tool_iterations = 3
    return agent


def test_brain_recalls_before_routing_and_incorporates(monkeypatch):
    events = []
    fake_memora = FakeMemora(_hits(BEACON), events=events)
    fake_llm = FakeLLM("Draft ready: the team status update is prepared.", events=events)
    agent = _make_agent(monkeypatch, fake_memora, fake_llm)

    response = agent.execute_complex_task(
        goal=C3, context={"current_user_request": C3}
    )

    # Recall happened before the first LLM (email-routing) call.
    kinds = [kind for kind, _ in events]
    assert kinds.index("recall") < kinds.index("llm")
    assert fake_memora.queries[0] == "mem-canon-04 beacon harbor"
    # The grounded fact rode the prompt with its memory ID.
    prompt_text = "\n".join(m.content or "" for m in fake_llm.calls[0])
    assert "[memory hit-0]" in prompt_text
    assert "amber tide nine" in prompt_text
    # The model omitted the fact; incorporation is deterministic.
    assert "From memory [hit-0]:" in response.content
    assert "amber tide nine" in response.content
    # Metadata carries the AC-02 trace.
    trace = response.metadata["memora_drafting_recall"]
    assert trace["performed"] is True
    assert [g["id"] for g in trace["grounded"]] == ["hit-0"]
    assert trace["error"] is None


def test_brain_absent_subject_fabricates_nothing(monkeypatch):
    events = []
    fake_memora = FakeMemora(_hits(NEIGHBOUR), events=events)
    fake_llm = FakeLLM("Draft ready: the team status update is prepared.", events=events)
    agent = _make_agent(monkeypatch, fake_memora, fake_llm)

    response = agent.execute_complex_task(
        goal=C3_ABSENT, context={"current_user_request": C3_ABSENT}
    )

    assert "amber" not in response.content
    assert "From memory" not in response.content
    prompt_text = "\n".join(m.content or "" for m in fake_llm.calls[0])
    assert "no stored memory matches" in prompt_text
    trace = response.metadata["memora_drafting_recall"]
    assert trace["absent"] is True
    assert "mem-canon-99" in trace["absent_subject"]
    assert trace["grounded"] == []


def test_brain_recall_error_still_completes_the_turn(monkeypatch):
    events = []
    fake_memora = FakeMemora(fail=True, events=events)
    fake_llm = FakeLLM("Draft ready: the team status update is prepared.", events=events)
    agent = _make_agent(monkeypatch, fake_memora, fake_llm)

    response = agent.execute_complex_task(
        goal=C3, context={"current_user_request": C3}
    )

    assert response.metadata.get("is_successful") is True
    assert response.content == "Draft ready: the team status update is prepared."
    trace = response.metadata["memora_drafting_recall"]
    assert trace["performed"] is True
    assert trace["error"] == "RuntimeError"


def test_brain_non_drafting_turn_is_unchanged(monkeypatch):
    events = []
    fake_memora = FakeMemora(_hits(BEACON), events=events)
    fake_llm = FakeLLM("Canberra.", events=events)
    agent = _make_agent(monkeypatch, fake_memora, fake_llm)

    goal = "What is the capital of Australia?"
    response = agent.execute_complex_task(
        goal=goal, context={"current_user_request": goal}
    )

    assert response.content == "Canberra."
    assert "memora_drafting_recall" not in response.metadata
    assert fake_memora.queries == []


# ---------------------------------------------------------------------------
# Email drafting workflow: same gate on the workflow surface
# ---------------------------------------------------------------------------

def test_workflow_recalls_before_drafting_and_traces(monkeypatch):
    from friday.core.types import Message, Role
    from friday.workflows.email_workflow import EmailDraftingWorkflow

    events = []
    fake_memora = FakeMemora(_hits(BEACON), events=events)
    _install_memora(monkeypatch, fake_memora)

    mock_llm = mock.MagicMock()

    def _generate(messages=None, **kwargs):
        events.append(("llm", len(events)))
        mock_llm.seen_messages = messages
        return Message(
            role=Role.ASSISTANT,
            content="Subject: Beacon update\n\nHi team,\n\nAll quiet this week.\n\nBest,\nSurendra",
        )

    mock_llm.generate.side_effect = _generate
    with mock.patch("friday.llm.factory.create_llm_provider", return_value=mock_llm):
        draft = asyncio.run(
            EmailDraftingWorkflow().draft_email(
                "Draft an email to the team about the MEM-CANON-04 beacon harbor"
            )
        )

    kinds = [kind for kind, _ in events]
    assert kinds.index("recall") < kinds.index("llm")
    prompt_text = "\n".join(m.content or "" for m in mock_llm.seen_messages)
    assert "[memory hit-0]" in prompt_text
    assert "amber tide nine" in prompt_text
    # The model omitted the fact; the body incorporates it with trace.
    assert "From memory [hit-0]:" in draft["body"]
    assert "amber tide nine" in draft["body"]
    assert draft["memora_recall"]["performed"] is True
    assert draft["memora_recall"]["memory_ids"] == ["hit-0"]
    assert draft["memora_recall"]["error"] is None


def test_workflow_absent_subject_fabricates_nothing(monkeypatch):
    from friday.core.types import Message, Role
    from friday.workflows.email_workflow import EmailDraftingWorkflow

    fake_memora = FakeMemora(_hits(BEACON))
    _install_memora(monkeypatch, fake_memora)

    mock_llm = mock.MagicMock()
    mock_llm.generate.return_value = Message(
        role=Role.ASSISTANT,
        content="Subject: Beacon update\n\nHi team,\n\nAll quiet this week.\n\nBest,\nSurendra",
    )
    with mock.patch("friday.llm.factory.create_llm_provider", return_value=mock_llm):
        draft = asyncio.run(
            EmailDraftingWorkflow().draft_email(
                "Draft an email to the team about the MEM-CANON-99 beacon harbor"
            )
        )

    assert "amber" not in draft["body"]
    assert "From memory" not in draft["body"]
    assert draft["memora_recall"]["memory_ids"] == []
    assert draft["memora_recall"]["absent_subject"] == ["mem-canon-99"]
    prompt_text = "\n".join(
        m.content or "" for m in mock_llm.generate.call_args.kwargs["messages"]
    )
    assert "no stored memory matches 'mem-canon-99'" in prompt_text


# ---------------------------------------------------------------------------
# Chat-surface trace forwarding: CognitiveMixin.process_message rebuilds
# response metadata as a whitelist and dropped memora_drafting_recall, so
# the live /api/chat surface carried the grounded fact with no AC-02 trace
# (S3 re-proof 2026-12-04, D1/D3). The gate's trace must survive the
# wrapper; non-drafting turns stay key-free.
# ---------------------------------------------------------------------------

_FAST_PATH_STUBS = (
    "_greeting_fast_path",
    "_conversational_fast_path",
    "_pipeline_fast_path",
    "_task_status_fast_path",
    "_delegation_fast_path",
    "_security_fast_path",
    "_forecast_fast_path",
    "_batch3_delegation_fast_path",
    "_diagnostics_fast_path",
    "_fleet_status_fast_path",
    "_research_dispatch_fast_path",
    "_portfolio_fast_path",
    "_direct_desktop_action_fast_path",
    "_deterministic_action_fast_path",
    "_time_fast_path",
)


def _make_chat_agent(monkeypatch, fake_memora, fake_llm):
    agent = _make_agent(monkeypatch, fake_memora, fake_llm)
    from friday.agent.cognitive import CognitivePhase

    agent.memory = SimpleNamespace(
        max_messages=12,
        get_messages=lambda: [],
        add_message=lambda msg: None,
        search=lambda query, limit=5: [],
    )
    agent.settings = SimpleNamespace(
        max_recalled_memories=3,
        max_recall_chars=1000,
        user_name="Surendra",
        cost_mode="free_first",
        persona="friday",
    )
    agent.notifications = None
    agent.task_context = None
    agent._retrieve_relevant_memories = lambda goal: []
    agent.cognitive_engine = SimpleNamespace(
        evaluate_request=lambda text: SimpleNamespace(
            current_phase=CognitivePhase.EXECUTE,
            clarification_prompt=None,
            lacks_information=False,
            confidence=SimpleNamespace(
                understanding_confidence=0.9, to_dict=lambda: {}
            ),
        )
    )
    agent.capability_router = SimpleNamespace(
        route_request=lambda user_input, context=None: SimpleNamespace(
            selected_capability=SimpleNamespace(value="DIRECT_REASONING")
        )
    )
    for name in _FAST_PATH_STUBS:
        monkeypatch.setattr(agent, name, lambda *a, **k: None, raising=False)
    monkeypatch.setattr(agent, "normalize_wake_phrase", lambda text: text)
    import friday.routing.intent_classifier as intent_module

    monkeypatch.setattr(intent_module, "get_intent_classifier", lambda: None)
    return agent


def test_chat_surface_forwards_drafting_trace(monkeypatch):
    events = []
    fake_memora = FakeMemora(_hits(BEACON), events=events)
    fake_llm = FakeLLM("Draft ready: the team status update is prepared.", events=events)
    agent = _make_chat_agent(monkeypatch, fake_memora, fake_llm)

    response = agent.process_message(C3)

    assert "From memory [hit-0]:" in response.content
    assert "amber tide nine" in response.content
    trace = response.metadata["memora_drafting_recall"]
    assert trace["performed"] is True
    assert [g["id"] for g in trace["grounded"]] == ["hit-0"]
    assert trace["error"] is None


def test_chat_surface_omits_trace_on_non_drafting_turn(monkeypatch):
    events = []
    fake_memora = FakeMemora(_hits(BEACON), events=events)
    fake_llm = FakeLLM("The fleet is healthy.", events=events)
    agent = _make_chat_agent(monkeypatch, fake_memora, fake_llm)

    response = agent.process_message("How is the fleet doing today?")

    assert "memora_drafting_recall" not in response.metadata
