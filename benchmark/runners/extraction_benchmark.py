"""
CLI Content Extraction & Schema Benchmark Runner.
Evaluates markdown generation, token reduction, and JSON Schema adherence.
"""
import os
import sys
import json
import time
import asyncio
from typing import Dict, Any, List

# Ensure backend directory is in sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from benchmark.evaluators.extraction import evaluate_extraction_quality
from benchmark.evaluators.schema import evaluate_extracted_schema

SAMPLE_HTML_PAGES = [
    {
        "url": "https://fastapi.tiangolo.com/tutorial/path-params/",
        "html": """
        <html>
          <head><title>Path Parameters - FastAPI</title></head>
          <body>
            <nav><a href="/">Home</a><a href="/docs">Docs</a></nav>
            <main>
              <h1>Path Parameters</h1>
              <p>You can declare path "parameters" or "variables" with the same syntax used by Python format strings.</p>
              <pre><code>@app.get("/items/{item_id}")\nasync def read_item(item_id: int):\n    return {"item_id": item_id}</code></pre>
              <p>The value of the path parameter item_id will be passed to your function as the argument item_id.</p>
            </main>
            <footer>Copyright 2026 FastAPI</footer>
          </body>
        </html>
        """
    },
    {
        "url": "https://redis.io/commands/incr/",
        "html": """
        <html>
          <head><title>INCR | Redis</title></head>
          <body>
            <header>Redis Banner</header>
            <article>
              <h1>INCR key</h1>
              <p>Increments the number stored at key by one. If the key does not exist, it is set to 0 before performing the operation.</p>
              <h3>Return value</h3>
              <p>Integer reply: the value of key after the increment</p>
            </article>
            <aside>Related Commands: DECR, INCRBY</aside>
          </body>
        </html>
        """
    }
]

SAMPLE_SCHEMAS = [
    {
        "title": "Software Tool Schema",
        "schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "language": {"type": "string"},
                "version": {"type": "string"}
            },
            "required": ["name", "language"]
        },
        "extracted_sample": {
            "name": "FastAPI",
            "language": "Python",
            "version": "0.115.0"
        },
        "expected": {
            "name": "FastAPI",
            "language": "Python"
        }
    }
]

async def run_extraction_benchmark(output_dir: str = "benchmark/results"):
    print("\n=======================================================")
    print("SEARCHMIND EXTRACTION & SCHEMA BENCHMARK")
    print("=======================================================")
    os.makedirs(output_dir, exist_ok=True)

    # 1. Evaluate HTML to Markdown Extraction
    from app.services.extract_service import extract_content
    extraction_results = []
    for page in SAMPLE_HTML_PAGES:
        res = extract_content(page["html"], page["url"])
        metrics = evaluate_extraction_quality(page["html"], res.get("content", ""))
        extraction_results.append({
            "url": page["url"],
            "title": res.get("title"),
            "token_reduction_pct": metrics["token_reduction_percentage"],
            "clean_markdown": metrics["is_clean_markdown"],
            "code_blocks": metrics["has_code_blocks"]
        })
        print(f"URL: {page['url']} -> {metrics['token_reduction_percentage']}% token reduction (Clean: {metrics['is_clean_markdown']})")

    # 2. Evaluate Schema Extraction
    schema_results = []
    for item in SAMPLE_SCHEMAS:
        eval_metrics = evaluate_extracted_schema(
            extracted_json=item["extracted_sample"],
            schema_definition=item["schema"],
            expected_values=item["expected"]
        )
        schema_results.append(eval_metrics)
        print(f"Schema: {item['title']} -> Valid: {eval_metrics['is_schema_valid']}, Recall: {eval_metrics['field_recall']}")

    # 3. Live Provider Extraction Comparison
    import httpx
    from benchmark.adapters.firecrawl import FirecrawlAdapter
    from benchmark.adapters.tinyfish import TinyFishAdapter

    live_comparison = {}
    test_url = "https://example.com"
    try:
        t0 = time.perf_counter()
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(test_url)
            sm_ext = extract_content(resp.text, test_url)
        sm_lat = (time.perf_counter() - t0) * 1000.0
        live_comparison["searchmind"] = {
            "status": "success",
            "latency_ms": round(sm_lat, 1),
            "content_length": len(sm_ext.get("content", "")),
            "title": sm_ext.get("title", "")
        }
        print(f"Live Extract [SearchMind]: {round(sm_lat, 1)}ms | Chars: {len(sm_ext.get('content', ''))}")
    except Exception as e:
        live_comparison["searchmind"] = {"status": "failed", "error": str(e)}

    fc = FirecrawlAdapter()
    if fc.is_configured():
        fc_res = await fc.extract([test_url])
        live_comparison["firecrawl"] = {
            "status": fc_res.status,
            "latency_ms": round(fc_res.latency_ms, 1),
            "content_length": len(fc_res.items[0].content or "") if fc_res.items else 0,
            "title": fc_res.items[0].title if fc_res.items else ""
        }
        print(f"Live Extract [Firecrawl]: {round(fc_res.latency_ms, 1)}ms | Chars: {live_comparison['firecrawl']['content_length']}")

    tf = TinyFishAdapter()
    if tf.is_configured():
        tf_res = await tf.extract([test_url])
        live_comparison["tinyfish"] = {
            "status": tf_res.status,
            "latency_ms": round(tf_res.latency_ms, 1),
            "content_length": len(tf_res.items[0].content or "") if tf_res.items else 0,
            "title": tf_res.items[0].title if tf_res.items else ""
        }
        print(f"Live Extract [TinyFish]: {round(tf_res.latency_ms, 1)}ms | Chars: {live_comparison['tinyfish']['content_length']}")

    summary = {
        "extraction_samples": extraction_results,
        "schema_samples": schema_results,
        "live_provider_comparison": live_comparison
    }
    out_file = os.path.join(output_dir, "extraction_benchmark.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"\nExtraction benchmark results saved to {out_file}\n")
    return summary

if __name__ == "__main__":
    asyncio.run(run_extraction_benchmark())
