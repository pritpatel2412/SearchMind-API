import sys
import os
sys.path.insert(0, os.path.abspath("."))
import asyncio
from benchmark.adapters import get_adapter

async def probe():
    for name in ['tavily', 'tinyfish', 'exa', 'firecrawl']:
        ad = get_adapter(name)
        res = await ad.search('Python programming language', num_results=2)
        print(f"{name.upper()}: status={res.status}, items={len(res.items)}, latency={res.latency_ms:.1f}ms, error={res.error_message}")
        if res.items:
            print(f"  Sample Item: {res.items[0].title} | {res.items[0].url}")

if __name__ == "__main__":
    asyncio.run(probe())
