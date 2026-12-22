"""Regression coverage for the predeclared forecast-score sample."""
import asyncio
from datetime import timedelta
from types import SimpleNamespace
from uuid import uuid4

from futuris.api.routers import forecasts
from futuris.core.enums import EvidenceClass
from futuris.services.forecast_tracker import STAGE5_SAMPLE_END_UTC, STAGE5_SAMPLE_START_UTC


def _pair(resolved_at, actual=True):
    forecast_id = uuid4()
    forecast = SimpleNamespace(
        forecast_id=forecast_id,
        as_of=resolved_at - timedelta(hours=2),
        expires_at=resolved_at - timedelta(hours=1),
        evidence_class=EvidenceClass.LIVE,
        target="service:sample:capacity_exceedance_24h",
        probability=0.75 if actual else 0.25,
    )
    outcome = SimpleNamespace(
        forecast_id=forecast_id,
        resolved_at=resolved_at,
        event_occurred=actual,
        resolution_rule_version="rule:capacity_exceedance:v1",
    )
    return forecast, outcome


class _OutcomeStore:
    def __init__(self, pairs):
        self.pairs = pairs

    async def list_resolved_with_forecasts(self, *, limit, resolved_at_or_after=None, resolved_before=None):
        return [
            pair for pair in self.pairs
            if (resolved_at_or_after is None or pair[1].resolved_at >= resolved_at_or_after)
            and (resolved_before is None or pair[1].resolved_at < resolved_before)
        ][:limit]


def test_repository_window_precedes_the_limit(monkeypatch):
    monkeypatch.setattr(forecasts, "_SCORE_PAIR_LIMIT", 2)
    scorer = forecasts.build_probability_score_report
    monkeypatch.setattr(forecasts, "build_probability_score_report", lambda pairs: scorer(
        pairs, now=STAGE5_SAMPLE_END_UTC,
    ))
    older = [_pair(STAGE5_SAMPLE_START_UTC - timedelta(days=1))] * 50_000
    store = _OutcomeStore(older + [
        _pair(STAGE5_SAMPLE_START_UTC),
        _pair(STAGE5_SAMPLE_END_UTC - timedelta(seconds=1), False),
        _pair(STAGE5_SAMPLE_END_UTC),
    ])
    report = asyncio.run(forecasts.get_forecast_score(None, store))
    assert report["sample"]["total_resolved_pairs_considered"] == 2
    assert report["resolved_count"] == 2
    assert report["brier_score"] == 0.0625


def test_truncated_window_withholds_counts_and_skill(monkeypatch):
    monkeypatch.setattr(forecasts, "_SCORE_PAIR_LIMIT", 2)
    store = _OutcomeStore([
        _pair(STAGE5_SAMPLE_START_UTC + timedelta(seconds=i), bool(i % 2))
        for i in range(4)
    ])
    report = asyncio.run(forecasts.get_forecast_score(None, store))
    assert report["status"] == "incomplete_data"
    assert report["resolved_count"] is None
    assert report["sample"]["candidate_pairs_lower_bound"] == 3
    assert report["sample"]["total_resolved_pairs_considered"] is None
    assert report["brier_score"] is None
    assert report["skill_claim_allowed"] is False
    assert report["decision_authority"] is False


def test_skill_claim_matches_score_against_base_rate(monkeypatch):
    scorer = forecasts.build_probability_score_report
    monkeypatch.setattr(forecasts, "build_probability_score_report", lambda pairs: scorer(
        pairs, now=STAGE5_SAMPLE_END_UTC,
    ))

    def report_for(prob_true, prob_false):
        pairs = []
        for i in range(30):
            actual = bool(i % 2)
            pair = _pair(STAGE5_SAMPLE_START_UTC + timedelta(seconds=i), actual)
            pair[0].probability = prob_true if actual else prob_false
            pairs.append(pair)
        return asyncio.run(forecasts.get_forecast_score(None, _OutcomeStore(pairs)))

    improved = report_for(0.75, 0.25)
    tied = report_for(0.5, 0.5)
    worse = report_for(0.25, 0.75)
    assert improved["skill_verdict"] == "better_than_base_rate"
    assert improved["skill_claim_allowed"] is True
    for no_improvement in (tied, worse):
        assert no_improvement["status"] == "measured"
        assert no_improvement["skill_verdict"] == "not_better_than_base_rate"
        assert no_improvement["skill_claim_allowed"] is False
        assert no_improvement["decision_authority"] is False


def test_malformed_resolved_rows_do_not_poison_valid_scores():
    at = STAGE5_SAMPLE_START_UTC + timedelta(days=1)
    valid = [_pair(at), _pair(at, False)]
    invalid = []
    for value in (float("nan"), float("inf"), -0.1, 1.1, True, "0.75"):
        pair = _pair(at)
        pair[0].probability = value
        invalid.append(pair)
    for value in ("false", 0):
        pair = _pair(at)
        pair[1].event_occurred = value
        invalid.append(pair)
    report = asyncio.run(forecasts.get_forecast_score(None, _OutcomeStore(invalid + valid)))
    assert report["resolved_count"] == 2
    assert report["brier_score"] == 0.0625
    assert report["sample"]["excluded"]["invalid_probability"] == 6
    assert report["sample"]["excluded"]["invalid_binary_outcome"] == 2
    assert report["skill_claim_allowed"] is False
    assert report["decision_authority"] is False


def test_score_window_displays_preliminary_metrics_without_claiming_skill(monkeypatch):
    pairs = [
        _pair(STAGE5_SAMPLE_START_UTC + timedelta(seconds=i), bool(i % 2)) for i in range(30)
    ]
    scorer = forecasts.build_probability_score_report
    now = STAGE5_SAMPLE_END_UTC - timedelta(microseconds=1)
    monkeypatch.setattr(forecasts, "build_probability_score_report", lambda rows: scorer(rows, now=now))

    before = asyncio.run(forecasts.get_forecast_score(None, _OutcomeStore(pairs)))
    assert before["brier_score"] == 0.0625
    assert before["status"] == "preliminary"
    assert before["sample"]["window_closed"] is False
    assert before["skill_claim_allowed"] is False
    assert before["skill_verdict"] == "withheld_open_window"

    now = STAGE5_SAMPLE_END_UTC
    boundary = asyncio.run(forecasts.get_forecast_score(None, _OutcomeStore(pairs)))
    assert boundary["brier_score"] == before["brier_score"]
    assert boundary["status"] == "measured"
    assert boundary["sample"]["window_closed"] is True
    assert boundary["skill_claim_allowed"] is True
    assert boundary["decision_authority"] is False


def test_score_excludes_future_dated_outcomes_until_evaluation_reaches_them(monkeypatch):
    at = STAGE5_SAMPLE_START_UTC + timedelta(days=2)
    later = at + timedelta(microseconds=1)
    first = _pair(at, True)
    future = _pair(later, False)
    future[0].probability = 0.85  # excluding it must change the metric, not just the count
    scorer = forecasts.build_probability_score_report
    now = at
    monkeypatch.setattr(forecasts, "build_probability_score_report", lambda rows: scorer(rows, now=now))

    as_of = asyncio.run(forecasts.get_forecast_score(None, _OutcomeStore([first, future])))
    assert as_of["resolved_count"] == 1
    assert as_of["sample"]["excluded"]["not_yet_resolved_as_of"] == 1
    assert as_of["brier_score"] == 0.0625
    assert as_of["skill_claim_allowed"] is False

    now = later
    after = asyncio.run(forecasts.get_forecast_score(None, _OutcomeStore([first, future])))
    assert after["resolved_count"] == 2
    assert after["sample"]["excluded"]["not_yet_resolved_as_of"] == 0
    assert after["brier_score"] == 0.3925


def test_malformed_timestamps_do_not_hide_the_valid_forecast_score(monkeypatch):
    at = STAGE5_SAMPLE_START_UTC + timedelta(days=1)
    valid = [_pair(at), _pair(at, False)]
    missing_issue = _pair(at)
    missing_issue[0].as_of = None
    text_expiry = _pair(at)
    text_expiry[0].expires_at = at.isoformat()
    missing_resolution = _pair(at)
    missing_resolution[1].resolved_at = None

    # A repository normally enforces the outcome date. This fixture models
    # an inconsistent adapter returning malformed rows along with good ones.
    class InconsistentStore:
        async def list_resolved_with_forecasts(self, **kwargs):
            return [missing_resolution, missing_issue, text_expiry, *valid]

    scorer = forecasts.build_probability_score_report
    monkeypatch.setattr(forecasts, "build_probability_score_report", lambda pairs: scorer(
        pairs, now=STAGE5_SAMPLE_END_UTC,
    ))
    report = asyncio.run(forecasts.get_forecast_score(None, InconsistentStore()))
    assert report["resolved_count"] == 2
    assert report["sample"]["excluded"]["invalid_timestamps"] == 3
    assert report["brier_score"] == 0.0625
    assert report["skill_claim_allowed"] is False
    assert report["decision_authority"] is False


def test_identical_forecast_replays_cannot_reach_the_skill_threshold(monkeypatch):
    at = STAGE5_SAMPLE_START_UTC + timedelta(days=1)
    good, bad = _pair(at), _pair(at, False)
    scorer = forecasts.build_probability_score_report
    monkeypatch.setattr(forecasts, "build_probability_score_report", lambda pairs: scorer(
        pairs, now=STAGE5_SAMPLE_END_UTC,
    ))
    report = asyncio.run(forecasts.get_forecast_score(None, _OutcomeStore([good, bad] * 15)))
    assert report["resolved_count"] == 2
    assert report["sample"]["excluded"]["duplicate_forecast_pair"] == 28
    assert report["brier_score"] == 0.0625
    assert report["skill_claim_allowed"] is False


def test_conflicting_replays_and_mismatched_ids_are_not_scored(monkeypatch):
    at = STAGE5_SAMPLE_START_UTC + timedelta(days=1)
    original = _pair(at)
    contradictory = (original[0], SimpleNamespace(**vars(original[1])))
    contradictory[1].event_occurred = False
    wrong_pair = _pair(at)
    wrong_pair[1].forecast_id = uuid4()
    independent = _pair(at, False)
    scorer = forecasts.build_probability_score_report
    monkeypatch.setattr(forecasts, "build_probability_score_report", lambda pairs: scorer(
        pairs, now=STAGE5_SAMPLE_END_UTC,
    ))
    for uncertain in (original, contradictory), (contradictory, original):
        report = asyncio.run(forecasts.get_forecast_score(None, _OutcomeStore(
            [*uncertain, original, wrong_pair, independent],
        )))
        assert report["resolved_count"] == 1
        assert report["brier_score"] == 0.0625
        assert report["sample"]["excluded"]["conflicting_forecast_pair"] == 3
        assert report["sample"]["excluded"]["invalid_forecast_pair"] == 1
        assert report["skill_claim_allowed"] is False


def test_conflict_exclusion_counts_are_independent_of_replay_order(monkeypatch):
    at = STAGE5_SAMPLE_START_UTC + timedelta(days=1)
    original = _pair(at)
    contradiction = (original[0], SimpleNamespace(**vars(original[1])))
    contradiction[1].event_occurred = False
    independent = _pair(at, False)
    scorer = forecasts.build_probability_score_report
    monkeypatch.setattr(forecasts, "build_probability_score_report", lambda rows: scorer(
        rows, now=STAGE5_SAMPLE_END_UTC,
    ))
    for rows in (
        [original, original, contradiction],
        [contradiction, original, original],
        [original, contradiction, original],
    ):
        report = asyncio.run(forecasts.get_forecast_score(
            None, _OutcomeStore([*rows, independent, independent]),
        ))
        assert report["sample"]["excluded"]["conflicting_forecast_pair"] == 3
        assert report["sample"]["excluded"]["duplicate_forecast_pair"] == 1
        assert report["resolved_count"] == 1
        assert report["brier_score"] == 0.0625
        assert report["skill_claim_allowed"] is False


def test_conflicting_outcomes_withhold_skill_in_an_otherwise_qualifying_window(monkeypatch):
    at = STAGE5_SAMPLE_START_UTC + timedelta(days=1)
    qualifying = [_pair(at, bool(i % 2)) for i in range(30)]
    original = _pair(at)
    conflict = (original[0], SimpleNamespace(**vars(original[1])))
    conflict[1].event_occurred = False
    scorer = forecasts.build_probability_score_report
    monkeypatch.setattr(forecasts, "build_probability_score_report", lambda rows: scorer(
        rows, now=STAGE5_SAMPLE_END_UTC,
    ))
    normal = asyncio.run(forecasts.get_forecast_score(None, _OutcomeStore([*qualifying, qualifying[0]])))
    assert normal["skill_claim_allowed"] is True
    assert normal["sample"]["excluded"]["duplicate_forecast_pair"] == 1

    affected = asyncio.run(forecasts.get_forecast_score(None, _OutcomeStore([
        *qualifying, original, conflict,
    ])))
    assert affected["resolved_count"] == normal["resolved_count"]
    assert affected["brier_score"] == normal["brier_score"]
    assert affected["sample"]["excluded"]["conflicting_forecast_pair"] == 2
    assert affected["skill_claim_allowed"] is False
    assert affected["skill_verdict"] == "withheld_conflicting_outcomes"
    assert affected["decision_authority"] is False


def test_malformed_resolution_metadata_is_excluded_without_hiding_valid_scores(monkeypatch):
    at = STAGE5_SAMPLE_START_UTC + timedelta(days=1)
    valid = [_pair(at), _pair(at, False)]
    malformed = [_pair(at) for _ in range(4)]
    malformed[0][1].resolution_rule_version = None
    malformed[1][1].resolution_rule_version = 11
    malformed[2][0].target = 12
    malformed[3][1].resolution_rule_version = "  "
    wrong_rule = _pair(at)
    wrong_rule[1].resolution_rule_version = "rule:fleet_forecast_demand:v1"

    scorer = forecasts.build_probability_score_report
    monkeypatch.setattr(forecasts, "build_probability_score_report", lambda pairs: scorer(
        pairs, now=STAGE5_SAMPLE_END_UTC,
    ))
    report = asyncio.run(forecasts.get_forecast_score(None, _OutcomeStore([
        *malformed, wrong_rule, *valid,
    ])))
    assert report["resolved_count"] == 2
    assert report["sample"]["excluded"]["invalid_resolution_metadata"] == 4
    assert report["sample"]["excluded"]["rule_target_mismatch"] == 1
    assert report["brier_score"] == 0.0625
    assert report["decision_authority"] is False


def test_malformed_join_rows_withhold_skill_without_hiding_valid_scores(monkeypatch):
    scorer = forecasts.build_probability_score_report
    pairs = [
        _pair(STAGE5_SAMPLE_START_UTC + timedelta(seconds=i), actual=bool(i % 2))
        for i in range(30)
    ]
    at = STAGE5_SAMPLE_END_UTC
    at_start = STAGE5_SAMPLE_START_UTC
    good = scorer(pairs, now=at)
    assert good["skill_claim_allowed"]
    assert good["brier_score"] == 0.0625
    forecast, outcome = _pair(at_start + timedelta(seconds=50))
    corrupt = [None, (), (forecast,), (forecast, None), (None, outcome), "ab"]
    report = scorer([*pairs, *corrupt], now=at)
    assert report["sample"]["excluded"]["malformed_forecast_join"] == len(corrupt)
    assert report["resolved_count"] == 30
    assert report["brier_score"] == good["brier_score"]
    assert report["status"] == "preliminary"
    assert report["skill_verdict"] == "withheld_malformed_forecast_join"
    assert not report["skill_claim_allowed"] and not report["decision_authority"]
    assert scorer(pairs, now=at)["skill_claim_allowed"]


def test_only_malformed_join_rows_are_not_reported_as_an_empty_sample():
    scorer = forecasts.build_probability_score_report
    report = scorer([None], now=STAGE5_SAMPLE_END_UTC)
    assert report["status"] == "incomplete_data"
    assert report["skill_verdict"] == "withheld_malformed_forecast_join"
    assert report["sample"]["excluded"]["malformed_forecast_join"] == 1
    assert report["brier_score"] is None and not report["skill_claim_allowed"]


def test_mismatched_forecast_identifiers_block_skill_without_hiding_valid_scores():
    scorer = forecasts.build_probability_score_report
    at = STAGE5_SAMPLE_START_UTC + timedelta(days=1)
    good = [_pair(at, bool(i % 2)) for i in range(30)]
    bad = _pair(at)
    bad[1].forecast_id = uuid4()
    healthy = scorer(good, now=STAGE5_SAMPLE_END_UTC)
    assert healthy["skill_claim_allowed"]
    affected = scorer([*good, bad], now=STAGE5_SAMPLE_END_UTC)
    assert affected["resolved_count"] == 30
    assert affected["brier_score"] == healthy["brier_score"]
    assert affected["sample"]["excluded"]["invalid_forecast_pair"] == 1
    assert affected["status"] == "preliminary"
    assert affected["skill_verdict"] == "withheld_invalid_forecast_pair"
    assert not affected["skill_claim_allowed"] and not affected["decision_authority"]
    only_bad = scorer([bad], now=STAGE5_SAMPLE_END_UTC)
    assert only_bad["status"] == "incomplete_data"
    assert only_bad["brier_score"] is None
    assert only_bad["skill_verdict"] == "withheld_invalid_forecast_pair"
    assert scorer(good, now=STAGE5_SAMPLE_END_UTC)["skill_claim_allowed"]


def test_corrupt_eligible_forecast_values_withhold_skill_and_retain_valid_metrics():
    scorer = forecasts.build_probability_score_report
    at = STAGE5_SAMPLE_START_UTC + timedelta(days=1)
    good = [_pair(at, bool(i % 2)) for i in range(30)]
    healthy = scorer(good, now=STAGE5_SAMPLE_END_UTC)
    assert healthy["skill_claim_allowed"]
    cases = [
        ("invalid_probability", 0, "probability", True),
        ("invalid_binary_outcome", 1, "event_occurred", "false"),
        ("invalid_resolution_metadata", 1, "resolution_rule_version", None),
        ("invalid_timestamps", 1, "resolved_at", "not a timestamp"),
    ]
    for reason, index, attr, value in cases:
        corrupt = _pair(at)
        setattr(corrupt[index], attr, value)
        affected = scorer([*good, corrupt], now=STAGE5_SAMPLE_END_UTC)
        assert affected["resolved_count"] == 30
        assert affected["brier_score"] == healthy["brier_score"]
        assert affected["sample"]["excluded"][reason] == 1
        assert affected["status"] == "preliminary"
        assert affected["skill_verdict"] == "withheld_invalid_forecast_values"
        assert not affected["skill_claim_allowed"] and not affected["decision_authority"]
        only_bad = scorer([corrupt], now=STAGE5_SAMPLE_END_UTC)
        assert only_bad["status"] == "incomplete_data"
        assert only_bad["brier_score"] is None and not only_bad["skill_claim_allowed"]
    assert scorer(good, now=STAGE5_SAMPLE_END_UTC)["skill_claim_allowed"]


def test_unknown_forecast_evidence_class_withholds_skill_but_known_nonlive_is_excluded():
    scorer = forecasts.build_probability_score_report
    at = STAGE5_SAMPLE_START_UTC + timedelta(days=1)
    good = [_pair(at, bool(i % 2)) for i in range(30)]
    healthy = scorer(good, now=STAGE5_SAMPLE_END_UTC)
    assert healthy["skill_claim_allowed"]

    nonlive = [_pair(at) for _ in range(3)]
    for pair, provenance in zip(nonlive, [EvidenceClass.DERIVED, EvidenceClass.SYNTHETIC, EvidenceClass.DEMO]):
        pair[0].evidence_class = provenance
    expected = scorer([*good, *nonlive], now=STAGE5_SAMPLE_END_UTC)
    assert expected["sample"]["excluded"]["not_live_evidence"] == 3
    assert expected["skill_claim_allowed"]

    for malformed in (None, True, "unknown", "", []):
        bad = _pair(at)
        bad[0].evidence_class = malformed
        affected = scorer([*good, bad], now=STAGE5_SAMPLE_END_UTC)
        assert affected["resolved_count"] == 30
        assert affected["brier_score"] == healthy["brier_score"]
        assert affected["sample"]["excluded"]["invalid_evidence_class"] == 1
        assert affected["skill_verdict"] == "withheld_invalid_forecast_values"
        assert affected["skill_claim_allowed"] is False and affected["decision_authority"] is False
        only_bad = scorer([bad], now=STAGE5_SAMPLE_END_UTC)
        assert only_bad["status"] == "incomplete_data"
        assert only_bad["brier_score"] is None and not only_bad["skill_claim_allowed"]
    assert scorer(good, now=STAGE5_SAMPLE_END_UTC)["skill_claim_allowed"]


def test_conflicts_are_incomplete_evidence_even_when_no_usable_sample_remains():
    scorer = forecasts.build_probability_score_report
    at = STAGE5_SAMPLE_START_UTC + timedelta(days=1)
    original = _pair(at)
    conflict = (original[0], SimpleNamespace(**vars(original[1])))
    conflict[1].event_occurred = False
    valid = _pair(at, False)
    for now in (at + timedelta(days=1), STAGE5_SAMPLE_END_UTC):
        blocked = scorer([original, conflict], now=now)
        assert blocked["status"] == "incomplete_data"
        assert blocked["resolved_count"] == 0 and blocked["brier_score"] is None
        assert blocked["sample"]["excluded"]["conflicting_forecast_pair"] == 2
        assert blocked["skill_verdict"] == "withheld_conflicting_outcomes"
        assert not blocked["skill_claim_allowed"] and not blocked["decision_authority"]
        partial = scorer([original, conflict, valid], now=now)
        assert partial["status"] == "preliminary"
        assert partial["resolved_count"] == 1 and partial["brier_score"] == 0.0625
        assert partial["skill_verdict"] == "withheld_conflicting_outcomes"
        assert not partial["skill_claim_allowed"]
    repaired = scorer([original, valid], now=STAGE5_SAMPLE_END_UTC)
    assert repaired["status"] == "insufficient_data" and repaired["resolved_count"] == 2
    assert repaired["sample"]["excluded"]["conflicting_forecast_pair"] == 0
