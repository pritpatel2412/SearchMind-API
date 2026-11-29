"""
TinyFish (TinySearch/TinyFetch) Adapter.
Official Endpoints:
  - Search: https://api.search.tinyfish.ai (GET with query)
  - Fetch/Extract: https://api.fetch.tinyfish.ai (POST with urls array)
"""
import os
import time
import httpx
from typing import Optional, List
from benchmark.adapters.base import BaseAdapter, BenchmarkResult, BenchmarkItem

class TinyFishAdapter(BaseAdapter):
    def __init__(self, api_key: Optional[str] = None):
        key = api_key or os.getenv("TINYFISH_API_KEY")
        super().__init__(api_key=key, base_url="https://api.search.tinyfish.ai")
        self.fetch_url = "https://api.fetch.tinyfish.ai"

    def get_provider_name(self) -> str:
        return "tinyfish"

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
        headers = {"X-API-Key": self.api_key}
        params = {
            "query": query,
        }

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.get(self.base_url, params=params, headers=headers)
                latency_ms = (time.perf_counter() - start_time) * 1000.0

                if resp.status_code == 200:
                    data = resp.json()
                    raw_results = data.get("results", [])
                    items = [
                        BenchmarkItem(
                            title=r.get("title", ""),
                            url=r.get("url", ""),
                            snippet=r.get("snippet", ""),
                            content=r.get("snippet"),
                            score=1.0 - (i * 0.1)
                        )
                        for i, r in enumerate(raw_results[:num_results])
                    ]
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=query,
                        status="success",
                        latency_ms=latency_ms,
                        items=items,
                        answer=None,
                        estimated_cost_usd=(min(len(items), num_results) / 1000.0) * 4.00,
                        raw_response=data
                    )
                else:
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=query,
                        status="failed",
                        latency_ms=latency_ms,
                        error_message=f"HTTP {resp.status_code}: {resp.text[:300]}"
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
            "X-API-Key": self.api_key,
            "Content-Type": "application/json"
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(self.fetch_url, json={"urls": urls}, headers=headers)
                latency_ms = (time.perf_counter() - start_time) * 1000.0

                if resp.status_code == 200:
                    data = resp.json()
                    items = []
                    for r in data.get("results", []):
                        items.append(BenchmarkItem(
                            title=r.get("title", ""),
                            url=r.get("url", "") or r.get("final_url", ""),
                            snippet=(r.get("text", "") or "")[:300],
                            content=r.get("text")
                        ))
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=",".join(urls),
                        status="success",
                        latency_ms=latency_ms,
                        items=items,
                        estimated_cost_usd=len(urls) * 0.004,
                        raw_response=data
                    )
                else:
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=",".join(urls),
                        status="failed",
                        latency_ms=latency_ms,
                        error_message=f"HTTP {resp.status_code}: {resp.text[:300]}"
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
