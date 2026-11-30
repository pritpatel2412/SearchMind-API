"""
Tavily Search API Adapter.
Supports variants: tavily_basic, tavily_advanced.
Official Endpoint: https://api.tavily.com/search
"""
import os
import time
import hashlib
import json
import httpx
from typing import Optional
from benchmark.adapters.base import BaseAdapter, BenchmarkResult, BenchmarkItem

class TavilyAdapter(BaseAdapter):
    def __init__(self, api_key: Optional[str] = None, variant: str = "basic"):
        key = api_key or os.getenv("TAVILY_API_KEY")
        super().__init__(api_key=key, base_url="https://api.tavily.com")
        self.variant = variant.lower().strip()

    def get_provider_name(self) -> str:
        return f"tavily_{self.variant}" if self.variant in ("basic", "advanced") else "tavily"

    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_key.strip())

    async def search(
        self,
        query: str,
        num_results: int = 5,
        search_depth: Optional[str] = None,
        include_answer: bool = False,
        **kwargs
    ) -> BenchmarkResult:
        if not self.is_configured():
            return self._not_configured_result(query)

        start_time = time.perf_counter()
        depth = search_depth or ("advanced" if self.variant == "advanced" else "basic")
        # Tavily pricing: PAYG $0.008/credit. Basic=1 credit ($0.008), Advanced=2 credits ($0.016)
        query_cost = 0.016 if depth == "advanced" else 0.008

        payload = {
            "api_key": self.api_key,
            "query": query,
            "max_results": num_results,
            "search_depth": depth,
            "include_answer": include_answer
        }

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(f"{self.base_url}/search", json=payload)
                latency_ms = (time.perf_counter() - start_time) * 1000.0

                if resp.status_code == 200:
                    data = resp.json()
                    resp_str = json.dumps(data, sort_keys=True)
                    resp_hash = hashlib.sha256(resp_str.encode("utf-8")).hexdigest()[:16]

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
                        cost_usd=query_cost,
                        estimated_cost_usd=query_cost,
                        provider_used=["tavily"],
                        response_hash=resp_hash,
                        raw_response=data
                    )
                else:
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=query,
                        status="failed",
                        latency_ms=latency_ms,
                        cost_usd=0.0,
                        provider_used=["tavily"],
                        error_message=f"HTTP {resp.status_code}: {resp.text[:300]}"
                    )
        except Exception as e:
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            return BenchmarkResult(
                provider=self.get_provider_name(),
                query=query,
                status="failed",
                latency_ms=latency_ms,
                cost_usd=0.0,
                provider_used=["tavily"],
                error_message=str(e)
            )
