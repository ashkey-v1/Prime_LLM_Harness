from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

core_path = PROJECT_ROOT / "prime_core.py"
core = core_path.read_text(encoding="utf-8")

# Stop feeding partial LLM tokens into TTS.
core = core.replace(
'''                        console.print(part, end="", highlight=False)
                        if speaker:
                            speaker.stream(part)
''',
'''                        console.print(part, end="", highlight=False)
'''
)
core = core.replace(
'''        if speaker and content_parts:
            speaker.flush()
''',
''
)

# Speak only once the complete final assistant response is available.
old = '''        if not calls:
            if result["content"]:
                messages.append({"role": "assistant", "content": result["content"]})
            return True
'''
new = '''        if not calls:
            if result["content"]:
                messages.append({"role": "assistant", "content": result["content"]})
                if speaker:
                    speaker.say(result["content"])
            return True
'''
if old not in core:
    raise SystemExit("Could not locate run_turn final-response block; prime_core.py not written.")
core = core.replace(old, new, 1)
core_path.write_text(core, encoding="utf-8")

voice_path = PROJECT_ROOT / "voice.py"
voice = voice_path.read_text(encoding="utf-8")
start = voice.index("class SpeechSpeaker:")
end = voice.index("class VoiceInput:")
original_class = '''class SpeechSpeaker:
    """Kokoro-first speaker with automatic Piper fallback."""

    def __init__(self):
        self.model_path = os.getenv(
            "PRIME_TTS_MODEL",
            os.path.join("models", "tts", "kokoro-v1.0.int8.onnx")
        )
        self.voices_path = os.getenv(
            "PRIME_TTS_VOICES",
            os.path.join("models", "tts", "voices-v1.0.bin")
        )
        self.voice = os.getenv("PRIME_TTS_VOICE", "am_michael")
        self.fallback = None
        self.tts = None
        self.jobs = queue.Queue()
        self.worker = threading.Thread(target=self._worker, daemon=True)
        self.worker.start()

    def say(self, text):
        """Queue one complete assistant response for speech synthesis."""
        speech_text = prepare_speech_text(text)
        if speech_text:
            self.jobs.put(speech_text)

    def _worker(self):
        import numpy as np
        import sounddevice as sd

        try:
            from kokoro_onnx import Kokoro
            if not os.path.isfile(self.model_path):
                raise FileNotFoundError(
                    f"Kokoro model not found: {self.model_path}. Run python voice_setup.py"
                )
            if not os.path.isfile(self.voices_path):
                raise FileNotFoundError(
                    f"Kokoro voices file not found: {self.voices_path}. Run python voice_setup.py"
                )
            self.tts = Kokoro(self.model_path, self.voices_path)
            print(f"[PRIME voice] Kokoro 82M ready · voice: {self.voice}")
        except Exception as exc:
            print(f"[PRIME voice] Kokoro unavailable ({exc}); switching to Piper fallback.")
            self.fallback = PiperFallbackSpeaker()

        while True:
            text = self.jobs.get()
            try:
                if self.fallback is not None:
                    self.fallback.say(text)
                    self.fallback.wait()
                    continue

                samples, sample_rate = self.tts.create(
                    text,
                    voice=self.voice,
                    speed=float(os.getenv("PRIME_TTS_SPEED", "1.0")),
                    lang="en-us",
                )
                audio = np.asarray(samples, dtype=np.float32)
                if audio.size:
                    sd.play(audio, sample_rate, blocking=True)
            except Exception as exc:
                print(f"\\\\n[PRIME voice] Kokoro synthesis/playback error: {exc}")
            finally:
                self.jobs.task_done()

    def wait(self):
        self.jobs.join()
        if self.fallback is not None:
            self.fallback.wait()

    def stop(self):
        import sounddevice as sd
        sd.stop()
        while True:
            try:
                self.jobs.get_nowait()
                self.jobs.task_done()
            except queue.Empty:
                break
        if self.fallback is not None:
            self.fallback.stop()


'''
voice = voice[:start] + original_class + voice[end:]
voice_path.write_text(voice, encoding="utf-8")

# Remove temporary patch scripts created during the experiment.
for name in (
    "enable_voice_streaming_patch.py",
    "fix_streaming_location.py",
    "fix_streaming_regex.py",
    "tune_voice_chunk_size.py",
    "overlap_tts_workers.py",
):
    path = Path(name)
    if path.exists():
        path.unlink()

print("Rolled back incremental TTS. Full-response synthesis and sequential playback restored.")
