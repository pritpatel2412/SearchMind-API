"""
Exa (formerly Metaphor) Neural Search Adapter.
Supports variants: exa_instant, exa_fast, exa_auto.
Official Endpoint: https://api.exa.ai/search
"""
import os
import time
import hashlib
import json
import httpx
from typing import Optional
from benchmark.adapters.base import BaseAdapter, BenchmarkResult, BenchmarkItem

class ExaAdapter(BaseAdapter):
    def __init__(self, api_key: Optional[str] = None, variant: str = "instant"):
        key = api_key or os.getenv("EXA_API_KEY")
        super().__init__(api_key=key, base_url="https://api.exa.ai")
        self.variant = variant.lower().strip()

    def get_provider_name(self) -> str:
        return f"exa_{self.variant}" if self.variant in ("instant", "fast", "auto") else "exa"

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
            "x-api-key": self.api_key,
            "Content-Type": "application/json"
        }
        # Pricing from pricing.yaml: ~$7.00/1k ($0.007 per query)
        query_cost = 0.007

        payload = {
            "query": query,
            "numResults": num_results,
            "contents": {
                "text": True if search_depth == "advanced" else False
            }
        }
        if self.variant in ("fast", "auto"):
            payload["type"] = self.variant

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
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
                            snippet=r.get("text", "")[:300] if r.get("text") else "",
                            content=r.get("text"),
                            score=r.get("score"),
                            published_date=r.get("publishedDate")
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
                        provider_used=["exa"],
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
                        provider_used=["exa"],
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
                provider_used=["exa"],
                error_message=str(e)
            )
