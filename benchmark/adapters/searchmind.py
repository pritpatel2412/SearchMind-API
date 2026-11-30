"""
SearchMind API Benchmark Adapter.
Supports variants:
  - searchmind_a: Config A (DuckDuckGo fallback / local in-process)
  - searchmind_b: Config B (Brave web provider; requires BRAVE_API_KEY)
"""
import os
import sys
import time
import hashlib
import json
import httpx
from typing import List, Optional

# Ensure backend directory is in sys.path for direct service imports
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from benchmark.adapters.base import BaseAdapter, BenchmarkResult, BenchmarkItem

class SearchMindAdapter(BaseAdapter):
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, variant: str = "a"):
        key = api_key or os.getenv("SEARCHMIND_API_KEY", "sm_live_dev_benchmark")
        url = (base_url or os.getenv("SEARCHMIND_API_URL", "http://localhost:8000")).rstrip("/")
        super().__init__(api_key=key, base_url=url)
        self.variant = variant.lower().strip()  # "a" or "b"

    def get_provider_name(self) -> str:
        return f"searchmind_{self.variant}" if self.variant in ("a", "b") else "searchmind"

    def is_configured(self) -> bool:
        if self.variant == "b":
            brave_key = os.getenv("BRAVE_API_KEY")
            return bool(brave_key and brave_key.strip())
        return True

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
            "X-API-Key": self.api_key,
            "Content-Type": "application/json"
        }
        payload = {
            "query": query,
            "num_results": num_results,
            "search_depth": search_depth,
            "include_answer": include_answer
        }

        # First attempt HTTP API if running
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(f"{self.base_url}/v1/search", json=payload, headers=headers)
                latency_ms = (time.perf_counter() - start_time) * 1000.0
                if resp.status_code == 200:
                    data = resp.json()
                    resp_str = json.dumps(data, sort_keys=True)
                    resp_hash = hashlib.sha256(resp_str.encode("utf-8")).hexdigest()[:16]

                    items = [
                        BenchmarkItem(
                            title=r.get("title", ""),
                            url=r.get("url", ""),
                            snippet=r.get("content", "") or r.get("snippet", ""),
                            content=r.get("content"),
                            score=r.get("score"),
                            published_date=r.get("published_date")
                        )
                        for r in data.get("results", [])
                    ]
                    provider_used = data.get("provider_used") or (["brave"] if self.variant == "b" else ["duckduckgo"])
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=query,
                        status="success",
                        latency_ms=latency_ms,
                        items=items,
                        answer=data.get("answer"),
                        cost_usd=data.get("cost_usd", 0.001),
                        estimated_cost_usd=0.001,
                        request_id=data.get("request_id"),
                        provider_used=provider_used,
                        cache=data.get("cache", "miss"),
                        response_hash=resp_hash,
                        raw_response=data
                    )
        except Exception:
            pass

        # In-process service execution
        try:
            from app.schemas.search import SearchRequest, SearchDepth
            from app.services.search_service import perform_search

            depth_enum = SearchDepth.advanced if search_depth == "advanced" else SearchDepth.basic
            req = SearchRequest(
                query=query,
                num_results=num_results,
                search_depth=depth_enum,
                include_answer=include_answer
            )

            # In Config A, force DDG provider order if needed
            res = await perform_search(req, db=None)
            latency_ms = (time.perf_counter() - start_time) * 1000.0

            res_dict = res.model_dump()
            resp_str = json.dumps(res_dict, default=str, sort_keys=True)
            resp_hash = hashlib.sha256(resp_str.encode("utf-8")).hexdigest()[:16]

            items = [
                BenchmarkItem(
                    title=r.title,
                    url=r.url,
                    snippet=r.content[:300] if r.content else "",
                    content=r.content,
                    score=r.score,
                    published_date=r.published_date
                )
                for r in res.results
            ]
            return BenchmarkResult(
                provider=self.get_provider_name(),
                query=query,
                status="success",
                latency_ms=latency_ms,
                items=items,
                answer=res.answer,
                cost_usd=getattr(res, "cost_usd", 0.001) or 0.001,
                estimated_cost_usd=0.001,
                request_id=getattr(res, "request_id", None),
                provider_used=getattr(res, "provider_used", ["duckduckgo"]),
                cache=getattr(res, "cache", "miss"),
                response_hash=resp_hash,
                raw_response=res_dict
            )
        except Exception as e:
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            return BenchmarkResult(
                provider=self.get_provider_name(),
                query=query,
                status="failed",
                latency_ms=latency_ms,
                cost_usd=0.0,
                provider_used=["duckduckgo" if self.variant == "a" else "brave"],
                error_message=str(e)
            )

    async def extract(self, urls: List[str], **kwargs) -> BenchmarkResult:
        start_time = time.perf_counter()
        try:
            from app.services.fetch_service import fetch_url_content
            from app.services.extract_service import extract_content

            items = []
            for u in urls:
                html = await fetch_url_content(u, use_js=kwargs.get("use_js", False))
                ext = extract_content(html, u)
                items.append(BenchmarkItem(
                    title=ext.get("title", ""),
                    url=u,
                    snippet=ext.get("content", "")[:300],
                    content=ext.get("content", "")
                ))

            latency_ms = (time.perf_counter() - start_time) * 1000.0
            cost_usd = 0.0005 * len(urls)
            return BenchmarkResult(
                provider=self.get_provider_name(),
                query=",".join(urls),
                status="success",
                latency_ms=latency_ms,
                items=items,
                cost_usd=cost_usd,
                estimated_cost_usd=cost_usd,
                provider_used=["searchmind_native"]
            )
        except Exception as e:
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            return BenchmarkResult(
                provider=self.get_provider_name(),
                query=",".join(urls),
                status="failed",
                latency_ms=latency_ms,
                cost_usd=0.0,
                error_message=str(e)
            )
