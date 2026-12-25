"""A session-local call control capability; no caller-selected room or biometric data."""
import asyncio
import logging
import re
import unicodedata
import time
from typing import Any, Callable


_log = logging.getLogger(__name__)


def _normalized(text: str) -> str:
    return " ".join(text.casefold().split())


def is_clear_call_end(text: str) -> bool:
    """Conservative complete-turn grammar; uncertain intent never auto-closes."""
    if not isinstance(text, str) or not text.strip() or len(text) > 400:
        return False
    # Preserve internal quotation/conditions. Only trailing sentence
    # punctuation and harmless direct-address/politeness are normalized.
    raw = _normalized(unicodedata.normalize("NFC", text))
    if raw.endswith("?") and not re.match(r"^(?:(?:hey )?friday[, ]+)?(?:can|could|would|will) you ", raw):
        return False
    t = raw.rstrip(".!? ")
    if any(mark in t for mark in ('"', '“', '”', '«', '»', ';', ':')):
        return False
    t = re.sub(r"^(?:(?:hey\s+)?friday|ఫ్రైడే)[, ]+","",t).strip()
    t = re.sub(r"^(?:please|దయచేసి)\s+","",t)
    t = re.sub(r"\s+(?:please|now|ఇప్పుడు)$","",t).strip()
    # No substring trigger, quoted example, pause, another app or mixed work.
    english = (
        r"(?:bye(?:\s+bye)?|goodbye|good bye|see you(?: later)?|talk to you later|"
        r"that(?:['’]s| is) all[,]? (?:bye|see you(?: later)?)|exit|hang up|disconnect us|"
        r"(?:(?:can|could|would|will) you (?:please )?)?"
        r"(?:end|close|stop|finish|terminate|exit|disconnect|hang up) (?:the |this |our |current )?"
        r"(?:call|voice call|voice chat|conversation))"
    )
    telugu = (
        r"(?:బై(?: బై)?|వీడ్కోలు|మళ్ళీ మాట్లాడుదాం|మళ్లీ మాట్లాడుదాం|"
        r"(?:ఇక వెళ్తాను[,]? )?(?:ఈ )?కాల్ (?:ముగించు|ముగించండి|ఆపు|ఆపండి|కట్ చేయి|కట్ చెయ్|కట్ చేయండి)|"
        r"(?:ఈ )?సంభాషణ (?:ముగించు|ముగించండి|ఆపు|ఆపండి)|"
        r"(?:కాల్ )?(?:ఎండ్|కట్) (?:చేయి|చెయ్|చేయండి))"
    )
    romanized = (
        r"(?:bye(?: ra| anna)?|malli matlad(?:udam|adam|tham)|"
        r"(?:ee |ika )?call (?:end|cut|close|stop) (?:chey|cheyyi|cheyi|cheyandi|cheyyandi)|"
        r"(?:ee )?call (?:aapu|apu|apandi|muginchu|muginchandi)|"
        r"call (?:ముగించు|ముగించండి|ఆపు|కట్ చేయి|ఎండ్ చేయి)|"
        r"కాల్ (?:end|cut) (?:chey|cheyyi|చేయి|చెయ్|చేయండి))"
    )
    return bool(re.fullmatch(english,t) or re.fullmatch(telugu,t) or re.fullmatch(romanized,t))


class CurrentCallEnd:
    """Gate an explicit semantic end-call tool against the actual current turn.

    Connected-room authority is intentionally narrow: the browser's unique
    voice room and sole matching caller. This is not identity/voiceprint proof
    and grants no permission to access private account data or any other room.
    """

    def __init__(self, job: Any, current_session: Callable[[], Any],
                 final_turn: Callable[[], tuple[str, int, float, Any]],
                 clock: Callable[[], float] = time.monotonic,
                 revoke_private: Callable[[Any], Any] | None = None):
        self.job = job
        self.room = job.room
        self.room_name = getattr(self.room, "name", "")
        self.current_session = current_session
        self.final_turn = final_turn
        self.clock = clock
        self.pending = False
        self.closed = False
        self.uncertain = False
        self.revoke_private = revoke_private
        self.scheduled = None
        self.final_authority = None

    def _scope_participant(self, session: Any):
        if session is None or session is not self.current_session():
            return None
        if self.job.room is not self.room or getattr(self.room, "name", None) != self.room_name:
            return None
        if not isinstance(self.room_name, str) or not self.room_name.startswith("friday-"):
            return None
        suffix = self.room_name.removeprefix("friday-")
        if not suffix or len(suffix) > 32 or not all(c.isalnum() or c == "-" for c in suffix):
            return None
        participants = list(self.room.remote_participants.values())
        if len(participants) != 1:
            return None
        participant = participants[0]
        identity, sid = getattr(participant, "identity", None), getattr(participant, "sid", None)
        if identity != f"owner-{suffix}" or not isinstance(sid, str) or not sid:
            return None
        return identity, sid

    def _matching_turn(self, request: str, session: Any) -> tuple[str, int, float] | None:
        if not isinstance(request, str) or not request or len(request) > 400:
            return None
        text, seq, stamp, heard_session = self.final_turn()
        if heard_session is not session:
            return None
        if not isinstance(text, str) or not text.strip() or type(seq) is not int or seq <= 0:
            return None
        if not isinstance(stamp, (int, float)) or not 0 <= self.clock() - stamp <= 30:
            return None
        if _normalized(text) != _normalized(request) or not is_clear_call_end(text):
            return None
        return text, seq, stamp

    def capture_final(self, session: Any, request: str) -> bool:
        """Capture sole actual participant identity *and SID* on the positive final."""
        self.final_authority = None
        try:
            observed = self._matching_turn(request, session)
            participant = self._scope_participant(session)
            if observed is None or participant is None:
                return False
            self.final_authority = (observed, participant)
            return True
        except Exception:
            return False

    def observe_final(self, session: Any, request: str) -> None:
        """A provider tool may arrive before its transcript final; never require it."""
        if self.closed or self.uncertain or not self.capture_final(session, request):
            return
        if self.pending:
            return
        if self.scheduled is not None and not self.scheduled.done():
            return
        self.scheduled = asyncio.create_task(self._end_after_final(session, request))
        self.scheduled.add_done_callback(self._settled)

    @staticmethod
    def _settled(task):
        if not task.cancelled():
            task.exception()  # observe local cleanup errors, never emit user content

    def _still_valid(self, session, request, observed):
        try:
            participant = self._scope_participant(session)
            return (participant is not None and self._matching_turn(request, session) == observed
                    and self.final_authority == (observed, participant))
        except Exception:
            return False

    async def _end_after_final(self, session: Any, request: str) -> str:
        # Provider's final can arrive after generation has completed, while
        # its speech is still playing. Close even if no farewell was generated;
        # a direct hang-up request must not depend on a provider saying goodbye.
        async def wait():
            await asyncio.sleep(0.15)
            speech = getattr(session, "current_speech", None)
            if speech is not None:
                await speech.wait_for_playout()
        # The semantic tool may have won this event-loop turn. Let its
        # attempt settle; if it never reached deletion (e.g. no farewell
        # playout), the verified final still authorizes one local close.
        for _ in range(80):
            if not self.pending:
                break
            if self.closed or self.uncertain:
                break
            await asyncio.sleep(0.1)
        return await self._end(session, request, wait, require_playout=False)

    async def _delete_room_verified(self):
        # LiveKit JobContext.delete_room() swallows Twirp/network failures.
        # Call the same room's API directly to receive a real acknowledgement.
        from livekit import api
        response = await self.job.api.room.delete_room(api.DeleteRoomRequest(room=self.room_name))
        if not isinstance(response, api.DeleteRoomResponse):
            raise RuntimeError("room deletion acknowledgement unavailable")

    async def end(self, context: Any, request: str) -> str:
        """Semantic tool also needs a verified positive complete final."""
        return await self._end(context.session, request, context.wait_for_playout,
                               require_playout=True)

    async def _end(self, session: Any, request: str, wait_playout, *, require_playout: bool) -> str:
        if self.closed:
            return "The current call has already ended."
        if self.pending:
            return "The current call is already ending."
        if self.uncertain:
            return "The previous close was not confirmed; do not retry automatically."
        try:
            observed = self._matching_turn(request, session)
            valid = observed is not None and self._still_valid(session, request, observed)
        except Exception:
            valid = False
        if not valid:
            return "Call not ended: a recent matching current-room user request was not verified."
        self.pending = True
        try:
            try:
                await asyncio.wait_for(wait_playout(), timeout=5)
            except Exception:
                if require_playout:
                    return "Call not ended: farewell playout was not confirmed."
            if not self._still_valid(session, request, observed):
                return "Call not ended: the session or latest user turn changed."
            revoke_confirmed = None
            if self.revoke_private is not None:
                try:
                    revoke_confirmed = await asyncio.wait_for(self.revoke_private(session), timeout=3)
                except Exception:
                    revoke_confirmed = False
                if not self._still_valid(session, request, observed):
                    return "Call not ended: the session or latest user turn changed."
            try:
                await asyncio.wait_for(self._delete_room_verified(), timeout=5)
            except asyncio.CancelledError:
                self.uncertain = True
                _log.info("VOICE_ACCEPTANCE_WORKER call_end=unconfirmed")
                raise
            except Exception:
                self.uncertain = True
                _log.info("VOICE_ACCEPTANCE_WORKER call_end=unconfirmed")
                return "Current-call closure was not confirmed. Do not repeat automatically."
            self.closed = True
            _log.info("VOICE_ACCEPTANCE_WORKER call_end=acknowledged private_revoke=%s",
                      "confirmed" if revoke_confirmed is True else
                      "unconfirmed" if revoke_confirmed is False else "not_applicable")
            return ("Current voice room was closed. Private binding revocation was not confirmed."
                    if revoke_confirmed is False else "Current voice room was closed.")
        finally:
            self.pending = False


def make_end_current_call_tool(controller: CurrentCallEnd):
    """SDK tool with semantic instruction, not a trigger-phrase table."""
    from livekit.agents import RunContext, function_tool

    @function_tool(name="end_current_call")
    async def end_current_call(context: RunContext, request: str) -> str:
        """End the currently connected voice call only when the user clearly wants
        to end this conversation now. Say a brief casual farewell first in the
        user's current language. Supply their latest complete spoken request
        verbatim. Never call for a quoted/discussed phrase, a negated request,
        a question about exiting another app, pause/hold, or ambiguous intent.
        Ask briefly if uncertain. Never end another room or invoke at greeting.
        """
        return await controller.end(context, request)

    return end_current_call
