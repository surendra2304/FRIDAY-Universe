"""Actual fresh-process LiveKit plugin registration and THREAD job boundary."""

import os
import subprocess
import sys
from pathlib import Path


def _run(script):
    env = {"PATH": os.environ["PATH"], "HOME": os.environ.get("HOME", "/tmp"),
           "PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src"),
           "PYTHONDONTWRITEBYTECODE": "1",
           "FRIDAY_VOICE_HYBRID_VAD_ENABLED": "1",
           "FRIDAY_MEMORY_BACKEND": "sqlite",
           "FRIDAY_INTENT_CLASSIFIER": "off",
           "FRIDAY_REFLEX_ENABLED": "false",
           "FRIDAY_SELF_REPAIR_ENABLED": "false",
           "FRIDAY_PROACTIVE_ENABLED": "false",
           "LIVEKIT_URL": "wss://example.invalid",
           "LIVEKIT_API_KEY": "fixture",
           "LIVEKIT_API_SECRET": "fixture"}
    result = subprocess.run([sys.executable, "-c", script], env=env, text=True,
                            capture_output=True, timeout=20)
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def test_main_entrypoint_prepares_native_silero_before_thread_job():
    output = _run(r"""
import socket,sys,threading,runpy,concurrent.futures
from google.genai import types
from livekit.agents import cli
def deny(*args,**kwargs):raise AssertionError('network forbidden in fixture')
socket.create_connection=deny
socket.getaddrinfo=deny
assert 'livekit.plugins.silero' not in sys.modules
def fake_run_app(options):
    globals_ = options.entrypoint_fnc.__globals__
    assert threading.current_thread() is threading.main_thread()
    assert 'livekit.plugins.silero' in sys.modules
    assert globals_['_HYBRID_ADAPTER'] is not None
    def actual_job_thread():
        assert threading.current_thread() is not threading.main_thread()
        model=globals_['_new_configured_realtime_model']({
            'api_key':'fixture-not-real','model':'gemini-3.8-live','vertexai':False,
            'realtime_input_config':types.RealtimeInputConfig(
                automatic_activity_detection=types.AutomaticActivityDetection(disabled=False)),
            'input_audio_transcription':types.AudioTranscriptionConfig(mode='VERBATIM'),
        })
        assert type(model).__name__=='HybridRealtimeModel'
        assert model.capabilities.turn_detection and model.hybrid_vad is not None
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        pool.submit(actual_job_thread).result(timeout=10)
    print('native process main registered; actual THREAD job model built')
cli.run_app=fake_run_app
runpy.run_module('friday.voice.livekit_worker',run_name='__main__')
""")
    assert "native process main registered; actual THREAD job model built" in output


def test_unprepared_thread_uses_stock_without_importing_silero():
    output = _run(r"""
import socket,sys,concurrent.futures
from google.genai import types
from friday.voice import livekit_worker as worker
def deny(*args,**kwargs):raise AssertionError('network forbidden in fixture')
socket.create_connection=deny
socket.getaddrinfo=deny
assert 'livekit.plugins.silero' not in sys.modules
def actual_job_thread():
    assert not worker._prepare_hybrid_adapter()
    m=worker._new_configured_realtime_model({
        'api_key':'fixture-not-real','model':'gemini-3.8-live','vertexai':False,
        'realtime_input_config':types.RealtimeInputConfig(
            automatic_activity_detection=types.AutomaticActivityDetection(disabled=False)),
        'input_audio_transcription':types.AudioTranscriptionConfig(mode='VERBATIM'),
    })
    assert type(m).__name__=='RealtimeModel'
    assert 'livekit.plugins.silero' not in sys.modules
with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
    pool.submit(actual_job_thread).result(timeout=10)
print('unprepared actual THREAD job safely kept stock model')
""")
    assert "unprepared actual THREAD job safely kept stock model" in output
