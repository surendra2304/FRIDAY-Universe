"""Explicit, opt-in Gemini hybrid VAD transport for the reviewed SDK pins.

The stock LiveKit Google 1.8.10 sender has no audio_stream_end branch.
Google's automatic-AAD hybrid mode supports that marker after a verified
local speech end. This adapter owns one ordered sender and never writes
to a private active WebSocket from a competing task. It does not synthesize,
promote, or rewrite transcripts, and local VAD never authorizes an action.

The small adaptations of RealtimeModel.session, RealtimeSession.push_audio,
and RealtimeSession._send_task are based on LiveKit's Apache-2.0 Google
plugin 1.8.10. Private implementation interfaces are deliberately version
pinned and tested; unsupported versions leave the ordinary worker intact.
"""
from __future__ import annotations

import asyncio
import importlib.metadata
import logging
import math
from array import array
from collections import Counter
from dataclasses import dataclass

from google.genai import types
from pydantic import Field
from livekit import rtc
from livekit.agents import vad as lk_vad
from livekit.plugins.google.realtime import realtime_api as sdk
from livekit.plugins import silero

logger = logging.getLogger("friday.voice.hybrid")

# Exact deployed and reviewed interfaces. No automatic provider/SDK upgrade.
_PINS = {
    "livekit": "1.2.0",
    "livekit-agents": "1.8.11",
    "livekit-plugins-google": "1.8.10",
    "livekit-plugins-silero": "1.8.10",
    "google-genai": "2.33.0",
}
_SAMPLE_RATE = 16000
_MIN_SPEECH = 0.10
_MIN_SILENCE = 1.20
_MAX_EVENT_LAG_SAMPLES = int(.30 * _SAMPLE_RATE)
_ENERGY_FLOOR = 200.0


class HybridUnavailable(RuntimeError):
    """The explicit adapter cannot be used safely on this configuration."""


def _require_pins() -> None:
    try:
        for package, version in _PINS.items():
            if importlib.metadata.version(package) != version:
                raise HybridUnavailable("unsupported Gemini hybrid SDK versions")
    except importlib.metadata.PackageNotFoundError as exc:
        raise HybridUnavailable("missing Gemini hybrid SDK dependency") from exc
    if sdk.INPUT_AUDIO_SAMPLE_RATE != _SAMPLE_RATE or sdk.INPUT_AUDIO_CHANNELS != 1:
        raise HybridUnavailable("unsupported Gemini wire audio shape")


def _above_floor(frame: rtc.AudioFrame) -> bool:
    try:
        data = bytes(frame.data)
        if len(data) < 2 or len(data) % 2:
            return False
        samples = array("h")
        samples.frombytes(data)
        return math.sqrt(sum(int(s) * int(s) for s in samples) / len(samples)) >= _ENERGY_FLOOR
    except Exception:
        return False


class _EpochAudio(types.LiveClientRealtimeInput):
    # Same typed PCM shape/counters as upstream, but never carry old audio
    # from an abandoned sender epoch into a new provider connection.
    hybrid_epoch: int = Field(exclude=True)


@dataclass(frozen=True)
class _OrderedStreamEnd:
    epoch: int
    turn: int
    start_sample: int
    end_sample: int


class HybridRealtimeModel(sdk.RealtimeModel):
    """Existing Gemini model with explicit, locally verified hybrid EOS."""

    def __init__(self, *, local_vad=None, **kwargs):
        _require_pins()
        config = kwargs.get("realtime_input_config")
        aad = getattr(config, "automatic_activity_detection", None)
        if aad is None or getattr(aad, "disabled", False) is True:
            raise HybridUnavailable("hybrid EOS requires provider automatic activity detection")
        if kwargs.get("input_audio_transcription") is None:
            raise HybridUnavailable("hybrid EOS requires explicit input transcription")
        try:
            self.hybrid_vad = local_vad or silero.VAD.load(
                min_speech_duration=_MIN_SPEECH,
                min_silence_duration=_MIN_SILENCE,
                prefix_padding_duration=.20,
                max_buffered_speech=12.0,
                activation_threshold=.50,
                sample_rate=_SAMPLE_RATE,
                force_cpu=True,
            )
        except Exception as exc:
            raise HybridUnavailable("local VAD initialization failed") from exc
        super().__init__(**kwargs)
        if not self.capabilities.turn_detection or not self.capabilities.user_transcription:
            raise HybridUnavailable("provider capabilities do not preserve automatic ASR")
 
    def session(self, *, turn_detection_disabled: bool = False) -> HybridRealtimeSession:
        # Same ownership as the pinned upstream session factory; no monkeypatch.
        if turn_detection_disabled:
            raise HybridUnavailable("hybrid EOS cannot hand turn detection to manual mode")
        session = HybridRealtimeSession(self)
        self._sessions.add(session)
        return session


class HybridRealtimeSession(sdk.RealtimeSession):
    def __init__(self, realtime_model: HybridRealtimeModel) -> None:
        self._hybrid_vad = realtime_model.hybrid_vad
        self._hybrid_epoch = 0
        self._hybrid_stream = None
        self._hybrid_task: asyncio.Task | None = None
        self._hybrid_active = False
        self._hybrid_closed = False
        self._hybrid_cleanups: set[asyncio.Task] = set()
        self._hybrid_provider_session = None
        self._wire_samples = 0
        self._last_energy_sample = -1
        self._turn_serial = 0
        self._last_vad_index = 0
        self._turn_start = -1
        self._local_speaking = False
        self._last_attempted_turn = 0
        self._provider_input_sample = -1
        self._provider_completed_sample = -1
        self._hybrid_counts = Counter({name: 0 for name in (
            "sender_epochs", "audio_rejected_epoch", "local_speech_start", "local_speech_end",
            "end_queued", "end_attempted", "end_send_returned",
            "end_rejected_epoch", "end_rejected_duplicate", "end_rejected_stale",
            "end_rejected_provider_complete", "end_rejected_short_or_unsettled",
            "stale_vad_event",
            "provider_input_event", "provider_input_nonempty", "provider_input_finished",
            "provider_interim_event", "provider_interim_nonempty",
            "provider_interim_finished_flag", "provider_waiting_for_input",
            "provider_generation_complete", "provider_turn_complete",
            "provider_turn_complete_with_input", "provider_turn_reason_present",
            "provider_interaction_status_present",
        )})
        self._metadata_logged = False
        super().__init__(realtime_model)

    async def _close_hybrid_epoch(self, epoch: int | None = None) -> None:
        # Concurrent sender-finally and agent close cannot cancel/close the
        # same VAD stream twice; clear the owned handles before awaiting.
        if epoch is not None and epoch != self._hybrid_epoch:
            return
        self._hybrid_active = False
        self._local_speaking = False
        self._hybrid_provider_session = None
        task, self._hybrid_task = self._hybrid_task, None
        stream, self._hybrid_stream = self._hybrid_stream, None
        if task is not None or stream is not None:
            cleanup = asyncio.create_task(self._dispose_hybrid_stream(task, stream))
            self._hybrid_cleanups.add(cleanup)
            cleanup.add_done_callback(self._hybrid_cleanups.discard)
        pending = tuple(self._hybrid_cleanups)
        if pending:
            # A cancelled sender-finally must not double-cancel the local
            # VAD's own shutdown. Agent aclose also awaits the retained task.
            await asyncio.shield(asyncio.gather(*pending, return_exceptions=True))

    async def _dispose_hybrid_stream(self, task, stream) -> None:
        if task is not None and task is not asyncio.current_task():
            if not task.done():
                task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        if stream is not None:
            try:
                await asyncio.wait_for(stream.aclose(), timeout=3.0)
            except Exception as exc:
                self._hybrid_counts["local_vad_close_failed"] += 1
                logger.warning("VOICE hybrid VAD close failed type=%s", type(exc).__name__)

    async def _open_hybrid_epoch(self, session) -> int:
        await self._close_hybrid_epoch()
        if self._hybrid_epoch:
            # Drop sub-frame/resampler tails belonging to a previous provider
            # connection rather than mix them into a new epoch.
            self._input_resampler = None
            self._bstream = sdk.audio_utils.AudioByteStream(
                sdk.INPUT_AUDIO_SAMPLE_RATE, sdk.INPUT_AUDIO_CHANNELS,
                samples_per_channel=sdk.INPUT_AUDIO_SAMPLE_RATE // 20,
            )
        self._hybrid_epoch += 1
        epoch = self._hybrid_epoch
        self._hybrid_counts["sender_epochs"] += 1
        self._wire_samples = 0
        self._last_energy_sample = -1
        self._turn_serial = 0
        self._last_vad_index = 0
        self._turn_start = -1
        self._local_speaking = False
        self._last_attempted_turn = 0
        self._provider_input_sample = -1
        self._provider_completed_sample = -1
        self._hybrid_provider_session = session
        if self._hybrid_closed:
            return epoch
        try:
            stream = self._hybrid_vad.stream()
            self._hybrid_stream = stream
            self._hybrid_active = True
            self._hybrid_task = asyncio.create_task(
                self._consume_local_vad(stream, epoch), name="friday-gemini-hybrid-vad"
            )
        except Exception as exc:
            self._hybrid_counts["local_vad_open_failed"] += 1
            logger.warning("VOICE hybrid VAD open failed type=%s; retaining provider AAD",
                           type(exc).__name__)
        return epoch

    def push_audio(self, frame: rtc.AudioFrame) -> None:
        # Pinned upstream 16k mono, 50ms wire chunks. Queue audio first, then
        # analyze *those same* PCM blocks; never replay or store audio here.
        for resampled in self._resample_audio(frame):
            for block in self._bstream.write(resampled.data.tobytes()):
                self._send_client_event(_EpochAudio(
                    hybrid_epoch=self._hybrid_epoch,
                    audio=types.Blob(
                        data=block.data.tobytes(),
                        mime_type=f"audio/pcm;rate={sdk.INPUT_AUDIO_SAMPLE_RATE}",
                    ),
                ))
                stream = self._hybrid_stream
                if not self._hybrid_active or stream is None:
                    continue
                self._wire_samples += block.samples_per_channel
                if _above_floor(block):
                    self._last_energy_sample = self._wire_samples
                try:
                    stream.push_frame(block)
                except Exception as exc:
                    self._hybrid_counts["local_vad_push_failed"] += 1
                    self._hybrid_active = False
                    logger.warning("VOICE hybrid VAD push failed type=%s; retaining provider AAD",
                                   type(exc).__name__)

    async def _consume_local_vad(self, stream, epoch: int) -> None:
        try:
            async for event in stream:
                if self._hybrid_closed or not self._hybrid_active or epoch != self._hybrid_epoch:
                    return
                self._on_vad_event(event, epoch)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            self._hybrid_counts["local_vad_read_failed"] += 1
            if epoch == self._hybrid_epoch:
                self._hybrid_active = False
            logger.warning("VOICE hybrid VAD read failed type=%s; retaining provider AAD",
                           type(exc).__name__)

    def _on_vad_event(self, event, epoch: int) -> None:
        if (self._hybrid_closed or not self._hybrid_active
                or epoch != self._hybrid_epoch
                or self._hybrid_provider_session is not self._active_session
                or self._session_should_close.is_set()):
            return
        if event.type not in (lk_vad.VADEventType.START_OF_SPEECH,
                              lk_vad.VADEventType.END_OF_SPEECH):
            return
        idx = event.samples_index
        if (type(idx) is not int or not 0 < idx <= self._wire_samples
                or not math.isfinite(event.speech_duration)
                or not math.isfinite(event.silence_duration)
                or event.speech_duration < 0 or event.silence_duration < 0):
            self._hybrid_counts["invalid_vad_index"] += 1
            return
        # Both START and END are monotonically indexed within the captured
        # PCM epoch. A replayed old START/END pair cannot rearm a turn after
        # its original EOS was sent, even if the sender is otherwise idle.
        if idx <= self._last_vad_index:
            self._hybrid_counts["stale_vad_event"] += 1
            return
        self._last_vad_index = idx
        if event.type == lk_vad.VADEventType.START_OF_SPEECH:
            if self._local_speaking:
                return
            self._turn_serial += 1
            self._turn_start = max(0, idx - int(event.speech_duration * _SAMPLE_RATE))
            self._local_speaking = True
            self._hybrid_counts["local_speech_start"] += 1
            return

        if not self._local_speaking:
            return
        self._local_speaking = False
        self._hybrid_counts["local_speech_end"] += 1
        if event.speech_duration < _MIN_SPEECH or event.silence_duration + .001 < _MIN_SILENCE:
            self._hybrid_counts["end_rejected_short_or_unsettled"] += 1
            return
        # If VAD processing is behind or new above-floor PCM has already
        # entered the queue, a late EOS must not terminate a newer utterance.
        if (self._wire_samples - idx > _MAX_EVENT_LAG_SAMPLES
                or self._last_energy_sample > idx):
            self._hybrid_counts["end_rejected_stale"] += 1
            return
        if self._provider_completed_sample >= self._turn_start:
            self._hybrid_counts["end_rejected_provider_complete"] += 1
            return
        # The marker is in the same queue *after* all audio blocks analyzed by
        # the local VAD and *before* later audio. No concurrent socket send.
        self._send_client_event(_OrderedStreamEnd(
            epoch=epoch, turn=self._turn_serial,
            start_sample=self._turn_start, end_sample=idx,
        ))  # type: ignore[arg-type]  # consumed only by this pinned sender
        self._hybrid_counts["end_queued"] += 1

    def _handle_server_content(self, content: types.LiveServerContent) -> None:
        # Metadata presence only: never retain raw provider payloads, never
        # promote interim or infer a final from waiting/generation flags.
        c = self._hybrid_counts
        text = content.input_transcription
        if text is not None:
            c["provider_input_event"] += 1
            if text.text:
                c["provider_input_nonempty"] += 1
                self._provider_input_sample = self._wire_samples
            if text.finished is True:
                c["provider_input_finished"] += 1
                if self._turn_start >= 0 and self._provider_input_sample >= self._turn_start:
                    self._provider_completed_sample = self._wire_samples
        interim = content.interim_input_transcription
        if interim is not None:
            c["provider_interim_event"] += 1
            if interim.text:
                c["provider_interim_nonempty"] += 1
            if interim.finished is True:
                c["provider_interim_finished_flag"] += 1
        if content.waiting_for_input is True:
            c["provider_waiting_for_input"] += 1
        if content.generation_complete is True:
            c["provider_generation_complete"] += 1
        if content.turn_complete is True:
            c["provider_turn_complete"] += 1
            if self._turn_start >= 0 and self._provider_input_sample >= self._turn_start:
                self._provider_completed_sample = self._wire_samples
                c["provider_turn_complete_with_input"] += 1
        if content.turn_complete_reason is not None:
            c["provider_turn_reason_present"] += 1
        if content.interaction_status is not None:
            c["provider_interaction_status_present"] += 1
        super()._handle_server_content(content)

    async def _send_task(self, session) -> None:
        # Pinned upstream single sender semantics, with one additional
        # epoch-tagged control marker. Use public GenAI send_realtime_input
        # with exactly one documented argument.
        epoch = await self._open_hybrid_epoch(session)
        try:
            async for msg in self._msg_ch:
                async with self._session_lock:
                    if self._session_should_close.is_set() or (
                        not self._active_session or self._active_session != session
                    ):
                        break
                if isinstance(msg, _OrderedStreamEnd):
                    if (msg.epoch != epoch or epoch != self._hybrid_epoch
                            or not self._hybrid_active or self._hybrid_closed
                            or self._hybrid_provider_session is not session):
                        self._hybrid_counts["end_rejected_epoch"] += 1
                        continue
                    if msg.turn <= self._last_attempted_turn:
                        self._hybrid_counts["end_rejected_duplicate"] += 1
                        continue
                    if self._provider_completed_sample >= msg.start_sample:
                        self._hybrid_counts["end_rejected_provider_complete"] += 1
                        continue
                    # A returned websocket send is not an ASR acknowledgment.
                    # A failed/ambiguous attempt is never retried in any epoch.
                    self._last_attempted_turn = msg.turn
                    self._hybrid_counts["end_attempted"] += 1
                    await session.send_realtime_input(audio_stream_end=True)
                    self._hybrid_counts["end_send_returned"] += 1
                elif isinstance(msg, _EpochAudio):
                    # Epoch zero was queued before the initial connection;
                    # keep that valid onset for the first sender. Reconnects
                    # must never send abandoned prior-connection PCM.
                    if msg.hybrid_epoch != epoch and not (
                        msg.hybrid_epoch == 0 and epoch == 1
                    ):
                        self._hybrid_counts["audio_rejected_epoch"] += 1
                        continue
                    if msg.audio is not None:
                        await session.send_realtime_input(audio=msg.audio)
                elif isinstance(msg, types.LiveClientContent):
                    await session.send_client_content(
                        turns=msg.turns,
                        turn_complete=msg.turn_complete if msg.turn_complete is not None else True,
                    )
                elif isinstance(msg, types.LiveClientToolResponse) and msg.function_responses:
                    await session.send_tool_response(function_responses=msg.function_responses)
                elif isinstance(msg, types.LiveClientRealtimeInput):
                    if msg.audio:
                        await session.send_realtime_input(audio=msg.audio)
                    elif msg.video:
                        await session.send_realtime_input(video=msg.video)
                    elif msg.text:
                        await session.send_realtime_input(text=msg.text)
                    elif msg.activity_start:
                        await session.send_realtime_input(activity_start=msg.activity_start)
                    elif msg.activity_end:
                        await session.send_realtime_input(activity_end=msg.activity_end)
                else:
                    logger.warning("VOICE Gemini hybrid sender unhandled type=%s", type(msg).__name__)

                if isinstance(msg, (sdk._ChatCtxContent, sdk._ChatCtxToolResponse)):
                    self._unsent_item_ids -= msg.item_ids
        except Exception as exc:
            if not self._session_should_close.is_set():
                logger.warning("VOICE Gemini hybrid send failed type=%s", type(exc).__name__)
                self._session_error = exc
                self._mark_restart_needed(on_error=True)
        finally:
            await self._close_hybrid_epoch(epoch)

    async def aclose(self) -> None:
        self._hybrid_closed = True
        try:
            await self._close_hybrid_epoch()
        finally:
            try:
                await super().aclose()
            finally:
                if not self._metadata_logged:
                    self._metadata_logged = True
                    logger.info("VOICE_GEMINI_HYBRID_METADATA %s",
                                dict(sorted(self._hybrid_counts.items())))
