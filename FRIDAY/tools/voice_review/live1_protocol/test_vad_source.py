import asyncio,unittest
from livekit import rtc
from livekit.agents.vad import VADEvent,VADEventType as T
from vad_source import VADSource

def event(t,index,contents=b""):
    frames=[rtc.AudioFrame(data=contents,sample_rate=16000,num_channels=1,
                           samples_per_channel=len(contents)//2)] if contents else []
    return VADEvent(type=t,samples_index=index,timestamp=0,speech_duration=.5,
                    silence_duration=.5,frames=frames)

class Lane:
    def __init__(self):self.turns=[];self.closed=False
    async def run(self,*,epoch,utterance,frames):
        data=[]
        try:
            async for f in frames:data.append(f)
        finally:self.turns.append((epoch,data))
    async def close(self):self.closed=True

class Native(unittest.IsolatedAsyncioTestCase):
    async def test_onset_order_no_end_duplicate(self):
        l=Lane();revoked=[];s=VADSource(l,on_start=lambda:revoked.append(True))
        await s.event(event(T.INFERENCE_DONE,100,b"\x01\0"*10))
        await s.event(event(T.START_OF_SPEECH,100,b"\x02\0"*20))
        await s.event(event(T.INFERENCE_DONE,100,b"\x02\0"*10))
        await s.event(event(T.INFERENCE_DONE,120,b"\x03\0"*10))
        await s.event(event(T.END_OF_SPEECH,120,b"\x02\0"*20+b"\x03\0"*10))
        await s.task
        self.assertEqual(l.turns,[(1,[b"\x02\0"*20,b"\x03\0"*10])])
        await s.event(event(T.START_OF_SPEECH,100,b"\x01\0"*20))
        self.assertEqual(s.epoch,1)
        await s.event(event(T.INFERENCE_DONE,180,b"\x01\0"*10))
        await s.event(event(T.START_OF_SPEECH,150,b"\x01\0"*20))
        self.assertEqual(s.epoch,1)
        self.assertEqual(revoked,[True])
        await s.close()
        self.assertTrue(l.closed)

    async def test_new_start_cancels_old_and_epoch(self):
        l=Lane();s=VADSource(l)
        await s.event(event(T.START_OF_SPEECH,100,b"\x02\0"*20))
        await asyncio.sleep(0)
        await s.event(event(T.START_OF_SPEECH,200,b"\x04\0"*20))
        await s.event(event(T.END_OF_SPEECH,200,b"\x04\0"*20)) # stale same index
        await s.event(event(T.INFERENCE_DONE,220,b"\x05\0"*10))
        await s.event(event(T.END_OF_SPEECH,220,b"\x04\0"*20+b"\x05\0"*10))
        await s.task
        self.assertEqual(l.turns,[(1,[b"\x02\0"*20]),(2,[b"\x04\0"*20,b"\x05\0"*10])])
        await s.close()

if __name__=="__main__":unittest.main()
