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
    assert delivery["metadata"]["delivered_at"] == second["due_at"]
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
    voice.OwnerReminder(db).release_failed_send(delivery["metadata"])
    assert len(connect(voice.OwnerReminder(db), READ)) == 2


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


def test_second_cancellation_does_not_discard_queued_release(session, tmp_path, monkeypatch):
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
        release_queued, allow_release = asyncio.Event(), asyncio.Event()
        to_thread = asyncio.to_thread

        async def delayed_thread(func, *args, **kwargs):
            if func.__name__ == "release_failed_send":
                release_queued.set()
                await allow_release.wait()
            return await to_thread(func, *args, **kwargs)

        class CancellingReminder(voice.OwnerReminder):
            def poll(self, **kwargs):
                event = super().poll(**kwargs)
                loop.call_soon_threadsafe(reader.cancel)
                return event

        with monkeypatch.context() as patch:
            patch.setattr(voice.asyncio, "to_thread", delayed_thread)
            events = voice.voice_events(Socket(), lambda: True, CancellingReminder(db))
            reader = asyncio.create_task(anext(events))
            await asyncio.wait_for(release_queued.wait(), 2)
            reader.cancel()
            allow_release.set()
            with pytest.raises(asyncio.CancelledError):
                await asyncio.wait_for(reader, 2)

    asyncio.run(run())
    assert sent == ["voice_reply"]
    (delivery,) = [e for e in connect(voice.OwnerReminder(db), READ) if e["type"] == "voice_reminder"]
    assert delivery["metadata"]["id"] == created["id"]
    assert len(connect(voice.OwnerReminder(db), READ)) == 1
