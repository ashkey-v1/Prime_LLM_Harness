import unittest

from prime_core import (
    _activate_voice_mode_context,
    _deactivate_voice_mode_context,
)


class VoiceMessageOrderTests(unittest.TestCase):
    def test_voice_context_stays_inside_leading_system_message(self):
        messages = [
            {"role": "system", "content": "PRIME base instructions"},
            {"role": "user", "content": "hello"},
            {"role": "assistant", "content": "hi"},
        ]
        original = messages[0]["content"]

        saved = _activate_voice_mode_context(messages)
        self.assertEqual(saved, original)
        self.assertEqual(messages[0]["role"], "system")
        self.assertIn("VOICE MODE IS ACTIVE", messages[0]["content"])
        self.assertEqual(
            [i for i, message in enumerate(messages) if message["role"] == "system"],
            [0],
        )

        _deactivate_voice_mode_context(messages, saved)
        self.assertEqual(messages[0]["content"], original)
        self.assertEqual(len(messages), 3)

    def test_voice_context_rejects_missing_leading_system_message(self):
        with self.assertRaises(ValueError):
            _activate_voice_mode_context([{"role": "user", "content": "hello"}])


if __name__ == "__main__":
    unittest.main()
