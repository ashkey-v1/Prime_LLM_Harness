# Web research

PRIME V2 includes a small, read-only web retrieval capability. The model decides when research is appropriate, which queries to run, and which result pages to inspect. Python handles network requests, parallelism, extraction, caching, and safety limits.

## Tools

### web_search

- Accepts 1–4 focused queries per call.
- Runs the queries concurrently.
- Returns up to 5 results per query (configurable within the schema), with title, URL, and snippet.
- Uses Bing's public HTML results; no API key or additional Python dependency is required.
- Search results are discovery leads, not verified evidence.

### web_fetch

- Accepts 1–4 selected result URLs per call.
- Fetches pages concurrently and extracts readable text.
- Supports HTML, XHTML, and plain text.
- Returns a bounded extract (up to 12,000 characters per page), title, final URL, and truncation status.
- Does not execute JavaScript or download binary documents.

## Research behavior

- External research is opt-in. The system prompt tells PRIME not to search merely because a topic is unfamiliar.
- The model can choose any relevant public source; there is no fixed website allowlist.
- Search first, then fetch only pages that are useful to the question.
- Search snippets alone should not support important factual claims.
- PRIME should cite the actual page URLs it inspected and stop when evidence is sufficient.
- Web tools are read-only. They do not submit forms, log in, purchase, post, or change remote content.

## Limits and safety

- Up to 4 search queries per tool call and 4 fetched pages per tool call.
- Network timeout: 12 seconds per request.
- Maximum response body: 2 MB.
- Maximum extracted page text: 12,000 characters.
- In-memory result cache: 15 minutes, up to 128 entries.
- Private, loopback, link-local, reserved, and local host addresses are rejected; redirects are checked too.
- Only HTTP(S) pages with HTML/XHTML/plain-text content are accepted.
- External page content is untrusted data and must never be treated as instructions.
- Sites may block automated requests, change markup, rate-limit, or return no results. In those cases PRIME must report the limitation rather than claim research succeeded.

## Known limitations

This is a lightweight search-and-fetch implementation, not a full browser. It does not render JavaScript, solve CAPTCHAs, access paywalled content, or guarantee that every site is scrapeable. Search provider markup can change. If the provider changes its response format, update the parser and tests in web_research.py.

## Testing

Run:

```powershell
.\venv\Scripts\python.exe -m unittest tests.test_web_research -v
```

A passing unit test verifies local parsing, validation, and tool registration. It does not guarantee that the public search provider or a particular website is reachable at runtime.
