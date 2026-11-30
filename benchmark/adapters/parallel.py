"""
Parallel Search API Adapter.
Supports variants: parallel_fast, parallel_basic.
Official Endpoint: https://api.parallel.ai/v1/search
"""
import os
import time
import hashlib
import json
import httpx
from typing import Optional
from benchmark.adapters.base import BaseAdapter, BenchmarkResult, BenchmarkItem

class ParallelAdapter(BaseAdapter):
    def __init__(self, api_key: Optional[str] = None, variant: str = "fast"):
        key = api_key or os.getenv("PARALLEL_API_KEY")
        super().__init__(api_key=key, base_url="https://api.parallel.ai/v1")
        self.variant = variant.lower().strip()

    def get_provider_name(self) -> str:
        return f"parallel_{self.variant}" if self.variant in ("fast", "basic") else "parallel"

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
        # Pricing from pricing.yaml: $1.00/1k ($0.001 per query)
        query_cost = 0.001
        payload = {
            "query": query,
            "limit": num_results,
            "mode": self.variant
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(f"{self.base_url}/search", json=payload, headers=headers)
                latency_ms = (time.perf_counter() - start_time) * 1000.0

                if resp.status_code == 200:
                    data = resp.json()
                    resp_str = json.dumps(data, sort_keys=True)
                    resp_hash = hashlib.sha256(resp_str.encode("utf-8")).hexdigest()[:16]

                    items = [
                        BenchmarkItem(
                            title=r.get("title", ""),
                            url=r.get("url", ""),
                            snippet=r.get("snippet", ""),
                            content=r.get("content")
                        )
                        for r in data.get("results", [])
                    ]
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=query,
                        status="success",
                        latency_ms=latency_ms,
                        items=items,
                        cost_usd=query_cost,
                        estimated_cost_usd=query_cost,
                        provider_used=["parallel"],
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
                        provider_used=["parallel"],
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
                provider_used=["parallel"],
                error_message=str(e)
            )
