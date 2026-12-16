import unittest
from unittest.mock import patch
import urllib.parse

from capabilities.capability_tools import PrimeCapabilities, _TextExtractor


class WebIntelligenceTests(unittest.TestCase):
    def setUp(self):
        self.cap = PrimeCapabilities(".", ".")

    def test_html_extractor_collects_title_description_and_links(self):
        parser = _TextExtractor()
        parser.feed("""<!doctype html><html><head>
            <title>Example Research</title>
            <meta name="description" content="A useful page">
            <link rel="canonical" href="https://example.com/canonical">
            </head><body><p>Evidence text</p>
            <a href="/details">Read details</a>
            <script>ignore_this()</script></body></html>""")
        self.assertEqual(" ".join(parser.title_parts), "Example Research")
        self.assertEqual(parser.description, "A useful page")
        self.assertEqual(parser.canonical, "https://example.com/canonical")
        self.assertIn("Evidence text", parser.parts)
        self.assertNotIn("ignore_this()", parser.parts)
        self.assertEqual(parser.links[0]["url"], "/details")
        self.assertIn("Read details", parser.links[0]["text"])

    def test_web_fetch_rejects_private_redirect_targets(self):
        public_url = "https://example.com/"
        html_body = b"<html><head><title>Public page</title></head><body>Page body</body></html>"

        class Response:
            headers = {"Content-Type": "text/html; charset=utf-8"}
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def geturl(self): return public_url
            def read(self, size): return html_body

        captured = {}
        class Opener:
            def open(self, *args, **kwargs): return Response()

        def build_opener(handler):
            captured["handler"] = handler
            return Opener()

        def validate(url):
            parsed = urllib.parse.urlparse(url)
            if parsed.hostname == "127.0.0.1":
                raise PermissionError("private destination blocked")
            return parsed

        with patch.object(self.cap, "_validate_public_url", side_effect=validate), \
             patch("capabilities.capability_tools.urllib.request.build_opener", side_effect=build_opener):
            result = self.cap.web_fetch(public_url)
            handler = captured["handler"]
            with self.assertRaises(PermissionError):
                handler.redirect_request(None, None, 302, "Found", {}, "http://127.0.0.1/admin")

        self.assertEqual(result["title"], "Public page")
        self.assertIn("Page body", result["content"])
        self.assertIn("retrieved_at", result)

    def test_web_search_validates_result_urls_and_deduplicates(self):
        rss = b"""<rss><channel>
        <item><title>Good result</title><link>https://example.com/a</link>
        <description>Useful evidence</description><pubDate>Mon, 01 Dec 2026 00:00:00 GMT</pubDate></item>
        <item><title>Private result</title><link>http://127.0.0.1/admin</link></item>
        <item><title>Duplicate result</title><link>https://example.com/a</link></item>
        </channel></rss>"""

        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, size): return rss

        class Opener:
            def open(self, *args, **kwargs): return Response()

        def validate(url):
            parsed = urllib.parse.urlparse(url)
            if parsed.hostname == "127.0.0.1":
                raise PermissionError("private result blocked")
            return parsed

        with patch.object(self.cap, "_validate_public_url", side_effect=validate), \
             patch("capabilities.capability_tools.urllib.request.build_opener", return_value=Opener()):
            result = self.cap.web_search("test research", 8)

        self.assertEqual(result["result_count"], 1)
        self.assertEqual(result["results"][0]["title"], "Good result")
        self.assertEqual(result["results"][0]["domain"], "example.com")
        self.assertIn("retrieved_at", result)


if __name__ == "__main__":
    unittest.main()
