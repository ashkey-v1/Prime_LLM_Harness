import unittest
from unittest.mock import patch

import numpy as np
import sounddevice as sd

from interface.voice import VoiceInput


class FakeInputStream:
    def __init__(self, **_kwargs):
        pass

    def __enter__(self):
        self.calls = 0
        return self

    def __exit__(self, *args):
        return False

    def read(self, frames):
        self.calls += 1
        if self.calls <= 20:
            return np.zeros((frames, 1), dtype=np.float32), False
        if self.calls == 21:
            return np.full((frames, 1), 0.1, dtype=np.float32), False
        return np.zeros((frames, 1), dtype=np.float32), False


class FakeWhisperModel:
    def __init__(self, model_name, device, compute_type):
        self.device = device
        self.compute_type = compute_type


class VoiceRecoveryTests(unittest.TestCase):
    def test_lazy_gpu_transcription_failure_retries_on_cpu(self):
        voice = VoiceInput()
        voice.model = object()
        voice.device = "cuda"
        attempts = []

        def transcribe(_audio):
            attempts.append(voice.device)
            if voice.device == "cuda":
                raise RuntimeError("simulated lazy CUDA inference failure")
            return "CPU recovery succeeded"

        voice._transcribe_all = transcribe
        with patch.object(sd, "InputStream", FakeInputStream), \
             patch("faster_whisper.WhisperModel", FakeWhisperModel), \
             patch("interface.voice._error_journal.record"):
            result = voice.listen_once()

        self.assertEqual(result, "CPU recovery succeeded")
        self.assertEqual(attempts, ["cuda", "cpu"])
        self.assertEqual(voice.device, "cpu")
        self.assertIsInstance(voice.model, FakeWhisperModel)


if __name__ == "__main__":
    unittest.main()
