"""Tests for the optional voice pipeline configuration and lazy behavior."""
import unittest

from voice import VoiceError, VoicePipeline


class VoicePipelineTests(unittest.TestCase):
    def test_empty_audio_does_not_initialize_whisper(self):
        pipeline = VoicePipeline()
        self.assertEqual(pipeline.transcribe(None), "")
        self.assertIsNone(pipeline._whisper)

    def test_missing_piper_model_has_actionable_error(self):
        pipeline = VoicePipeline(piper_model=None)
        with self.assertRaisesRegex(VoiceError, "PRIME_PIPER_MODEL"):
            pipeline._load_piper()

    def test_barge_in_during_synthesis_skips_stale_playback(self):
        import threading

        class Chunk:
            audio_int16_bytes = b"\x00\x00"

        class FakeVoice:
            config = type("Config", (), {"sample_rate": 22050})()
            def synthesize(self, _text):
                yield Chunk()

        class FakeAudio:
            played = False
            def play(self, *_args, **_kwargs):
                self.played = True

        pipeline = VoicePipeline()
        pipeline._piper = FakeVoice()
        pipeline._audio = FakeAudio()
        cancelled = threading.Event()
        cancelled.set()
        pipeline.speak("This must not play.", cancel_event=cancelled)
        self.assertFalse(pipeline._audio.played)


if __name__ == "__main__":
    unittest.main()
