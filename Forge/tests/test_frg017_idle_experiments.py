"""TASK-FRG-017: Forge idle experiment loop.

The loop's contract, pinned here:

  * it never runs while Forge has assigned work (idle gate) and never
    runs with the kill switch off;
  * hypotheses come from Forge's own failure clusters, in the same
    taxonomy as app.improvement.self_improve; when the previous ran
    cycle already probed the dominant failure cluster and a second
    cluster is present in the current mix, the next cycle rotates to
    the next cluster whose spec differs from the previous cycle's spec
    instead of re-testing the same spec forever (TASK-P22-220;
    TASK-P22-297: a runner-up mapping to the same spec does not count
    as a rotation);
  * a challenger is promoted only by the pre-declared bar (composite
    margin AND no generated-test regression) — never by a prettier
    story, and never when it produced no scored project (a faster
    failure is still a failure — TASK-P22-250, slice 6);
  * challenger selection never re-tests a shape already DISCARDed
    against the current champion manifest under the current failure
    cluster — a PROMOTE or a changed failure mix re-opens it
    (TASK-P22-287, slice 9);
  * only ran ledger rows are measurements: a skipped row never
    advances the challenger-mutation rotation and never counts toward
    the no-failure probe's least-tested tally (TASK-P22-312, slice
    11); the daily cap and the DISCARD filter already count ran rows
    only — the prior-counts tally was the inconsistent one;
  * every ran cycle lands in the experiment ledger with its scores,
    and its lesson is delivered as a procedural-type memory: PROMOTE
    lessons to Forge's private section only, DISCARD (failed
    experiment) lessons privately AND to the universal section
    (owner's standing rule R);
  * a failed Memora delivery stays pending in the local lessons ledger
    and is retried, never silently dropped;
  * the real golden battery, run on the real deterministic builder,
    produces a complete, passing build for the CLI golden shape.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.improvement.idle_loop import (
    SPECS_BY_ID,
    ArmScore,
    FabricLessonWriter,
    GoldenBattery,
    GoldenSpec,
    HostLoadSnapshot,
    IdleExperimentLoop,
    challenger_mutations,
    champion_manifest,
    cluster_of,
    discarded_mutations,
    form_hypothesis,
)
from app.memory.models import TaskEntity, TaskState

# ---------------------------------------------------------------------------
# Test doubles
# ---------------------------------------------------------------------------


class FakeStore:
    """Minimal StateStore stand-in: the loop only calls list_tasks."""

    def __init__(self, tasks: list[TaskEntity]):
        self._tasks = tasks

    async def list_tasks(self, state=None, limit: int = 50, since_timestamp=None):
        return self._tasks[:limit]


class FakeBattery:
    """Scripted battery: champion fractions for the incumbent mutation,
    challenger fractions for everything else."""

    def __init__(self, champion: tuple[float, float, float], challenger: tuple[float, float, float]):
        self._champion = champion  # (test, manifest, compile) fractions
        self._challenger = challenger
        self.calls: list[str] = []

    def run_arm(self, spec: GoldenSpec, manifest: list[str], mutation: str) -> ArmScore:
        self.calls.append(mutation)
        tf, mf, cf = self._champion if mutation == "forge_default" else self._challenger
        return ArmScore(
            manifest=list(manifest),
            mutation=mutation,
            files_written=3,
            manifest_fraction=mf,
            compile_fraction=cf,
            test_fraction=tf,
            tests_passed=int(tf * 10),
            tests_failed=int((1 - tf) * 10),
        )


class FakeWriter:
    def __init__(self, ok: bool = True):
        self.ok = ok
        self.calls: list[dict] = []

    def deliver(self, content: str, metadata: dict, *, universal: bool) -> bool:
        self.calls.append(
            {"content": content, "metadata": metadata, "universal": universal}
        )
        return self.ok


def make_task(state: TaskState, error: str | None = None, goal: str = "build something") -> TaskEntity:
    return TaskEntity(
        goal=goal,
        workspace_path="/tmp/forge-idle-test",
        state=state,
        error_message=error,
    )


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def make_loop(tmp_path: Path, tasks, battery, writer, **kwargs) -> IdleExperimentLoop:
    # Slice-2 C2 disclosure: the loop gained a host-load gate whose
    # default probe reads the REAL host. These slice-1 tests pin
    # non-gate behaviour, so they inject a calm-host probe to stay
    # deterministic on a loaded machine; the gate itself (refusals,
    # fail-closed readings, boundaries) is pinned in
    # test_frg017_wiring_gates.py.
    kwargs.setdefault(
        "load_probe",
        lambda: HostLoadSnapshot(
            load1=0.2, cpu_count=4, mem_available_fraction=0.9
        ),
    )
    return IdleExperimentLoop(
        store=FakeStore(tasks),
        data_dir=tmp_path / "idle",
        battery=battery,
        lesson_writer=writer,
        **kwargs,
    )


# ---------------------------------------------------------------------------
# Gates
# ---------------------------------------------------------------------------


async def test_kill_switch_skips_cycle(tmp_path, monkeypatch):
    monkeypatch.setenv("FORGE_IDLE_EXPERIMENTS", "off")
    loop = make_loop(tmp_path, [], FakeBattery((1, 1, 1), (1, 1, 1)), FakeWriter())
    report = await loop.run_one_cycle()
    assert report.status == "skipped"
    assert report.reason == "kill_switch_off"
    assert read_jsonl(tmp_path / "idle" / "experiments.jsonl") == []


async def test_busy_forge_skips_cycle(tmp_path):
    tasks = [make_task(TaskState.RUNNING)]
    loop = make_loop(tmp_path, tasks, FakeBattery((1, 1, 1), (1, 1, 1)), FakeWriter())
    report = await loop.run_one_cycle()
    assert report.status == "skipped"
    assert report.reason == "forge_busy"


async def test_daily_cap_stops_second_cycle(tmp_path):
    tasks = [make_task(TaskState.COMPLETED)]
    loop = make_loop(
        tmp_path,
        tasks,
        FakeBattery((0.5, 1.0, 1.0), (1.0, 1.0, 1.0)),
        FakeWriter(),
        daily_cap=1,
    )
    first = await loop.run_one_cycle()
    assert first.status == "ran"
    second = await loop.run_one_cycle()
    assert second.status == "skipped"
    assert second.reason == "daily_cap_reached"


# ---------------------------------------------------------------------------
# Hypothesis formation
# ---------------------------------------------------------------------------


def test_cluster_taxonomy_matches_self_improve():
    assert cluster_of("ModuleNotFoundError: no module named x") == "missing_dependencies"
    assert cluster_of("SyntaxError: invalid syntax") == "syntax_errors"
    assert cluster_of("Verification failed: assert 1 == 2") == "verification_failures"
    assert cluster_of("fallback stub written") == "fallback_stub_issues"
    assert cluster_of("security scan blocked the build") == "security_violations"
    assert cluster_of("something else entirely") == "runtime_failures"
    assert cluster_of(None) == "runtime_failures"


def test_hypothesis_comes_from_dominant_failure_cluster():
    tasks = [
        make_task(TaskState.FAILED, "Verification failed: assert x"),
        make_task(TaskState.FAILED, "verification battery: check failed"),
        make_task(TaskState.FAILED, "SyntaxError somewhere"),
        make_task(TaskState.COMPLETED),
    ]
    hyp = form_hypothesis(tasks, {})
    assert hyp.cluster == "verification_failures"
    assert hyp.spec_id == "cli_todo"
    assert "verification_failures" in hyp.statement


def test_hypothesis_without_failures_probes_least_tested_spec():
    tasks = [make_task(TaskState.COMPLETED)]
    hyp = form_hypothesis(tasks, {"cli_todo": 3, "api_items": 1})
    assert hyp.cluster is None
    assert hyp.spec_id in {"library_roman", "script_textstats"}


def _mixed_failure_tasks() -> list[TaskEntity]:
    """Dominant verification_failures (3) + second syntax_errors (1)."""
    return [
        make_task(TaskState.FAILED, "Verification failed: assert x"),
        make_task(TaskState.FAILED, "verification battery: check failed"),
        make_task(TaskState.FAILED, "Verification failed: assert y"),
        make_task(TaskState.FAILED, "SyntaxError somewhere"),
        make_task(TaskState.COMPLETED),
    ]


def test_hypothesis_rotates_to_second_cluster_when_previous_cycle_probed_dominant():
    """TASK-P22-220: the previous cycle probed the dominant cluster,
    so the next cycle rotates to the second cluster's spec instead of
    re-testing the same spec while the mix persists."""
    hyp = form_hypothesis(
        _mixed_failure_tasks(), {}, prev_cluster="verification_failures"
    )
    assert hyp.cluster == "syntax_errors"
    assert hyp.spec_id == "library_roman"
    assert "rotating" in hyp.statement
    assert "verification_failures" in hyp.statement


def test_hypothesis_keeps_dominant_when_previous_cluster_differs():
    hyp = form_hypothesis(
        _mixed_failure_tasks(), {}, prev_cluster="syntax_errors"
    )
    assert hyp.cluster == "verification_failures"
    assert hyp.spec_id == "cli_todo"
    assert "rotating" not in hyp.statement


def test_hypothesis_keeps_dominant_with_single_cluster_mix():
    """No second cluster exists, so there is nothing to rotate to."""
    tasks = [
        make_task(TaskState.FAILED, "Verification failed: assert x"),
        make_task(TaskState.FAILED, "verification battery: check failed"),
    ]
    hyp = form_hypothesis(tasks, {}, prev_cluster="verification_failures")
    assert hyp.cluster == "verification_failures"
    assert hyp.spec_id == "cli_todo"
    assert "rotating" not in hyp.statement


def test_hypothesis_rotation_picks_second_by_count():
    """The runner-up is second by count, not first alphabetically:
    runtime_failures (2) outranks missing_dependencies (1) — but
    runtime_failures maps to the same spec as the dominant cluster
    (cli_todo), so TASK-P22-297 rotates past it to the next cluster
    whose spec differs (missing_dependencies -> api_items)."""
    tasks = [
        make_task(TaskState.FAILED, "Verification failed: assert x"),
        make_task(TaskState.FAILED, "verification battery: check failed"),
        make_task(TaskState.FAILED, "Verification failed: assert y"),
        make_task(TaskState.FAILED, "something else entirely"),
        make_task(TaskState.FAILED, "another odd failure"),
        make_task(TaskState.FAILED, "ModuleNotFoundError: no module named x"),
    ]
    hyp = form_hypothesis(tasks, {}, prev_cluster="verification_failures")
    assert hyp.cluster == "missing_dependencies"
    assert hyp.spec_id == "api_items"
    assert "rotating" in hyp.statement


def test_hypothesis_rotation_skips_runner_up_sharing_the_previous_spec():
    """TASK-P22-297 (slice 10): a rotation must change the SPEC, not just
    the cluster. verification_failures and runtime_failures both map to
    cli_todo, so rotating to runtime_failures re-tests the same spec
    while the ledger statement claims a rotation. The next-ranked
    cluster whose spec differs (missing_dependencies -> api_items) is
    probed instead."""
    tasks = [
        make_task(TaskState.FAILED, "Verification failed: assert x"),
        make_task(TaskState.FAILED, "verification battery: check failed"),
        make_task(TaskState.FAILED, "Verification failed: assert y"),
        make_task(TaskState.FAILED, "something else entirely"),
        make_task(TaskState.FAILED, "another odd failure"),
        make_task(TaskState.FAILED, "ModuleNotFoundError: no module named x"),
    ]
    hyp = form_hypothesis(tasks, {}, prev_cluster="verification_failures")
    assert hyp.cluster == "missing_dependencies"
    assert hyp.spec_id == "api_items"
    assert "rotating" in hyp.statement


def test_hypothesis_no_rotation_when_every_other_cluster_shares_the_spec():
    """TASK-P22-297 (slice 10): when every other cluster in the mix maps
    to the same spec as the dominant cluster, there is no spec to rotate
    to — the dominant cluster stands and no rotation is claimed."""
    tasks = [
        make_task(TaskState.FAILED, "Verification failed: assert x"),
        make_task(TaskState.FAILED, "verification battery: check failed"),
        make_task(TaskState.FAILED, "Verification failed: assert y"),
        make_task(TaskState.FAILED, "something else entirely"),
        make_task(TaskState.FAILED, "another odd failure"),
    ]
    hyp = form_hypothesis(tasks, {}, prev_cluster="verification_failures")
    assert hyp.cluster == "verification_failures"
    assert hyp.spec_id == "cli_todo"
    assert "rotating" not in hyp.statement


def test_hypothesis_no_rotation_without_previous_cluster():
    hyp = form_hypothesis(_mixed_failure_tasks(), {})
    assert hyp.cluster == "verification_failures"
    assert hyp.spec_id == "cli_todo"


async def test_run_one_cycle_rotates_from_ledger_prev_cluster(tmp_path):
    """TASK-P22-220: run_one_cycle threads the previous ran cycle's
    hypothesis cluster (from the ledger) into form_hypothesis, so a
    live ledger whose last cycle probed verification_failures rotates
    the next cycle to the second cluster's spec."""
    tasks = _mixed_failure_tasks()
    writer = FakeWriter()
    loop = make_loop(
        tmp_path, tasks, FakeBattery((0.5, 1.0, 1.0), (1.0, 1.0, 1.0)), writer
    )
    idle_dir = tmp_path / "idle"
    (idle_dir / "experiments.jsonl").write_text(
        json.dumps(
            {
                "ts": "2026-11-28T00:00:00+00:00",
                "status": "ran",
                "experiment_id": "exp_20261128000000_cli_todo",
                "spec_id": "cli_todo",
                "hypothesis": {
                    "cluster": "verification_failures",
                    "statement": "prior cycle",
                },
                "verdict": "DISCARD",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    report = await loop.run_one_cycle()
    assert report.status == "ran"
    assert report.spec_id == "library_roman"
    ledger = read_jsonl(idle_dir / "experiments.jsonl")
    assert len(ledger) == 2
    assert ledger[1]["hypothesis"]["cluster"] == "syntax_errors"
    assert "rotating" in ledger[1]["hypothesis"]["statement"]


async def test_run_one_cycle_rotation_skips_same_spec_runner_up(tmp_path):
    """TASK-P22-297 (slice 10): run_one_cycle threads the ledger's previous
    cluster into form_hypothesis; when the runner-up maps to the same spec
    as the dominant cluster, the cycle rotates to the next cluster whose
    spec differs instead of re-testing the same spec."""
    tasks = [
        make_task(TaskState.FAILED, "Verification failed: assert x"),
        make_task(TaskState.FAILED, "verification battery: check failed"),
        make_task(TaskState.FAILED, "Verification failed: assert y"),
        make_task(TaskState.FAILED, "something else entirely"),
        make_task(TaskState.FAILED, "another odd failure"),
        make_task(TaskState.FAILED, "ModuleNotFoundError: no module named x"),
        make_task(TaskState.COMPLETED),
    ]
    writer = FakeWriter()
    loop = make_loop(
        tmp_path, tasks, FakeBattery((0.5, 1.0, 1.0), (1.0, 1.0, 1.0)), writer
    )
    idle_dir = tmp_path / "idle"
    (idle_dir / "experiments.jsonl").write_text(
        json.dumps(
            {
                "ts": "2026-11-28T00:00:00+00:00",
                "status": "ran",
                "experiment_id": "exp_20261128000000_cli_todo",
                "spec_id": "cli_todo",
                "hypothesis": {
                    "cluster": "verification_failures",
                    "statement": "prior cycle",
                },
                "verdict": "DISCARD",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    report = await loop.run_one_cycle()
    assert report.status == "ran"
    assert report.spec_id == "api_items"
    ledger = read_jsonl(idle_dir / "experiments.jsonl")
    assert len(ledger) == 2
    assert ledger[1]["hypothesis"]["cluster"] == "missing_dependencies"
    assert "rotating" in ledger[1]["hypothesis"]["statement"]


def test_no_challenger_when_manifest_has_no_mutable_difference():
    spec = GoldenSpec(id="nonsense", goal="Zqx wobble frobnicate the gizmo")
    assert challenger_mutations(spec, ["main.py"]) == []


# ---------------------------------------------------------------------------
# Verdicts, champion registry, lessons
# ---------------------------------------------------------------------------


async def test_promote_updates_champion_and_lesson_stays_private(tmp_path):
    tasks = [make_task(TaskState.COMPLETED)]
    writer = FakeWriter()
    loop = make_loop(
        tmp_path, tasks, FakeBattery((0.5, 1.0, 1.0), (1.0, 1.0, 1.0)), writer
    )
    report = await loop.run_one_cycle()
    assert report.status == "ran"
    assert report.verdict == "PROMOTE"
    assert report.champion_composite == 75.0
    assert report.challenger_composite == 100.0

    champions = json.loads((tmp_path / "idle" / "champions.json").read_text())
    entry = champions[report.spec_id]
    assert entry["mutation"] != "forge_default"
    assert entry["composite"] == 100.0
    assert entry["experiment_id"] == report.experiment_id

    ledger = read_jsonl(tmp_path / "idle" / "experiments.jsonl")
    assert len(ledger) == 1
    assert ledger[0]["verdict"] == "PROMOTE"
    assert ledger[0]["hypothesis"]["bar"]  # the bar was declared in advance
    assert ledger[0]["champion"]["composite"] == 75.0
    assert ledger[0]["challenger"]["composite"] == 100.0

    # PROMOTE lesson: private section only, no universal copy.
    assert len(writer.calls) == 1
    assert writer.calls[0]["universal"] is False
    assert "PROMOTE" in writer.calls[0]["content"]
    lessons = read_jsonl(tmp_path / "idle" / "lessons.jsonl")
    assert lessons[0]["deliveries"] == {"private": True, "universal": None}


async def test_discard_keeps_champion_and_lesson_goes_universal(tmp_path):
    tasks = [make_task(TaskState.COMPLETED)]
    writer = FakeWriter()
    loop = make_loop(
        tmp_path, tasks, FakeBattery((0.5, 1.0, 1.0), (0.4, 1.0, 1.0)), writer
    )
    report = await loop.run_one_cycle()
    assert report.status == "ran"
    assert report.verdict == "DISCARD"
    assert not (tmp_path / "idle" / "champions.json").exists()

    # Failed experiment: private lesson AND a universal copy (rule R).
    assert len(writer.calls) == 2
    assert writer.calls[0]["universal"] is False
    assert writer.calls[1]["universal"] is True
    assert "DISCARD" in writer.calls[0]["content"]
    lessons = read_jsonl(tmp_path / "idle" / "lessons.jsonl")
    assert lessons[0]["deliveries"] == {"private": True, "universal": True}


async def test_test_regression_blocks_promotion_despite_higher_composite(tmp_path):
    tasks = [make_task(TaskState.COMPLETED)]
    loop = make_loop(
        tmp_path,
        tasks,
        # champion: tests perfect, manifest empty -> 70.0
        # challenger: composite 95.0 but generated tests regressed
        FakeBattery((1.0, 0.0, 1.0), (0.9, 1.0, 1.0)),
        FakeWriter(),
    )
    report = await loop.run_one_cycle()
    assert report.verdict == "DISCARD"
    assert "regressed" in report.reason
    assert not (tmp_path / "idle" / "champions.json").exists()


# ---------------------------------------------------------------------------
# Slice 6 (TASK-P22-250): a challenger that produced no scored project
# must never promote. Two failed arms tie at composite 0.0, and the
# speed tie-break would otherwise promote the faster failure and
# install an empty manifest as the spec's champion.
# ---------------------------------------------------------------------------


def _errored_arm(mutation: str, wall_seconds: float) -> ArmScore:
    return ArmScore(
        manifest=[],
        mutation=mutation,
        files_written=0,
        error="synthesis_failed: boom",
        wall_seconds=wall_seconds,
    )


def test_judge_never_promotes_a_faster_failed_challenger():
    champion = _errored_arm("forge_default", wall_seconds=10.0)
    challenger = _errored_arm("drop_readme", wall_seconds=5.0)
    assert champion.composite == challenger.composite == 0.0
    verdict, reason = IdleExperimentLoop._judge(champion, challenger)
    assert verdict == "DISCARD"
    assert "no scored project" in reason


def test_judge_discards_challenger_with_no_files_and_no_error():
    champion = ArmScore(
        manifest=["main.py"],
        mutation="forge_default",
        files_written=3,
        manifest_fraction=0.0,
        compile_fraction=0.0,
        test_fraction=0.0,
        wall_seconds=10.0,
    )
    challenger = ArmScore(
        manifest=[], mutation="drop_readme", files_written=0, wall_seconds=2.0
    )
    assert champion.composite == challenger.composite == 0.0
    verdict, reason = IdleExperimentLoop._judge(champion, challenger)
    assert verdict == "DISCARD"
    assert "no scored project" in reason


def test_judge_still_promotes_healthy_faster_challenger_on_tie():
    champion = ArmScore(
        manifest=["main.py"],
        mutation="forge_default",
        files_written=3,
        manifest_fraction=1.0,
        compile_fraction=1.0,
        test_fraction=1.0,
        wall_seconds=10.0,
    )
    challenger = ArmScore(
        manifest=["main.py"],
        mutation="drop_readme",
        files_written=3,
        manifest_fraction=1.0,
        compile_fraction=1.0,
        test_fraction=1.0,
        wall_seconds=5.0,
    )
    assert champion.composite == challenger.composite == 100.0
    verdict, reason = IdleExperimentLoop._judge(champion, challenger)
    assert verdict == "PROMOTE"
    assert "faster" in reason


def test_judge_promotes_healthy_challenger_over_broken_champion():
    champion = _errored_arm("forge_default", wall_seconds=10.0)
    challenger = ArmScore(
        manifest=["main.py"],
        mutation="drop_readme",
        files_written=3,
        manifest_fraction=1.0,
        compile_fraction=1.0,
        test_fraction=0.5,
        wall_seconds=8.0,
    )
    verdict, _reason = IdleExperimentLoop._judge(champion, challenger)
    assert verdict == "PROMOTE"


class FailingChallengerBattery:
    """Champion scores healthy; the challenger arm errors (synthesis
    failure) faster than the champion — the exact shape that used to
    promote through the speed tie-break."""

    def run_arm(self, spec: GoldenSpec, manifest: list[str], mutation: str) -> ArmScore:
        if mutation == "forge_default":
            return ArmScore(
                manifest=list(manifest),
                mutation=mutation,
                files_written=3,
                manifest_fraction=1.0,
                compile_fraction=1.0,
                test_fraction=1.0,
                tests_passed=10,
                tests_failed=0,
                wall_seconds=10.0,
            )
        return ArmScore(
            manifest=list(manifest),
            mutation=mutation,
            files_written=0,
            error="synthesis_failed: boom",
            wall_seconds=2.0,
        )


async def test_failed_challenger_arm_discards_and_keeps_champion(tmp_path):
    tasks = [make_task(TaskState.COMPLETED)]
    writer = FakeWriter()
    loop = make_loop(tmp_path, tasks, FailingChallengerBattery(), writer)
    report = await loop.run_one_cycle()
    assert report.status == "ran"
    assert report.verdict == "DISCARD"
    assert "no scored project" in report.reason
    assert not (tmp_path / "idle" / "champions.json").exists()
    ledger = read_jsonl(tmp_path / "idle" / "experiments.jsonl")
    assert len(ledger) == 1
    assert ledger[0]["verdict"] == "DISCARD"
    # Failed experiment: private lesson AND a universal copy (rule R).
    assert len(writer.calls) == 2
    assert writer.calls[1]["universal"] is True


# ---------------------------------------------------------------------------
# Slice 8 (TASK-P22-269): a challenger whose generated tests all failed
# must never promote — even over a broken champion. Slice 6 guarded "no
# scored project"; this closes the hole it left: an errored champion
# (composite 0.0) and a challenger that builds and compiles (composite
# 50.0) but fails every generated test promotes through the margin rule
# and installs a broken build as the spec's champion.
# ---------------------------------------------------------------------------


def _all_failed_challenger(mutation: str, wall_seconds: float) -> ArmScore:
    return ArmScore(
        manifest=["main.py"],
        mutation=mutation,
        files_written=3,
        manifest_fraction=1.0,
        compile_fraction=1.0,
        test_fraction=0.0,
        tests_passed=0,
        tests_failed=3,
        wall_seconds=wall_seconds,
    )


def test_judge_never_promotes_challenger_whose_tests_all_failed():
    champion = _errored_arm("forge_default", wall_seconds=10.0)
    challenger = _all_failed_challenger("drop_readme", wall_seconds=8.0)
    assert champion.composite == 0.0
    assert challenger.composite == 50.0
    verdict, reason = IdleExperimentLoop._judge(champion, challenger)
    assert verdict == "DISCARD"
    assert "all failed" in reason


def test_judge_still_promotes_challenger_with_no_tests_run():
    # No test signal at all (0 passed / 0 failed) is not a failure: the
    # guard fires only when tests ran and every one failed.
    champion = _errored_arm("forge_default", wall_seconds=10.0)
    challenger = ArmScore(
        manifest=["main.py"],
        mutation="drop_readme",
        files_written=3,
        manifest_fraction=1.0,
        compile_fraction=1.0,
        test_fraction=0.0,
        tests_passed=0,
        tests_failed=0,
        wall_seconds=8.0,
    )
    assert challenger.composite == 50.0
    verdict, _reason = IdleExperimentLoop._judge(champion, challenger)
    assert verdict == "PROMOTE"


class AllFailedChallengerBattery:
    """Champion arm errors; the challenger builds and compiles but its
    generated tests all fail — the exact shape that used to promote
    through the margin rule over a broken champion."""

    def run_arm(self, spec: GoldenSpec, manifest: list[str], mutation: str) -> ArmScore:
        if mutation == "forge_default":
            return _errored_arm(mutation, wall_seconds=10.0)
        return _all_failed_challenger(mutation, wall_seconds=8.0)


async def test_all_failed_challenger_arm_discards_and_keeps_champion(tmp_path):
    tasks = [make_task(TaskState.COMPLETED)]
    writer = FakeWriter()
    loop = make_loop(tmp_path, tasks, AllFailedChallengerBattery(), writer)
    report = await loop.run_one_cycle()
    assert report.status == "ran"
    assert report.verdict == "DISCARD"
    assert "all failed" in report.reason
    assert not (tmp_path / "idle" / "champions.json").exists()
    ledger = read_jsonl(tmp_path / "idle" / "experiments.jsonl")
    assert len(ledger) == 1
    assert ledger[0]["verdict"] == "DISCARD"
    # Failed experiment: private lesson AND a universal copy (rule R).
    assert len(writer.calls) == 2
    assert writer.calls[1]["universal"] is True


async def test_failed_delivery_stays_pending_and_is_retried(tmp_path):
    tasks = [make_task(TaskState.COMPLETED)]
    writer = FakeWriter(ok=False)
    loop = make_loop(
        tmp_path, tasks, FakeBattery((0.5, 1.0, 1.0), (1.0, 1.0, 1.0)), writer
    )
    report = await loop.run_one_cycle()
    assert report.status == "ran"
    lessons = read_jsonl(tmp_path / "idle" / "lessons.jsonl")
    assert lessons[0]["deliveries"]["private"] is False

    writer.ok = True
    assert loop.flush_pending_lessons() == 1
    lessons = read_jsonl(tmp_path / "idle" / "lessons.jsonl")
    assert lessons[0]["deliveries"]["private"] is True


# ---------------------------------------------------------------------------
# Lesson writer — the real fabric call shape
# ---------------------------------------------------------------------------


def test_fabric_writer_writes_procedural_type_to_the_right_sections():
    pytest.importorskip("mesh.memory_fabric")
    from mesh.memory_fabric import MemoryScope

    captured: list[dict] = []

    # Slice-2 C3 contract (disclosed update to this slice-1 test): the
    # writer delivers through record_and_confirm_cloud and counts a
    # lesson delivered only when the fabric reports Memora confirmed
    # it — a record()-only fabric can no longer confirm delivery (see
    # test_frg017_wiring_gates.py for the full C3 suite).
    class FakeFabric:
        def record_and_confirm_cloud(self, **kwargs):
            captured.append(kwargs)
            return object(), True

    writer = FabricLessonWriter(fabric=FakeFabric())
    assert writer.deliver("a lesson", {"experiment_id": "exp_x"}, universal=False) is True
    assert writer.deliver("a lesson", {"experiment_id": "exp_x"}, universal=True) is True

    private_call, universal_call = captured
    assert private_call["owner_agent"] == "FORGE"
    assert private_call["memory_type"] == "procedural"
    assert private_call["scope"] == MemoryScope.AGENT  # Forge's private section
    assert universal_call["scope"] == MemoryScope.UNIVERSAL  # every agent's section
    assert universal_call["memory_type"] == "procedural"


def test_fabric_writer_failure_is_a_pending_not_an_exception():
    class ExplodingFabric:
        def record_and_confirm_cloud(self, **kwargs):
            raise RuntimeError("memora unreachable")

    writer = FabricLessonWriter(
        fabric=ExplodingFabric(), max_attempts=1, backoff_seconds=0
    )
    assert writer.deliver("a lesson", {}, universal=False) is False


# ---------------------------------------------------------------------------
# The real battery against the real deterministic builder
# ---------------------------------------------------------------------------


def test_real_battery_scores_the_cli_golden_shape():
    spec = SPECS_BY_ID["cli_todo"]
    manifest = champion_manifest(spec)
    assert manifest  # Forge has a starting shape for its own golden goal
    battery = GoldenBattery(timeout_s=120)
    score = battery.run_arm(spec, manifest, "forge_default")
    assert score.error == ""
    assert score.files_written > 0
    assert score.manifest_fraction == 1.0
    assert score.compile_fraction == 1.0
    assert score.test_fraction > 0.9
    assert score.composite > 80.0

# ---------------------------------------------------------------------------
# Slice 9 — never re-test a DISCARDed shape (TASK-P22-287)
# ---------------------------------------------------------------------------


def _discard_row(mutation: str, champ_manifest: list[str], cluster: str | None,
                 spec_id: str = "cli_todo", verdict: str = "DISCARD") -> dict:
    return {
        "ts": "2026-11-28T00:00:00+00:00",
        "status": "ran",
        "experiment_id": f"exp_20261128000000_{spec_id}",
        "spec_id": spec_id,
        "hypothesis": {"cluster": cluster, "statement": "prior cycle"},
        "champion": {"manifest": list(champ_manifest), "mutation": "forge_default"},
        "challenger": {"manifest": [], "mutation": mutation},
        "verdict": verdict,
    }


def _verification_tasks() -> list[TaskEntity]:
    """Single-cluster verification mix: cli_todo, no rotation away."""
    return [
        make_task(TaskState.FAILED, "Verification failed: assert x"),
        make_task(TaskState.FAILED, "verification battery: check failed"),
        make_task(TaskState.COMPLETED),
    ]


def _seed_ledger(tmp_path: Path, rows: list[dict]) -> Path:
    idle_dir = tmp_path / "idle"
    idle_dir.mkdir(parents=True, exist_ok=True)
    (idle_dir / "experiments.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8"
    )
    return idle_dir


def test_discarded_mutations_matches_champion_and_cluster():
    """TASK-P22-287: only DISCARDs against the same spec, champion
    manifest and cluster count; PROMOTEs, other specs, other
    champions and other clusters re-open the shape."""
    champ = ["main.py", "README.md"]
    ledger = [
        _discard_row("drop_readme", champ, "verification_failures"),
        _discard_row("py_only", champ, "runtime_failures"),
        _discard_row("library_shape", ["other.py"], "verification_failures"),
        _discard_row("drop_readme", champ, "verification_failures",
                     spec_id="api_items"),
        _discard_row("py_only", champ, "verification_failures",
                     verdict="PROMOTE"),
        {"status": "skipped", "spec_id": "cli_todo"},
    ]
    assert discarded_mutations(
        ledger, "cli_todo", champ, "verification_failures"
    ) == {"drop_readme"}
    assert discarded_mutations(
        ledger, "cli_todo", champ, "runtime_failures"
    ) == {"py_only"}
    assert discarded_mutations(
        ledger, "cli_todo", ["new_champion.py"], "verification_failures"
    ) == set()
    assert discarded_mutations([], "cli_todo", champ, None) == set()


async def test_cycle_never_re_picks_a_discarded_shape(tmp_path):
    """TASK-P22-287: with one shape DISCARDed against the current
    champion+cluster, the cycle runs a different shape — plain
    rotation (prior_count=1) would re-pick the discarded one."""
    spec = SPECS_BY_ID["cli_todo"]
    champ = champion_manifest(spec)
    names = [n for n, _ in challenger_mutations(spec, champ)]
    assert len(names) >= 2
    discarded_name = names[1 % len(names)]  # the pre-fix rotation pick
    _seed_ledger(
        tmp_path,
        [_discard_row(discarded_name, champ, "verification_failures")],
    )
    battery = FakeBattery((0.5, 1.0, 1.0), (1.0, 1.0, 1.0))
    loop = make_loop(tmp_path, _verification_tasks(), battery, FakeWriter())
    report = await loop.run_one_cycle()
    assert report.status == "ran"
    assert report.spec_id == "cli_todo"
    assert battery.calls[0] == "forge_default"
    assert battery.calls[1] != discarded_name
    remaining = [n for n in names if n != discarded_name]
    assert battery.calls[1] == remaining[1 % len(remaining)]


async def test_cycle_skips_when_all_shapes_discarded(tmp_path):
    """TASK-P22-287: every catalogue shape DISCARDed against the
    current champion+cluster — the cycle skips with
    all_challenger_shapes_discarded and runs no arms, instead of
    burning a daily-cap slot re-proving banked lessons."""
    spec = SPECS_BY_ID["cli_todo"]
    champ = champion_manifest(spec)
    names = [n for n, _ in challenger_mutations(spec, champ)]
    assert names
    idle_dir = _seed_ledger(
        tmp_path,
        [_discard_row(n, champ, "verification_failures") for n in names],
    )
    battery = FakeBattery((0.5, 1.0, 1.0), (1.0, 1.0, 1.0))
    loop = make_loop(tmp_path, _verification_tasks(), battery, FakeWriter())
    report = await loop.run_one_cycle()
    assert report.status == "skipped"
    assert report.reason == "all_challenger_shapes_discarded"
    assert battery.calls == []
    ledger = read_jsonl(idle_dir / "experiments.jsonl")
    assert ledger[-1]["status"] == "skipped"
    assert ledger[-1]["reason"] == "all_challenger_shapes_discarded"
    assert ledger[-1]["discarded_mutations"] == sorted(names)


async def test_discarded_shape_reopens_when_cluster_changes(tmp_path):
    """TASK-P22-287: DISCARDs recorded under runtime_failures do not
    block shapes under verification_failures — the lesson's "until
    the underlying failure mix changes" is honoured."""
    spec = SPECS_BY_ID["cli_todo"]
    champ = champion_manifest(spec)
    names = [n for n, _ in challenger_mutations(spec, champ)]
    assert names
    _seed_ledger(
        tmp_path,
        [_discard_row(n, champ, "runtime_failures") for n in names],
    )
    battery = FakeBattery((0.5, 1.0, 1.0), (1.0, 1.0, 1.0))
    loop = make_loop(tmp_path, _verification_tasks(), battery, FakeWriter())
    report = await loop.run_one_cycle()
    assert report.status == "ran"
    assert battery.calls[1] in names


async def test_discarded_shape_reopens_after_promotion(tmp_path):
    """TASK-P22-287: DISCARDs against the old champion manifest do
    not block shapes once a PROMOTE installs a new champion."""
    spec = SPECS_BY_ID["cli_todo"]
    champ = champion_manifest(spec)
    names = [n for n, _ in challenger_mutations(spec, champ)]
    assert names
    idle_dir = _seed_ledger(
        tmp_path,
        [_discard_row(n, champ, "verification_failures") for n in names],
    )
    promoted = list(champ) + ["EXTRA.md"]
    assert challenger_mutations(spec, promoted)
    (idle_dir / "champions.json").write_text(
        json.dumps(
            {
                "cli_todo": {
                    "manifest": promoted,
                    "mutation": names[0],
                    "composite": 100.0,
                    "experiment_id": "exp_20261129000000_cli_todo",
                    "updated_at": "2026-11-29T00:00:00+00:00",
                }
            }
        ),
        encoding="utf-8",
    )
    battery = FakeBattery((0.5, 1.0, 1.0), (1.0, 1.0, 1.0))
    loop = make_loop(tmp_path, _verification_tasks(), battery, FakeWriter())
    report = await loop.run_one_cycle()
    assert report.status == "ran"
    assert battery.calls[0] == names[0]


# ---------------------------------------------------------------------------
# Slice 11 — skipped ledger rows are not measurements (TASK-P22-312)
# ---------------------------------------------------------------------------


async def test_cycle_rotation_ignores_skipped_ledger_rows(tmp_path):
    """TASK-P22-312 (slice 11): a skipped ledger row is not a test —
    it must not advance the challenger-mutation rotation. One ran
    cycle + one skipped cycle for cli_todo: the rotation counts the
    ran row only (prior_count=1 -> py_only), not both rows (2 ->
    drop_readme). The daily cap and the DISCARD filter already count
    ran rows only; prior_counts was the inconsistent one."""
    spec = SPECS_BY_ID["cli_todo"]
    champ = champion_manifest(spec)
    names = [n for n, _ in challenger_mutations(spec, champ)]
    assert names == ["drop_readme", "py_only"]
    _seed_ledger(
        tmp_path,
        [
            _discard_row("drop_readme", champ, "verification_failures",
                         verdict="PROMOTE"),
            {
                "ts": "2026-11-28T01:00:00+00:00",
                "status": "skipped",
                "reason": "all_challenger_shapes_discarded",
                "spec_id": "cli_todo",
            },
        ],
    )
    battery = FakeBattery((0.5, 1.0, 1.0), (1.0, 1.0, 1.0))
    loop = make_loop(tmp_path, _verification_tasks(), battery, FakeWriter())
    report = await loop.run_one_cycle()
    assert report.status == "ran"
    assert report.spec_id == "cli_todo"
    assert battery.calls[1] == "py_only"


async def test_cycle_least_tested_probe_ignores_skipped_ledger_rows(tmp_path):
    """TASK-P22-312 (slice 11): a skipped ledger row is not a test —
    it must not count toward the no-failure probe's least-tested
    tally. Two skipped rows for api_items + one ran row for cli_todo:
    the probe counts ran rows only, so api_items (0 ran) is the
    least-tested spec — not library_roman, which the inflated tally
    (api_items=2, cli_todo=1) would pick instead."""
    _seed_ledger(
        tmp_path,
        [
            {
                "ts": "2026-11-28T00:00:00+00:00",
                "status": "skipped",
                "reason": "all_challenger_shapes_discarded",
                "spec_id": "api_items",
            },
            {
                "ts": "2026-11-28T01:00:00+00:00",
                "status": "skipped",
                "reason": "all_challenger_shapes_discarded",
                "spec_id": "api_items",
            },
            _discard_row("drop_readme",
                         champion_manifest(SPECS_BY_ID["cli_todo"]),
                         "verification_failures", verdict="PROMOTE"),
        ],
    )
    battery = FakeBattery((0.5, 1.0, 1.0), (1.0, 1.0, 1.0))
    loop = make_loop(
        tmp_path, [make_task(TaskState.COMPLETED)], battery, FakeWriter()
    )
    report = await loop.run_one_cycle()
    assert report.status == "ran"
    assert report.spec_id == "api_items"

