import asyncio,base64,json,unittest
from contextlib import asynccontextmanager
from google import genai
from google.genai.live import AsyncSession
from lane import DedicatedLane

class Socket:
    def __init__(self,events):
        self.sent=[]
        self.events=events
        self.incoming=asyncio.Queue()
        self.closed=False
    async def send(self,message):
        data=json.loads(message)
        self.sent.append(data)
        if data.get("realtime_input",data.get("realtimeInput",{})).get("audio_stream_end",
            data.get("realtime_input",data.get("realtimeInput",{})).get("audioStreamEnd")):
            for event in self.events:self.incoming.put_nowait(json.dumps(event))
    async def recv(self,**_):
        return await self.incoming.get()

def event(**fields):return {"serverContent":fields}

async def frames():
    yield bytes(640)
    yield bytes(3200)

class Tests(unittest.IsolatedAsyncioTestCase):
    def make(self,events,timeout=.4):
        sock=Socket(events); calls=[]; current=[True]
        c=genai.Client(api_key="offline-fixture")
        @asynccontextmanager
        async def connect(*,model,config):
            self.assertEqual(model,"gemini-transcribe-live-1")
            self.assertEqual(config.response_modalities,["TEXT"])
            try:yield AsyncSession(c._api_client,sock)
            finally:sock.closed=True
        lane=DedicatedLane(room_generation=1,connect=connect,
            is_current=lambda key:current[0],observe_final=lambda f:calls.append(("observe",f)),
            generate_reply=lambda t:calls.append(("reply",t)),
            invalidate_final=lambda k:calls.append(("invalidate",k)),timeout=timeout)
        return lane,sock,calls,current

    async def test_real_sdk_wire_eos_and_final(self):
        l,s,c,_=self.make([event(interimInputTranscription={"text":"speculative"}),
            event(inputTranscription={"text":"హలో FRIDAY","languageCode":"te-IN"}),event(turnComplete=True)])
        self.assertTrue(await l.run(epoch=1,utterance=1,frames=frames()))
        self.assertTrue(s.closed)
        self.assertEqual([x[0] for x in c],["observe","reply"])
        self.assertEqual(c[1][1],"హలో FRIDAY")
        self.assertEqual(c[0][1].language,"te-IN")
        inputs=[x.get("realtimeInput",x.get("realtime_input")) for x in s.sent]
        self.assertEqual(len(inputs),3)
        for i in inputs[:2]:
            self.assertEqual(len(base64.b64decode(i["audio"]["data"])),3200)
        self.assertTrue(inputs[-1].get("audioStreamEnd",inputs[-1].get("audio_stream_end")))

    async def test_interim_only_no_dispatch(self):
        l,s,c,_=self.make([event(interimInputTranscription={"text":"speculative"}),event(turnComplete=True)])
        self.assertFalse(await l.run(epoch=1,utterance=1,frames=frames()))
        self.assertTrue(s.closed);self.assertEqual(c,[("invalidate",(1,1,1))])

    async def test_timeout_cancel_clean(self):
        l,s,c,_=self.make([],timeout=.05)
        self.assertFalse(await l.run(epoch=1,utterance=1,frames=frames()))
        self.assertTrue(s.closed);self.assertEqual(c,[("invalidate",(1,1,1))])

    async def test_close_cancels_transport(self):
        l,s,c,_=self.make([],timeout=5)
        task=asyncio.create_task(l.run(epoch=1,utterance=1,frames=frames()))
        while not s.sent:await asyncio.sleep(0)
        await l.close()
        self.assertTrue(task.cancelled());self.assertTrue(s.closed);self.assertEqual(c,[("invalidate",(1,1,1))])

    async def test_stale_room_no_dispatch(self):
        l,s,c,current=self.make([event(inputTranscription={"text":"old"}),event(turnComplete=True)])
        async def stale():
            yield bytes(3200)
            current[0]=False
        self.assertFalse(await l.run(epoch=1,utterance=1,frames=stale()))
        self.assertTrue(s.closed);self.assertEqual(c,[("invalidate",(1,1,1))])

if __name__=="__main__":unittest.main()
