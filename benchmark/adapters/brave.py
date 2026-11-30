"""
Brave Search API Adapter.
Supports variants: brave_web, brave_llm_context.
Official Endpoints:
  - Web: https://api.search.brave.com/res/v1/web/search
  - LLM Context: https://api.search.brave.com/res/v1/llm/context
"""
import os
import time
import hashlib
import json
import httpx
from typing import Optional
from benchmark.adapters.base import BaseAdapter, BenchmarkResult, BenchmarkItem

class BraveAdapter(BaseAdapter):
    def __init__(self, api_key: Optional[str] = None, variant: str = "web"):
        key = api_key or os.getenv("BRAVE_API_KEY")
        super().__init__(api_key=key, base_url="https://api.search.brave.com")
        self.variant = variant.lower().strip()

    def get_provider_name(self) -> str:
        return f"brave_{self.variant}" if self.variant in ("web", "llm_context") else "brave"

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
            "Accept": "application/json",
            "X-Subscription-Token": self.api_key
        }
        # Pricing from pricing.yaml: $5.00/1k ($0.005 per query)
        query_cost = 0.005

        endpoint = f"{self.base_url}/res/v1/llm/context" if self.variant == "llm_context" else f"{self.base_url}/res/v1/web/search"
        params = {
            "q": query,
            "count": min(num_results, 20),
            "text_decorations": False
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.get(endpoint, headers=headers, params=params)
                latency_ms = (time.perf_counter() - start_time) * 1000.0

                if resp.status_code == 200:
                    data = resp.json()
                    resp_str = json.dumps(data, sort_keys=True)
                    resp_hash = hashlib.sha256(resp_str.encode("utf-8")).hexdigest()[:16]

                    items = [
                        BenchmarkItem(
                            title=r.get("title", ""),
                            url=r.get("url", ""),
                            snippet=r.get("description", ""),
                            content=r.get("description"),
                            published_date=r.get("page_age")
                        )
                        for r in data.get("web", {}).get("results", [])
                    ]
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=query,
                        status="success",
                        latency_ms=latency_ms,
                        items=items,
                        cost_usd=query_cost,
                        estimated_cost_usd=query_cost,
                        provider_used=["brave"],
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
                        provider_used=["brave"],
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
                provider_used=["brave"],
                error_message=str(e)
            )
