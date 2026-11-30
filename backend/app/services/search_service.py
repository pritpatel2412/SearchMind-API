
import asyncio
import hashlib
import json
import logging
import time
import uuid
import datetime
from urllib.parse import urlparse
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from app.services.progress_emitter import ProgressEmitter
from app.utils.bot_wall_detector import is_blocked_content

from app.services.search_provider import web_search
from app.services.fetch_service import fetch_url_content
from app.services.extract_service import extract_content
from app.services.rank_service import rank_results
from app.services.ai_service import synthesize_answer
from app.services.cache_service import get_cached, set_cached
from app.services.safety_service import filter_safe_results
from app.services.embedding_service import embedding_service
from app.services.highlight_service import extract_dynamic_highlights
from app.schemas.search import SearchRequest, SearchResponse, SearchResult
from app.config import settings

logger = logging.getLogger("searchmind.search_service")

async def perform_search(req: SearchRequest, db: Optional[AsyncSession] = None) -> SearchResponse:
    """Core search pipeline: cache-lookup -> search -> enrich -> safety-filter -> rank -> synthesize."""
    
    # 1. Cache key generation
    cache_payload = {
        "query": req.query, 
        "num_results": req.num_results,
        "search_depth": req.search_depth, 
        "include_domains": req.include_domains,
        "exclude_domains": req.exclude_domains, 
        "topic": req.topic,
        "vectorize": req.vectorize,
        "highlights": req.highlights,
        "highlight_strategy": req.highlight_strategy,
        "max_highlights": req.max_highlights
    }
    cache_key = "search:" + hashlib.sha256(json.dumps(cache_payload, sort_keys=True).encode()).hexdigest()

    t_pipeline_start = time.perf_counter()
    fetch_ms = 0
    rerank_ms = 0

    try:
        cached = await get_cached(cache_key, db=db)
        if cached:
            cached["cached"] = True
            cached["cache"] = "hit"
            if not cached.get("request_id"):
                cached["request_id"] = f"req_{uuid.uuid4().hex[:16]}"
            if not cached.get("meta"):
                cached["meta"] = {
                    "provider_used": cached.get("provider_used", []),
                    "cache": "hit",
                    "latency_ms": {"provider": 0, "fetch": 0, "rerank": 0, "total": int((time.perf_counter() - t_pipeline_start) * 1000)},
                    "cost_usd": 0.0,
                    "confidence": 0.95,
                    "conflict": False,
                    "escalations": 0,
                    "unsupported_claims": 0,
                    "warnings": []
                }
            return SearchResponse(**cached)
    except Exception as e:
        logger.error(f"Error checking cache: {e}")

    # 2. Get search results (Brave → SerpAPI → DuckDuckGo)
    t_prov_start = time.perf_counter()
    raw_results = await web_search(
        query=req.query,
        num_results=req.num_results + 5,  # Fetch extra to allow filtering
        freshness=req.time_range,
    )
    provider_ms = int((time.perf_counter() - t_prov_start) * 1000)

    # 3. Filter by include/exclude domains
    if req.include_domains:
        raw_results = [r for r in raw_results if any(d in r["url"] for d in req.include_domains)]
    if req.exclude_domains:
        raw_results = [r for r in raw_results if not any(d in r["url"] for d in req.exclude_domains)]

    # 4. Safety filtering
    raw_results = filter_safe_results(raw_results)

    # 5. Fetch + extract content (if advanced/deep search)
    if req.search_depth == "advanced":
        t_fetch_start = time.perf_counter()
        tasks = [enrich_result(r, extract_images=req.extract_images) for r in raw_results[:req.num_results]]
        raw_results = await asyncio.gather(*tasks)
        fetch_ms = int((time.perf_counter() - t_fetch_start) * 1000)
    else:
        for r in raw_results:
            r["content"] = r.get("snippet", "")

    # 6. Rank results
    t_rank_start = time.perf_counter()
    ranked = rank_results(raw_results, req.query)[:req.num_results]
    rerank_ms = int((time.perf_counter() - t_rank_start) * 1000)

    # 7. AI answer synthesis (if requested and we have results)
    answer = None
    if req.include_answer and ranked:
        try:
            answer = await synthesize_answer(req.query, ranked)
        except Exception as e:
            logger.error(f"AI Synthesis failed: {e}")

    # 8. Build citations
    citations = build_citations(ranked) if req.include_raw_content else []

    # 8.5 Vectorize if requested
    if req.vectorize:
        vector_tasks = []
        for r in ranked:
            content = r.get("content", "")
            if content:
                vector_tasks.append(embedding_service.vectorize_text(content))
            else:
                vector_tasks.append(asyncio.sleep(0, result=None)) # dummy task
        vectors_results = await asyncio.gather(*vector_tasks)
        for i, r in enumerate(ranked):
            r["vectors"] = vectors_results[i]

    # 8.6 Extract dynamic highlights if requested
    if req.highlights:
        for r in ranked:
            text_to_highlight = r.get("content", "") or r.get("snippet", "")
            h_list, savings = extract_dynamic_highlights(
                content=text_to_highlight,
                query=req.query,
                max_highlights=req.max_highlights,
                strategy=req.highlight_strategy
            )
            r["highlights"] = h_list
            r["token_savings_percentage"] = savings

    # 9. Assemble response model
    req_id = f"req_{uuid.uuid4().hex[:16]}"
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    providers_used = list(dict.fromkeys(r.get("provider", "duckduckgo") for r in ranked if r.get("provider")))
    if not providers_used:
        providers_used = ["duckduckgo"]

    search_results = [
        SearchResult(
            title=r.get("title", ""),
            url=r.get("url", ""),
            content=r.get("content", ""),
            score=r.get("score", 0.5),
            published_date=r.get("published_date"),
            source_type=r.get("source_type", "webpage"),
            author=r.get("author"),
            extraction_status=r.get("extraction_status", "ok"),
            vectors=r.get("vectors"),
            highlights=r.get("highlights"),
            token_savings_percentage=r.get("token_savings_percentage"),
            domain=urlparse(r.get("url", "")).netloc,
            published_at=r.get("published_date"),
            date_confidence="high" if r.get("published_date") else "none",
            content_hash=f"sha256:{hashlib.sha256(r.get('content', '').encode()).hexdigest()}" if r.get("content") else None,
            retrieved_at=now_iso,
            provider=r.get("provider", providers_used[0])
        )
        for r in ranked
    ]

    total_ms = int((time.perf_counter() - t_pipeline_start) * 1000)
    latency_dict = {
        "provider": provider_ms,
        "fetch": fetch_ms,
        "rerank": rerank_ms,
        "total": total_ms
    }
    cost_val = 0.005 if "brave" in providers_used else (0.008 if "serpapi" in providers_used else 0.0)

    meta_dict = {
        "provider_used": providers_used,
        "cache": "miss",
        "latency_ms": latency_dict,
        "cost_usd": cost_val,
        "confidence": 0.95 if ranked else 0.0,
        "conflict": False,
        "escalations": 0,
        "unsupported_claims": 0,
        "warnings": []
    }

    response = SearchResponse(
        query=req.query,
        answer=answer,
        results=search_results,
        citations=citations,
        cached=False,
        result_count=len(search_results),
        search_depth=req.search_depth.value,
        response_time_ms=total_ms,
        request_id=req_id,
        provider_used=providers_used,
        cache="miss",
        latency_ms=latency_dict,
        cost_usd=cost_val,
        meta=meta_dict
    )

    # 10. Cache the response
    try:
        await set_cached(
            cache_key, response.model_dump(), ttl=settings.SEARCH_CACHE_TTL, db=db
        )
    except Exception as e:
        logger.error(f"Error storing in cache: {e}")

    return response

async def perform_search_streaming(req: SearchRequest, emitter: ProgressEmitter, db: Optional[AsyncSession] = None) -> SearchResponse:
    """Same pipeline as perform_search, instrumented with progress events."""

    cache_payload = {
        "query": req.query, "num_results": req.num_results,
        "search_depth": req.search_depth, "include_domains": req.include_domains,
        "exclude_domains": req.exclude_domains, "topic": req.topic,
        "vectorize": req.vectorize,
        "highlights": req.highlights,
        "highlight_strategy": req.highlight_strategy,
        "max_highlights": req.max_highlights
    }
    cache_key = "search:" + hashlib.sha256(json.dumps(cache_payload, sort_keys=True).encode()).hexdigest()

    t_stream_start = time.perf_counter()

    cached = await get_cached(cache_key, db=db)
    if cached:
        cached["cached"] = True
        cached["cache"] = "hit"
        if not cached.get("request_id"):
            cached["request_id"] = f"req_{uuid.uuid4().hex[:16]}"
        if not cached.get("meta"):
            cached["meta"] = {
                "provider_used": cached.get("provider_used", []),
                "cache": "hit",
                "latency_ms": {"provider": 0, "fetch": 0, "rerank": 0, "total": int((time.perf_counter() - t_stream_start) * 1000)},
                "cost_usd": 0.0,
                "confidence": 0.95,
                "conflict": False,
                "escalations": 0,
                "unsupported_claims": 0,
                "warnings": []
            }
        await emitter.emit("progress", {"stage": "cache", "status": "hit"})
        return SearchResponse(**cached)

    await emitter.emit("progress", {"stage": "provider_query", "provider": "brave", "status": "start"})
    t_prov = time.perf_counter()
    raw_results = await web_search(query=req.query, num_results=req.num_results + 5, freshness=req.time_range)
    prov_ms = int((time.perf_counter() - t_prov) * 1000)
    await emitter.emit("progress", {"stage": "provider_query", "provider": "brave", "status": "done", "results_found": len(raw_results)})

    if req.include_domains:
        raw_results = [r for r in raw_results if any(d in r["url"] for d in req.include_domains)]
    if req.exclude_domains:
        raw_results = [r for r in raw_results if not any(d in r["url"] for d in req.exclude_domains)]

    raw_results = filter_safe_results(raw_results)

    fetch_ms = 0
    if req.search_depth == "advanced":
        t_f = time.perf_counter()
        tasks = [enrich_result(r, emitter, i, extract_images=req.extract_images) for i, r in enumerate(raw_results[:req.num_results])]
        raw_results = await asyncio.gather(*tasks)
        fetch_ms = int((time.perf_counter() - t_f) * 1000)
    else:
        for r in raw_results:
            r["content"] = r.get("snippet", "")

    await emitter.emit("progress", {"stage": "rank", "status": "start"})
    t_rk = time.perf_counter()
    ranked = rank_results(raw_results, req.query)[:req.num_results]
    rk_ms = int((time.perf_counter() - t_rk) * 1000)
    await emitter.emit("progress", {"stage": "rank", "status": "done", "ranked_count": len(ranked)})

    answer = None
    if req.include_answer and ranked:
        await emitter.emit("progress", {"stage": "synthesize", "status": "start"})
        answer = await synthesize_answer(req.query, ranked)
        await emitter.emit("progress", {"stage": "synthesize", "status": "done"})

    citations = build_citations(ranked) if req.include_raw_content else []

    if req.vectorize:
        await emitter.emit("progress", {"stage": "vectorize", "status": "start"})
        vector_tasks = []
        for r in ranked:
            content = r.get("content", "")
            if content:
                vector_tasks.append(embedding_service.vectorize_text(content))
            else:
                vector_tasks.append(asyncio.sleep(0, result=None))
        vectors_results = await asyncio.gather(*vector_tasks)
        for i, r in enumerate(ranked):
            r["vectors"] = vectors_results[i]
        await emitter.emit("progress", {"stage": "vectorize", "status": "done"})

    if req.highlights:
        for r in ranked:
            text_to_highlight = r.get("content", "") or r.get("snippet", "")
            h_list, savings = extract_dynamic_highlights(
                content=text_to_highlight,
                query=req.query,
                max_highlights=req.max_highlights,
                strategy=req.highlight_strategy
            )
            r["highlights"] = h_list
            r["token_savings_percentage"] = savings

    req_id = f"req_{uuid.uuid4().hex[:16]}"
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    providers_used = list(dict.fromkeys(r.get("provider", "duckduckgo") for r in ranked if r.get("provider")))
    if not providers_used:
        providers_used = ["duckduckgo"]

    search_results = [
        SearchResult(
            title=r.get("title", ""),
            url=r.get("url", ""),
            content=r.get("content", ""),
            score=r.get("score", 0.5),
            published_date=r.get("published_date"),
            source_type=r.get("source_type", "webpage"),
            author=r.get("author"),
            extraction_status=r.get("extraction_status", "ok"),
            vectors=r.get("vectors"),
            highlights=r.get("highlights"),
            token_savings_percentage=r.get("token_savings_percentage"),
            domain=urlparse(r.get("url", "")).netloc,
            published_at=r.get("published_date"),
            date_confidence="high" if r.get("published_date") else "none",
            content_hash=f"sha256:{hashlib.sha256(r.get('content', '').encode()).hexdigest()}" if r.get("content") else None,
            retrieved_at=now_iso,
            provider=r.get("provider", providers_used[0])
        )
        for r in ranked
    ]

    total_ms = int((time.perf_counter() - t_stream_start) * 1000)
    latency_dict = {
        "provider": prov_ms,
        "fetch": fetch_ms,
        "rerank": rk_ms,
        "total": total_ms
    }
    cost_val = 0.005 if "brave" in providers_used else (0.008 if "serpapi" in providers_used else 0.0)

    meta_dict = {
        "provider_used": providers_used,
        "cache": "miss",
        "latency_ms": latency_dict,
        "cost_usd": cost_val,
        "confidence": 0.95 if ranked else 0.0,
        "conflict": False,
        "escalations": 0,
        "unsupported_claims": 0,
        "warnings": []
    }

    response = SearchResponse(
        query=req.query,
        answer=answer,
        results=search_results,
        citations=citations,
        cached=False,
        result_count=len(search_results),
        search_depth=req.search_depth.value,
        response_time_ms=total_ms,
        request_id=req_id,
        provider_used=providers_used,
        cache="miss",
        latency_ms=latency_dict,
        cost_usd=cost_val,
        meta=meta_dict
    )
    
    try:
        await set_cached(cache_key, response.model_dump(), ttl=settings.SEARCH_CACHE_TTL, db=db)
    except Exception as e:
        logger.error(f"Error storing in cache: {e}")
        
    return response

async def enrich_result(result: dict, emitter: Optional["ProgressEmitter"] = None, index: int = 0, extract_images: bool = False) -> dict:
    """Same as enrich_result but forwards the emitter into fetch_url_content
    so Playwright-rendered pages can push a screenshot event."""
    if emitter:
        await asyncio.sleep(index * 0.15) # Stagger starts slightly for better UI feedback
        await emitter.emit("progress", {"stage": "fetch", "url": result["url"], "status": "start"})
    try:
        html = await fetch_url_content(result["url"], extract_images=extract_images, emitter=emitter)
        if not html:
            result["content"] = result.get("snippet", "")
            result["extraction_status"] = "fetch_failed"
            return result

        extracted = extract_content(html, result["url"])
        extracted_content = extracted.get("content", "")

        if is_blocked_content(extracted_content):
            result["content"] = result.get("snippet", "")
            result["extraction_status"] = "blocked_fallback_to_snippet"
            if emitter:
                await emitter.emit("progress", {
                    "stage": "extract", "url": result["url"],
                    "status": "blocked", "fallback": "snippet"
                })
        else:
            result.update({
                "content": extracted_content,
                "author": extracted.get("author"),
                "published_date": result.get("published_date") or extracted.get("published_date"),
                "extraction_method": extracted.get("extraction_method"),
            })
            result["extraction_status"] = "ok"
            if emitter:
                await emitter.emit("progress", {
                    "stage": "extract", "url": result["url"], "status": "done",
                    "method": extracted.get("extraction_method"),
                    "word_count": len(extracted_content.split())
                })
    except Exception as e:
        logger.debug(f"Failed to enrich result for {result.get('url')}: {e}")
        result["content"] = result.get("snippet", "")
        result["extraction_status"] = "error"
        if emitter:
            await emitter.emit("error", {"stage": "fetch", "url": result["url"], "message": str(e)})
    return result


def build_citations(results: list) -> list:
    """Creates index citation references for search results."""
    return [
        {"index": i + 1, "title": r.get("title", ""), "url": r.get("url", ""), "score": r.get("score", 0.5)}
        for i, r in enumerate(results)
    ]
