"""Local voice I/O for PRIME.

Speech recognition: faster-whisper with CUDA 12 runtime discovery and CPU recovery.
Speech synthesis: Piper using en_US-danny-low.
Each complete assistant response is synthesized as one job; no streaming.
"""
import os
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import wave
import unicodedata
from pathlib import Path

from core.error_journal import ErrorJournal

_error_journal = ErrorJournal(Path(__file__).resolve().parents[1] / "capabilities" / "data" / "errors.jsonl")


def _register_nvidia_dll_directories():
    """Register pip-installed NVIDIA runtime DLL folders before CTranslate2 loads."""
    if os.name != "nt":
        return []
    try:
        import nvidia
    except ImportError:
        return []
    root = Path(next(iter(nvidia.__path__))).resolve()
    handles = []
    # CUDA 12 packages use these namespace paths. Keep handles alive for process lifetime.
    for relative in ("cublas/bin", "cuda_runtime/bin", "cudnn/bin",
                     "cuda_nvrtc/bin", "curand/bin", "cufft/bin", "nvjitlink/bin"):
        folder = root / relative
        if folder.is_dir():
            folder_text = str(folder)
            # CTranslate2's Windows loader may use LoadLibrary rather than the
            # Python DLL-directory search API, so make these wheel-local paths
            # visible through PATH as well.
            current_path = os.environ.get("PATH", "")
            if folder_text.casefold() not in current_path.casefold().split(os.pathsep):
                os.environ["PATH"] = folder_text + os.pathsep + current_path
            try:
                handles.append(os.add_dll_directory(folder_text))
            except OSError:
                pass
    return handles


def prepare_speech_text(text):
    """Convert assistant output into plain, TTS-safe prose.

    Only letters, numbers, whitespace and , . ! ? are passed to Piper.
    This operates on a speech-only copy; the displayed assistant response is untouched.
    """
    if not text:
        return ""

    # Remove code blocks and link destinations while keeping readable link labels.
    tick = chr(96)
    text = re.sub(tick * 3 + r"[\s\S]*?" + tick * 3, " ", str(text))
    text = re.sub(tick + r"([^" + tick + r"]+)" + tick, r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"https?://\S+", " ", text)

    # Strip common Markdown structure before applying the strict character policy.
    text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[-*+]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+[.)]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*(.*?)\*\*|__(.*?)__", lambda m: m.group(1) or m.group(2), text)
    text = re.sub(r"(?<!\*)(?!\s)\*(.*?)(?<!\s)\*(?!\*)", r"\1", text)
    text = re.sub(r"(?<!_)(?!\s)_(.*?)(?<!\s)_(?!_)", r"\1", text)

    # Replace unsupported characters, including emojis and lone surrogates, with spaces.
    cleaned = []
    for ch in text:
        if ch.isalnum() or ch.isspace() or ch in ",.!?:;'":
            cleaned.append(ch)
        else:
            cleaned.append(" ")
    return re.sub(r"\s+", " ", "".join(cleaned)).strip()


class PiperSpeaker:
    """Piper speech synthesis with a single worker and complete-response playback."""

    def __init__(self):
        model_setting = Path(os.getenv(
            "PRIME_PIPER_MODEL",
            str(Path(__file__).resolve().parents[1] / "resources" / "models" / "tts" / "en_US-danny-low.onnx")
        )).expanduser()
        if not model_setting.is_absolute():
            project_root = Path(__file__).resolve().parents[1]
            if model_setting.parts and model_setting.parts[0].lower() == "models":
                model_setting = project_root / "resources" / "models" / Path(*model_setting.parts[1:])
            else:
                model_setting = project_root / model_setting
        self.model = str(model_setting.resolve())
        self.executable = os.getenv("PRIME_PIPER_EXECUTABLE", "piper")
        self.sentence_silence = os.getenv("PRIME_TTS_SENTENCE_SILENCE", "0.08")
        self.jobs = queue.Queue()
        self.worker = threading.Thread(target=self._worker, daemon=True)
        self.worker.start()
        print("[PRIME voice] Piper selected · voice: en_US-danny-low")

    def say(self, text):
        speech_text = prepare_speech_text(text)
        if speech_text:
            self.jobs.put(speech_text)

    def _worker(self):
        import numpy as np
        import sounddevice as sd
        while True:
            text = self.jobs.get()
            try:
                if not os.path.isfile(self.model):
                    print(f"\n[PRIME voice] Piper model missing: {self.model}")
                    continue
                if not shutil.which(self.executable) and not os.path.isfile(self.executable):
                    print("\n[PRIME voice] Piper executable missing.")
                    continue
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp:
                    wav_path = temp.name
                try:
                    command = [self.executable, "--model", self.model,
                               "--output_file", wav_path, "--sentence-silence", self.sentence_silence]
                    result = subprocess.run(command, input=text.encode("utf-8"),
                                            capture_output=True, check=False)
                    if result.returncode != 0:
                        error_text = result.stderr.decode("utf-8", errors="replace")[-1500:]
                        _error_journal.record(
                            f"Piper exited with code {result.returncode}: {error_text}",
                            component="voice", operation="Piper speech synthesis"
                        )
                        print(f"\n[PRIME voice] Piper error: {error_text[-500:]}")
                        continue
                    with wave.open(wav_path, "rb") as audio:
                        channels, rate, width = audio.getnchannels(), audio.getframerate(), audio.getsampwidth()
                        frames = audio.readframes(audio.getnframes())
                    if width != 2:
                        print("[PRIME voice] Unsupported Piper WAV sample width.")
                        continue
                    samples = np.frombuffer(frames, dtype=np.int16)
                    if channels > 1:
                        samples = samples.reshape(-1, channels)
                    sd.play(samples, rate, blocking=True)
                finally:
                    try:
                        os.unlink(wav_path)
                    except OSError:
                        pass
            except Exception as exc:
                _error_journal.record(exc, component="voice", operation="Piper playback")
                print(f"\n[PRIME voice] Piper playback error: {type(exc).__name__}: {exc}")
            finally:
                self.jobs.task_done()

    def wait(self):
        self.jobs.join()

    def stop(self):
        import sounddevice as sd
        sd.stop()
        while True:
            try:
                self.jobs.get_nowait()
                self.jobs.task_done()
            except queue.Empty:
                break


SpeechSpeaker = PiperSpeaker


class VoiceInput:
    def __init__(self):
        self.model_name = os.getenv("PRIME_STT_MODEL", "small")
        self.model = None
        self.device = None
        self._dll_handles = []

    def _load_cpu(self, WhisperModel):
        self.model = WhisperModel(self.model_name, device="cpu", compute_type="int8")
        self.device = "cpu"
        print("[PRIME voice] Speech recognition ready (CPU int8 fallback).")

    def load(self):
        if self.model is not None:
            return
        # DLL search paths must be registered before importing/initializing CTranslate2.
        self._dll_handles = _register_nvidia_dll_directories()
        from faster_whisper import WhisperModel
        print(f"\n[PRIME voice] Loading speech recognition model ({self.model_name})...")
        try:
            import ctranslate2
            if ctranslate2.get_cuda_device_count() > 0:
                self.model = WhisperModel(self.model_name, device="cuda", compute_type="float16")
                self.device = "cuda"
                print("[PRIME voice] Speech recognition model loaded for NVIDIA GPU.")
                return
            print("[PRIME voice] No CUDA device detected; using CPU.")
        except Exception as exc:
            _error_journal.record(
                exc, component="voice", operation="CUDA speech model initialization",
                status="recovered", details={"fallback": "CPU int8"}
            )
            print(f"[PRIME voice] GPU initialization failed; falling back to CPU: {type(exc).__name__}: {exc}")
        self._load_cpu(WhisperModel)

    def _transcribe_all(self, audio):
        segments, _info = self.model.transcribe(
            audio, language="en", beam_size=3, vad_filter=True,
            condition_on_previous_text=False
        )
        # faster-whisper performs inference lazily while this iterator is consumed.
        return " ".join(segment.text.strip() for segment in segments).strip()

    def listen_once(self):
        """Listen until speech is followed by sufficient silence."""
        import numpy as np
        import sounddevice as sd

        self.load()
        print("\n[PRIME listening] Speak naturally. Say 'exit voice mode' to return to text.")
        chunks = []
        speech_started = False
        silence_frames = 0
        noise_levels = []
        max_seconds = float(os.getenv("PRIME_MAX_UTTERANCE_SECONDS", "20"))
        silence_limit = int(float(os.getenv("PRIME_END_SILENCE_SECONDS", "0.9")) * 1000 / 30)
        max_frames = int(max_seconds * 1000 / 30)
        frame_samples = int(16000 * 30 / 1000)
        try:
            with sd.InputStream(samplerate=16000, channels=1, dtype="float32",
                                blocksize=frame_samples) as stream:
                for _ in range(20):
                    block, _overflowed = stream.read(frame_samples)
                    noise_levels.append(float(np.sqrt(np.mean(block * block)) + 1e-9))
                threshold = max(0.009, float(np.median(noise_levels)) * 2.8)
                for _ in range(max_frames):
                    block, _overflowed = stream.read(frame_samples)
                    audio_block = block[:, 0].copy()
                    level = float(np.sqrt(np.mean(audio_block * audio_block)) + 1e-9)
                    if level >= threshold:
                        speech_started = True
                        silence_frames = 0
                        chunks.append(audio_block)
                    elif speech_started:
                        chunks.append(audio_block)
                        silence_frames += 1
                        if silence_frames >= silence_limit:
                            break
        except Exception as exc:
            raise RuntimeError(f"Microphone capture failed: {exc}") from exc

        if not speech_started or not chunks:
            return ""
        audio = np.concatenate(chunks)
        try:
            return self._transcribe_all(audio)
        except Exception as exc:
            if self.device != "cuda":
                raise
            _error_journal.record(
                exc, component="voice", operation="CUDA speech transcription",
                status="recovered", details={"fallback": "CPU int8"}
            )
            print(f"\n[PRIME voice] GPU transcription failed ({type(exc).__name__}: {exc}).")
            print("[PRIME voice] Retrying this utterance on CPU; voice mode will remain active.")
            from faster_whisper import WhisperModel
            self.model = None
            self._load_cpu(WhisperModel)
            return self._transcribe_all(audio)
