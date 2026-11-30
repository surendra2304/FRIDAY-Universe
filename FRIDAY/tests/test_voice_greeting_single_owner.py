"""TASK-VOI-014 — production greeting path: D5 + D8.

FRD-005 re-run #3 (run 20261116-120503, deploy blob-proven) failed the
greeting at +33.90 s participant clock despite VOI-013 being live, and
fired the greeting machinery three times. The journal (with
code.line.number) decomposes it:

- D5: the early greeting task launched at room-up correctly, but
  sess.start() executed on the same job loop through a page-fault
  storm (the production worker sits ~87% in swap: VmRSS 25 MB /
  VmSwap 166 MB) and the ready task got no effective loop time for
  ~21 s; the executor warm's discarded sync recall (21.0 s, fired by
  the replacement executor's prewarm AT job launch) competed on top.
  Fix: the ready path awaits the greeting's settlement (bounded,
  non-cancelling) BEFORE starting the session, and the warm loses
  its recall step + never starts while a job is live.
- D8: _greet_when_ready's layer 2 fired generate_reply
  UNCONDITIONALLY — its 30 s shield timed out while the fixed line
  was still playing, and the model spoke a second greeting 39 s
  after the user's first request. Fix: the fixed line is the ONE
  greeting owner; the model greeting survives only as the last
  resort when the line could not be played at all, and no greeting
  stack fires once the user has spoken.

TASK-P18-02 (2026-11-30) inverts the D8 priority: the generated
greeting is now primary (the recorded line was identical every
session — owner defect 1) and the shipped WAV survives only as the
dead-air fallback when the model greeting never materializes. The
one-greeting-owner rule and the user-spoke suppression are
unchanged; only which greeting fires first flips, and the tests
below pin the new order.

TASK-VOI-016 (2026-11-17) supersedes the D5 half of the fix above:
re-run #10d proved the settle-hold itself is a defect — it delayed
the session start by the greeting's whole stretched playback
(11.61 s of a 21.1 s join-to-hearing window) and a caller's first
sentence spoken in that window is dropped by construction. The
hold is removed: the session starts when the build resolves, and
the greeting waits at the session-listening gate instead (pinned
in test_voice_dead_input_voi016.py). The _await_greeting_settled
unit tests below stay: they pin the bounded non-cancelling wait
primitive's semantics, which VOI-016 retired from the ready path
but did not change. The D8 half (one greeting owner) is unchanged.
"""

import asyncio
import inspect
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from friday.voice import livekit_worker as w  # noqa: E402


@pytest.fixture(autouse=True)
def _reset_warm_state():
    w._EXECUTOR_WARM_LAST[0] = 0.0
    w._JOBS_ACTIVE[0] = 0
    yield
    w._EXECUTOR_WARM_LAST[0] = 0.0
    w._JOBS_ACTIVE[0] = 0


# ---------- _await_greeting_settled ----------

def test_settled_wait_none_task_is_settled():
    assert asyncio.run(w._await_greeting_settled(None)) is True


def test_settled_wait_fast_task():
    async def main():
        async def _quick():
            return None

        task = asyncio.ensure_future(_quick())
        return await w._await_greeting_settled(task, timeout_s=5.0)

    assert asyncio.run(main()) is True


def test_settled_wait_timeout_never_cancels_the_line():
    async def main():
        release = asyncio.Event()

        async def _slow_line():
            await release.wait()

        task = asyncio.ensure_future(_slow_line())
        settled = await w._await_greeting_settled(task, timeout_s=0.2)
        # The bound expired, the session would start anyway — and the
        # line task must still be alive (the backstop is concurrency,
        # never cancellation).
        assert settled is False
        assert not task.cancelled() and not task.done()
        release.set()
        await task
        return True

    assert asyncio.run(main()) is True


def test_settled_wait_failed_task_counts_as_settled():
    async def main():
        async def _boom():
            raise RuntimeError("line playback failed")

        task = asyncio.ensure_future(_boom())
        return await w._await_greeting_settled(task, timeout_s=5.0)

    assert asyncio.run(main()) is True


# ---------- entrypoint source shape: NO settle-hold before start ----------
# TASK-VOI-016 supersedes the VOI-014 shape this section originally
# pinned (settle awaited BEFORE `await _start(session, agent)`):
# re-run #10d proved the hold is the deaf-window defect. The session
# now starts the moment the build resolves; the greeting waits at
# the listening gate (test_voice_dead_input_voi016.py pins the gate
# and the watchdog's dead-input trigger).

def test_entrypoint_starts_session_without_the_greeting_settle_hold():
    src = inspect.getsource(w.entrypoint)
    start_at = src.index("await _start(session, agent)")
    launch_at = src.index('early_greeting["task"] = asyncio.ensure_future(')
    assert launch_at < start_at
    # The VOI-014 hold is gone from the entrypoint entirely: the
    # ready path never awaits the greeting's settlement.
    assert 'await _await_greeting_settled(early_greeting["task"])' not in src


def test_entrypoint_counts_the_job_active_for_the_warm_guard():
    src = inspect.getsource(w.entrypoint)
    assert "_JOBS_ACTIVE[0] += 1" in src
    assert "ctx.add_shutdown_callback(_voi014_job_finished)" in src


# ---------- D8: one greeting owner; TASK-P18-02 inverts the priority ----------

def _greet_src() -> str:
    src = inspect.getsource(w.entrypoint)
    greet_at = src.index("async def _greet_when_ready")
    close_at = src.index("async def _close_quietly")
    return src[greet_at:close_at]


def test_greet_when_ready_attempted_line_is_the_only_greeting():
    greet_src = _greet_src()
    attempted_at = greet_src.index('if greeting_state["attempted"]:')
    reply_at = greet_src.index("sess.generate_reply(user_input=_greeting_prompt)")
    # The attempted check returns before the model greeting can fire.
    assert attempted_at < reply_at
    assert "return" in greet_src[attempted_at:reply_at]


def test_greet_when_ready_user_spoke_blocks_every_greeting():
    greet_src = _greet_src()
    # The user-spoke gate is checked before the fallback line play AND
    # before the last-resort model greeting.
    assert greet_src.count('greeting_state.get("user_spoke")') >= 2
    first_gate = greet_src.index('greeting_state.get("user_spoke")')
    assert first_gate < greet_src.index("_play_fixed_line")
    assert first_gate < greet_src.index("sess.generate_reply(user_input=_greeting_prompt)")


def test_model_greeting_first_wav_only_as_dead_air_fallback():
    greet_src = _greet_src()
    reply_at = greet_src.index("sess.generate_reply(user_input=_greeting_prompt)")
    fallback_at = greet_src.index("VOICE generated greeting never materialized")
    play_at = greet_src.index('_play_fixed_line(ctx.room, "greeting")')
    delivered_at = greet_src.index("VOICE generated greeting delivered (model spoke)")
    # The generated greeting is requested first; a delivered model
    # greeting returns before the fallback can fire; the WAV plays
    # only after the model watch expires with nothing materialized.
    assert reply_at < delivered_at < fallback_at < play_at


# ---------- TASK-P18-02: _greeting_delivered watch ----------

def _turn(last_assistant_ts=0.0, spoke=False):
    return {
        "last_assistant_ts": last_assistant_ts,
        "spoke": spoke,
    }


def test_greeting_delivered_on_assistant_item():
    assert w._greeting_delivered(_turn(12.0), 10.0, False) is True


def test_greeting_delivered_on_agent_speaking():
    assert w._greeting_delivered(_turn(0.0, True), 0.0, False) is True


def test_greeting_not_delivered_on_silence():
    # No assistant item, no speech: the watch must keep waiting so
    # the dead-air fallback can fire.
    assert w._greeting_delivered(_turn(0.0), 0.0, False) is False


def test_greeting_not_delivered_by_a_stale_assistant_item():
    # The turn dict is shared across watchdog rebuilds: an assistant
    # item from BEFORE the greeting request must not certify it.
    assert w._greeting_delivered(_turn(10.0), 10.0, False) is False
    # Nor must speech that already happened before the request.
    assert w._greeting_delivered(_turn(0.0, True), 0.0, True) is False


def test_handlers_mark_user_spoke():
    src = inspect.getsource(w.entrypoint)
    # Transcription-final handler + user-item handler.
    assert src.count('greeting_state["user_spoke"] = True') == 2


# ---------- the defused warm ----------

def test_warm_steps_never_recall():
    assert "_owner_memory_lines" not in inspect.getsource(w._executor_warm_steps)


def test_warm_never_starts_while_a_job_is_live(monkeypatch):
    ran = []
    monkeypatch.setattr(w, "_executor_warm_steps", lambda: ran.append(1))
    w._JOBS_ACTIVE[0] = 1
    w._prewarm_job_executor(object())
    time.sleep(0.3)
    assert ran == []
    # And it fires again once no job is live.
    w._JOBS_ACTIVE[0] = 0
    w._prewarm_job_executor(object())
    deadline = time.time() + 5.0
    while not ran and time.time() < deadline:
        time.sleep(0.05)
    assert ran == [1]
