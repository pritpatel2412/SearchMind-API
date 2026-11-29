"""
SerpAPI Google Search Adapter.
Official Endpoint: https://serpapi.com/search
"""
import os
import time
import httpx
from typing import Optional
from benchmark.adapters.base import BaseAdapter, BenchmarkResult, BenchmarkItem

class SerpApiAdapter(BaseAdapter):
    def __init__(self, api_key: Optional[str] = None):
        key = api_key or os.getenv("SERPAPI_KEY") or os.getenv("SERPAPI_API_KEY")
        super().__init__(api_key=key, base_url="https://serpapi.com/search")

    def get_provider_name(self) -> str:
        return "serpapi"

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
        params = {
            "q": query,
            "engine": "google",
            "api_key": self.api_key,
            "num": num_results
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.get(self.base_url, params=params)
                latency_ms = (time.perf_counter() - start_time) * 1000.0

                if resp.status_code == 200:
                    data = resp.json()
                    items = [
                        BenchmarkItem(
                            title=r.get("title", ""),
                            url=r.get("link", ""),
                            snippet=r.get("snippet", ""),
                            content=r.get("snippet"),
                            published_date=r.get("date")
                        )
                        for r in data.get("organic_results", [])
                    ]
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=query,
                        status="success",
                        latency_ms=latency_ms,
                        items=items,
                        estimated_cost_usd=(num_results / 1000.0) * 15.00,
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
