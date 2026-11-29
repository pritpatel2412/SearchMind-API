import asyncio
import logging
import re
import html
from urllib.parse import unquote
from typing import Optional
import httpx
try:
    from duckduckgo_search import DDGS
except ImportError:
    try:
        from ddgs import DDGS
    except ImportError:
        DDGS = None

logger = logging.getLogger("searchmind.ddg")

async def _fallback_html_search(query: str, num_results: int = 10) -> list[dict]:
    """Fallback parser using DuckDuckGo HTML endpoint when unofficial SDK encounters rate limits."""
    url = "https://html.duckduckgo.com/html/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5"
    }
    try:
        async with httpx.AsyncClient(timeout=6.0, follow_redirects=True) as client:
            resp = await client.post(url, data={"q": query}, headers=headers)
            if resp.status_code != 200:
                return []

            raw = resp.text
            result_blocks = re.findall(r'<div[^>]+class="[^"]*result\s+results_links[^"]*"[^>]*>(.*?)(?=<div[^>]+class="[^"]*result\s+results_links|\Z)', raw, re.DOTALL)
            results = []
            for b in result_blocks:
                title_m = re.search(r'<a[^>]+class="[^"]*result__a[^"]*"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', b, re.DOTALL)
                snip_m = re.search(r'<a[^>]+class="[^"]*result__snippet[^"]*"[^>]*>(.*?)</a>', b, re.DOTALL)
                if title_m:
                    href = title_m.group(1).strip()
                    if "uddg=" in href:
                        m_u = re.search(r'uddg=([^&]+)', href)
                        if m_u:
                            href = unquote(m_u.group(1))
                    title = html.unescape(re.sub(r'<[^>]+>', '', title_m.group(2)).strip())
                    snippet = html.unescape(re.sub(r'<[^>]+>', '', snip_m.group(1)).strip()) if snip_m else ""

                    if href and title and not href.startswith("https://duckduckgo.com"):
                        results.append({
                            "title": title,
                            "url": href,
                            "snippet": snippet,
                            "published_date": None,
                            "language": "en",
                            "family_friendly": True,
                            "source": "duckduckgo"
                        })
                        if len(results) >= num_results:
                            break
            return results
    except Exception as e:
        logger.debug(f"HTML fallback failed: {e}")
        return []

async def ddg_search(
    query: str,
    num_results: int = 10,
    time_range: Optional[str] = None
) -> list[dict]:
    """
    Query DuckDuckGo for search results (no API key required).
    Uses DDGS SDK with resilient HTML fallback to guarantee high retrieval availability.
    """
    timelimit = None
    if time_range:
        mapping = {"pd": "d", "pw": "w", "pm": "m", "py": "y"}
        timelimit = mapping.get(time_range, time_range)

    results = []

    # 1. Primary retrieval: High-speed, high-relevance direct HTML endpoint
    results = await _fallback_html_search(query, num_results=num_results)

    # 2. Secondary fallback: DDGS SDK if direct endpoint returned empty
    if not results and DDGS:
        def blocking_search():
            try:
                with DDGS() as ddgs:
                    ddg_results = ddgs.text(
                        keywords=query,
                        max_results=num_results,
                        timelimit=timelimit
                    )
                    return list(ddg_results)
            except Exception as e:
                logger.debug(f"SDK search exception: {e}")
                return []

        try:
            raw_results = await asyncio.to_thread(blocking_search)
            for item in raw_results:
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("href", ""),
                    "snippet": item.get("body", ""),
                    "published_date": None,
                    "language": None,
                    "family_friendly": True,
                    "source": "duckduckgo"
                })
        except Exception as e:
            logger.debug(f"Failed to fetch DuckDuckGo SDK results: {e}")

    return results
