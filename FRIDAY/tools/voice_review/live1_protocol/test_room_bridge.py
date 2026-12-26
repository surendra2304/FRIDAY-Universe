import asyncio,unittest
from types import SimpleNamespace as NS
from livekit import rtc
from room_bridge import RoomBinding,LiveKitDedicatedBridge

class Tests(unittest.IsolatedAsyncioTestCase):
    def fixtures(self):
        track=NS(kind=rtc.TrackKind.KIND_AUDIO)
        publication=NS(sid="track",source=rtc.TrackSource.SOURCE_MICROPHONE,track=track)
        peer=NS(sid="peer",identity="owner-looking",metadata="signed-by-existing-scope",
                track_publications={"track":publication})
        room=NS(name="room",remote_participants={"owner-looking":peer})
        session=NS(generate_reply=lambda **_:None)
        args=(room,peer,publication,track,session,lambda:session)
        return args,room,peer

    async def test_default_deny_even_owner_identity(self):
        args,_,_=self.fixtures()
        with self.assertRaises(ValueError):RoomBinding(*args)

    async def test_exact_bound_input_and_membership(self):
        args,room,peer=self.fixtures()
        b=RoomBinding(*args,authorize=lambda **x:x==dict(room="room",participant_sid="peer",
            track_sid="track",model="gemini-transcribe-live-1"))
        options=b.input_options()
        self.assertFalse(options.audio_enabled);self.assertTrue(options.text_enabled)
        self.assertEqual(options.participant_identity,"owner-looking")
        room.remote_participants["other"]=NS(sid="other")
        self.assertFalse(b.current())
        del room.remote_participants["other"]
        peer.metadata="changed";self.assertFalse(b.current())

    async def test_stream_cancel_native_cleanup_callback(self):
        args,_,_=self.fixtures()
        b=RoomBinding(*args,authorize=lambda **_:True)
        closed=[];revoked=[];started=asyncio.Event();block=asyncio.Event()
        class Stream:
            def __init__(self,track,**kwargs):
                self.kwargs=kwargs
                started.set()
            async def __aiter__(self):
                await block.wait()
                if False:yield None
        class VAD:
            async def __aiter__(self):
                await block.wait()
                if False:yield None
            async def aclose(self):closed.append("vad")
        async def cleanup(stream):
            self.assertEqual(stream.kwargs,dict(sample_rate=16000,num_channels=1))
            closed.append("stream")
        bridge=LiveKitDedicatedBridge(b,room_generation=1,connect=lambda **_:None,
            make_vad=VAD,close_stream=cleanup,observe_final=lambda _:None,
            invalidate_final=lambda _:None,revoke_authority=lambda:revoked.append(True),close_scope=lambda:None,stream_factory=Stream)
        bridge.start();await started.wait();await bridge.close()
        self.assertEqual(closed,["vad","stream"])
        self.assertEqual(revoked,[True])
        self.assertFalse(b.current())
    async def test_idle_admission_revocation_closes_without_audio(self):
        args,_,peer=self.fixtures()
        b=RoomBinding(*args,authorize=lambda **_:True)
        started=asyncio.Event();closed=[];block=asyncio.Event()
        class Stream:
            def __init__(self,*a,**k):started.set()
            async def __aiter__(self):
                await block.wait()
                if False:yield None
        class VAD:
            async def __aiter__(self):
                await block.wait()
                if False:yield None
            async def aclose(self):closed.append("vad")
        async def cleanup(_):closed.append("stream")
        bridge=LiveKitDedicatedBridge(b,room_generation=1,connect=lambda **_:None,
            make_vad=VAD,close_stream=cleanup,observe_final=lambda _:None,
            invalidate_final=lambda _:None,revoke_authority=lambda:None,close_scope=lambda:None,stream_factory=Stream)
        bridge.start();await started.wait()
        peer.metadata="changed"
        await asyncio.wait_for(bridge._task,timeout=1)
        self.assertEqual(closed,["vad","stream"])
        self.assertFalse(b.current())
        await bridge.close()
    async def test_authority_clear_failure_requests_scoped_close(self):
        args,_,_=self.fixtures()
        binding=RoomBinding(*args,authorize=lambda **_:True)
        requests=[]
        def fail():raise RuntimeError("fixture")
        bridge=LiveKitDedicatedBridge(binding,room_generation=1,connect=lambda **_:None,
            make_vad=lambda:None,close_stream=lambda _:None,observe_final=lambda _:None,
            invalidate_final=lambda _:None,revoke_authority=fail,
            close_scope=lambda:requests.append(True))
        await bridge.close()
        self.assertFalse(binding.current())
        self.assertTrue(bridge.authority_clear_failed)
        self.assertEqual(requests,[True])
if __name__=="__main__":unittest.main()
