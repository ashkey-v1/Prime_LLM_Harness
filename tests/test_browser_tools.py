import tempfile
import unittest

from tools import ToolExecutor
from browser_tools import (
    ChromeBrowser,
    MAX_TABS,
    _validate_url,
    register_browser_tools,
)


class FakePage:
    def is_closed(self):
        return False


class FakeContext:
    def __init__(self, pages):
        self.pages = pages

    def new_page(self):
        page = FakePage()
        self.pages.append(page)
        return page


class BrowserToolTests(unittest.TestCase):
    def test_blocks_local_and_non_http_destinations(self):
        for url in (
            "http://127.0.0.1/",
            "http://192.168.1.5/",
            "file:///C:/Windows/win.ini",
        ):
            with self.subTest(url=url), self.assertRaises(ValueError):
                _validate_url(url)

    def test_registers_browser_tools_with_download_approval(self):
        with tempfile.TemporaryDirectory() as root:
            executor = ToolExecutor(approval_callback=lambda name, args: False)
            browser = register_browser_tools(executor, root)
            names = {item["function"]["name"] for item in executor.definitions}
            self.assertEqual(
                names,
                {
                    "browser_search",
                    "browser_open",
                    "browser_read",
                    "browser_click",
                    "browser_tabs",
                    "browser_close_tab",
                    "browser_download",
                },
            )
            result = executor.execute(
                "browser_download",
                {"url": "https://example.com/archive.zip"},
            )
            self.assertFalse(result["ok"])
            self.assertIsNone(browser._context)
            browser.close()

    def test_browser_is_limited_to_three_tabs(self):
        with tempfile.TemporaryDirectory() as root:
            browser = ChromeBrowser(root, chrome_path="not-launched-in-this-test")
            browser._context = FakeContext([FakePage() for _ in range(MAX_TABS)])
            with self.assertRaisesRegex(ValueError, "at most 3"):
                browser._new_page()
            browser._context = None

    def test_default_and_maximum_search_result_limits(self):
        from browser_tools import DEFAULT_RESULTS, MAX_RESULTS
        self.assertEqual(DEFAULT_RESULTS, 3)
        self.assertEqual(MAX_RESULTS, 5)


if __name__ == "__main__":
    unittest.main()
