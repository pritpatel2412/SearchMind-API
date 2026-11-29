"""
Perplexity Search / Sonar API Adapter.
Official Endpoint: https://api.perplexity.ai/chat/completions
"""
import os
import time
import httpx
from typing import Optional
from benchmark.adapters.base import BaseAdapter, BenchmarkResult, BenchmarkItem

class PerplexityAdapter(BaseAdapter):
    def __init__(self, api_key: Optional[str] = None):
        key = api_key or os.getenv("PERPLEXITY_API_KEY")
        super().__init__(api_key=key, base_url="https://api.perplexity.ai")

    def get_provider_name(self) -> str:
        return "perplexity"

    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_key.strip())

    async def search(
        self,
        query: str,
        num_results: int = 5,
        search_depth: str = "basic",
        include_answer: bool = True,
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
            "model": "sonar",
            "messages": [
                {"role": "system", "content": "Be concise. Return clean factual answers with citations."},
                {"role": "user", "content": query}
            ]
        }

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(f"{self.base_url}/chat/completions", json=payload, headers=headers)
                latency_ms = (time.perf_counter() - start_time) * 1000.0

                if resp.status_code == 200:
                    data = resp.json()
                    content = data["choices"][0]["message"]["content"]
                    citations = data.get("citations", [])
                    items = [
                        BenchmarkItem(
                            title=f"Citation {i+1}",
                            url=u,
                            snippet=content[:200]
                        )
                        for i, u in enumerate(citations[:num_results])
                    ]
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=query,
                        status="success",
                        latency_ms=latency_ms,
                        items=items,
                        answer=content,
                        estimated_cost_usd=0.005,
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
