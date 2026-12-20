"""Chrome-backed browser tools for PRIME V2.

Uses the user's installed Google Chrome with an isolated PRIME profile.
The browser starts on first use and is closed when PRIME shuts down.
"""
from __future__ import annotations

import base64
import ipaddress
import os
import re
import socket
import urllib.parse
from pathlib import Path
from typing import Any

MAX_TABS = 3
DEFAULT_RESULTS = 3
MAX_RESULTS = 5
MAX_READ_CHARS = 16000
MAX_DOWNLOAD_BYTES = 25 * 1024 * 1024
MAX_LINKS = 25
USER_AGENT = "PRIME-V2/2.0"


def _validate_url(url: str) -> str:
    if not isinstance(url, str) or len(url) > 2048:
        raise ValueError("A valid HTTP(S) URL is required.")
    parsed = urllib.parse.urlsplit(url.strip())
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")
    if parsed.username or parsed.password:
        raise ValueError("URLs containing embedded credentials are not allowed.")
    host = parsed.hostname.rstrip(".").lower()
    try:
        addresses = {ipaddress.ip_address(host)}
    except ValueError:
        try:
            addresses = {
                ipaddress.ip_address(item[4][0])
                for item in socket.getaddrinfo(
                    host,
                    parsed.port or (443 if parsed.scheme == "https" else 80),
                    type=socket.SOCK_STREAM,
                )
            }
        except OSError as exc:
            raise ValueError(f"Could not resolve host: {host}") from exc
    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("Local, private, reserved, and non-public network addresses are blocked.")
    return urllib.parse.urlunsplit(
        (parsed.scheme.lower(), parsed.netloc, parsed.path or "/", parsed.query, "")
    )


def _clean(value: str, limit: int = 700) -> str:
    return re.sub(r"\s+", " ", value or "").strip()[:limit]


class ChromeBrowser:
    def __init__(self, workspace_root: str | Path, chrome_path: str | None = None):
        self.root = Path(workspace_root).resolve()
        self.profile_dir = self.root / ".browser_profile"
        self.download_dir = self.root / "downloads"
        self.chrome_path = chrome_path or self._find_chrome()
        self._playwright = None
        self._context = None
        self._active_page = None
        self._link_maps: dict[int, list[str]] = {}

    @staticmethod
    def _find_chrome() -> str:
        candidates = [
            Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Google/Chrome/Application/chrome.exe",
            Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe",
            Path(r"C:\Program Files (x86)") / "Google/Chrome/Application/chrome.exe",
        ]
        for candidate in candidates:
            if candidate.is_file():
                return str(candidate)
        return ""

    def _ensure(self):
        if self._context is not None:
            return
        if not Path(self.chrome_path).is_file():
            raise RuntimeError(f"Chrome executable not found: {self.chrome_path}")
        try:
            from playwright.sync_api import sync_playwright
        except ImportError as exc:
            raise RuntimeError("Chrome automation dependency is missing. Install PRIME requirements.") from exc

        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self._playwright = sync_playwright().start()
        try:
            self._context = self._playwright.chromium.launch_persistent_context(
                user_data_dir=str(self.profile_dir),
                executable_path=self.chrome_path,
                headless=False,
                accept_downloads=True,
                downloads_path=str(self.download_dir),
                args=["--no-first-run", "--no-default-browser-check", "--disable-sync"],
                viewport={"width": 1440, "height": 900},
            )
            self._context.route("**/*", self._guard_request)
            pages = self._context.pages
            self._active_page = pages[0] if pages else self._context.new_page()
        except Exception:
            try:
                self._playwright.stop()
            except Exception:
                pass
            self._playwright = None
            self._context = None
            raise

    @staticmethod
    def _guard_request(route, request):
        scheme = urllib.parse.urlsplit(request.url).scheme.lower()
        if scheme not in {"http", "https"}:
            return route.continue_()
        try:
            _validate_url(request.url)
        except ValueError:
            return route.abort()
        return route.continue_()

    def _pages(self):
        self._ensure()
        return [page for page in self._context.pages if not page.is_closed()]

    def _page(self, tab: int | None = None):
        pages = self._pages()
        if tab is None:
            if self._active_page is None or self._active_page.is_closed():
                self._active_page = pages[-1] if pages else self._context.new_page()
            return self._active_page
        if not isinstance(tab, int) or tab < 1 or tab > len(pages):
            raise ValueError(f"Tab must be between 1 and {len(pages)}.")
        self._active_page = pages[tab - 1]
        return self._active_page

    def _new_page(self):
        pages = self._pages()
        if len(pages) >= MAX_TABS:
            raise ValueError(f"PRIME allows at most {MAX_TABS} active Chrome tabs. Close a tab before opening another.")
        self._active_page = self._context.new_page()
        return self._active_page

    def search(self, args: dict[str, Any]) -> dict[str, Any]:
        query = str(args.get("query", "")).strip()
        if not query or len(query) > 400:
            raise ValueError("Search query must contain 1-400 characters.")
        count = max(1, min(int(args.get("max_results", DEFAULT_RESULTS)), MAX_RESULTS))
        news = args.get("news") is True
        endpoint = "https://www.bing.com/news/search?" if news else "https://www.bing.com/search?"
        params = {"q": query}
        if news:
            params["qft"] = 'sortbydate="1"'
        else:
            params["count"] = str(count)
        search_url = endpoint + urllib.parse.urlencode(params)
        page = self._page()
        page.goto(search_url, wait_until="domcontentloaded", timeout=45000)
        selector = "div.news-card a.title" if news else "li.b_algo h2 a"
        try:
            page.locator(selector).first.wait_for(timeout=8000)
        except Exception:
            pass

        results = []
        anchors = page.locator(selector)
        for index in range(min(anchors.count(), 40)):
            anchor = anchors.nth(index)
            href = anchor.get_attribute("href") or ""
            title = _clean(anchor.inner_text(), 300)
            if not title or not href.startswith(("http://", "https://")):
                continue
            if news and (title.lower() in {"big tech", "tech companies"} or "/topic/" in urllib.parse.urlsplit(href).path.lower()):
                continue
            parsed_href = urllib.parse.urlsplit(href)
            if parsed_href.hostname and parsed_href.hostname.endswith("bing.com"):
                encoded = urllib.parse.parse_qs(parsed_href.query).get("u", [""])[0]
                if encoded.startswith("a1"):
                    try:
                        token = encoded[2:]
                        token += "=" * (-len(token) % 4)
                        decoded = base64.urlsafe_b64decode(token).decode("utf-8")
                        if decoded.startswith(("http://", "https://")):
                            href = decoded
                    except Exception:
                        pass
            try:
                href = _validate_url(href)
            except ValueError:
                continue
            if any(item["url"] == href for item in results):
                continue
            container_text = ""
            try:
                if news:
                    container_text = anchor.locator("xpath=ancestor::div[contains(@class,'news-card')][1]").inner_text(timeout=1000)
                else:
                    container_text = anchor.locator("xpath=ancestor::li[contains(@class,'b_algo')][1]").inner_text(timeout=1000)
            except Exception:
                pass
            snippet = _clean(container_text.replace(title, "", 1), 700)
            results.append({"index": len(results) + 1, "title": title, "url": href, "snippet": snippet})
            if len(results) >= count:
                break

        if not results:
            page_text = ""
            try:
                page_text = _clean(page.locator("body").inner_text(timeout=3000), 900)
            except Exception:
                pass
            return {
                "ok": False,
                "query": query,
                "news_search": news,
                "count": 0,
                "page_title": _clean(page.title(), 200),
                "error": "Bing returned no readable search results. Do not treat this as a successful empty search or keep retrying automatically.",
                "page_excerpt": page_text,
            }
        return {"ok": True, "query": query, "news_search": news, "count": len(results), "results": results}

    def open(self, args: dict[str, Any]) -> dict[str, Any]:
        url = _validate_url(str(args.get("url", "")))
        new_tab = args.get("new_tab", True) is not False
        page = self._new_page() if new_tab else self._page()
        response = page.goto(url, wait_until="domcontentloaded", timeout=45000)
        self._link_maps.pop(id(page), None)
        return {
            "ok": True,
            "tab": self._pages().index(page) + 1,
            "url": page.url,
            "title": _clean(page.title(), 300),
            "status": response.status if response else None,
        }

    def read(self, args: dict[str, Any]) -> dict[str, Any]:
        page = self._page(args.get("tab"))
        full_text = page.locator("body").inner_text(timeout=10000)
        text = _clean(full_text, MAX_READ_CHARS)
        anchors = page.locator("a[href]")
        links = []
        seen = set()
        for index in range(min(anchors.count(), 150)):
            anchor = anchors.nth(index)
            href = anchor.get_attribute("href") or ""
            label = _clean(anchor.inner_text(timeout=500), 180)
            if not label or not href.startswith(("http://", "https://")):
                continue
            try:
                href = _validate_url(href)
            except ValueError:
                continue
            if href in seen:
                continue
            seen.add(href)
            links.append({"index": len(links) + 1, "text": label, "url": href})
            if len(links) >= MAX_LINKS:
                break
        self._link_maps[id(page)] = [item["url"] for item in links]
        return {
            "ok": True,
            "tab": self._pages().index(page) + 1,
            "url": page.url,
            "title": _clean(page.title(), 300),
            "text": text,
            "truncated": len(full_text) > MAX_READ_CHARS,
            "links": links,
        }

    def click(self, args: dict[str, Any]) -> dict[str, Any]:
        page = self._page(args.get("tab"))
        index = args.get("link_index")
        links = self._link_maps.get(id(page), [])
        if not isinstance(index, int) or index < 1 or index > len(links):
            raise ValueError("Invalid link index. Run browser_read first to get the numbered links.")
        url = _validate_url(links[index - 1])
        if args.get("new_tab", False):
            page = self._new_page()
        response = page.goto(url, wait_until="domcontentloaded", timeout=45000)
        self._link_maps.pop(id(page), None)
        return {
            "ok": True,
            "tab": self._pages().index(page) + 1,
            "url": page.url,
            "title": _clean(page.title(), 300),
            "status": response.status if response else None,
        }

    def tabs(self, _args: dict[str, Any]) -> dict[str, Any]:
        pages = self._pages()
        return {
            "ok": True,
            "active_tab": pages.index(self._active_page) + 1 if self._active_page in pages else None,
            "tabs": [
                {"tab": index + 1, "active": page is self._active_page, "title": _clean(page.title(), 160), "url": page.url}
                for index, page in enumerate(pages)
            ],
            "max_tabs": MAX_TABS,
        }

    def close_tab(self, args: dict[str, Any]) -> dict[str, Any]:
        page = self._page(args.get("tab"))
        pages = self._pages()
        if len(pages) == 1:
            page.goto("about:blank")
            self._active_page = page
            return {"ok": True, "message": "The only tab was cleared rather than closed."}
        page.close()
        remaining = self._pages()
        self._active_page = remaining[-1]
        return {"ok": True, "closed_tab": args.get("tab"), "remaining_tabs": len(remaining)}

    def download(self, args: dict[str, Any]) -> dict[str, Any]:
        url = _validate_url(str(args.get("url", "")))
        requested = str(args.get("filename", "")).strip()
        filename = Path(requested).name if requested else Path(urllib.parse.unquote(urllib.parse.urlsplit(url).path)).name
        filename = re.sub(r"[^A-Za-z0-9._ -]", "_", filename).strip(" .")[:120] or "download"
        if Path(filename).suffix.lower() in {".exe", ".msi", ".bat", ".cmd", ".ps1", ".com", ".scr", ".dll", ".sys", ".vbs", ".hta", ".jar"}:
            raise ValueError("Executable or script downloads are blocked.")
        self.download_dir.mkdir(parents=True, exist_ok=True)
        target = self.download_dir / filename
        stem, suffix = target.stem, target.suffix
        number = 2
        while target.exists():
            target = self.download_dir / f"{stem}_{number}{suffix}"
            number += 1
        page = self._page()
        try:
            with page.expect_download(timeout=30000) as pending:
                page.goto(url, wait_until="commit", timeout=45000)
            download = pending.value
            temporary_path = download.path()
            if temporary_path and Path(temporary_path).stat().st_size > MAX_DOWNLOAD_BYTES:
                download.delete()
                raise ValueError("Download exceeds the 25 MB size limit.")
            download.save_as(str(target))
        except Exception as exc:
            raise RuntimeError(f"Chrome did not start a file download from that URL: {exc}") from exc
        return {"ok": True, "filename": target.name, "path": str(target), "size_bytes": target.stat().st_size}

    def close(self) -> None:
        if self._context is not None:
            try:
                self._context.close()
            except Exception:
                pass
            finally:
                self._context = None
                self._active_page = None
        if self._playwright is not None:
            try:
                self._playwright.stop()
            except Exception:
                pass
            self._playwright = None


def register_browser_tools(executor, workspace_root):
    browser = ChromeBrowser(workspace_root, os.environ.get("PRIME_CHROME_PATH"))
    executor.register(
        {"type": "function", "function": {
            "name": "browser_search",
            "description": "Search the public web in PRIME's dedicated Chrome window when the user explicitly asks for web research or current information. Uses Bing. Set news=true for recent news articles. Returns at most 5 results (3 by default).",
            "parameters": {"type": "object", "properties": {
                "query": {"type": "string"},
                "max_results": {"type": "integer", "minimum": 1, "maximum": 5, "default": 3},
                "news": {"type": "boolean", "default": False, "description": "Use Bing News results for current news articles."},
            }, "required": ["query"], "additionalProperties": False},
        }},
        browser.search,
    )
    executor.register(
        {"type": "function", "function": {
            "name": "browser_open",
            "description": "Open a public HTTP(S) website in PRIME's dedicated Chrome browser. Opens a new tab by default; at most 3 tabs.",
            "parameters": {"type": "object", "properties": {
                "url": {"type": "string"}, "new_tab": {"type": "boolean", "default": True},
            }, "required": ["url"], "additionalProperties": False},
        }},
        browser.open,
    )
    executor.register(
        {"type": "function", "function": {
            "name": "browser_read",
            "description": "Read the visible page text and get numbered public links from a Chrome tab. Reads at most 16,000 characters and 25 links.",
            "parameters": {"type": "object", "properties": {
                "tab": {"type": "integer", "minimum": 1, "maximum": MAX_TABS},
            }, "additionalProperties": False},
        }},
        browser.read,
    )
    executor.register(
        {"type": "function", "function": {
            "name": "browser_click",
            "description": "Navigate to a numbered link returned by browser_read. Can open it in the current tab or a new tab.",
            "parameters": {"type": "object", "properties": {
                "link_index": {"type": "integer", "minimum": 1},
                "tab": {"type": "integer", "minimum": 1, "maximum": MAX_TABS},
                "new_tab": {"type": "boolean", "default": False},
            }, "required": ["link_index"], "additionalProperties": False},
        }},
        browser.click,
    )
    executor.register(
        {"type": "function", "function": {
            "name": "browser_tabs",
            "description": "List PRIME's currently open Chrome tabs and identify the active tab.",
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
        }},
        browser.tabs,
    )
    executor.register(
        {"type": "function", "function": {
            "name": "browser_close_tab",
            "description": "Close a Chrome tab by its current tab number. The only remaining tab is cleared instead of closed.",
            "parameters": {"type": "object", "properties": {
                "tab": {"type": "integer", "minimum": 1, "maximum": MAX_TABS},
            }, "additionalProperties": False},
        }},
        browser.close_tab,
    )
    executor.register(
        {"type": "function", "function": {
            "name": "browser_download",
            "description": "Download a public file using Chrome into PRIME's workspace/downloads folder. Requires user approval. Executable and script files are blocked.",
            "parameters": {"type": "object", "properties": {
                "url": {"type": "string"}, "filename": {"type": "string"},
            }, "required": ["url"], "additionalProperties": False},
        }},
        browser.download,
        requires_approval=True,
    )
    return browser
