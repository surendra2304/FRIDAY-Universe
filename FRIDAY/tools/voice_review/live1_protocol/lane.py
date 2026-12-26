"""Network-injection-only review adapter for one dedicated STT PCM turn.

The live caller must supply a verified participant's local-VAD-bounded
16k mono s16le frames, an authorized connection factory, and current-room
callbacks. No key, client, audio storage or activation path is built here.
"""
import asyncio
from typing import AsyncIterable
from profiles import TRANSCRIBE_MODEL, transcript_config, pcm_chunk
from strict_transcript import StrictTurn, ExclusiveSpeechDispatch

class DedicatedTurnError(RuntimeError):
    """No transcript/voice data is included in exception messages."""

async def _chunks(frames:AsyncIterable[bytes], *, max_seconds:float):
    pending=bytearray()
    total=0
    limit=int(max_seconds*32000)
    async for frame in frames:
        if not isinstance(frame,bytes) or not frame or len(frame)%2:
            raise DedicatedTurnError("invalid PCM frame")
        total+=len(frame)
        if total>limit:
            raise DedicatedTurnError("utterance limit")
        pending.extend(frame)
        while len(pending)>=3200:
            chunk=bytes(pending[:3200])
            del pending[:3200]
            yield chunk
    if not total:
        raise DedicatedTurnError("empty utterance")
    if pending:
        yield bytes(pending)+bytes(3200-len(pending))

class DedicatedLane:
    def __init__(self, *, room_generation:int, connect, is_current,
                 observe_final, generate_reply, invalidate_final,
                 timeout:float=15, max_audio_seconds:float=10):
        self._dispatch=ExclusiveSpeechDispatch(
            dedicated_enabled=True,room_generation=room_generation)
        self._connect=connect
        self._is_current=is_current
        self._observe=observe_final
        self._reply=generate_reply
        self._invalidate=invalidate_final
        self._timeout=timeout
        self._max_audio=max_audio_seconds
        self._active=None
        self._closed=False

    async def close(self):
        self._closed=True
        self._dispatch.close()
        active=self._active
        if active and active is not asyncio.current_task():
            active.cancel()
            await asyncio.gather(active,return_exceptions=True)

    async def run(self, *, epoch:int, utterance:int, frames:AsyncIterable[bytes]):
        if self._closed or self._active is not None:
            raise DedicatedTurnError("lane unavailable")
        key=self._dispatch.begin(epoch=epoch,utterance=utterance)
        self._active=asyncio.current_task()
        observed=False
        try:
            if not self._is_current(key):
                return False
            # Entire network+close lifecycle bounded. No final from cancelled
            # or stale sessions is dispatched.
            final=await asyncio.wait_for(self._recognize(key,frames),self._timeout)
            if not final or not self._is_current(key) or self._closed:
                return False
            if not self._dispatch.accept(source="dedicated",final=final):
                return False
            # Both callbacks are synchronous, binding the exact same current
            # room/session before requesting generation. No typed or recovery
            # prompts may invoke observe_final.
            observed=True
            self._observe(final)
            self._reply(final.text)
            return True
        except asyncio.CancelledError:
            if observed:
                self._invalidate(key)
            raise
        except Exception:
            if observed:
                self._invalidate(key)
            # Provider exceptions may carry content; do not log or propagate.
            return False
        finally:
            self._active=None

    async def _recognize(self,key,frames):
        gate=StrictTurn(room_generation=key[0],epoch=key[1],utterance=key[2])
        future=asyncio.get_running_loop().create_future()
        def settle(result):
            if result is not None and not future.done():
                future.set_result(result)
        async with self._connect(model=TRANSCRIBE_MODEL,config=transcript_config()) as session:
            async def send():
                async for data in _chunks(frames,max_seconds=self._max_audio):
                    if not self._is_current(key):
                        raise DedicatedTurnError("room changed")
                    await session.send_realtime_input(audio=pcm_chunk(data))
                await session.send_realtime_input(audio_stream_end=True)
                settle(gate.local_eos(key))
            async def receive():
                async for event in session.receive():
                    if not self._is_current(key):
                        raise DedicatedTurnError("room changed")
                    settle(gate.provider_message(key,event))
                    if event.go_away is not None:
                        break
                # A stream without a final must not fabricate one.
            sender=asyncio.create_task(send())
            receiver=asyncio.create_task(receive())
            try:
                while True:
                    for task in (sender,receiver):
                        if task.done():
                            task.result()
                    if future.done():
                        await sender
                        return future.result()
                    if sender.done() and receiver.done():
                        return None
                    pending=[t for t in (sender,receiver,future) if not t.done()]
                    await asyncio.wait(pending,return_when=asyncio.FIRST_COMPLETED)
            finally:
                gate.close()
                if not future.done():
                    future.cancel()
                for task in (sender,receiver):
                    if not task.done():
                        task.cancel()
                await asyncio.gather(sender,receiver,return_exceptions=True)
