"""
Tavily Search API Adapter.
Official Endpoint: https://api.tavily.com/search
"""
import os
import time
import httpx
from typing import Optional
from benchmark.adapters.base import BaseAdapter, BenchmarkResult, BenchmarkItem

class TavilyAdapter(BaseAdapter):
    def __init__(self, api_key: Optional[str] = None):
        key = api_key or os.getenv("TAVILY_API_KEY")
        super().__init__(api_key=key, base_url="https://api.tavily.com")

    def get_provider_name(self) -> str:
        return "tavily"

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
        payload = {
            "api_key": self.api_key,
            "query": query,
            "max_results": num_results,
            "search_depth": "advanced" if search_depth == "advanced" else "basic",
            "include_answer": include_answer
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(f"{self.base_url}/search", json=payload)
                latency_ms = (time.perf_counter() - start_time) * 1000.0

                if resp.status_code == 200:
                    data = resp.json()
                    items = [
                        BenchmarkItem(
                            title=r.get("title", ""),
                            url=r.get("url", ""),
                            snippet=r.get("content", ""),
                            content=r.get("raw_content") or r.get("content"),
                            score=r.get("score")
                        )
                        for r in data.get("results", [])
                    ]
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=query,
                        status="success",
                        latency_ms=latency_ms,
                        items=items,
                        answer=data.get("answer"),
                        estimated_cost_usd=(num_results / 1000.0) * 5.00,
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
