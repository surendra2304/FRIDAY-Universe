import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

import pytest

from friday.voice import intelx_reminder as voice
from friday.workflows.signal_brief import ENVELOPE_SCHEMA

CREATE = "IntelX 1 గురించి రేపు 09:00కి గుర్తు చేయి"
MOVE = "దాన్ని ౧౦:౩౦కి మార్చు"
READ = "What is my IntelX reminder?"
START = datetime.fromisoformat("2030-01-01T08:00:00+05:30")


@pytest.fixture
def session(tmp_path, monkeypatch):
    clock = [START]
    monkeypatch.setattr(voice, "now_owner_tz", lambda: clock[0])
    path = tmp_path / "watch.jsonl"
    monkeypatch.setenv("INTELX_WATCH_OUTBOX_PATH", str(path))
    monkeypatch.setenv("INTELX_WATCH_INSTANT_OUTBOX_PATH", str(tmp_path / "missing"))
    path.write_text(
        json.dumps(
            dict(
                schema=ENVELOPE_SCHEMA, fired_at=START.isoformat(), title="Moon report", url="https://example.org/moon"
            )
        )
    )
    return voice.OwnerReminder(), clock, path


def connect(memory, command, owner=True, consent=True):
    sent = []
    frames = iter(
        [dict(type="voice_command", command=command, reminder_consent=consent, owner=True), dict(type="stop")]
    )

    class Socket:
        async def receive_json(self):
            return next(frames)

        async def send_json(self, event):
            sent.append(event)

    assert asyncio.run(anext(voice.voice_events(Socket(), lambda: owner, memory))) == {"type": "stop"}
    return sent


def test_resume(session):
    memory, clock, path = session
    first = connect(memory, CREATE)[0]["metadata"]
    path.unlink()
    clock[0] += timedelta(minutes=5)
    second = connect(memory, MOVE)[0]["metadata"]
    assert first["id"] == second["id"]
    assert first["turns"] == second["turns"][:1]
    assert second["turns"] == [
        dict(transcript=CREATE, at="2030-01-01T02:30:00+00:00", due_at="2030-01-02T03:30:00+00:00"),
        dict(transcript=MOVE, at="2030-01-01T02:35:00+00:00", due_at="2030-01-02T05:00:00+00:00"),
    ]
    clock[0] = START + timedelta(days=1, hours=1)
    assert len(connect(memory, READ)) == 1
    clock[0] += timedelta(minutes=90)
    for cmd in [CREATE, MOVE, READ]:
        for owner, consent in [(False, True), (True, False), (True, "true")]:
            assert connect(memory, cmd, owner, consent) == [
                {"type": "voice_reply", "reply": "Owner authorization and consent required."}
            ]
    with ThreadPoolExecutor(8) as pool:
        events = sum(pool.map(lambda _: connect(memory, READ), range(64)), [])
    (delivery,) = [e for e in events if e["type"] == "voice_reminder"]
    assert delivery["metadata"]["delivered_at"] is None
    assert delivery["metadata"]["claim"]["at"] == second["due_at"]
    assert memory.receipt()["delivered_at"] == second["due_at"]
    assert "moon report" in delivery["reply"]
    (recall,) = connect(memory, READ)
    assert recall["reply"] == "Already sent for 2030-01-02 10:30 IST to review Moon report (https://example.org/moon)."
    assert len(memory.memory.commitments) == 1


def test_duplicate_turns(session):
    memory, _, _ = session
    with ThreadPoolExecutor(8) as pool:
        for command in [CREATE, MOVE]:
            results = list(pool.map(lambda _: connect(memory, command), range(32)))
            assert len({r[0]["metadata"]["id"] for r in results}) == 1
    assert len(memory.turns) == 2
    assert len(memory.memory.commitments) == 1


def test_missing_source(session):
    memory, _, path = session
    path.unlink()
    assert "No matching" in connect(memory, CREATE)[0]["reply"]
    assert not memory.memory.commitments


def test_idle_socket(session):
    memory, clock, _ = session
    sent = []

    class Socket:
        async def receive_json(self):
            if not sent:
                return dict(type="voice_command", command=CREATE, reminder_consent=True)
            if len(sent) == 1:
                clock[0] += timedelta(days=1, hours=1)
                await asyncio.sleep(5)
            return dict(type="command", command="hello")

        async def send_json(self, event):
            sent.append(event)

    async def run():
        events = voice.voice_events(Socket(), lambda: True, memory)
        assert await asyncio.wait_for(anext(events), 3) == dict(type="command", command="hello")

    asyncio.run(run())
    assert [e["type"] for e in sent] == ["voice_reply", "voice_reminder"]


def test_persistent_workers(session, tmp_path):
    _, clock, _ = session
    db = tmp_path / "private" / "owner.db"
    first = connect(voice.OwnerReminder(db), CREATE)[0]["metadata"]
    moved = connect(voice.OwnerReminder(db), MOVE)[0]["metadata"]
    assert first["id"] == moved["id"]
    assert db.stat().st_mode & 0o077 == 0
    clock[0] += timedelta(days=1, hours=3)
    with ThreadPoolExecutor(8) as pool:
        events = sum(pool.map(lambda _: connect(voice.OwnerReminder(db), READ), range(32)), [])
    (delivery,) = [e for e in events if e["type"] == "voice_reminder"]
    assert delivery["metadata"]["turns"] == moved["turns"]
    assert len(connect(voice.OwnerReminder(db), READ)) == 1
    # A late failure cannot re-open a confirmed delivery.
    voice.OwnerReminder(db).release_failed_send(delivery["metadata"])
    assert len(connect(voice.OwnerReminder(db), READ)) == 1


def test_failed_send_retries_after_reconnect(session, tmp_path):
    _, clock, _ = session
    db = tmp_path / "owner.db"
    connect(voice.OwnerReminder(db), CREATE)
    clock[0] += timedelta(days=1, hours=3)

    class DroppedSocket:
        async def receive_json(self):
            return dict(type="command", command=READ, reminder_consent=True)

        async def send_json(self, event):
            if event["type"] == "voice_reminder":
                raise ConnectionError("socket dropped")

    with pytest.raises(ConnectionError):
        asyncio.run(anext(voice.voice_events(DroppedSocket(), lambda: True, voice.OwnerReminder(db))))
    assert len(connect(voice.OwnerReminder(db), READ)) == 2
    assert len(connect(voice.OwnerReminder(db), READ)) == 1


def test_cancel_during_poll_retries_after_reconnect(session, tmp_path):
    _, clock, _ = session
    db = tmp_path / "owner.db"
    created = connect(voice.OwnerReminder(db), CREATE)[0]["metadata"]
    clock[0] += timedelta(days=1, hours=3)
    sent = []

    class Socket:
        async def receive_json(self):
            return dict(type="command", command=READ, reminder_consent=True)

        async def send_json(self, event):
            sent.append(event["type"])

    async def run():
        loop = asyncio.get_running_loop()

        class CancellingReminder(voice.OwnerReminder):
            def poll(self, **kwargs):
                event = super().poll(**kwargs)
                # Queue cancellation before the worker can publish its result.
                loop.call_soon_threadsafe(reader.cancel)
                return event

        events = voice.voice_events(Socket(), lambda: True, CancellingReminder(db))
        reader = asyncio.create_task(anext(events))
        with pytest.raises(asyncio.CancelledError):
            await reader

    asyncio.run(run())
    assert sent == ["voice_reply"]
    (delivery,) = [e for e in connect(voice.OwnerReminder(db), READ) if e["type"] == "voice_reminder"]
    assert delivery["metadata"]["id"] == created["id"]
    assert len(connect(voice.OwnerReminder(db), READ)) == 1


def test_process_exit_before_socket_send(session, tmp_path):
    import subprocess
    from pathlib import Path
    import sys

    _, clock, _ = session
    db = tmp_path / "crash.db"
    created = connect(voice.OwnerReminder(db), CREATE)[0]["metadata"]
    clock[0] += timedelta(days=1, hours=3)
    code = """
import os, sys, json
sys.path.insert(0, sys.argv[3])
from pathlib import Path
from datetime import datetime
from friday.voice import intelx_reminder as voice
voice.now_owner_tz = lambda: datetime.fromisoformat(sys.argv[2])
event = voice.OwnerReminder(Path(sys.argv[1])).poll(owner=True, consent=True)
print(json.dumps(event["metadata"]), flush=True)
os._exit(0)
"""
    stale = json.loads(subprocess.check_output([sys.executable, "-c", code, str(db), clock[0].isoformat(), str(Path(voice.__file__).resolve().parents[2])]))
    worker = voice.OwnerReminder(db)
    assert worker.poll(owner=True, consent=True) is None
    clock[0] += timedelta(seconds=61)
    assert worker.poll(owner=False, consent=True) is None
    retry = worker.poll(owner=True, consent=True)
    assert retry and retry["metadata"]["id"] == created["id"]
    worker.release_failed_send(stale)
    assert worker.poll(owner=True, consent=True) is None
    worker.confirm_send(stale)
    clock[0] += timedelta(seconds=61)
    latest = worker.poll(owner=True, consent=True)
    assert latest
    worker.confirm_send(latest["metadata"])
    clock[0] += timedelta(seconds=61)
    assert voice.OwnerReminder(db).poll(owner=True, consent=True) is None


def test_owner_revocation_during_reservation(session):
    memory, clock, _ = session
    connect(memory, CREATE)
    clock[0] += timedelta(days=1, hours=3)
    authorized = [True]
    original = memory.poll

    def revoke(**kwargs):
        result = original(**kwargs)
        authorized[0] = False
        return result

    memory.poll = revoke
    frames = iter([dict(type="command", command=READ, reminder_consent=True), dict(type="stop")])

    class Socket:
        async def receive_json(self):
            return next(frames)

        async def send_json(self, event):
            assert event["type"] != "voice_reminder"

    asyncio.run(anext(voice.voice_events(Socket(), lambda: authorized[0], memory)))
    assert original(owner=True, consent=True)


@pytest.mark.parametrize("phrase,hour,minute", [
    ("Remind me about IntelX 1 tomorrow at 12 AM", 0, 0),
    ("Remind me about IntelX 1 tomorrow at 12:15 p.m.", 12, 15),
    ("Remind me about IntelX ౧ రేపు at ౭:౩౦ PM", 19, 30),
    ("IntelX 1 గురించి tomorrow 19:45కి గుర్తు చేయి", 19, 45),
])
def test_mixed_language_reminder_roundtrip(session, phrase, hour, minute):
    memory, _, _ = session
    assert "metadata" not in connect(memory, phrase, owner=False)[0]
    assert "metadata" not in connect(memory, phrase, consent=False)[0]
    assert memory.item is None
    record = connect(memory, phrase)[0]["metadata"]
    assert memory.item.target_date == START.replace(day=2, hour=hour, minute=minute)
    moved = connect(memory, "Move my IntelX reminder to 8:05 PM")[0]["metadata"]
    assert memory.item.target_date == START.replace(day=2, hour=20, minute=5)
    recall = connect(memory, "నా IntelX రిమైండర్ ఎప్పుడు?")[0]["metadata"]
    assert record["id"] == moved["id"] == recall["id"]
    assert recall["turns"][0]["transcript"] == phrase


@pytest.mark.parametrize("clock", ["7", "13 PM", "00 AM", "24:01", "11:75 AM", "8 AM PST"])
def test_invalid_time_never_schedules(session, clock):
    memory, _, _ = session
    response = connect(memory, f"Remind me about IntelX 1 tomorrow at {clock}")[0]
    assert "metadata" not in response
    assert memory.item is None


@pytest.mark.parametrize("owner,flag,enabled", [
    (True, True, True), (False, True, False), (True, "true", False),
    (True, 1, False), (True, False, False),
])
def test_consent_frame_without_command(session, owner, flag, enabled):
    memory, clock, _ = session
    connect(memory, CREATE)
    clock[0] += timedelta(days=2)
    frames = iter([{"type": "reminder_consent", "enabled": flag}, {"type": "stop"}])
    sent = []

    class Socket:
        async def receive_json(self):
            return next(frames)

        async def send_json(self, event):
            sent.append(event)

    assert asyncio.run(anext(voice.voice_events(Socket(), lambda: owner, memory))) == {"type": "stop"}
    assert sent[0] == {"type": "reminder_consent", "enabled": enabled}
    assert [e["type"] for e in sent[1:]] == (["voice_reminder"] if enabled else [])
    assert len(memory.turns) == 1


def test_revocation_on_noncommand_frame_prevents_due_delivery(session):
    memory, clock, _ = session
    connect(memory, CREATE)
    sent = []
    frames = iter([{"type": "reminder_consent", "enabled": True},
                   {"type": "telemetry", "reminder_consent": False}, {"type": "stop"}])

    class Socket:
        async def receive_json(self):
            return next(frames)

        async def send_json(self, event):
            sent.append(event)

    async def run():
        events = voice.voice_events(Socket(), lambda: True, memory)
        assert (await anext(events))["type"] == "telemetry"
        clock[0] += timedelta(days=2)
        assert (await anext(events))["type"] == "stop"
        await events.aclose()

    asyncio.run(run())
    assert sent == [{"type": "reminder_consent", "enabled": True}]
    assert memory.poll(owner=True, consent=True)


def test_idle_owner_loss_requires_fresh_consent(session):
    memory, clock, _ = session
    connect(memory, CREATE)
    owner = True
    sent = []

    class Socket:
        async def receive_json(self):
            return {"type": "reminder_consent", "enabled": True} if not sent else {"type": "ping"}

        async def send_json(self, event):
            sent.append(event)

    async def run():
        nonlocal owner
        stream = voice.voice_events(Socket(), lambda: owner, memory)
        await anext(stream)
        owner = False
        await anext(stream)
        clock[0] += timedelta(days=2)
        owner = True
        await anext(stream)
        await stream.aclose()

    asyncio.run(run())
    assert not any(e["type"] == "voice_reminder" for e in sent)
    assert memory.poll(owner=True, consent=True)


@pytest.mark.parametrize("phrase,hour,minute", [
    ("ఉదయం ౭ కి", 7, 0),
    ("సాయంత్రం 6:35కి", 18, 35),
    ("7:15 PM కి", 19, 15),
    ("౧౨ a.m.కి", 0, 0),
])
def test_period_survives_reconnect(session, tmp_path, phrase, hour, minute):
    db = tmp_path / "period.sqlite3"
    memory = voice.OwnerReminder(db)
    command = f"IntelX ౧ గురించి రేపు {phrase} గుర్తు చేయి"
    assert "metadata" not in connect(memory, command, owner=False)[0]
    assert "metadata" not in connect(memory, command, consent=False)[0]
    created = connect(memory, command)[0]["metadata"]
    resumed = voice.OwnerReminder(db)
    assert connect(resumed, READ)[0]["metadata"]["id"] == created["id"]
    assert resumed.item.target_date == START.replace(day=2, hour=hour, minute=minute)
    moved = connect(resumed, "దాన్ని సాయంత్రం ౭ కి మార్చు")[0]["metadata"]
    assert moved["id"] == created["id"]
    assert resumed.item.target_date == START.replace(day=2, hour=19, minute=0)


@pytest.mark.parametrize("phrase", ["ఉదయం 12", "సాయంత్రం 13", "ఉదయం 7 PM", "సాయంత్రం 7 AM", "7:60 AM", "7"])
def test_ambiguous_telugu_clock_keeps_pending_time(session, phrase):
    memory, _, _ = session
    created = connect(memory, CREATE)[0]["metadata"]
    memory.command(f"దాన్ని {phrase}కి మార్చు", owner=True, consent=True)
    assert memory.receipt() == created


def test_cancel_after_send_waits_for_confirmation(session, tmp_path, monkeypatch):
    _, clock, _ = session
    db = tmp_path / "confirmed.sqlite3"
    memory = voice.OwnerReminder(db)
    connect(memory, CREATE)
    clock[0] += timedelta(days=2)
    real_thread = asyncio.to_thread
    sent = []

    class Socket:
        async def receive_json(self):
            return {"type": "reminder_consent", "enabled": True}

        async def send_json(self, event):
            if event["type"] == "voice_reminder":
                sent.append(event)
                clock[0] += timedelta(seconds=2)

    async def run():
        queued, resume = asyncio.Event(), asyncio.Event()

        async def delayed(fn, *args, **kwargs):
            if fn == memory.confirm_send:
                queued.set()
                await resume.wait()
            return await real_thread(fn, *args, **kwargs)

        monkeypatch.setattr(asyncio, "to_thread", delayed)
        stream = voice.voice_events(Socket(), lambda: True, memory)
        reader = asyncio.create_task(anext(stream))
        await asyncio.wait_for(queued.wait(), 3)
        for _ in range(2):
            reader.cancel()
            await asyncio.sleep(0)
        resume.set()
        with pytest.raises(asyncio.CancelledError):
            await asyncio.wait_for(reader, 3)

    asyncio.run(run())
    confirmed = voice.utc(clock[0])
    clock[0] += timedelta(seconds=61)
    assert voice.OwnerReminder(db).poll(owner=True, consent=True) is None
    assert memory.receipt()["delivered_at"] == confirmed
    assert len(sent) == 1
    assert sent[0]["metadata"]["delivered_at"] is None
