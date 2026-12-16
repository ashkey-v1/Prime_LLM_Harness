import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from prime_workspace.integrations.telegram import TelegramConnector


class FakeTelegram(TelegramConnector):
    def __init__(self, responses, **kwargs):
        super().__init__(token="123456:abcdefghijklmnopqrstuvwxyz", allowed_chat_ids=["555"], **kwargs)
        self.responses = list(responses)
        self.calls = []

    def _request(self, method, payload=None):
        self.calls.append((method, payload))
        return self.responses.pop(0)


class TelegramConnectorTests(unittest.TestCase):
    def test_requires_token_and_allowlist(self):
        with self.assertRaises(RuntimeError):
            TelegramConnector(token="", allowed_chat_ids=["555"]).status()
        with self.assertRaises(RuntimeError):
            TelegramConnector(token="123456:abcdefghijklmnopqrstuvwxyz", allowed_chat_ids=[]).status()

    def test_status_returns_bot_identity(self):
        client = FakeTelegram([{"id": 42, "username": "prime_helper_bot", "first_name": "PRIME"}])
        result = client.status()
        self.assertTrue(result["connected"])
        self.assertEqual(result["username"], "prime_helper_bot")

    def test_updates_filter_non_allowlisted_and_non_private_messages(self):
        with tempfile.TemporaryDirectory() as folder:
            client = FakeTelegram([[
                {"update_id": 8, "message": {"chat": {"id": 555, "type": "private"}, "from": {"id": 555, "username": "owner"}, "text": "hello"}},
                {"update_id": 9, "message": {"chat": {"id": 777, "type": "private"}, "from": {"id": 777}, "text": "not allowed"}},
                {"update_id": 10, "message": {"chat": {"id": -100, "type": "supergroup"}, "from": {"id": 555}, "text": "group"}},
            ]], offset_file=Path(folder) / "offset.json")
            result = client.get_updates(limit=100, wait_seconds=50)
            self.assertEqual(result["count"], 1)
            self.assertEqual(result["updates"][0]["text"], "hello")
            self.assertTrue(result["updates"][0]["untrusted_content"])
            self.assertEqual(client.calls[0][1]["limit"], 20)
            self.assertEqual(client.calls[0][1]["timeout"], 20)
            self.assertEqual(client._load_offset(), 11)

    def test_send_only_allowlisted_chat_and_bounded_text(self):
        client = FakeTelegram([{"chat": {"id": 555}, "message_id": 12}])
        result = client.send_message("555", "Hello")
        self.assertTrue(result["sent"])
        self.assertEqual(client.calls[0][0], "sendMessage")
        with self.assertRaises(PermissionError):
            client.send_message("777", "Hello")
        with self.assertRaises(ValueError):
            client.send_message("555", "x" * 4097)

    def test_non_text_updates_are_ignored(self):
        with tempfile.TemporaryDirectory() as folder:
            client = FakeTelegram([[
                {"update_id": 1, "message": {"chat": {"id": 555, "type": "private"}, "from": {"id": 555}, "photo": []}},
            ]], offset_file=Path(folder) / "offset.json")
            self.assertEqual(client.get_updates()["count"], 0)


if __name__ == "__main__":
    unittest.main()
