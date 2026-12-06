"""TASK-P22-118: Forge idle loop promotes a faster challenger on a tie.

The defect: ArmScore.composite caps at 100.0 (0.5 tests + 0.3 manifest
+ 0.2 compile, each fraction <= 1.0), and the promotion rule required
challenger >= champion + PROMOTION_MARGIN (2.0). Once a champion sits
at the ceiling, no challenger can ever clear the bar — the loop
DISCARDs forever and learns nothing. Proven live: both cycles so far
DISCARDed at 100.0 vs 100.0 while the challenger was strictly faster:

- 2026-11-23 (exp_20261123104439_cli_todo): champion 100.0 / 9.52 s,
  challenger (drop_readme) 100.0 / 6.0 s — 37% faster, DISCARDed.
- 2026-11-28 (exp_20261128150612_cli_todo): champion 100.0 / 13.24 s,
  challenger (py_only) 100.0 / 6.23 s — 53% faster, DISCARDed.

The fix: on a composite tie, the challenger promotes when it is at
least 20% faster (challenger wall <= TIEBREAK_SPEED_RATIO * champion
wall, ratio 0.8) — far above run-to-run wall-time noise and far below
those live speedups. The test-fraction regression guard stays first,
and the +2.0 margin bar is unchanged for non-ties.
"""

from __future__ import annotations

from app.improvement.idle_loop import (
    TIEBREAK_SPEED_RATIO,
    ArmScore,
    IdleExperimentLoop,
)


def arm(
    mutation: str,
    *,
    test: float = 1.0,
    manifest: float = 1.0,
    compile_: float = 1.0,
    wall: float = 10.0,
) -> ArmScore:
    return ArmScore(
        manifest=["main.py", "test_main.py"],
        mutation=mutation,
        files_written=2,
        manifest_fraction=manifest,
        compile_fraction=compile_,
        test_fraction=test,
        tests_passed=int(test * 11),
        tests_failed=int((1 - test) * 11),
        wall_seconds=wall,
    )


def judge(champion: ArmScore, challenger: ArmScore) -> tuple[str, str]:
    return IdleExperimentLoop._judge(champion, challenger)


def test_tiebreak_ratio_is_0_8():
    assert TIEBREAK_SPEED_RATIO == 0.8


# ---------------------------------------------------------------------------
# The two live cycles flip from DISCARD to PROMOTE
# ---------------------------------------------------------------------------


def test_live_cycle_nov23_flips_to_promote():
    # exp_20261123104439_cli_todo: champion 100.0 / 9.52 s, challenger
    # (drop_readme) 100.0 / 6.0 s — 37% faster.
    champion = arm("forge_default", wall=9.52)
    challenger = arm("drop_readme", wall=6.0)
    assert champion.composite == 100.0
    assert challenger.composite == 100.0
    verdict, reason = judge(champion, challenger)
    assert verdict == "PROMOTE"
    assert "tied on composite" in reason
    assert "strictly faster" in reason


def test_live_cycle_nov28_flips_to_promote():
    # exp_20261128150612_cli_todo: champion 100.0 / 13.24 s, challenger
    # (py_only) 100.0 / 6.23 s — 53% faster.
    champion = arm("forge_default", wall=13.24)
    challenger = arm("py_only", wall=6.23)
    assert champion.composite == 100.0
    assert challenger.composite == 100.0
    verdict, _reason = judge(champion, challenger)
    assert verdict == "PROMOTE"


# ---------------------------------------------------------------------------
# The margin guards against noise: a small speedup does not promote
# ---------------------------------------------------------------------------


def test_tie_below_speed_margin_discards():
    # 5% faster is below the 20% margin — noise, not a real speedup.
    champion = arm("forge_default", wall=10.0)
    challenger = arm("drop_readme", wall=9.5)
    verdict, _reason = judge(champion, challenger)
    assert verdict == "DISCARD"


def test_tie_slower_challenger_discards():
    champion = arm("forge_default", wall=6.0)
    challenger = arm("drop_readme", wall=9.0)
    verdict, _reason = judge(champion, challenger)
    assert verdict == "DISCARD"


def test_tie_equal_wall_discards():
    # Same speed is not strictly faster.
    champion = arm("forge_default", wall=10.0)
    challenger = arm("drop_readme", wall=10.0)
    verdict, _reason = judge(champion, challenger)
    assert verdict == "DISCARD"


def test_zero_champion_wall_discards():
    # Degenerate timing (champion wall 0) must not promote on a 0/0 tie.
    champion = arm("forge_default", wall=0.0)
    challenger = arm("drop_readme", wall=0.0)
    verdict, _reason = judge(champion, challenger)
    assert verdict == "DISCARD"


# ---------------------------------------------------------------------------
# The existing guards and bar are unchanged
# ---------------------------------------------------------------------------


def test_test_regression_still_discards_even_if_faster():
    # The test-fraction guard stays first: a faster challenger that
    # regresses the generated-test pass rate still discards.
    champion = arm("forge_default", test=1.0, wall=10.0)
    challenger = arm("drop_readme", test=0.9, wall=5.0)
    assert challenger.composite == 95.0
    verdict, reason = judge(champion, challenger)
    assert verdict == "DISCARD"
    assert "regressed the generated-test pass rate" in reason


def test_margin_bar_still_promotes_when_slower():
    # The +2.0 bar is unchanged: a challenger that beats the champion
    # by >= 2.0 promotes even when it is slower (speed is only a
    # tie-break, never a substitute for the margin).
    champion = arm("forge_default", test=0.9, wall=10.0)
    challenger = arm("drop_readme", test=1.0, wall=12.0)
    assert champion.composite == 95.0
    assert challenger.composite == 100.0
    verdict, _reason = judge(champion, challenger)
    assert verdict == "PROMOTE"


def test_below_margin_discards_even_if_faster():
    # Not a tie and below the +2.0 bar: a faster challenger still
    # discards. The tie-break requires an exact composite tie.
    champion = arm("forge_default", test=1.0, wall=10.0)
    challenger = arm("drop_readme", test=0.98, wall=5.0)
    assert challenger.composite == 99.0
    verdict, _reason = judge(champion, challenger)
    assert verdict == "DISCARD"


# ---------------------------------------------------------------------------
# The tie-break applies at any tie, not only at the ceiling
# ---------------------------------------------------------------------------


def test_non_ceiling_tie_promotes_when_faster():
    # 90.0 vs 90.0 (test 0.8, manifest 1.0, compile 1.0) with the
    # challenger 30% faster: equal quality, speed decides.
    champion = arm("forge_default", test=0.8, wall=10.0)
    challenger = arm("drop_readme", test=0.8, wall=7.0)
    assert champion.composite == 90.0
    assert challenger.composite == 90.0
    verdict, _reason = judge(champion, challenger)
    assert verdict == "PROMOTE"
