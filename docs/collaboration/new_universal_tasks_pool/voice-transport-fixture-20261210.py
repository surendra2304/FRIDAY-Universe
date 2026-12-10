import ast, asyncio, logging, math, os, subprocess, time, wave
from array import array
from inspect import isawaitable
from pathlib import Path
from urllib.request import urlopen
from livekit import rtc, api
import numpy as np
from scipy.signal import correlate, resample_poly

# Use precisely the checked-in playback functions, without importing the
# unrelated Gemini agent/plugin startup chain for this transport-only proof.
source = Path("/tmp/friday-bridge-utp035.1CsV2U/FRIDAY/src/friday/voice/livekit_worker.py")
tree = ast.parse(source.read_text())
names = {"_fixed_line_path", "_read_fixed_line", "_play_fixed_line"}
constants = {"_FIXED_LINE_DIR", "_FIXED_LINES", "_FIXED_LINE_PLAYBACK_SLACK_S", "_FIXED_LINE_CLEANUP_TIMEOUT_S"}
selected = [n for n in tree.body if
            (isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in names)
            or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in constants for t in n.targets))]
assert len(selected) == 7
env = dict(__file__=str(source), Path=Path, wave=wave, asyncio=asyncio,
           isawaitable=isawaitable, _rtc=rtc, logger=logging.getLogger("voice_fixture"))
exec(compile(ast.Module(body=selected, type_ignores=[]), str(source), "exec"), env)
play, read = env["_play_fixed_line"], env["_read_fixed_line"]

def token(identity, room):
    return api.AccessToken("devkey", "secret").with_identity(identity).with_grants(
        api.VideoGrants(room_join=True, room=room)).to_jwt()

async def one(line, roomname):
    sender, receiver = rtc.Room(), rtc.Room()
    records, jobs, captured = [], [], []
    started = None
    def subscribed(track, publication, participant):
        if track.kind != rtc.TrackKind.KIND_AUDIO:
            return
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
    try:
        await asyncio.wait_for(receiver.connect("ws://192.0.2.10:7880", token("fixture-receiver", roomname)), 10)
        await asyncio.wait_for(sender.connect("ws://192.0.2.10:7880", token("fixture-sender", roomname)), 10)
        raw, rate, expected = read(line)
        started = time.monotonic()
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
    finally:
        for job in jobs:
            job.cancel()
        await asyncio.gather(*jobs, return_exceptions=True)
        await asyncio.gather(sender.disconnect(), receiver.disconnect(), return_exceptions=True)

async def main():
    await one("greeting", "voice-owned-fixture")
    await one("voice_unavailable", "voice-owned-fixture")
    print("TWO_REAL_PARTICIPANT_ROUNDTRIPS_PASS", flush=True)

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
