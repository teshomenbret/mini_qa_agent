import httpx
from typing import Optional, Dict

WIKI_SUMMARY = "https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
WIKI_SEARCH = "https://en.wikipedia.org/w/api.php"

def _resolve_title(client: httpx.Client, query: str) -> Optional[str]:
    r = client.get(
        WIKI_SEARCH,
        params={
            "action": "query",
            "list": "search",
            "srsearch": query,
            "srlimit": 1,
            "format": "json",
        },
        headers={
            "accept": "application/json",
            "user-agent": "mini_qa_agent/0.1 (https://example.com; teshomenbret4@gmail.com)",
        },
    )
    if r.status_code != 200:
        return None
    hits = r.json().get("query", {}).get("search", [])
    return hits[0]["title"] if hits else None

def wikipedia_summary(query: str) -> Optional[Dict]:
    """
    Returns {'title':..., 'extract':..., 'url':...} or None if not found.
    Treats `query` as free-text: resolves it via the search API, then
    fetches the summary for the top-ranked page.
    """
    with httpx.Client(timeout=20) as client:
        title = _resolve_title(client, query)
        if not title:
            return None
        safe = title.replace(" ", "_")
        r = client.get(
            WIKI_SUMMARY.format(title=safe),
            headers={
            "accept": "application/json",
            "user-agent": "mini_qa_agent/0.1 (https://example.com; teshomenbret4@gmail.com)",
        },
        )
        if r.status_code != 200:
            return None
        j = r.json()
        return {
            "title": j.get("title"),
            "extract": j.get("extract"),
            "url": j.get("content_urls", {}).get("desktop", {}).get("page"),
        }
