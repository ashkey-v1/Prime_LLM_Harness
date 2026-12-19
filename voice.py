"""Local microphone, Faster-Whisper STT, and Piper TTS for PRIME V2.

Configure PRIME_PIPER_MODEL to the .onnx voice file. The matching .onnx.json
sidecar must be beside it. Audio I/O is lazy-loaded so text-only PRIME works
without optional audio packages or a configured voice model.
"""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path
from typing import Any, Callable



class VoiceError(RuntimeError):
    """Raised for microphone, transcription, or speech-synthesis failures."""


class VoicePipeline:
    def __init__(
        self,
        *,
        piper_model: str | Path | None = None,
        whisper_model: str = "small",
        sample_rate: int = 16000,
        device: str | None = None,
    ) -> None:
        self.piper_model = Path(
            piper_model or os.environ.get("PRIME_PIPER_MODEL", "")
        ).expanduser() if (piper_model or os.environ.get("PRIME_PIPER_MODEL")) else None
        self.whisper_model_name = whisper_model
        self.sample_rate = sample_rate
        self.device = device
        self._whisper = None
        self._piper = None
        self._audio = None
        self._audio_lock = threading.Lock()

    def _sounddevice(self):
        if self._audio is None:
            try:
                import sounddevice as sd
                self._audio = sd
            except Exception as exc:
                raise VoiceError(f"Audio device support is unavailable: {exc}") from exc
        return self._audio

    def _load_whisper(self):
        if self._whisper is not None:
            return self._whisper
        try:
            from faster_whisper import WhisperModel
        except Exception as exc:
            raise VoiceError(f"Faster-Whisper is not installed: {exc}") from exc
        try:
            self._whisper = WhisperModel(
                self.whisper_model_name, device="cuda", compute_type="float16"
            )
            print("[VOICE] Faster-Whisper: NVIDIA CUDA / FP16")
        except Exception as gpu_error:
            try:
                self._whisper = WhisperModel(
                    self.whisper_model_name, device="cpu", compute_type="int8"
                )
                print(f"[VOICE] CUDA unavailable; using CPU / int8 ({gpu_error})")
            except Exception as cpu_error:
                raise VoiceError(
                    f"Could not initialize Faster-Whisper on GPU or CPU: {cpu_error}"
                ) from cpu_error
        return self._whisper

    def validate_output(self) -> None:
        """Check the configured Piper model before entering voice mode."""
        self._load_piper()

    def _load_piper(self):
        if self._piper is not None:
            return self._piper
        if self.piper_model is None:
            raise VoiceError(
                "Piper voice model is not configured. Set PRIME_PIPER_MODEL "
                "to the en_US-danny-low.onnx file."
            )
        if not self.piper_model.is_file():
            raise VoiceError(f"Piper voice model not found: {self.piper_model}")
        try:
            from piper import PiperVoice
            self._piper = PiperVoice.load(self.piper_model)
        except Exception as exc:
            raise VoiceError(f"Could not load Piper voice: {exc}") from exc
        return self._piper

    def listen_once(
        self,
        *,
        stop_event: threading.Event | None = None,
        on_speech_start: Callable[[], None] | None = None,
        speech_filter: Callable[[], bool] | None = None,
        start_timeout: float | None = 60.0,
        max_seconds: float = 25.0,
        silence_seconds: float = 0.8,
    ) -> Any | None:
        """Record one utterance using a simple RMS voice-activity detector.

        If stop_event is set before speech starts, return None. Once speech
        starts, finish that utterance even if stop_event becomes set.
        """
        import numpy as np
        sd = self._sounddevice()
        block = 1024
        frames = []
        speaking = False
        silence_blocks = 0
        required_silence = max(1, int(silence_seconds * self.sample_rate / block))
        started_at = time.monotonic()
        speech_at = None
        noise_floor = 0.003
        threshold = 0.012

        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype="float32",
                blocksize=block,
                device=self.device,
            ) as stream:
                while True:
                    if not speaking and stop_event is not None and stop_event.is_set():
                        return None
                    if not speaking and start_timeout is not None:
                        if time.monotonic() - started_at >= start_timeout:
                            return None
                    chunk, overflowed = stream.read(block)
                    audio = np.asarray(chunk, dtype=np.float32).reshape(-1)
                    rms = float(np.sqrt(np.mean(np.square(audio)))) if audio.size else 0.0

                    if not speaking:
                        noise_floor = min(0.03, max(0.0005, noise_floor * 0.95 + rms * 0.05))
                        threshold = max(0.012, noise_floor * 3.2)
                        if rms >= threshold:
                            if speech_filter is not None and not speech_filter():
                                continue
                            speaking = True
                            speech_at = time.monotonic()
                            frames.append(audio.copy())
                            if on_speech_start:
                                on_speech_start()
                        continue

                    frames.append(audio.copy())
                    if rms < threshold * 0.65:
                        silence_blocks += 1
                    else:
                        silence_blocks = 0

                    elapsed = time.monotonic() - speech_at
                    if silence_blocks >= required_silence and elapsed >= 0.25:
                        break
                    if elapsed >= max_seconds:
                        break
        except Exception as exc:
            raise VoiceError(f"Microphone capture failed: {exc}") from exc

        if not frames:
            return None
        return np.concatenate(frames).astype(np.float32, copy=False)

    def transcribe(self, audio: np.ndarray) -> str:
        if audio is None or not len(audio):
            return ""
        model = self._load_whisper()
        try:
            segments, _info = model.transcribe(
                audio,
                language=None,
                vad_filter=True,
                beam_size=1,
                condition_on_previous_text=False,
            )
            return " ".join(segment.text.strip() for segment in segments).strip()
        except Exception as exc:
            raise VoiceError(f"Speech transcription failed: {exc}") from exc

    def listen_and_transcribe(self, **kwargs) -> str:
        audio = self.listen_once(**kwargs)
        return self.transcribe(audio) if audio is not None else ""

    def stop_playback(self) -> None:
        if self._audio is not None:
            try:
                self._audio.stop()
            except Exception:
                pass

    def speak(self, text: str, cancel_event: threading.Event | None = None) -> None:
        """Synthesize and play speech; a cancellation event can abort before playback."""
        text = " ".join(str(text).split()).strip()
        if not text:
            return
        voice = self._load_piper()
        sd = self._sounddevice()
        try:
            audio_bytes = b"".join(
                chunk.audio_int16_bytes for chunk in voice.synthesize(text)
            )
            if not audio_bytes or (cancel_event is not None and cancel_event.is_set()):
                return
            import numpy as np
            samples = np.frombuffer(audio_bytes, dtype=np.int16)
            sd.play(samples, samplerate=voice.config.sample_rate, blocking=True)
        except Exception as exc:
            raise VoiceError(f"Piper speech playback failed: {exc}") from exc

    def speak_interruptibly(self, text: str) -> str:
        """Play TTS while listening for barge-in; return the interrupting utterance."""
        finished = threading.Event()
        playback_error: list[BaseException] = []
        interrupted = threading.Event()

        def playback():
            try:
                self.speak(text, cancel_event=interrupted)
            except BaseException as exc:
                playback_error.append(exc)
            finally:
                finished.set()

        worker = threading.Thread(target=playback, name="prime-piper-playback", daemon=True)
        worker.start()
        def stop_for_barge_in():
            interrupted.set()
            self.stop_playback()

        try:
            audio = self.listen_once(
                stop_event=finished,
                start_timeout=None,
                on_speech_start=stop_for_barge_in,
            )
            worker.join(timeout=2.0)
            if playback_error:
                raise VoiceError(str(playback_error[0])) from playback_error[0]
            return self.transcribe(audio) if audio is not None else ""
        finally:
            self.stop_playback()
            finished.set()
            worker.join(timeout=2.0)
