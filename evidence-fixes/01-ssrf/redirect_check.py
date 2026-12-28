"""Check that every redirect hop is validated.

The checker is monkeypatched to allow only the first hop.
Hop 2 points to 127.0.0.1:9099 and must be blocked before any request.
"""

import asyncio

import ingestion.sources.crawler as crawler_mod
from ingestion.sources.crawler import SitemapCrawlerSource

FIRST = "http://127.0.0.1:9098/redirect"


async def main():
    real = crawler_mod.is_public_http_url
    crawler_mod.is_public_http_url = lambda u: u.rstrip("/") == FIRST or real(u)
    try:
        src = SitemapCrawlerSource()
        docs = await src.fetch(FIRST, max_results=1)
    finally:
        crawler_mod.is_public_http_url = real
    print("documents returned:", len(docs))
    print("expected: 0 (hop 1 allowed, hop 2 blocked)")


asyncio.run(main())
