"""Regression tests for interrupting an active llama.cpp response stream."""
import threading
import time
import unittest
from unittest.mock import patch

from prime import GenerationCancelled, LlamaCppAdapter


class BlockingResponse:
    def __init__(self):
        self.closed = threading.Event()
        self.started = threading.Event()

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        self.close()

    def __iter__(self):
        payload = b'data: {"choices":[{"delta":{"content":"partial"}}]}\n\n'
        yield payload
        self.started.set()
        self.closed.wait(5)
        if self.closed.is_set():
            raise OSError("stream closed by cancellation")
        yield b"data: [DONE]\n\n"

    def close(self):
        self.closed.set()


class CancellationTests(unittest.TestCase):
    def test_cancel_closes_active_stream_and_raises_cancelled(self):
        adapter = LlamaCppAdapter()
        response = BlockingResponse()
        errors = []

        def fake_urlopen(_request, timeout=None):
            return response

        def run():
            try:
                adapter.chat_stream(
                    [{"role": "user", "content": "hello"}],
                    lambda _chunk: None,
                )
            except BaseException as exc:
                errors.append(exc)

        with patch("prime.urlopen", side_effect=fake_urlopen):
            worker = threading.Thread(target=run)
            worker.start()
            self.assertTrue(response.started.wait(1))
            adapter.cancel_generation()
            worker.join(2)

        self.assertFalse(worker.is_alive(), "cancel did not release the stream")
        self.assertEqual(len(errors), 1)
        self.assertIsInstance(errors[0], GenerationCancelled)

    def test_cancel_without_active_response_is_safe(self):
        adapter = LlamaCppAdapter()
        adapter.cancel_generation()
        self.assertTrue(adapter._cancel_requested.is_set())


if __name__ == "__main__":
    unittest.main()
