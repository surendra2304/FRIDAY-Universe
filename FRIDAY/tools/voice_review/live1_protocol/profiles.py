"""Isolated, non-network Google Gemini Live 1 migration contracts.

This module does not resolve keys, connect, send audio, select the deployed
worker model, or authorize calls. It is a preflight for a future explicit
provider adapter; no role-model replay or implicit user authority.
"""
from google.genai import types

LIVE_MODEL = "gemini-live-1"
TRANSCRIBE_MODEL = "gemini-transcribe-live-1"

def live_config(*, system_instruction: str, voice: str):
    if not system_instruction.strip() or not voice.strip():
        raise ValueError("explicit system instruction and voice required")
    # System authority is setup-only in this offline contract. Dynamic
    # system/tool changes need reviewed send_context_update integration.
    return types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        system_instruction=system_instruction,
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice)
            )
        ),
        input_audio_transcription=types.AudioTranscriptionConfig(),
        output_audio_transcription=types.AudioTranscriptionConfig(),
    )

def transcript_config():
    # Omit language restriction for documented English/Telugu code-switching.
    # Dedicated STT is recognition-only, never a source of owner authority.
    return types.LiveConnectConfig(
        response_modalities=["TEXT"],
        input_audio_transcription=types.AudioTranscriptionConfig(language_codes=[]),
    )

def validate_live_turns(turns):
    """Reject forbidden history rather than quietly changing its authority."""
    for turn in turns:
        if turn.role != "user":
            raise ValueError("Live 1 Bidi supports user turns only; no history replay")
    return turns

def typed_user_turn(text: str):
    """Transport text only. Callers must enforce existing session scope."""
    if not text.strip():
        raise ValueError("empty text")
    return validate_live_turns([types.Content(role="user", parts=[types.Part(text=text)])])

def read_transcription(message):
    """Documented dedicated-STT final and interim fields stay separate.

    A final is not a capability grant, and must pass normal room/owner
    authorization, turn deduplication and application routing downstream.
    No model-turn text or interim is substituted for a final.
    """
    sc = message.server_content
    if sc is None:
        return (None, None)
    interim = sc.interim_input_transcription
    final = sc.input_transcription
    def text_or_none(value):
        return value.text if value and value.text and value.text.strip() else None
    return text_or_none(interim), text_or_none(final)

def pcm_chunk(data: bytes):
    # 100ms at 16k mono signed 16-bit PCM; no WAV headers or odd bytes.
    if not isinstance(data, bytes) or len(data) != 3200:
        raise ValueError("expected exact 100ms 16kHz mono s16le PCM")
    return types.Blob(data=data, mime_type="audio/pcm;rate=16000")
