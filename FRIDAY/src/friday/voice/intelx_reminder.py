"""Single-owner IntelX reminders. A private SQLite record coordinates local workers."""

import asyncio
import json
import os
import re
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path
from datetime import datetime, timedelta, timezone
from threading import Lock
from time import perf_counter
from urllib.parse import urlsplit
from uuid import uuid4

from friday.core.owner_time import OWNER_TZ, now_owner_tz
from friday.memory.proactive import ProactiveMemory, UserCommitment
from friday.workflows.signal_brief import read_recent_signals

_CLOCK = r"([01]?\d|2[0-3]):([0-5]\d)"
_CREATE = re.compile(r"intelx (\d{1,2}) (?:గురించి )?(రేపు|ఈరోజు) " + _CLOCK + r"కి గుర్తు చేయి")
_MOVE = re.compile(r"(?:దాన్ని |రిమైండర్ )?" + _CLOCK + r"కి మార్చు")
_RECALL = {"what is my intelx reminder", "when is my intelx reminder", "recall my intelx reminder"}


def utc(moment):
    return moment.astimezone(timezone.utc).isoformat()


class OwnerReminder:
    def __init__(self, path=None):
        self.path = path
        self.lock = Lock()
        self.memory = ProactiveMemory()
        self.item = None
        self.turns = []
        self.delivered = None

    @contextmanager
    def transaction(self):
        with self.lock:
            if self.path is None:
                yield
                return
            self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            if not self.path.exists():
                self.path.touch(mode=0o600, exist_ok=True)
            with closing(sqlite3.connect(self.path)) as db, db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("CREATE TABLE IF NOT EXISTS reminder (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)")
                row = db.execute("SELECT payload FROM reminder WHERE id=1").fetchone()
                self.memory.commitments.clear()
                self.item = None
                if row:
                    saved = json.loads(row[0])
                    self.title, self.source = saved["title"], saved["source"]
                    self.turns, self.delivered = saved["turns"], saved["delivered_at"]
                    due = datetime.fromisoformat(saved["due_at"]).astimezone(OWNER_TZ)
                    self.item = UserCommitment(
                        saved["id"], "IntelX", f"review {self.title}", due,
                        self.turns[0]["transcript"], created_at=self.turns[0]["at"]
                    )
                    self.memory.commitments.append(self.item)
                    if self.delivered:
                        self.item.status = "PROMPTED"
                yield
                if self.item:
                    payload = json.dumps(self.receipt(), ensure_ascii=False)
                    if not row or row[0] != payload:
                        db.execute("INSERT OR REPLACE INTO reminder VALUES (1, ?)", (payload,))

    def receipt(self):
        item = self.item
        return {
            "id": item.commitment_id,
            "source": self.source,
            "title": self.title,
            "due_at": utc(item.target_date),
            "turns": list(self.turns),
            "delivered_at": self.delivered,
        }

    def command(self, transcript, *, owner, consent):
        if not isinstance(transcript, str):
            return {"reply": "Expected a spoken command."}
        text = transcript.translate(str.maketrans("౦౧౨౩౪౫౬౭౮౯", "0123456789")).strip().lower().rstrip("?.!")
        move = _MOVE.fullmatch(text)
        if not (move or "intelx" in text and any(word in text for word in ("remind", "గుర్తు", "రిమైండర్"))):
            return None
        if owner is not True or consent is not True:
            return {"reply": "Owner authorization and consent required."}
        with self.transaction():
            now = now_owner_tz()
            create = _CREATE.fullmatch(text)
            item = self.item
            pending = item and item.status == "PENDING"
            if create and not pending:
                index, day, hour, minute = create.groups()
                signals = read_recent_signals(now=now)["signals"]
                if not 1 <= int(index) <= len(signals):
                    return {"reply": "No matching IntelX signal."}
                signal = signals[int(index) - 1]
                title, url = signal.get("title"), signal.get("url")
                if not (
                    isinstance(title, str)
                    and title.strip()
                    and isinstance(url, str)
                    and re.fullmatch(r"https?://[\w.-]+(?:/\S*)?", url)
                    and urlsplit(url).hostname
                ):
                    return {"reply": "No sourced IntelX signal."}
                day_date = now + timedelta(days=int(day == "రేపు"))
            elif move and pending:
                hour, minute = move.groups()
                day_date = item.target_date
            elif text in _RECALL or (create and pending):
                if not item:
                    return {"reply": "No IntelX reminder."}
                state = "Already sent" if self.delivered else "Scheduled"
                return {
                    "reply": f"{state} for {item.target_date:%Y-%m-%d %H:%M} IST to review {self.title} ({self.source}).",
                    "metadata": self.receipt(),
                }
            else:
                return {"reply": "Unable to apply that reminder command."}

            due = day_date.replace(hour=int(hour), minute=int(minute), second=0, microsecond=0)
            if due <= now:
                return {"reply": "Choose a future time in IST."}
            if create:
                self.title, self.source = title, url
                self.memory.commitments.clear()
                self.item = self.memory.record_commitment("IntelX", f"review {title}", due, transcript)
                self.item.commitment_id = f"intelx_{uuid4().hex}"
                self.turns = []
                self.delivered = None
            elif due != item.target_date:
                item.target_date = due
            else:
                return {"reply": "Time unchanged.", "metadata": self.receipt()}
            self.turns.append({"transcript": transcript, "at": utc(now), "due_at": utc(due)})
            return {"reply": f"Review {self.title} on {due:%Y-%m-%d at %H:%M} IST.", "metadata": self.receipt()}

    def release_failed_send(self, receipt):
        with self.transaction():
            if self.item and self.receipt() == receipt:
                self.delivered = None
                self.item.status = "PENDING"

    def poll(self, *, owner, consent):
        if owner is not True or consent is not True:
            return None
        with self.transaction():
            now = now_owner_tz()
            prompts = self.memory.check_pending_commitments(now)
            if prompts:
                self.delivered = utc(now)
                return {"type": "voice_reminder", "reply": prompts[0], "metadata": self.receipt()}
        return None


owner_reminder = OwnerReminder(Path(os.getenv(
    "FRIDAY_REMINDER_DB", str(Path.home() / ".friday" / "private" / "reminders.sqlite3")
)))


async def release_unsent_reminder(reminders, event):
    # Another disconnect/shutdown cancellation must not cancel a queued release.
    release = asyncio.create_task(asyncio.to_thread(reminders.release_failed_send, event["metadata"]))
    cancelled = False
    while not release.done():
        try:
            await asyncio.shield(release)
        except asyncio.CancelledError:
            cancelled = True
    release.result()
    if cancelled:
        raise asyncio.CancelledError


async def voice_events(socket, verified, reminders=owner_reminder):
    """Consume private commands here. Yield unrelated events to the normal router."""
    consent = False
    while True:
        if consent:
            # Cancelling the reader cannot stop a worker that is claiming a reminder.
            poll = asyncio.create_task(asyncio.to_thread(reminders.poll, owner=verified(), consent=consent))
            try:
                event = await asyncio.shield(poll)
            except asyncio.CancelledError:
                while not poll.done():
                    try:
                        await asyncio.shield(poll)
                    except asyncio.CancelledError:
                        continue
                event = poll.result()
                if event:
                    await release_unsent_reminder(reminders, event)
                raise
            if event:
                try:
                    await socket.send_json(event)
                except (Exception, asyncio.CancelledError):
                    await release_unsent_reminder(reminders, event)
                    raise
        try:
            data = await asyncio.wait_for(socket.receive_json(), timeout=1 if consent else None)
        except asyncio.TimeoutError:
            continue
        if data.get("type") not in ("voice_command", "command"):
            yield data
            continue
        consent = data.get("reminder_consent", consent) is True and verified()
        started = perf_counter()
        result = await asyncio.to_thread(reminders.command, data.get("command", ""), owner=verified(), consent=consent)
        if result is None:
            yield data
            continue
        if result.get("metadata") and verified():
            result.update(command=data["command"], latency_ms=int(1000 * (perf_counter() - started)))
        elif result.get("metadata"):
            result = {"reply": "Owner authorization and consent required."}
        await socket.send_json({"type": "voice_reply", **result})
