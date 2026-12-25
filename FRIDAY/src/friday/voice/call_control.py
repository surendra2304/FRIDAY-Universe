"""A session-local call control capability; no caller-selected room or biometric data."""
import asyncio
import time
from typing import Any, Callable


def _normalized(text: str) -> str:
    return " ".join(text.casefold().split())


class CurrentCallEnd:
    """Gate an explicit semantic end-call tool against the actual current turn.

    Connected-room authority is intentionally narrow: the browser's unique
    voice room and sole matching caller. This is not identity/voiceprint proof
    and grants no permission to access private account data or any other room.
    """

    def __init__(self, job: Any, current_session: Callable[[], Any],
                 final_turn: Callable[[], tuple[str, int, float, Any]],
                 clock: Callable[[], float] = time.monotonic):
        self.job = job
        self.room = job.room
        self.room_name = getattr(self.room, "name", "")
        self.current_session = current_session
        self.final_turn = final_turn
        self.clock = clock
        self.pending = False
        self.closed = False
        self.uncertain = False

    def _scope_valid(self, session: Any) -> bool:
        if session is None or session is not self.current_session():
            return False
        if self.job.room is not self.room or getattr(self.room, "name", None) != self.room_name:
            return False
        if not isinstance(self.room_name, str) or not self.room_name.startswith("friday-"):
            return False
        suffix = self.room_name.removeprefix("friday-")
        if not suffix or len(suffix) > 32 or not all(c.isalnum() or c == "-" for c in suffix):
            return False
        participants = list(self.room.remote_participants.values())
        return len(participants) == 1 and getattr(participants[0], "identity", None) == f"owner-{suffix}"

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
        if _normalized(text) != _normalized(request):
            return None
        return text, seq, stamp

    async def end(self, context: Any, request: str) -> str:
        """Called by the semantic tool only for an unambiguous current-request ending."""
        if self.closed:
            return "The current call has already ended."
        if self.pending:
            return "The current call is already ending."
        if self.uncertain:
            return "The previous close was not confirmed; do not retry automatically."
        try:
            session = context.session
            observed = self._matching_turn(request, session)
            valid = observed is not None and self._scope_valid(session)
        except Exception:
            valid = False
        if not valid:
            return "Call not ended: a recent matching current-room user request was not verified."
        self.pending = True
        try:
            # The SDK waits for the agent's already-started farewell audio.
            # If audio cannot finish or the owner changes their mind, don't
            # claim a successful hangup or close a different room.
            try:
                await asyncio.wait_for(context.wait_for_playout(), timeout=5)
            except Exception:
                return "Call not ended: farewell playout was not confirmed."
            if not self._scope_valid(session) or self._matching_turn(request, session) != observed:
                return "Call not ended: the session or latest user turn changed."
            try:
                # No room parameter: LiveKit binds deletion to this job's room.
                await asyncio.wait_for(self.job.delete_room(), timeout=5)
            except asyncio.CancelledError:
                self.uncertain = True
                raise
            except Exception:
                self.uncertain = True
                return "Current-call closure was not confirmed. Do not repeat automatically."
            self.closed = True
            return "Current voice room was closed."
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
