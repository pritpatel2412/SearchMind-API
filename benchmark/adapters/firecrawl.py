"""
Firecrawl Scraper, Crawler & Search Adapter.
Official Endpoint: https://api.firecrawl.dev/v1/scrape & /search
"""
import os
import time
import httpx
from typing import Optional, List
from benchmark.adapters.base import BaseAdapter, BenchmarkResult, BenchmarkItem

class FirecrawlAdapter(BaseAdapter):
    def __init__(self, api_key: Optional[str] = None):
        key = api_key or os.getenv("FIRECRAWL_API_KEY")
        super().__init__(api_key=key, base_url="https://api.firecrawl.dev/v1")

    def get_provider_name(self) -> str:
        return "firecrawl"

    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_key.strip())

    async def search(
        self,
        query: str,
        num_results: int = 5,
        search_depth: str = "basic",
        include_answer: bool = False,
        **kwargs
    ) -> BenchmarkResult:
        if not self.is_configured():
            return self._not_configured_result(query)

        start_time = time.perf_counter()
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "query": query,
            "limit": num_results
        }

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(f"{self.base_url}/search", json=payload, headers=headers)
                latency_ms = (time.perf_counter() - start_time) * 1000.0

                if resp.status_code == 200:
                    data = resp.json()
                    items = [
                        BenchmarkItem(
                            title=r.get("title", ""),
                            url=r.get("url", ""),
                            snippet=r.get("markdown", "")[:300],
                            content=r.get("markdown"),
                            score=r.get("score")
                        )
                        for r in data.get("data", [])
                    ]
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=query,
                        status="success",
                        latency_ms=latency_ms,
                        items=items,
                        estimated_cost_usd=(num_results / 1000.0) * 6.00,
                        raw_response=data
                    )
                else:
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=query,
                        status="failed",
                        latency_ms=latency_ms,
                        error_message=f"HTTP {resp.status_code}: {resp.text}"
                    )
        except Exception as e:
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            return BenchmarkResult(
                provider=self.get_provider_name(),
                query=query,
                status="failed",
                latency_ms=latency_ms,
                error_message=str(e)
            )

    async def extract(self, urls: List[str], **kwargs) -> BenchmarkResult:
        if not self.is_configured():
            return self._not_configured_result(",".join(urls))

        start_time = time.perf_counter()
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        items = []
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                for u in urls:
                    resp = await client.post(f"{self.base_url}/scrape", json={"url": u, "formats": ["markdown"]}, headers=headers)
                    if resp.status_code == 200:
                        data = resp.json().get("data", {})
                        items.append(BenchmarkItem(
                            title=data.get("metadata", {}).get("title", ""),
                            url=u,
                            snippet=data.get("markdown", "")[:300],
                            content=data.get("markdown")
                        ))
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            return BenchmarkResult(
                provider=self.get_provider_name(),
                query=",".join(urls),
                status="success",
                latency_ms=latency_ms,
                items=items,
                estimated_cost_usd=len(urls) * 0.006
            )
        except Exception as e:
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            return BenchmarkResult(
                provider=self.get_provider_name(),
                query=",".join(urls),
                status="failed",
                latency_ms=latency_ms,
                error_message=str(e)
            )
