import os
os.environ["DISABLE_PLAYWRIGHT"] = "1"
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.schemas.search import SearchRequest, SearchResponse, SearchResult
from app.schemas.extract import ExtractRequest, ExtractResponse, ExtractedPage, SchemaExtractResponse

def test_search_response_contract_v11():
    result = SearchResult(
        title="Test Page",
        url="https://example.com/test",
        content="Example content",
        score=0.92,
        domain="example.com",
        published_at="2026-11-29",
        date_confidence="high",
        content_hash="sha256:abc123456",
        retrieved_at="2026-11-29T12:00:00Z",
        provider="brave"
    )
    
    resp = SearchResponse(
        query="test query",
        results=[result],
        result_count=1,
        request_id="req_test_123",
        provider_used=["brave"],
        cache="miss",
        latency_ms={"provider": 120, "fetch": 50, "rerank": 15, "total": 185},
        cost_usd=0.005,
        meta={
            "provider_used": ["brave"],
            "cache": "miss",
            "latency_ms": {"provider": 120, "fetch": 50, "rerank": 15, "total": 185},
            "cost_usd": 0.005,
            "confidence": 0.95
        }
    )
    
    dump = resp.model_dump()
    assert dump["request_id"] == "req_test_123"
    assert dump["provider_used"] == ["brave"]
    assert dump["cache"] == "miss"
    assert dump["latency_ms"]["total"] == 185
    assert dump["cost_usd"] == 0.005
    assert dump["results"][0]["domain"] == "example.com"
    assert dump["results"][0]["provider"] == "brave"

def test_extract_response_contract_v11():
    page = ExtractedPage(
        url="https://example.com/doc",
        content="Extracted markdown text",
        word_count=3,
        extraction_method="trafilatura",
        success=True,
        domain="example.com",
        content_hash="sha256:def789",
        provider="httpx"
    )
    
    resp = ExtractResponse(
        results=[page],
        extracted_count=1,
        failed_count=0,
        request_id="req_ext_456",
        provider_used=["httpx"],
        cache="miss",
        latency_ms={"provider": 0, "fetch": 210, "rerank": 0, "total": 210},
        cost_usd=0.0005,
        meta={"provider_used": ["httpx"], "cache": "miss"}
    )
    
    dump = resp.model_dump()
    assert dump["request_id"] == "req_ext_456"
    assert dump["provider_used"] == ["httpx"]
    assert dump["latency_ms"]["total"] == 210
    assert dump["cost_usd"] == 0.0005
    assert dump["results"][0]["domain"] == "example.com"

def test_schema_extract_response_contract_v11():
    resp = SchemaExtractResponse(
        url="https://example.com/api",
        data={"name": "SearchMind", "status": "active"},
        validation_status="valid",
        execution_time_ms=340,
        tokens_used=150,
        cached=False,
        request_id="req_schema_789",
        provider_used=["groq_json_schema"],
        cache="miss",
        latency_ms={"provider": 340, "fetch": 0, "rerank": 0, "total": 340},
        cost_usd=0.000015
    )
    
    dump = resp.model_dump()
    assert dump["request_id"] == "req_schema_789"
    assert dump["provider_used"] == ["groq_json_schema"]
    assert dump["latency_ms"]["provider"] == 340
