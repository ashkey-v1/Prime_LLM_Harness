import base64
import unittest

from prime_workspace.integrations.gmail import GmailConnector
import prime_core
from prime_core import progressive_loader, permission_manager


class TestGmailIntegration(unittest.TestCase):
    def test_plain_text_body_decodes(self):
        encoded = base64.urlsafe_b64encode("Hello PRIME".encode()).decode().rstrip("=")
        self.assertEqual(GmailConnector._extract_body({
            "mimeType": "text/plain", "body": {"data": encoded}
        }), "Hello PRIME")

    def test_multipart_prefers_plain_text(self):
        plain = base64.urlsafe_b64encode(b"Plain body").decode().rstrip("=")
        html = base64.urlsafe_b64encode(b"<b>HTML</b>").decode().rstrip("=")
        payload = {"mimeType": "multipart/alternative", "parts": [
            {"mimeType": "text/html", "body": {"data": html}},
            {"mimeType": "text/plain", "body": {"data": plain}},
        ]}
        self.assertEqual(GmailConnector._extract_body(payload), "Plain body")

    def test_gmail_requires_local_model_endpoint(self):
        self.assertTrue(prime_core.is_local_model_endpoint("http://127.0.0.1:9931/v1"))
        self.assertTrue(prime_core.is_local_model_endpoint("http://localhost:9931/v1"))
        self.assertFalse(prime_core.is_local_model_endpoint("https://api.example.com/v1"))

    def test_gmail_tools_load_only_when_integrations_are_requested(self):
        initial = progressive_loader.initial_tools()
        initial_names = {x["function"]["name"] for x in initial}
        self.assertIn("request_capabilities", initial_names)
        self.assertIn("search_memory", initial_names)
        self.assertIn("load_skill", initial_names)
        mail = progressive_loader.expand({"request_capabilities"}, ["integrations"])
        mail_names = set(mail["tools_added"])
        self.assertIn("gmail_search", mail_names)
        self.assertIn("gmail_read", mail_names)
        self.assertNotIn("gmail_search", {
            x["function"]["name"] for x in progressive_loader.initial_tools()
        })

    def test_trusted_reads_and_drafts_are_automatic_in_supervised_mode(self):
        previous_mode = permission_manager.mode
        try:
            permission_manager.set_mode("supervised")
            self.assertEqual(permission_manager.evaluate("gmail_search", {"query": "is:unread"})["decision"], "allow")
            self.assertEqual(permission_manager.evaluate("gmail_create_draft", {
                "to": "person@example.com", "subject": "Draft", "body": "Hello"
            })["decision"], "allow")
        finally:
            permission_manager.set_mode(previous_mode)

    def test_restricted_mode_blocks_draft_creation(self):
        previous_mode = permission_manager.mode
        try:
            permission_manager.set_mode("restricted")
            self.assertEqual(permission_manager.evaluate("gmail_create_draft", {
                "to": "person@example.com", "subject": "Draft", "body": "Hello"
            })["decision"], "deny")
        finally:
            permission_manager.set_mode(previous_mode)

    def test_send_requires_explicit_approval(self):
        previous_mode = permission_manager.mode
        try:
            permission_manager.set_mode("supervised")
            decision = permission_manager.evaluate("gmail_send_email", {
                "to": "person@example.com", "subject": "Test", "body": "Hello"
            })
            self.assertEqual(decision["decision"], "approval_required")
        finally:
            permission_manager.set_mode(previous_mode)


if __name__ == "__main__":
    unittest.main()
