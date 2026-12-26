"""Review adapter for actual LiveKit Room/track callbacks.

No consent is inferred from an RTC identity, metadata text, environment flag,
or owner login. The caller must supply a verified explicit privacy/admission
callback for this separate processing model; default deny.
"""
import asyncio
from livekit import rtc
from livekit.agents.voice.room_io import RoomInputOptions
from lane import DedicatedLane
from vad_source import VADSource

class RoomBinding:
    def __init__(self, room, participant, publication, track, session, get_session, authorize=None):
        self.room=room
        self.room_name=room.name
        self.peer_sid=participant.sid
        self.identity=participant.identity
        self.track_sid=publication.sid
        self.participant_metadata=participant.metadata
        self.track=track
        self.session=session
        self.get_session=get_session
        self.authorize=authorize or (lambda **_:False)
        self.revoked=False
        if not self.current():
            raise ValueError("dedicated voice admission unavailable")

    def revoke(self):self.revoked=True

    def current(self):
        if self.revoked or self.room.name!=self.room_name or self.get_session() is not self.session:
            return False
        peers=list(self.room.remote_participants.values())
        if len(peers)!=1:return False
        p=peers[0]
        if ((p.sid,p.identity,p.metadata)!=(self.peer_sid,self.identity,self.participant_metadata)
            or not self.peer_sid or not self.track_sid):return False
        pubs=list(p.track_publications.values())
        microphones=[pub for pub in pubs if pub.source==rtc.TrackSource.SOURCE_MICROPHONE
                     and pub.track is not None]
        if len(microphones)!=1:return False
        pub=microphones[0]
        if pub.sid!=self.track_sid or pub.track is not self.track or self.track.kind!=rtc.TrackKind.KIND_AUDIO:
            return False
        try:
            return self.authorize(room=self.room_name,participant_sid=self.peer_sid,
                                  track_sid=self.track_sid,model="gemini-transcribe-live-1") is True
        except Exception:
            return False

    def input_options(self):
        if not self.current():raise ValueError("dedicated voice admission unavailable")
        return RoomInputOptions(audio_enabled=False,text_enabled=True,
                                participant_identity=self.identity,pre_connect_audio=False)

class LiveKitDedicatedBridge:
    """Own one bound native stream counterpart, close on lifecycle changes.

    The worker supplies preloaded Silero stream construction and its existing
    safe native AudioStream cleanup helper, plus a synchronous final-evidence
    callback sharing its existing scoped owner/call-end logic. It must not
    wire this while ordinary realtime audio forwarding remains enabled.
    """
    def __init__(self,binding,*,room_generation,connect,make_vad,close_stream,
                 observe_final,invalidate_final,revoke_authority,close_scope,stream_factory=rtc.AudioStream):
        self.binding=binding
        self.make_vad=make_vad
        self.close_stream=close_stream
        self.stream_factory=stream_factory
        self._task=None
        self._closed=False
        self._revoke_authority=revoke_authority
        self._close_scope=close_scope
        self._authority_revoked=False
        self.authority_clear_failed=False
        def invalidate(key):
            try:invalidate_final(key)
            except Exception:
                self._revoke()
                self.authority_clear_failed=True
                try:self._close_scope()
                except Exception:pass
        self.lane=DedicatedLane(room_generation=room_generation,connect=connect,
            is_current=lambda key:self.binding.current(),
            observe_final=observe_final,
            # AgentSession.generate_reply(user_input=...) is the existing
            # genuine user text path, after the same final evidence hook.
            generate_reply=lambda text:self.binding.session.generate_reply(user_input=text),
            invalidate_final=invalidate)
        self.source=VADSource(self.lane,on_start=revoke_authority)

    def start(self):
        if self._task or self._closed or not self.binding.current():
            raise ValueError("dedicated voice admission unavailable")
        self._task=asyncio.create_task(self._run())

    def _revoke(self):
        self.binding.revoke()
        if not self._authority_revoked:
            self._authority_revoked=True
            try:
                self._revoke_authority()
            except Exception:
                # Dedicated binding is already irrevocably closed. Fail
                # closed on stale authority by requesting scoped-session
                # closure; still finish local resource cleanup.
                self.authority_clear_failed=True
                try:self._close_scope()
                except Exception:pass

    async def close(self):
        self._closed=True
        self._revoke()
        task=self._task
        if task and task is not asyncio.current_task():
            task.cancel()
            await asyncio.gather(task,return_exceptions=True)
        await self.source.close()

    async def _run(self):
        stream=vad=None
        tasks=[]
        try:
            if not self.binding.current():return
            stream=self.stream_factory(self.binding.track,sample_rate=16000,num_channels=1)
            vad=self.make_vad()
            async def consume():
                async for event in vad:
                    if not self.binding.current():break
                    await self.source.event(event)
            async def capture():
                async for event in stream:
                    if not self.binding.current():break
                    frame=event.frame
                    if frame.sample_rate!=16000 or frame.num_channels!=1:
                        break
                    vad.push_frame(frame)
            async def monitor():
                while self.binding.current():
                    await asyncio.sleep(.2)
            tasks=[asyncio.create_task(coro()) for coro in (consume,capture,monitor)]
            # VAD failure, track end or admission revocation each retires all
            # resources. Track ending is not a local VAD speech end.
            await asyncio.wait(tasks,return_when=asyncio.FIRST_COMPLETED)
        finally:
            self._revoke()
            for task in tasks:
                task.cancel()
            if tasks:
                # Never rethrow a provider/RTC error that may contain data.
                await asyncio.gather(*tasks,return_exceptions=True)
            try:
                await self.source.close()
            finally:
                try:
                    if vad:await vad.aclose()
                finally:
                    if stream:await self.close_stream(stream)
