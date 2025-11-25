import asyncio
import httpx
from selectolax.parser import HTMLParser
from aiolimiter import AsyncLimiter
import logging

logger = logging.getLogger(__name__)
rate_limiter = AsyncLimiter(2, 1)  # 2 requests per second

class Scraper:
    """Async scraping helper for quick fetch + parse tasks."""

    def __init__(self, headers=None):
        self.headers = headers or {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }

    async def fetch(self, url: str) -> str | None:
        """Fetch raw HTML."""
        await rate_limiter.acquire()
        try:
            async with httpx.AsyncClient(timeout=30, headers=self.headers) as client:
                res = await client.get(url)
                res.raise_for_status()
                return res.text
        except Exception as e:
            logger.error(f"Fetch failed for {url}: {e}")
            return None

    async def parse(self, url: str) -> HTMLParser | None:
        """Fetch and return parsed HTML tree."""
        html = await self.fetch(url)
        if not html:
            return None
        return HTMLParser(html)

    @staticmethod
    def extract_text(tree: HTMLParser, selector: str) -> str:
        node = tree.css_first(selector)
        return node.text(strip=True) if node else ""

    @staticmethod
    def extract_all_texts(tree: HTMLParser, selector: str) -> list[str]:
        return [n.text(strip=True) for n in tree.css(selector)]
