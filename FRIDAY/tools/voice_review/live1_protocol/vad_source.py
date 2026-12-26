"""Pinned Silero event-to-stream adapter, network-free and no RTC subscription.

The real worker must supply one admitted participant's 16k mono frames and
main-thread-preloaded Silero stream. START carries the padded onset; subsequent
INFERENCE_DONE events carry *only* new PCM; END repeats the full buffer and
must not be appended. One task/queue per ongoing speech, bounded and cancelable.
"""
import asyncio
from livekit.agents.vad import VADEventType

_STOP=object()

class VADSource:
    def __init__(self,lane,*,on_start=lambda:None,max_queue_chunks=128):
        self.lane=lane
        self.on_start=on_start
        self.max_queue_chunks=max_queue_chunks
        self.task=None
        self.queue=None
        self.start=None
        self.last=-1
        self.observed=-1
        self.epoch=0
        self.closed=False

    async def _retire(self):
        task=self.task
        self.task=self.queue=self.start=None
        if task:
            if not task.done():task.cancel()
            await asyncio.gather(task,return_exceptions=True)

    async def close(self):
        self.closed=True
        await self._retire()
        await self.lane.close()

    async def _frames(self,q):
        while True:
            value=await q.get()
            if value is _STOP:return
            yield value

    def _feed(self,ev):
        for f in ev.frames:
            if f.sample_rate!=16000 or f.num_channels!=1 or f.samples_per_channel<=0:
                raise ValueError("unexpected VAD audio format")
            data=f.data.tobytes()
            if len(data)!=f.samples_per_channel*2:
                raise ValueError("invalid VAD frame length")
            self.queue.put_nowait(data)

    async def event(self,ev):
        if self.closed:return
        index=ev.samples_index
        if ev.type==VADEventType.START_OF_SPEECH:
            if index<=self.last or index<self.observed:return
            # New turn invalidates outstanding one; never replays its audio.
            # Immediately revoke previous final authority before cancelling
            # or starting a new recognition task.
            self.on_start()
            await self._retire()
            self.observed=self.last=self.start=index
            self.epoch+=1
            self.queue=asyncio.Queue(maxsize=self.max_queue_chunks)
            self.task=asyncio.create_task(self.lane.run(
                epoch=self.epoch,utterance=self.epoch,frames=self._frames(self.queue)))
            try:self._feed(ev)
            except (ValueError,asyncio.QueueFull):await self._retire()
        elif ev.type==VADEventType.INFERENCE_DONE:
            if index<self.observed:return
            self.observed=index
            if self.start is None or index<=self.last:return
            self.last=index
            try:self._feed(ev)
            except (ValueError,asyncio.QueueFull):await self._retire()
        elif ev.type==VADEventType.END_OF_SPEECH:
            if self.start is None or index<=self.start or index<self.last or index<self.observed:return
            self.observed=self.last=index
            self.start=None
            # END contains entire speech buffer (duplicate). Do not re-send.
            try:self.queue.put_nowait(_STOP)
            except asyncio.QueueFull:await self._retire()
