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
_CREATE = re.compile(r"intelx (\d{1,2}) (?:గురించి )?(రేపు|ఈరోజు|today|tomorrow) " + _CLOCK + r"కి గుర్తు చేయి")
_MOVE = re.compile(r"(?:దాన్ని |రిమైండర్ )?" + _CLOCK + r"కి మార్చు")
_RECALL = {
    "what is my intelx reminder", "when is my intelx reminder", "recall my intelx reminder",
    "నా intelx రిమైండర్ ఎప్పుడు", "నా intelx reminder ఎప్పుడు",
}
_EN_CREATE = re.compile(
    r"remind me about intelx ([0-9]{1,2}) (today|tomorrow|ఈరోజు|రేపు) (?:at )?" + _CLOCK
)
_EN_MOVE = re.compile(r"(?:move|change) (?:my |the )?intelx reminder to " + _CLOCK)
_MERIDIEM = re.compile(r"(?<![\w:])(0?[1-9]|1[0-2])(?::([0-5][0-9]))?\s*([ap])\.?m\.?(?=$|\s*కి )")
_TELUGU_PERIOD = re.compile(
    r"(?<!\S)(ఉదయం|సాయంత్రం) (0?[1-9]|1[01])(?::([0-5][0-9]))?(?=\s*కి )"
)


def _period_clock(match):
    hour = int(match[2]) + (12 if match[1] == "సాయంత్రం" else 0)
    return f"{hour:02d}:{match[3] or '00'}"


def _normalize_clock(match):
    hour = int(match[1]) % 12 + (12 if match[3] == "p" else 0)
    return f"{hour:02d}:{match[2] or '00'}"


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
        self.claim = None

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
                    self.claim = saved.get("claim")
                    self.turns, self.delivered = saved["turns"], saved["delivered_at"]
                    due = datetime.fromisoformat(saved["due_at"]).astimezone(OWNER_TZ)
                    self.item = UserCommitment(
                        saved["id"], "IntelX", f"review {self.title}", due,
                        self.turns[0]["transcript"], created_at=self.turns[0]["at"]
                    )
                    self.memory.commitments.append(self.item)
                    if self.delivered or self.claim:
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
            "claim": self.claim,
        }

    def command(self, transcript, *, owner, consent):
        if not isinstance(transcript, str):
            return {"reply": "Expected a spoken command."}
        text = transcript.translate(str.maketrans("౦౧౨౩౪౫౬౭౮౯", "0123456789")).strip().lower().rstrip("?.!")
        text, has_meridiem = _MERIDIEM.subn(_normalize_clock, " ".join(text.split()))
        if not has_meridiem:  # Never reinterpret a conflicting AM/PM as a Telugu period.
            text = _TELUGU_PERIOD.sub(_period_clock, text)
        text = re.sub(r"(?<=\d) కి ", "కి ", text)
        move = _MOVE.fullmatch(text) or _EN_MOVE.fullmatch(text)
        if not (move or "intelx" in text and any(word in text for word in ("remind", "గుర్తు", "రిమైండర్"))):
            return None
        if owner is not True or consent is not True:
            return {"reply": "Owner authorization and consent required."}
        with self.transaction():
            now = now_owner_tz()
            create = _CREATE.fullmatch(text) or _EN_CREATE.fullmatch(text)
            item = self.item
            if item and self.claim:
                return {"reply": "Delivery pending.", "metadata": self.receipt()}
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
                day_date = now + timedelta(days=int(day in ("రేపు", "tomorrow")))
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

    def _matches_claim(self, receipt):
        return self.item and self.claim and self.claim == receipt.get("claim") and (
            self.item.commitment_id == receipt.get("id")
        )

    def confirm_send(self, receipt):
        with self.transaction():
            if self._matches_claim(receipt):
                self.delivered = utc(now_owner_tz())
                self.claim = None

    def release_failed_send(self, receipt):
        with self.transaction():
            if self._matches_claim(receipt):
                self.claim = None
                self.item.status = "PENDING"

    def poll(self, *, owner, consent):
        if owner is not True or consent is not True:
            return None
        with self.transaction():
            now = now_owner_tz()
            if self.item and self.claim:
                if now - datetime.fromisoformat(self.claim["at"]) < timedelta(seconds=60):
                    return None
                self.claim = None
                self.item.status = "PENDING"
            prompts = self.memory.check_pending_commitments(now)
            if prompts:
                self.claim = {"at": utc(now), "token": uuid4().hex}
                metadata = self.receipt()
                return {"type": "voice_reminder", "reply": prompts[0], "metadata": metadata}
        return None


owner_reminder = OwnerReminder(Path(os.getenv(
    "FRIDAY_REMINDER_DB", str(Path.home() / ".friday" / "private" / "reminders.sqlite3")
)))


async def voice_events(socket, verified, reminders=owner_reminder):
    """Consume private commands here. Yield unrelated events to the normal router."""
    consent = False
    while True:
        if consent and verified() is not True:
            consent = False
        if consent:
            # Cancelling the reader cannot stop a worker that is claiming a reminder.
            poll = asyncio.create_task(asyncio.to_thread(reminders.poll, owner=True, consent=consent))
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
                    await asyncio.to_thread(reminders.release_failed_send, event["metadata"])
                raise
            if verified() is not True:
                consent = False
            if event and not consent:
                await asyncio.to_thread(reminders.release_failed_send, event["metadata"])
                event = None
            if event:
                try:
                    await asyncio.wait_for(socket.send_json(event), timeout=30)
                except (Exception, asyncio.CancelledError):
                    await asyncio.to_thread(reminders.release_failed_send, event["metadata"])
                    raise
                # The socket write succeeded. Cancelling a queued executor job
                # here would permit another delivery when the claim expires.
                confirmation = asyncio.create_task(
                    asyncio.to_thread(reminders.confirm_send, event["metadata"])
                )
                try:
                    await asyncio.shield(confirmation)
                except asyncio.CancelledError:
                    while not confirmation.done():
                        try:
                            await asyncio.shield(confirmation)
                        except asyncio.CancelledError:
                            continue
                    confirmation.result()
                    raise
        try:
            data = await asyncio.wait_for(socket.receive_json(), timeout=1 if consent else None)
        except asyncio.TimeoutError:
            continue
        if not isinstance(data, dict):
            consent = False
            continue
        if data.get("type") == "reminder_consent":
            consent = data.get("enabled") is True and verified() is True
            await socket.send_json({"type": "reminder_consent", "enabled": consent})
            continue
        # Any explicit revocation takes effect before yielding to the router.
        # Telemetry can revoke, but never grant, reminder permission.
        if "reminder_consent" in data and data["reminder_consent"] is not True:
            consent = False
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
