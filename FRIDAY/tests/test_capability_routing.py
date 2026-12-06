"""Comprehensive Capability Routing Layer Test Suite.

Test Type: UNIT / PERFORMANCE / SECURITY

Validates:
1. Direct reasoning preference for pure conversational / factual queries.
2. Local computation preference for arithmetic and timestamps.
3. Memory retrieval preference for recall and past context queries.
4. Cached perception preference over repeated vision API calls on static screens.
5. External vision model routing only when screen state has changed or cache is missing.
6. Explicit cost, latency, confidence, and safety risk evaluation.
7. External API call avoidance tracking and cost savings computation.
"""

import pytest

# Explicit test markers
pytestmark = [pytest.mark.unit, pytest.mark.performance]

from friday.core.types import SafetyLevel
from friday.routing.capability_router import (
    CapabilityMetadata,
    CapabilityRouter,
    ExecutionCapabilityType,
)

# ============================================================================
# 1. Direct Reasoning Preference (0 External Calls)
# ============================================================================

def test_direct_reasoning_for_conversational_questions():
    """Verify conversational queries route directly without tool execution or vision."""
    router = CapabilityRouter()

    decision = router.route_request("Hello FRIDAY, how are you today?")

    assert decision.selected_capability == ExecutionCapabilityType.DIRECT_REASONING
    assert decision.avoided_external_call is True


# ============================================================================
# 2. Local Computation Preference
# ============================================================================

def test_local_computation_for_math_and_time():
    """Verify basic calculations and timestamp requests route to local deterministic computation."""
    router = CapabilityRouter()

    decision_math = router.route_request("What is 2 + 2?")
    assert decision_math.selected_capability == ExecutionCapabilityType.LOCAL_COMPUTATION
    assert decision_math.avoided_external_call is True

    decision_time = router.route_request("What time is it right now?")
    assert decision_time.selected_capability == ExecutionCapabilityType.LOCAL_COMPUTATION
    assert decision_time.avoided_external_call is True


# ============================================================================
# 3. Memory Retrieval Preference
# ============================================================================

def test_memory_retrieval_for_context_recall():
    """Verify past discussion recall routes to local memory search."""
    router = CapabilityRouter()

    decision = router.route_request("What did we talk about earlier yesterday?")

    assert decision.selected_capability == ExecutionCapabilityType.MEMORY_RETRIEVAL
    assert decision.avoided_external_call is True


# ============================================================================
# 4. Cached Screen vs Vision Model Routing
# ============================================================================

def test_cached_perception_preferred_when_screen_unchanged():
    """Verify unchanged screen reuses local cache and avoids external vision API calls."""
    router = CapabilityRouter(default_vision_cost_usd=0.002)

    context = {
        "cached_screen_observation": {"summary": "Active IDE"},
        "screen_unchanged": True,
        "cache_age_seconds": 1.5,
    }

    decision = router.route_request("Find the submit button on the screen", context=context)

    assert decision.selected_capability == ExecutionCapabilityType.LOCAL_SCREEN_INSPECTION
    assert decision.avoided_external_call is True
    assert decision.estimated_savings_usd == 0.002


def test_vision_model_invoked_when_screen_changed_or_uncached():
    """Verify changed screen or missing cache correctly invokes the external vision model."""
    router = CapabilityRouter(default_vision_cost_usd=0.002)

    context = {
        "cached_screen_observation": None,
        "screen_unchanged": False,
    }

    decision = router.route_request("Look at the screen and analyze what changed", context=context)

    assert decision.selected_capability == ExecutionCapabilityType.VISION_MODEL
    assert decision.avoided_external_call is False


# ============================================================================
# 5. Background Task Routing
# ============================================================================

def test_background_task_routing():
    """Verify asynchronous long running tasks route to BACKGROUND_TASK capability."""
    router = CapabilityRouter()

    decision = router.route_request("Monitor the build in the background and notify when done")

    assert decision.selected_capability == ExecutionCapabilityType.BACKGROUND_TASK


# ============================================================================
# 6. Scoring Telemetry & Risk Bounds
# ============================================================================

def test_capability_metadata_score_calculation():
    """Verify cost, latency, confidence, and risk score ordering."""
    local_meta = CapabilityMetadata(
        capability_type=ExecutionCapabilityType.LOCAL_COMPUTATION,
        estimated_cost_usd=0.0,
        estimated_latency_ms=1.0,
        confidence=1.0,
        risk_level=SafetyLevel.SAFE,
        is_local_deterministic=True,
    )

    external_meta = CapabilityMetadata(
        capability_type=ExecutionCapabilityType.VISION_MODEL,
        estimated_cost_usd=0.005,
        estimated_latency_ms=1000.0,
        confidence=0.85,
        risk_level=SafetyLevel.SAFE,
        is_local_deterministic=False,
    )

    # Local deterministic score must be strictly lower (better) than external API call
    assert local_meta.compute_selection_score() < external_meta.compute_selection_score()


# ============================================================================
# 7. Lead Generation Routing (TASK-IG2-FRD-03-FIX-01)
# ============================================================================

def test_lead_generation_routing_for_natural_directory_request():
    """The live FRD-054 failure: a natural lead request routed DIRECT_REASONING
    (score -16.5) and lead_generate never executed. It must reach TOOL_EXECUTION
    with required_tools == ["lead_generate"], as a single deterministic table hit."""
    router = CapabilityRouter()

    decision = router.route_request(
        "Generate leads for me from this business directory page "
        "https://www.findyello.com/jamaica/ category general, max 1 page")

    assert decision.selected_capability == ExecutionCapabilityType.TOOL_EXECUTION
    tools = [t for c in decision.candidate_evaluations for t in (c.required_tools or [])]
    assert tools == ["lead_generate"]
    assert router.deterministic_match_count(
        "Generate leads for me from this business directory page "
        "https://www.findyello.com/jamaica/ category general, max 1 page") == 1


def test_lead_generation_routing_for_jaranks_request():
    """The second FRD-054 leg: a JaRanks lead request must reach the tool too."""
    router = CapabilityRouter()

    decision = router.route_request(
        "Generate leads from the JaRanks best insurance brokers page, "
        "category insurance, max 1 page")

    assert decision.selected_capability == ExecutionCapabilityType.TOOL_EXECUTION
    tools = [t for c in decision.candidate_evaluations for t in (c.required_tools or [])]
    assert tools == ["lead_generate"]


def test_lead_generation_routing_for_explicit_tool_request():
    """An explicit lead_generate invocation names the tool and must route to it."""
    router = CapabilityRouter()

    decision = router.route_request(
        "Execute the lead_generate tool with directory_url "
        "https://www.findyello.com/jamaica/, category general, max_pages 1")

    assert decision.selected_capability == ExecutionCapabilityType.TOOL_EXECUTION
    tools = [t for c in decision.candidate_evaluations for t in (c.required_tools or [])]
    assert tools == ["lead_generate"]


def test_lead_keywords_do_not_fire_on_verb_or_own_contacts():
    """Narrow by design: bare 'leads' (verb) and the owner's own contact list
    are not lead-generation errands and must stay conversational."""
    router = CapabilityRouter()

    for utterance in ("He leads the team every morning",
                      "show me my contact list"):
        decision = router.route_request(utterance)
        assert decision.selected_capability == ExecutionCapabilityType.DIRECT_REASONING
        tools = [t for c in decision.candidate_evaluations for t in (c.required_tools or [])]
        assert "lead_generate" not in tools


# ============================================================================
# TASK-P22-27 (P22-02 F2): specific intent beats the generic fleet ping
# ============================================================================

def _winning_tools(decision):
    chosen = decision.candidate_evaluations[0]
    return chosen.required_tools or []


def test_f2_memora_save_beats_fleet_ping():
    """P22-02 case 13: 'save this to fleet memory' matched MEMORA_OP (25)
    and FLEET ('fleet', 5); the cheap fleet ping (-9.0) used to win on
    cost. Specificity must put memora_memory first."""
    router = CapabilityRouter()
    decision = router.route_request(
        "save this to fleet memory: my favourite colour is blue")
    assert decision.selected_capability == ExecutionCapabilityType.TOOL_EXECUTION
    assert _winning_tools(decision) == ["memora_memory"]


def test_f2_security_posture_beats_fleet_and_research():
    """P22-02 case 34: 'research the fleet's security posture' matched
    SECURITY ('security posture', 16), RESEARCH (8) and FLEET (5);
    sentinel_security is the specific intent."""
    router = CapabilityRouter()
    decision = router.route_request("research the fleet's security posture")
    assert decision.selected_capability == ExecutionCapabilityType.TOOL_EXECUTION
    assert _winning_tools(decision) == ["sentinel_security"]


def test_f2_plain_fleet_question_still_probes_fleet():
    """P22-02 case 5 regression guard: a bare fleet question has only the
    fleet candidate and must keep routing to get_fleet_status."""
    router = CapabilityRouter()
    decision = router.route_request("how's the fleet?")
    assert _winning_tools(decision) == ["get_fleet_status"]


def test_f2_memora_search_unchanged():
    """P22-02 case 14 regression guard: single-table memora search."""
    router = CapabilityRouter()
    decision = router.route_request("search memora for my favourite colour")
    assert _winning_tools(decision) == ["memora_memory"]
