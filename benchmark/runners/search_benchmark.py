"""
CLI Search Benchmark Runner.
Executes standardized datasets (SimpleQA, FreshQA, FRAMES, SearchMind 200) across configured providers.
Exports per-query JSON logs and aggregate CSV leaderboards.
"""
import os
import sys
import json
import csv
import time
import asyncio
import argparse
from typing import List, Dict, Any

from benchmark.adapters import get_all_adapters, get_adapter
from benchmark.datasets import load_dataset
from benchmark.graders.deterministic_grader import (
    calculate_precision_at_k,
    calculate_mrr,
    calculate_ndcg_at_10,
    calculate_duplicate_rate,
    calculate_domain_diversity,
    wilson_score_interval
)
from benchmark.graders.citation_grader import evaluate_citations
from benchmark.graders.llm_grader import grade_with_llm
from benchmark.evaluators.economics import calculate_economics

async def run_query_eval(adapter, item: Dict[str, Any], search_depth: str = "basic") -> Dict[str, Any]:
    query = item["query"]
    gold_answer = item.get("gold_answer", "")
    keywords = item.get("keywords", gold_answer)

    result = await adapter.search(
        query=query,
        num_results=5,
        search_depth=search_depth,
        include_answer=False
    )

    if result.status != "success":
        return {
            "id": item.get("id"),
            "provider": adapter.get_provider_name(),
            "query": query,
            "status": result.status,
            "latency_ms": result.latency_ms,
            "error": result.error_message,
            "p_at_5": 0.0,
            "mrr": 0.0,
            "ndcg_10": 0.0,
            "is_correct": False,
            "duplicate_rate": 0.0,
            "domain_diversity": 0.0
        }

    raw_items = [it.model_dump() for it in result.items]
    p_at_5 = calculate_precision_at_k(raw_items, keywords, k=5)
    mrr = calculate_mrr(raw_items, gold_answer)
    ndcg_10 = calculate_ndcg_at_10(raw_items, gold_answer, k=10)
    dup_rate = calculate_duplicate_rate(raw_items)
    diversity = calculate_domain_diversity(raw_items)
    citation_metrics = evaluate_citations(raw_items)

    # Check accuracy
    evidence_text = " ".join([f"{it.title} {it.snippet} {it.content or ''}" for it in result.items])
    grade_res = await grade_with_llm(
        query=query,
        gold_answer=gold_answer,
        candidate_answer=result.answer or evidence_text[:500],
        evidence_text=evidence_text
    )

    return {
        "id": item.get("id"),
        "provider": adapter.get_provider_name(),
        "query": query,
        "status": "success",
        "latency_ms": result.latency_ms,
        "p_at_5": round(p_at_5, 4),
        "mrr": round(mrr, 4),
        "ndcg_10": round(ndcg_10, 4),
        "duplicate_rate": round(dup_rate, 4),
        "domain_diversity": round(diversity, 4),
        "is_correct": bool(grade_res.get("is_correct")),
        "accuracy_score": float(grade_res.get("score", 0.0)),
        "valid_citation_rate": citation_metrics["valid_citation_rate"],
        "mean_authority_score": citation_metrics["mean_authority_score"]
    }

async def execute_search_benchmark(
    dataset_name: str = "simpleqa",
    providers: List[str] = None,
    limit: int = 20,
    search_depth: str = "basic",
    output_dir: str = "benchmark/results"
):
    print(f"\n=======================================================")
    print(f"SEARCHMIND COMPETITIVE BENCHMARK — DATASET: {dataset_name.upper()}")
    print(f"=======================================================")

    dataset = load_dataset(dataset_name, limit=limit)
    print(f"Loaded {len(dataset)} evaluation queries from '{dataset_name}'")

    all_adapters = get_all_adapters()
    target_providers = providers if providers else list(all_adapters.keys())

    os.makedirs(output_dir, exist_ok=True)
    provider_summaries = []

    for p_name in target_providers:
        adapter = all_adapters.get(p_name)
        if not adapter:
            print(f"Skipping unknown provider '{p_name}'")
            continue

        print(f"\nEvaluating Provider: {p_name.upper()} (Configured: {adapter.is_configured()})")
        if not adapter.is_configured():
            print(f" -> SKIPPED: Missing API key. Recorded as NOT CONFIGURED (No fabrication).")
            provider_summaries.append({
                "provider": p_name,
                "status": "NOT CONFIGURED",
                "queries_run": 0,
                "accuracy": "N/A",
                "p_at_5": "N/A",
                "mrr": "N/A",
                "ndcg_10": "N/A",
                "p50_latency_ms": "N/A",
                "p95_latency_ms": "N/A",
                "duplicate_rate": "N/A",
                "cost_per_1k": "N/A"
            })
            continue

        query_results = []
        for i, item in enumerate(dataset, 1):
            sys.stdout.write(f"\rExecuting query {i}/{len(dataset)}...")
            sys.stdout.flush()
            res = await run_query_eval(adapter, item, search_depth=search_depth)
            query_results.append(res)
            # Brief pause to respect local rates
            await asyncio.sleep(0.05)
        print()

        # Compute aggregate metrics
        success_results = [r for r in query_results if r["status"] == "success"]
        success_count = len(success_results)
        total_queries = len(query_results)

        latencies = sorted([r["latency_ms"] for r in success_results]) if success_results else [0.0]
        p50 = latencies[int(len(latencies) * 0.50)] if latencies else 0.0
        p95 = latencies[min(int(len(latencies) * 0.95), len(latencies) - 1)] if latencies else 0.0

        accuracies = [1 if r["is_correct"] else 0 for r in success_results]
        accuracy_rate, ci_low, ci_high = wilson_score_interval(sum(accuracies), total_queries)

        mean_p5 = sum(r["p_at_5"] for r in success_results) / max(success_count, 1)
        mean_mrr = sum(r["mrr"] for r in success_results) / max(success_count, 1)
        mean_ndcg = sum(r["ndcg_10"] for r in success_results) / max(success_count, 1)
        mean_dup = sum(r["duplicate_rate"] for r in success_results) / max(success_count, 1)

        econ = calculate_economics(p_name, total_queries, success_count)

        summary = {
            "provider": p_name,
            "status": "COMPLETED",
            "queries_run": total_queries,
            "success_rate": round(success_count / total_queries, 4),
            "accuracy": f"{round(accuracy_rate * 100, 1)}% [{round(ci_low*100,1)}% - {round(ci_high*100,1)}%]",
            "accuracy_val": round(accuracy_rate, 4),
            "p_at_5": round(mean_p5, 4),
            "mrr": round(mean_mrr, 4),
            "ndcg_10": round(mean_ndcg, 4),
            "p50_latency_ms": round(p50, 1),
            "p95_latency_ms": round(p95, 1),
            "duplicate_rate": f"{round(mean_dup * 100, 2)}%",
            "cost_per_1k": f"${econ['cost_1k_requests_usd']:.2f}"
        }
        provider_summaries.append(summary)

        # Save per-query raw logs
        raw_file = os.path.join(output_dir, f"raw_{p_name}_{dataset_name}.json")
        with open(raw_file, "w", encoding="utf-8") as f:
            json.dump(query_results, f, indent=2)

    # Save summary CSV
    csv_file = os.path.join(output_dir, f"leaderboard_{dataset_name}.csv")
    keys = list(provider_summaries[0].keys()) if provider_summaries else []
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(provider_summaries)

    # Save summary JSON
    json_summary_file = os.path.join(output_dir, f"summary_{dataset_name}.json")
    with open(json_summary_file, "w", encoding="utf-8") as f:
        json.dump(provider_summaries, f, indent=2)

    print(f"\nBenchmark completed. Results exported to:\n- {csv_file}\n- {json_summary_file}\n")
    return provider_summaries

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run competitive search benchmark")
    parser.add_argument("--dataset", type=str, default="simpleqa", choices=["simpleqa", "freshqa", "frames", "eval_200", "all"])
    parser.add_argument("--providers", nargs="+", default=["searchmind", "tavily", "tinyfish", "exa", "firecrawl", "brave", "serpapi", "parallel", "perplexity"])
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--depth", type=str, default="basic", choices=["basic", "advanced"])
    args = parser.parse_args()

    asyncio.run(execute_search_benchmark(
        dataset_name=args.dataset,
        providers=args.providers,
        limit=args.limit,
        search_depth=args.depth
    ))
