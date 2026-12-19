import base64
import unittest
from unittest.mock import patch

from tools import ToolExecutor
from web_research import (
    WEB_FETCH_TOOL,
    WEB_SEARCH_TOOL,
    _SearchParser,
    _TextExtractor,
    _unwrap_search_url,
    _validate_public_url,
    register_web_tools,
    web_fetch,
    web_search,
)


class WebResearchTests(unittest.TestCase):
    def test_registers_two_read_only_tools_in_existing_executor(self):
        executor = ToolExecutor()
        register_web_tools(executor)
        names = [item["function"]["name"] for item in executor.definitions]
        self.assertEqual(names, ["web_search", "web_fetch"])
        self.assertFalse(executor.requires_approval("web_search"))
        self.assertFalse(executor.requires_approval("web_fetch"))

    def test_search_schema_accepts_multiple_queries(self):
        self.assertEqual(WEB_SEARCH_TOOL["function"]["parameters"]["required"], ["queries"])
        self.assertEqual(WEB_FETCH_TOOL["function"]["parameters"]["required"], ["urls"])

    def test_search_validation_rejects_empty_or_excess_queries(self):
        self.assertFalse(web_search({"queries": []})["ok"])
        self.assertFalse(web_search({"queries": ["x"] * 5})["ok"])
        self.assertFalse(web_search({"queries": [""]})["ok"])

    def test_fetch_validation_rejects_local_addresses(self):
        result = web_fetch({"urls": ["http://127.0.0.1/admin"]})
        self.assertFalse(result["ok"])
        self.assertIn("Private", result["errors"][0]["error"])

    def test_url_validation_rejects_local_hosts(self):
        with self.assertRaises(ValueError):
            _validate_public_url("http://localhost:8000/")
        with self.assertRaises(ValueError):
            _validate_public_url("file:///etc/passwd")

    def test_bing_redirect_url_is_unwrapped(self):
        target = "https://docs.python.org/3/"
        encoded = base64.urlsafe_b64encode(target.encode()).decode().rstrip("=")
        self.assertEqual(
            _unwrap_search_url("https://www.bing.com/ck/a?u=a1" + encoded),
            target,
        )

    def test_search_parser_extracts_title_and_snippet(self):
        parser = _SearchParser()
        parser.feed(
            '<li class="b_algo"><h2><a href="https://example.com/a">Example title</a></h2>'
            '<div class="b_caption"><p class="b_lineclamp2">Useful description</p></div></li>'
        )
        self.assertEqual(len(parser.results), 1)
        self.assertEqual(parser.results[0]["title"], "Example title")
        self.assertEqual(parser.results[0]["snippet"], "Useful description")

    def test_text_extractor_omits_scripts_and_navigation(self):
        parser = _TextExtractor()
        parser.feed(
            "<html><title>Page title</title><body><nav>Menu</nav>"
            "<main><h1>Heading</h1><p>Useful text</p>"
            "<script>ignore this</script></main></body></html>"
        )
        text = "".join(parser.parts)
        self.assertIn("Heading", text)
        self.assertIn("Useful text", text)
        self.assertNotIn("Menu", text)
        self.assertNotIn("ignore this", text)
        self.assertEqual(" ".join(parser.title), "Page title")


if __name__ == "__main__":
    unittest.main()
