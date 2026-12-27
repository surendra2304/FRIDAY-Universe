"""Synthetic PortAudio callbacks must never cross capture or mute ownership."""
import asyncio
import threading
from types import SimpleNamespace

import pytest

from friday.voice import audio_io


class DelayedLoop:
    def __init__(self):
        self.jobs = []

    def is_closed(self):
        return False

    def call_soon_threadsafe(self, function, *args):
        self.jobs.append((function, args))

    def flush(self):
        jobs, self.jobs = self.jobs, []
        for function, args in jobs:
            function(*args)


@pytest.fixture
def fake_audio(monkeypatch):
    streams = []
    on_start = [None]

    class Stream:
        def __init__(self, **kwargs):
            self.callback = kwargs["callback"]
            self.closed = False
            streams.append(self)

        def start(self):
            if on_start[0] is not None:
                on_start[0]()

        def stop(self):
            pass

        def close(self):
            self.closed = True

        def emit(self, chunk):
            self.callback(chunk, len(chunk) // 2, None, None)

    monkeypatch.setattr(audio_io, "sd", SimpleNamespace(RawInputStream=Stream))

    def start():
        mic = audio_io.MicrophoneStream(max_queue_size=10)
        loop = DelayedLoop()
        mic.start(loop)
        return mic, loop, streams[-1]

    return SimpleNamespace(start=start, streams=streams, on_start=on_start)


def test_muted_callback_cannot_be_released_by_unmute(fake_audio):
    async def scenario():
        mic, loop, device = fake_audio.start()
        try:
            device.emit(b"normal")
            loop.flush()
            assert await mic.read_chunk() == b"normal"

            mic.set_muted(True)
            device.emit(b"muted")
            mic.set_muted(False)
            loop.flush()
            assert mic.queue_size == 0

            device.emit(b"waiting")
            mic.set_muted(True)
            mic.set_muted(False)
            loop.flush()
            assert mic.queue_size == 0

            # Existing pre-mute enqueued audio remains unchanged; only delayed
            # or captured-during-mute frames are prohibited.
            mic._safe_enqueue(b"already queued")
            mic.set_muted(True)
            mic._safe_enqueue(b"muted direct")
            mic.set_muted(False)
            assert await mic.read_chunk() == b"already queued"
            assert mic.queue_size == 0
        finally:
            mic.stop()

    asyncio.run(scenario())


def test_old_callback_never_enters_replacement_capture(fake_audio):
    async def scenario():
        mic, old_loop, old_device = fake_audio.start()
        old_device.emit(b"delayed previous")
        mic.stop()
        loop = DelayedLoop()
        mic.start(loop)
        try:
            old_loop.flush()
            old_device.emit(b"old device callback")
            old_loop.flush()
            loop.flush()
            assert mic.queue_size == 0
            device = fake_audio.streams[-1]
            device.emit(b"fresh")
            loop.flush()
            assert await mic.read_chunk() == b"fresh"

            device.emit(b"pending at stop")
            old_queue = mic._queue
            mic.stop()
            loop.flush()
            assert old_queue.qsize() == 1
            assert old_queue.get_nowait() == b""

            loop = DelayedLoop()
            mic.start(loop)
            fake_audio.streams[-1].emit(b"pending at async stop")
            await mic.stop_async()
            mic.start(DelayedLoop())
            loop.flush()
            assert mic.queue_size == 0
        finally:
            mic.stop()

    asyncio.run(scenario())


def test_old_read_and_iterator_cannot_cross_restart(fake_audio):
    async def scenario():
        mic, loop, device = fake_audio.start()
        try:
            reader = asyncio.create_task(mic.read_chunk())
            await asyncio.sleep(0)
            device.emit(b"old read")
            loop.flush()
            mic.stop()
            loop = DelayedLoop()
            mic.start(loop)
            assert await asyncio.wait_for(reader, 0.5) == b""

            iterator = mic.iter_chunks()
            read = asyncio.create_task(iterator.__anext__())
            await asyncio.sleep(0)
            fake_audio.streams[-1].emit(b"old iterator")
            loop.flush()
            mic.stop()
            new_loop = DelayedLoop()
            mic.start(new_loop)
            with pytest.raises(StopAsyncIteration):
                await asyncio.wait_for(read, 0.5)
            await iterator.aclose()
            fake_audio.streams[-1].emit(b"new iterator owner")
            new_loop.flush()
            assert await mic.read_chunk() == b"new iterator owner"
        finally:
            mic.stop()

    asyncio.run(scenario())


def test_device_start_cleanup_is_capture_owned(fake_audio):
    mic = audio_io.MicrophoneStream()
    fake_audio.on_start[0] = mic.stop
    mic.start(DelayedLoop())
    assert not mic.is_active and fake_audio.streams[-1].closed

    def broken_start():
        raise RuntimeError("synthetic device start failed")

    fake_audio.on_start[0] = broken_start
    mic.start(DelayedLoop())
    assert not mic.is_active and fake_audio.streams[-1].closed


def test_stop_releases_all_readers_in_retired_capture(fake_audio):
    async def scenario():
        mic = audio_io.MicrophoneStream(max_queue_size=1)
        loop = asyncio.get_running_loop()
        mic.start(loop)
        pending = [asyncio.create_task(mic.read_chunk()) for _ in range(3)]
        try:
            await asyncio.sleep(0)
            assert all(not reader.done() for reader in pending)
            mic.stop()
            mic.start(loop)
            assert await asyncio.wait_for(asyncio.gather(*pending), 0.5) == [b""] * 3

            # Terminal wakeups belong to the retired queue, not its successor.
            fake_audio.streams[-1].emit(b"new capture")
            assert await asyncio.wait_for(mic.read_chunk(), 0.5) == b"new capture"
            assert mic.queue_size == 0
        finally:
            mic.stop()
            for reader in pending:
                reader.cancel()

    asyncio.run(scenario())


def test_background_start_failure_releases_all_readers(fake_audio):
    async def scenario():
        mic = audio_io.MicrophoneStream()
        loop = asyncio.get_running_loop()
        started = threading.Event()
        fail = threading.Event()

        def broken_start():
            started.set()
            if not fail.wait(2):
                raise RuntimeError("fixture did not release startup")
            raise RuntimeError("synthetic background device start failed")

        fake_audio.on_start[0] = broken_start
        startup = asyncio.create_task(asyncio.to_thread(mic.start, loop))
        pending = []
        try:
            assert await asyncio.wait_for(asyncio.to_thread(started.wait, 1), 1.5)
            assert mic.is_active
            pending = [asyncio.create_task(mic.read_chunk()) for _ in range(2)]
            await asyncio.sleep(0)
            assert all(not reader.done() for reader in pending)
            fail.set()
            await asyncio.wait_for(startup, 1)
            assert not mic.is_active and fake_audio.streams[-1].closed
            assert await asyncio.wait_for(asyncio.gather(*pending), 0.5) == [b"", b""]
        finally:
            fail.set()
            await startup
            mic.stop()
            for reader in pending:
                reader.cancel()

    asyncio.run(scenario())


def test_threaded_and_async_stop_release_old_waiters(fake_audio):
    async def scenario():
        mic = audio_io.MicrophoneStream(max_queue_size=1)
        loop = asyncio.get_running_loop()
        for stop in (lambda: asyncio.to_thread(mic.stop), mic.stop_async):
            mic.start(loop)
            pending = [asyncio.create_task(mic.read_chunk()) for _ in range(2)]
            try:
                await asyncio.sleep(0)
                assert all(not reader.done() for reader in pending)
                await stop()
                assert await asyncio.wait_for(asyncio.gather(*pending), 0.5) == [b"", b""]
            finally:
                mic.stop()
                for reader in pending:
                    reader.cancel()

    asyncio.run(scenario())


def test_full_retired_queue_still_releases_every_waiter(fake_audio):
    async def scenario():
        mic = audio_io.MicrophoneStream(max_queue_size=1)
        mic.start(asyncio.get_running_loop())
        pending = [asyncio.create_task(mic.read_chunk()) for _ in range(3)]
        try:
            await asyncio.sleep(0)
            assert all(not reader.done() for reader in pending)
            # Wake one getter but retire the generation before it resumes.
            # A terminal put_nowait cannot fit while this queue is full.
            mic._safe_enqueue(b"old full queue")
            assert mic.queue_size == 1
            mic.stop()
            assert await asyncio.wait_for(asyncio.gather(*pending), 0.5) == [b""] * 3
        finally:
            mic.stop()
            for reader in pending:
                reader.cancel()

    asyncio.run(scenario())
