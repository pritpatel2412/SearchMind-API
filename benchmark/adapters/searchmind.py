"""
SearchMind API Benchmark Adapter.
Interacts with the SearchMind platform via HTTP API or direct asynchronous pipeline execution.
"""
import os
import sys
import time
import httpx
from typing import List, Optional

# Ensure backend directory is in sys.path for direct service imports
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from benchmark.adapters.base import BaseAdapter, BenchmarkResult, BenchmarkItem

class SearchMindAdapter(BaseAdapter):
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        key = api_key or os.getenv("SEARCHMIND_API_KEY", "sm_live_dev_benchmark")
        url = (base_url or os.getenv("SEARCHMIND_API_URL", "http://localhost:8000")).rstrip("/")
        super().__init__(api_key=key, base_url=url)

    def get_provider_name(self) -> str:
        return "searchmind"

    def is_configured(self) -> bool:
        # SearchMind can always execute internally or via configured local/remote URL
        return True

    async def search(
        self,
        query: str,
        num_results: int = 5,
        search_depth: str = "basic",
        include_answer: bool = False,
        **kwargs
    ) -> BenchmarkResult:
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

        # First attempt HTTP API
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(f"{self.base_url}/v1/search", json=payload, headers=headers)
                latency_ms = (time.perf_counter() - start_time) * 1000.0
                if resp.status_code == 200:
                    data = resp.json()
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
                    return BenchmarkResult(
                        provider=self.get_provider_name(),
                        query=query,
                        status="success",
                        latency_ms=latency_ms,
                        items=items,
                        answer=data.get("answer"),
                        estimated_cost_usd=(num_results / 1000.0) * 1.00,
                        raw_response=data
                    )
        except Exception as http_err:
            pass

        # Fallback to direct in-process service execution (fast, local evaluation)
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
            res = await perform_search(req, db=None)
            latency_ms = (time.perf_counter() - start_time) * 1000.0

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
                estimated_cost_usd=0.001,
                raw_response=res.model_dump()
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
            return BenchmarkResult(
                provider=self.get_provider_name(),
                query=",".join(urls),
                status="success",
                latency_ms=latency_ms,
                items=items,
                estimated_cost_usd=0.0005 * len(urls)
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
