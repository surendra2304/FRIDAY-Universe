"""TASK-FRD-069 — Gemini function-call turn-ordering 400 regression tests.

Live failures (FRIDAY-Server ``FRIDAY/logs/friday.log``):
- 2026-11-26 22:11:53Z and 2026-11-27 08:04:22Z: ``400 INVALID_ARGUMENT.
  Please ensure that function response turn comes immediately after a
  function call turn. Got function response with name 'intelx_research' /
  'workflow_template_run'.``
- 2026-11-28 22:23:09Z (TASK-REL-147 run R2, first generate() of the turn):
  ``400 INVALID_ARGUMENT. Please ensure that function call turn comes
  immediately after a user turn or after a function response turn.``

Mechanism: the tool loop slices the stored conversation by raw message
count, so a history window can open mid-turn on an assistant tool-call
turn or a tool-result turn, orphaning the call/response pair; a batched
tool call fans out to one TOOL message per result (one user turn each);
and the phantom-redirect path appended a bare assistant text turn. All
three shapes reach Gemini as a function-call turn that does not follow
a user turn, or a function-response turn that does not follow its call.

The fix has two layers, both covered here: the Gemini provider
normalizes outgoing contents at the single Gemini boundary, and the
tool loop aligns its history window to user-turn boundaries (plus the
phantom redirect is now a user turn).
"""

from unittest import mock

from google.genai import types as genai_types

from friday.agent.agent import FridayAgent
from friday.core.config import Settings
from friday.core.types import Message, Role, ToolCall
from friday.llm.gemini_provider import GeminiLLMProvider
from friday.memory.in_memory import InMemoryConversationMemory


def _part_text(part) -> str | None:
    return getattr(part, "text", None)


def _part_fn_call(part):
    return getattr(part, "function_call", None)


def _part_fn_resp(part):
    return getattr(part, "function_response", None)


def assert_valid_gemini_turn_shape(contents) -> None:
    """Mirror Gemini's turn-shape rule over SDK Content objects.

    Every model turn carrying a function call must directly follow a
    user turn; every user turn carrying a function response must
    directly follow a model turn that called the same function; a
    leading model turn must not carry function calls.
    """
    assert contents, "contents must not be empty"
    prev = None
    for content in contents:
        if prev is not None:
            assert content.role != prev.role, (
                f"consecutive {content.role} turns: {[content.role for content in contents]}"
            )
        for part in content.parts or []:
            if _part_fn_call(part) is not None:
                assert content.role == "model", "function call outside a model turn"
                assert prev is not None and prev.role == "user", (
                    "function call turn does not immediately follow a user turn"
                )
            if _part_fn_resp(part) is not None:
                assert content.role == "user", "function response outside a user turn"
                assert prev is not None and prev.role == "model", (
                    "function response turn does not immediately follow a model turn"
                )
                names = {
                    getattr(_part_fn_call(p), "name", "")
                    for p in (prev.parts or [])
                    if _part_fn_call(p) is not None
                }
                assert getattr(_part_fn_resp(part), "name", "") in names, (
                    "function response does not follow its function call turn"
                )
        prev = content
    if contents[0].role == "model":
        assert not any(
            _part_fn_call(p) is not None for p in (contents[0].parts or [])
        ), "leading model turn carries a function call"


def _provider() -> GeminiLLMProvider:
    return GeminiLLMProvider(api_key="TEST_GEMINI_API_KEY", model="gemini-2.5-flash")


def _build(messages, tools=None):
    return _provider()._build_contents_and_config(messages, tools)


def _tc(name, args=None, call_id="call_1"):
    return ToolCall(id=call_id, name=name, arguments=args or {})


# ----------------------------------------------------------------------
# Provider normalization
# ----------------------------------------------------------------------


def test_batched_tool_results_share_one_user_turn():
    """A batched call's results must land in ONE user turn after the call.

    Before the fix each TOOL message became its own user turn, so the
    second response followed a user turn instead of the call turn —
    the 2026-11-26/27 400s.
    """
    messages = [
        Message(role=Role.USER, content="research this and check time"),
        Message(
            role=Role.ASSISTANT,
            content="",
            tool_calls=[_tc("intelx_research", {}, "call_1"), _tc("get_time_date", {}, "call_2")],
        ),
        Message(role=Role.TOOL, content='{"status": "ok"}', name="intelx_research", tool_call_id="call_1"),
        Message(role=Role.TOOL, content="2026-11-29 04:00", name="get_time_date", tool_call_id="call_2"),
        Message(role=Role.USER, content="and now summarize"),
    ]
    contents, _ = _build(messages)
    assert_valid_gemini_turn_shape(contents)
    assert [c.role for c in contents] == ["user", "model", "user"]
    assert len(contents[2].parts) == 3  # two responses + the follow-up text
    assert _part_fn_resp(contents[2].parts[0]) is not None
    assert _part_fn_resp(contents[2].parts[1]) is not None
    assert _part_text(contents[2].parts[2]) == "and now summarize"


def test_assistant_text_then_tool_call_merges_into_one_model_turn():
    """Assistant text followed by a tool-call turn merges into one model turn.

    This is the shape the phantom-redirect path used to emit: a bare
    assistant text turn, then a model turn carrying the call.
    """
    messages = [
        Message(role=Role.USER, content="delegate the status check"),
        Message(role=Role.ASSISTANT, content="I will dispatch that now."),
        Message(role=Role.ASSISTANT, content="", tool_calls=[_tc("fleet_dispatch", {"agent": "stratex", "task": "status"})]),
        Message(role=Role.TOOL, content='{"status": "ok"}', name="fleet_dispatch", tool_call_id="call_1"),
    ]
    contents, _ = _build(messages)
    assert_valid_gemini_turn_shape(contents)
    assert [c.role for c in contents] == ["user", "model", "user"]
    assert _part_text(contents[1].parts[0]) == "I will dispatch that now."
    assert _part_fn_call(contents[1].parts[1]) is not None
    assert getattr(_part_fn_call(contents[1].parts[1]), "name", "") == "fleet_dispatch"


def test_truncated_history_opening_on_tool_call_is_repaired():
    """Replay of the REL-147 R2 failure: history opens on a tool-call turn.

    The window kept the assistant tool-call turn but lost the user turn
    before it, so the first generate() 400'd. The orphaned call is
    dropped (its text, if any, survives); the turn stays valid.
    """
    messages = [
        Message(role=Role.ASSISTANT, content="", tool_calls=[_tc("remember_fact", {"fact": "marker"}, "call_1")]),
        Message(role=Role.TOOL, content='{"saved": true}', name="remember_fact", tool_call_id="call_1"),
        Message(role=Role.ASSISTANT, content="Remembered."),
        Message(role=Role.USER, content="[memora context]"),
        Message(role=Role.USER, content="REL-147 united check R2: remember the marker"),
    ]
    contents, _ = _build(messages)
    assert_valid_gemini_turn_shape(contents)
    assert not any(
        _part_fn_call(p) is not None for c in contents for p in (c.parts or [])
    ), "orphaned function call must not reach Gemini"
    assert contents[-1].role == "user"
    assert "REL-147 united check R2" in (_part_text(contents[-1].parts[-1]) or "")


def test_truncated_history_opening_on_tool_result_becomes_text():
    """A window opening on a tool result keeps the information as text.

    The response's call was trimmed away, so the response part cannot
    stay a function response — it becomes plain user text naming the
    tool instead of being silently dropped.
    """
    messages = [
        Message(role=Role.TOOL, content='{"saved": true}', name="remember_fact", tool_call_id="call_1"),
        Message(role=Role.ASSISTANT, content="Remembered."),
        Message(role=Role.USER, content="what did you remember?"),
    ]
    contents, _ = _build(messages)
    assert_valid_gemini_turn_shape(contents)
    assert not any(
        _part_fn_resp(p) is not None for c in contents for p in (c.parts or [])
    ), "orphaned function response must not reach Gemini"
    assert any(
        "remember_fact" in (_part_text(p) or "") for c in contents for p in (c.parts or [])
    ), "orphaned tool result must survive as text"


def test_well_formed_history_is_unchanged():
    """A complete turn keeps its shape (only same-role merging applies)."""
    messages = [
        Message(role=Role.USER, content="What is 128 * 4?"),
        Message(role=Role.ASSISTANT, content="", tool_calls=[_tc("calculator", {"expression": "128 * 4"})]),
        Message(role=Role.TOOL, content="512", name="calculator", tool_call_id="call_1"),
        Message(role=Role.USER, content="and add 1"),
    ]
    contents, _ = _build(messages)
    assert_valid_gemini_turn_shape(contents)
    # The tool-result user turn and the follow-up user turn merge.
    assert [c.role for c in contents] == ["user", "model", "user"]
    assert _part_fn_call(contents[1].parts[0]) is not None
    assert _part_fn_resp(contents[2].parts[0]) is not None
    assert _part_text(contents[2].parts[1]) == "and add 1"


def test_payload_dict_mirror_repairs_same_shapes():
    """The dict serializer applies the same repairs as the SDK path."""
    provider = _provider()
    messages = [
        Message(role=Role.USER, content="research this and check time"),
        Message(
            role=Role.ASSISTANT,
            content="",
            tool_calls=[_tc("intelx_research", {}, "call_1"), _tc("get_time_date", {}, "call_2")],
        ),
        Message(role=Role.TOOL, content='{"status": "ok"}', name="intelx_research", tool_call_id="call_1"),
        Message(role=Role.TOOL, content="2026-11-29 04:00", name="get_time_date", tool_call_id="call_2"),
    ]
    payload = provider._build_gemini_payload(messages)
    contents = payload["contents"]
    assert [c["role"] for c in contents] == ["user", "model", "function"]
    assert len(contents[2]["parts"]) == 2
    assert "functionResponse" in contents[2]["parts"][0]
    assert "functionResponse" in contents[2]["parts"][1]


# ----------------------------------------------------------------------
# Tool-loop history alignment + phantom redirect
# ----------------------------------------------------------------------


def _make_text_response(text: str) -> genai_types.GenerateContentResponse:
    return genai_types.GenerateContentResponse(
        candidates=[
            genai_types.Candidate(
                content=genai_types.Content(
                    role="model",
                    parts=[genai_types.Part.from_text(text=text)],
                ),
                finish_reason=genai_types.FinishReason.STOP,
            )
        ]
    )


def _make_tool_response(calls, text: str = "") -> genai_types.GenerateContentResponse:
    parts = []
    if text:
        parts.append(genai_types.Part.from_text(text=text))
    for name, args in calls:
        parts.append(genai_types.Part.from_function_call(name=name, args=args))
    return genai_types.GenerateContentResponse(
        candidates=[
            genai_types.Candidate(
                content=genai_types.Content(role="model", parts=parts),
                finish_reason=genai_types.FinishReason.STOP,
            )
        ]
    )


def _agent_with_memory(memory):
    provider = GeminiLLMProvider(api_key="TEST_GEMINI_API_KEY", model="gemini-2.5-flash")
    settings = Settings(llm_provider="gemini", gemini_api_key="TEST_GEMINI_API_KEY", embedding_provider="none")
    agent = FridayAgent(settings=settings, llm_provider=provider, memory=memory)
    return agent, provider


def test_history_window_opens_on_user_turn():
    """The loop's history window never opens mid-turn (R2 replay, live path).

    Memory holds two tool turns (8 messages); the context limit slices
    the last 7, which opens on the first turn's assistant tool-call
    turn. The loop must drop the partial turn whole, so the first
    generate() call carries no orphaned call and no orphan repair text.
    """
    memory = InMemoryConversationMemory(max_messages=8)
    for role, content, tcs, name, tcid in [
        (Role.USER, "remember the marker alpha", None, None, None),
        (Role.ASSISTANT, "", [_tc("remember_fact", {"fact": "alpha"}, "call_1")], None, None),
        (Role.TOOL, '{"saved": true}', None, "remember_fact", "call_1"),
        (Role.ASSISTANT, "Remembered alpha.", None, None, None),
        (Role.USER, "remember the marker beta", None, None, None),
        (Role.ASSISTANT, "", [_tc("remember_fact", {"fact": "beta"}, "call_2")], None, None),
        (Role.TOOL, '{"saved": true}', None, "remember_fact", "call_2"),
        (Role.ASSISTANT, "Remembered beta.", None, None, None),
    ]:
        memory.add_message(
            Message(role=role, content=content, tool_calls=tcs, name=name, tool_call_id=tcid)
        )
    assert len(memory.get_messages()) == 8

    agent, provider = _agent_with_memory(memory)
    provider._client = mock.Mock()
    provider._client.models.generate_content.return_value = _make_text_response("Done.")
    agent.process_message("What is 128 * 4?")

    assert provider._client.models.generate_content.call_count >= 1
    first_contents = provider._client.models.generate_content.call_args.kwargs.get(
        "contents"
    ) or provider._client.models.generate_content.call_args[1].get("contents")
    assert_valid_gemini_turn_shape(first_contents)
    # The partial first turn was dropped whole by the loop: no orphan
    # repair text and no call for "alpha". The complete second turn
    # ("beta") survives intact in the aligned window.
    assert not any(
        "alpha" in (_part_text(p) or "")
        for c in first_contents
        for p in (c.parts or [])
    )
    assert not any(
        "alpha" in str(getattr(_part_fn_call(p), "args", "") or "")
        for c in first_contents
        for p in (c.parts or [])
        if _part_fn_call(p) is not None
    )
    assert any(
        getattr(_part_fn_call(p), "name", "") == "remember_fact"
        and "beta" in str(getattr(_part_fn_call(p), "args", "") or "")
        for c in first_contents
        for p in (c.parts or [])
        if _part_fn_call(p) is not None
    ), "the complete second turn must survive the alignment"


def test_phantom_redirect_keeps_valid_shape():
    """A phantom-XML turn followed by a tool call stays shape-valid.

    Before the fix the redirect appended a bare assistant text turn, so
    the next generate() carried model(text) then model(tool-call) and
    Gemini 400'd. The redirect is now a user turn.
    """
    agent, provider = _agent_with_memory(InMemoryConversationMemory())
    phantom = '<execute_agent agent="stratex" task="status"/>'
    provider._client = mock.Mock()
    provider._client.models.generate_content.side_effect = [
        _make_text_response(phantom),
        _make_tool_response([("calculator", {"expression": "50 * 2"})]),
        _make_text_response("50 multiplied by 2 is 100."),
    ]

    response = agent.process_message("Calculate 50 * 2 then add 25 to it.")

    assert provider._client.models.generate_content.call_count == 3
    assert response.is_done is True
    assert "100" in response.content
    for call in provider._client.models.generate_content.call_args_list:
        contents = call.kwargs.get("contents") or call[1].get("contents")
        assert_valid_gemini_turn_shape(contents)
    # The redirect turn is a user turn: the second call ends on one.
    second_contents = provider._client.models.generate_content.call_args_list[1].kwargs.get(
        "contents"
    ) or provider._client.models.generate_content.call_args_list[1][1].get("contents")
    assert second_contents[-1].role == "user"
    assert "fleet_dispatch" in (_part_text(second_contents[-1].parts[-1]) or "")
