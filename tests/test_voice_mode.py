"""Tests for the non-barge-in voice interaction loop."""
import unittest
from unittest.mock import Mock, patch

from voice_mode import run_voice_mode


class VoiceModeTests(unittest.TestCase):
    def test_generation_does_not_start_a_second_microphone_listener(self):
        voice = Mock()
        voice.listen_once.return_value = object()
        voice.transcribe.return_value = "hello PRIME"
        session = Mock()
        session.send_stream.return_value = "Hello."
        display = Mock()
        adapter = Mock()

        run_voice_mode(session, adapter, voice, lambda: display, lambda _display: None)

        voice.listen_once.assert_called_once_with(start_timeout=None)
        session.send_stream.assert_called_once()
        voice.speak.assert_called_once_with("Hello.")
        adapter.cancel_generation.assert_not_called()

    def test_ctrl_c_during_generation_cancels_and_returns_to_text(self):
        voice = Mock()
        voice.listen_once.return_value = object()
        voice.transcribe.return_value = "hello PRIME"
        session = Mock()
        session.send_stream.side_effect = KeyboardInterrupt()
        display = Mock()
        adapter = Mock()

        with patch("builtins.print"):
            run_voice_mode(session, adapter, voice, lambda: display, lambda _display: None)

        adapter.cancel_generation.assert_called_once()
        voice.stop_playback.assert_called_once()
        display.finish.assert_called_once()
        voice.speak.assert_not_called()


if __name__ == "__main__":
    unittest.main()
