import ast, asyncio, logging, math, os, subprocess, time, wave
from array import array
from inspect import isawaitable
from pathlib import Path
from urllib.request import urlopen
from livekit import rtc, api
import numpy as np
from scipy.signal import correlate, resample_poly

from friday.voice import livekit_worker as worker
assert worker._rtc is rtc and worker.GOOGLE_PLUGIN_AVAILABLE
play, read = worker._play_fixed_line, worker._read_fixed_line
print("FULL_REVIEWED_WORKER_IMPORTED", flush=True)

def token(identity, room):
    return api.AccessToken("devkey", "secret").with_identity(identity).with_grants(
        api.VideoGrants(room_join=True, room=room)).to_jwt()

async def one(line, roomname, interrupt=False):
    sender, receiver = rtc.Room(), rtc.Room()
    records, jobs, captured = [], [], []
    started = None
    subscriptions = []
    unsubscribed = asyncio.Event()
    def subscribed(track, publication, participant):
        if track.kind != rtc.TrackKind.KIND_AUDIO:
            return
        subscriptions.append(track.sid)
        async def consume():
            stream = rtc.AudioStream(track, sample_rate=24000, num_channels=1)
            try:
                async for event in stream:
                    frame = event.frame
                    samples = array("h", bytes(frame.data))
                    records.append((time.monotonic(), len(samples), sum(x*x for x in samples)))
                    captured.extend(samples)
            finally:
                await stream.aclose()
        jobs.append(asyncio.create_task(consume()))
    receiver.on("track_subscribed", subscribed)
    @receiver.on("track_unsubscribed")
    def removed(track, publication, participant):
        if track.sid in subscriptions:
            unsubscribed.set()
    try:
        await asyncio.wait_for(receiver.connect("ws://192.0.2.10:7880", token("fixture-receiver", roomname)), 10)
        await asyncio.wait_for(sender.connect("ws://192.0.2.10:7880", token("fixture-sender", roomname)), 10)
        raw, rate, expected = read(line)
        started = time.monotonic()
        if interrupt:
            active = asyncio.create_task(play(sender, line))
            try:
                deadline = time.monotonic() + 4
                while len(captured) < 24000 and time.monotonic() < deadline:
                    await asyncio.sleep(.02)
                assert len(captured) >= 24000, "no audio before interruption"
                cancel_at = time.monotonic()
                active.cancel()
                try:
                    await asyncio.wait_for(active, 4)
                except asyncio.CancelledError:
                    pass
                else:
                    raise AssertionError("interrupted playback did not propagate cancellation")
                await asyncio.wait_for(unsubscribed.wait(), 3)
                await asyncio.sleep(.4)
                snapshot = len(captured)
                await asyncio.sleep(.4)
                assert len(captured) == snapshot, "late PCM after unpublish"
                assert len(subscriptions) == 1
                assert not sender.local_participant.track_publications
                duration = snapshot/24000
                assert 0.8 <= duration < expected*.8
                print(f"INTERRUPTED_LINE={line} received_s={duration:.3f} cleanup_s={time.monotonic()-cancel_at:.3f} subscriptions={len(subscriptions)} late_samples=0", flush=True)
                return
            finally:
                if not active.done():
                    active.cancel()
                    await asyncio.gather(active, return_exceptions=True)
        result = await asyncio.wait_for(play(sender, line), expected+7)
        await asyncio.sleep(.6)
        count = sum(x[1] for x in records)
        energy = sum(x[2] for x in records)
        measured = count / 24000
        rms = math.sqrt(energy / count) if count else 0
        print(f"LINE={line} playback={result} expected_s={expected:.3f} received_s={measured:.3f} rms={rms:.1f} first_frame_s={records[0][0]-started if records else -1:.3f} frames={len(records)}", flush=True)
        assert result and count and measured >= expected*.90 and rms > 100, "remote PCM proof did not meet coverage/energy threshold"
        reference = np.frombuffer(raw, dtype=np.int16).astype(float)
        if rate != 24000:
            gcd = math.gcd(rate, 24000)
            reference = resample_poly(reference, 24000//gcd, rate//gcd)
        observed = np.asarray(captured, dtype=float)
        reference -= reference.mean(); observed -= observed.mean()
        coeff = float(np.max(np.abs(correlate(observed, reference, method="fft"))) / (np.linalg.norm(observed)*np.linalg.norm(reference)))
        print(f"CONTENT_CORRELATION={coeff:.4f}", flush=True)
        assert coeff >= .35, "received waveform does not match the expected clip"
        assert len(subscriptions) == 1
        assert not sender.local_participant.track_publications
    finally:
        for job in jobs:
            job.cancel()
        await asyncio.gather(*jobs, return_exceptions=True)
        await asyncio.gather(sender.disconnect(), receiver.disconnect(), return_exceptions=True)

async def main():
    await one("greeting", "voice-owned-fixture")
    await one("greeting", "voice-owned-fixture", interrupt=True)
    await one("voice_unavailable", "voice-owned-fixture")
    print("FULL_WORKER_TRANSPORT_AND_INTERRUPT_RECOVERY_PASS", flush=True)

with open("server.log","w") as log:
    server = subprocess.Popen(["./livekit-server", "--dev", "--bind", "192.0.2.10", "--node-ip", "192.0.2.10", "--rtc.enable_loopback_candidate"], stdout=log, stderr=subprocess.STDOUT)
    try:
        for i in range(60):
            if server.poll() is not None:
                raise RuntimeError("local server exited")
            try:
                urlopen("http://192.0.2.10:7880", timeout=.2).close()
                break
            except Exception:
                time.sleep(.1)
        else:
            raise RuntimeError("local server did not start")
        asyncio.run(main())
    finally:
        server.terminate()
        try: server.wait(timeout=5)
        except subprocess.TimeoutExpired: server.kill(); server.wait()
