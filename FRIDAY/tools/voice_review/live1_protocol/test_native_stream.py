"""Native side-stream lifecycle against actual installed RTC/worker cleanup."""
import asyncio,unittest
from types import SimpleNamespace as NS
from livekit import rtc
from livekit.rtc._ffi_client import FfiClient
from livekit.plugins import silero
from friday.voice.livekit_worker import _close_input_energy_stream
from room_bridge import RoomBinding,LiveKitDedicatedBridge

class NativeStream(unittest.IsolatedAsyncioTestCase):
    async def test_native_subscriber_returns_to_baseline(self):
        source=rtc.AudioSource(16000,1)
        track=rtc.LocalAudioTrack.create_audio_track("synthetic-test",source)
        pub=NS(source=rtc.TrackSource.SOURCE_MICROPHONE,sid="track",track=track)
        peer=NS(sid="peer",identity="synthetic",metadata="fixture",track_publications={"track":pub})
        room=NS(name="synthetic-room",remote_participants={"synthetic":peer})
        session=NS(generate_reply=lambda **_:None)
        binding=RoomBinding(room,peer,pub,track,session,lambda:session,authorize=lambda **_:True)
        model=silero.VAD.load()
        queue=FfiClient.instance.queue
        before=len(queue._subscribers)
        bridge=LiveKitDedicatedBridge(binding,room_generation=1,connect=lambda **_:None,
            make_vad=model.stream,close_stream=_close_input_energy_stream,
            observe_final=lambda _:None,invalidate_final=lambda _:None,revoke_authority=lambda:None,close_scope=lambda:None)
        try:
            bridge.start()
            await asyncio.sleep(.1)
            self.assertGreater(len(queue._subscribers),before)
        finally:
            await bridge.close()
            await source.aclose()
        self.assertEqual(len(queue._subscribers),before)
if __name__=="__main__":unittest.main()
