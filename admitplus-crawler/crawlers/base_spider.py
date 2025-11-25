import scrapy
from scrapy_playwright.page import PageCoroutine
from selectolax.parser import HTMLParser
from utils.logger import get_logger
from utils.helpers import clean_text, absolutize, find_first_text
logger = get_logger("base_spider")

class BaseSpider(scrapy.Spider):
    """Common helpers for site spiders."""

    # helper to create a playwright-request if needed
    def playwright_request(self, url):
        return scrapy.Request(
            url,
            meta={
                "playwright": True,
                "playwright_page_coroutines": [
                    PageCoroutine("wait_for_load_state", "networkidle")
                ],
            },
        )

    def parse_html(self, response):
        return HTMLParser(response.text)

    def first_text(self, node, selectors):
        return find_first_text(node, selectors)

    def abs(self, base, link):
        return absolutize(base, link)

    def clean(self, text):
        return clean_text(text)

# import scrapy
# import httpx
# from aiolimiter import AsyncLimiter
# from selectolax.parser import HTMLParser
# from scrapy_playwright.page import PageMethod
# from scrapy.utils.project import get_project_settings
# import logging
# import asyncio

# logger = logging.getLogger(__name__)

# # Polite rate limiter (2 req/sec)
# rate_limiter = AsyncLimiter(2, 1)

# class BaseCrawler(scrapy.Spider):
#     """Base class for all university crawlers.
#     Provides polite crawling, error handling, and Selectolax parsing helpers.
#     """

#     custom_settings = {
#         "DOWNLOAD_DELAY": 1.5,
#         "CONCURRENT_REQUESTS": 2,
#         "PLAYWRIGHT_LAUNCH_OPTIONS": {"headless": True},
#         "PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT": 60000,
#         "FEED_EXPORT_ENCODING": "utf-8",
#     }

#     async def fetch_page(self, url: str, use_playwright=False) -> HTMLParser | None:
#         """Fetch page content using httpx or Playwright (for JS-heavy pages)."""
#         await rate_limiter.acquire()

#         try:
#             if use_playwright:
#                 # Use Scrapy Playwright to render JS-heavy pages
#                 context = await self.crawler.engine.download(
#                     scrapy.Request(
#                         url,
#                         meta=dict(
#                             playwright=True,
#                             playwright_include_page=True,
#                             playwright_page_methods=[
#                                 PageMethod("wait_for_load_state", "networkidle")
#                             ],
#                         ),
#                     ),
#                     self,
#                 )
#                 page = context.meta["playwright_page"]
#                 content = await page.content()
#                 await page.close()
#             else:
#                 async with httpx.AsyncClient(timeout=30) as client:
#                     response = await client.get(url)
#                     content = response.text

#             return HTMLParser(content)

#         except Exception as e:
#             logger.error(f"Failed to fetch {url}: {e}")
#             return None

#     def parse_with_selectolax(self, html: str) -> HTMLParser:
#         """Utility to parse HTML string."""
#         return HTMLParser(html)

#     def absolutize(self, base_url: str, link: str) -> str:
#         """Ensure URLs are absolute."""
#         if not link:
#             return base_url
#         if link.startswith("http"):
#             return link
#         return base_url.rstrip("/") + "/" + link.lstrip("/")

#     def clean_text(self, text: str) -> str:
#         """Normalize whitespace and remove junk."""
#         if not text:
#             return ""
#         return " ".join(text.split()).strip()
