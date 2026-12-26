"""Review-only dedicated STT turn gate; no network or credentials.

Provider Bidi transcription messages have no reliable turn ID in the pinned
SDK. Do not reuse a connection for a later application utterance: a late or
duplicate final cannot otherwise be distinguished from the next utterance.
A future streaming adapter must bind exactly one gate to one connection,
one room generation, and one local speech turn, then close it on completion.
The overhead and actual provider semantics must be measured before rollout.
"""
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class ProviderFinal:
    room_generation: int
    epoch: int
    utterance: int
    text: str
    language: Optional[str]  # absent/unknown remains None

class StrictTurn:
    def __init__(self, *, room_generation:int, epoch:int, utterance:int):
        self.key=(room_generation,epoch,utterance)
        self._ended=False
        self._closed=False
        self._ambiguous=False
        self._pending=None
        self._emitted=False

    def close(self):
        self._closed=True
        self._pending=None

    def _take(self):
        if not self._closed and not self._ambiguous and self._ended and self._pending and not self._emitted:
            self._emitted=True
            result=self._pending
            self._pending=None
            return result
        return None

    def local_eos(self, key):
        # This means ordered send returned; NOT a remote acknowledgment.
        if tuple(key)!=self.key or self._closed or self._emitted:
            return None
        self._ended=True
        return self._take()

    def provider_message(self, key, message):
        if tuple(key)!=self.key or self._closed or self._emitted:
            return None
        if message.go_away is not None:
            self.close()
            return None
        sc=message.server_content
        if not sc:
            return None
        if sc.interrupted:
            self.close()
            return None
        # Dedicated model documents input_transcription as final and
        # interim_input_transcription as speculative. A contradictory
        # explicit finished=False is conservatively rejected.
        final=sc.input_transcription
        if not final or final.finished is False or not final.text or not final.text.strip():
            return None
        text=final.text
        language=final.language_code or None
        result=ProviderFinal(*self.key,text,language)
        if self._pending is not None and self._pending!=result:
            # Multiple distinct finals before EOS cannot safely be assigned
            # to a single utterance. Fail closed, never concatenate.
            self._ambiguous=True
            self._pending=None
            return None
        self._pending=result
        return self._take()

class ExclusiveSpeechDispatch:
    """One source, one active epoch/turn per room; no authority grant.

    Existing owner scope and action confirmation remain downstream. Typed
    requests remain independent and must never be synthesized from ASR.
    """
    def __init__(self, *, dedicated_enabled:bool, room_generation:int):
        self.source="dedicated" if dedicated_enabled else "realtime"
        self.room_generation=room_generation
        self._key=None
        self._epoch=-1
        self._used=False

    def begin(self, *, epoch:int, utterance:int):
        if epoch<=self._epoch:
            raise ValueError("new connection epoch required; no replay")
        self._epoch=epoch
        self._key=(self.room_generation,epoch,utterance)
        self._used=False
        return self._key

    def accept(self, *, source:str, final:ProviderFinal):
        if (source!=self.source or self._key is None or self._used
            or (final.room_generation,final.epoch,final.utterance)!=self._key
            or not final.text.strip()):
            return False
        self._used=True
        return True

    def close(self):
        self._key=None
        self._used=True
