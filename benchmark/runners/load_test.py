"""
CLI Multi-Concurrency Load Test & Latency Profiler.
Measures p50, p90, p95, p99 latency, throughput (QPS), and failure rate at concurrencies 1, 5, 10, 25, 50.
"""
import os
import sys
import time
import json
import asyncio
import argparse
from typing import List, Dict, Any

from benchmark.adapters.searchmind import SearchMindAdapter

TEST_QUERIES = [
    "Python asyncio event loop architecture",
    "FastAPI path parameters validation tutorial",
    "PostgreSQL HNSW vector search indexing pgvector",
    "Redis memory persistence RDB vs AOF",
    "LangGraph multi-agent ToolNode integration",
    "Playwright persistent context cookie injection",
    "Trafilatura HTML to markdown token efficiency",
    "Brave Search API vs Google SERP latency comparison",
    "Docker Compose healthcheck container directives",
    "Tailwind CSS flexbox responsive layout utilities"
]

async def worker(adapter: SearchMindAdapter, query_queue: asyncio.Queue, results: List[Dict[str, Any]]):
    while not query_queue.empty():
        q = await query_queue.get()
        start = time.perf_counter()
        res = await adapter.search(query=q, num_results=5)
        latency = (time.perf_counter() - start) * 1000.0
        results.append({
            "query": q,
            "status": res.status,
            "latency_ms": latency
        })
        query_queue.task_done()

async def run_load_test_level(concurrency: int, total_requests: int = 20) -> Dict[str, Any]:
    adapter = SearchMindAdapter()
    queue = asyncio.Queue()
    for i in range(total_requests):
        q = TEST_QUERIES[i % len(TEST_QUERIES)]
        queue.put_nowait(q)

    results = []
    start_total = time.perf_counter()
    tasks = [asyncio.create_task(worker(adapter, queue, results)) for _ in range(concurrency)]
    await queue.join()
    for t in tasks:
        t.cancel()

    total_time = time.perf_counter() - start_total
    latencies = sorted([r["latency_ms"] for r in results if r["status"] == "success"])
    success_count = len([r for r in results if r["status"] == "success"])
    error_count = len(results) - success_count

    p50 = latencies[int(len(latencies) * 0.50)] if latencies else 0.0
    p90 = latencies[int(len(latencies) * 0.90)] if latencies else 0.0
    p95 = latencies[min(int(len(latencies) * 0.95), len(latencies) - 1)] if latencies else 0.0
    p99 = latencies[min(int(len(latencies) * 0.99), len(latencies) - 1)] if latencies else 0.0

    return {
        "concurrency": concurrency,
        "total_requests": len(results),
        "success_count": success_count,
        "error_count": error_count,
        "success_rate": round(success_count / len(results), 4) if results else 0.0,
        "throughput_qps": round(len(results) / total_time, 2),
        "total_time_seconds": round(total_time, 2),
        "p50_latency_ms": round(p50, 1),
        "p90_latency_ms": round(p90, 1),
        "p95_latency_ms": round(p95, 1),
        "p99_latency_ms": round(p99, 1)
    }

async def execute_full_load_test(concurrency_levels: List[int] = [1, 5, 10, 25], output_dir: str = "benchmark/results"):
    print("\n=======================================================")
    print("SEARCHMIND MULTI-CONCURRENCY LOAD & LATENCY TEST")
    print("=======================================================")
    os.makedirs(output_dir, exist_ok=True)

    load_profiles = []
    for c in concurrency_levels:
        print(f"\nExecuting Load Test at Concurrency: {c}...")
        res = await run_load_test_level(concurrency=c, total_requests=max(c * 2, 10))
        load_profiles.append(res)
        print(f" -> QPS: {res['throughput_qps']} | p50: {res['p50_latency_ms']}ms | p95: {res['p95_latency_ms']}ms | Success: {res['success_rate']*100}%")

    out_file = os.path.join(output_dir, "load_test_results.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(load_profiles, f, indent=2)

    print(f"\nLoad test results saved to {out_file}\n")
    return load_profiles

if __name__ == "__main__":
    asyncio.run(execute_full_load_test())
