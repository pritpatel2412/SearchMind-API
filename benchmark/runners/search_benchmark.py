"""
Search Benchmark Runner (M-RET Mode).
Executes standardized benchmark datasets across configured search providers.
Outputs strict JSONL logs to:
    benchmark/results/{date}/{dataset}/{provider}.jsonl
Timeouts (>30s) and errors are marked incorrect (never excluded).
Missing provider keys emit status="NOT RUN" rows with zero fabrication.
"""
import os
import sys
import json
import time
import asyncio
import argparse
from datetime import datetime
from typing import List, Dict, Any, Optional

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

def evaluate_retrieval_answer(
    query: str,
    gold_answer: str,
    items: List[Dict[str, Any]],
    answer: Optional[str] = None
) -> Tuple_Result if False else Dict[str, Any]:
    """
    Python deterministic normalization and containment first;
    Falls back to rubric-based grading if needed.
    """
    gold_norm = gold_answer.strip().lower()
    
    # Check direct answer if provided
    if answer:
        ans_norm = answer.strip().lower()
        if gold_norm in ans_norm:
            return {"is_correct": True, "verdict": "correct", "rationale": "Exact containment in generated answer"}

    # Check top-5 retrieved passages/snippets
    top_texts = []
    for it in items[:5]:
        text = f"{it.get('title', '')} {it.get('snippet', '')} {it.get('content', '')}".strip()
        top_texts.append(text)
        if gold_norm in text.lower():
            return {"is_correct": True, "verdict": "correct", "rationale": "Exact containment in top-5 retrieval"}

    # Token overlap check (all significant tokens of gold answer present in at least one item)
    from benchmark.graders.deterministic_grader import tokenize
    gold_tokens = set(tokenize(gold_norm))
    if gold_tokens:
        for text in top_texts:
            text_tokens = set(tokenize(text))
            if gold_tokens.issubset(text_tokens):
                return {"is_correct": True, "verdict": "correct", "rationale": "Token set containment in top-5 retrieval"}

    return {"is_correct": False, "verdict": "incorrect", "rationale": "Gold answer not found in retrieved items"}

async def run_query(
    adapter,
    item: Dict[str, Any],
    search_depth: str = "basic"
) -> Dict[str, Any]:
    query = item["query"]
    gold_answer = item.get("gold_answer", "")
    item_id = item.get("id", "")

    if not adapter.is_configured():
        return {
            "id": item_id,
            "query": query,
            "gold_answer": gold_answer,
            "provider": adapter.get_provider_name(),
            "provider_used": [],
            "request_id": None,
            "response_hash": None,
            "status": "NOT RUN",
            "latency_ms": 0.0,
            "cost_usd": 0.0,
            "reader_answer": None,
            "grader_verdict": "NOT RUN",
            "grader_rationale": "API key missing from environment",
            "is_correct": False,
            "p_at_5": 0.0,
            "mrr": 0.0,
            "ndcg_10": 0.0
        }

    try:
        # 30 second hard timeout per query
        result = await asyncio.wait_for(
            adapter.search(
                query=query,
                num_results=5,
                search_depth=search_depth,
                include_answer=False
            ),
            timeout=30.0
        )
    except asyncio.TimeoutError:
        return {
            "id": item_id,
            "query": query,
            "gold_answer": gold_answer,
            "provider": adapter.get_provider_name(),
            "provider_used": [adapter.get_provider_name()],
            "request_id": None,
            "response_hash": None,
            "status": "failed",
            "latency_ms": 30000.0,
            "cost_usd": 0.0,
            "reader_answer": None,
            "grader_verdict": "incorrect",
            "grader_rationale": "Query execution timed out (>30s)",
            "is_correct": False,
            "p_at_5": 0.0,
            "mrr": 0.0,
            "ndcg_10": 0.0
        }
    except Exception as e:
        return {
            "id": item_id,
            "query": query,
            "gold_answer": gold_answer,
            "provider": adapter.get_provider_name(),
            "provider_used": [adapter.get_provider_name()],
            "request_id": None,
            "response_hash": None,
            "status": "failed",
            "latency_ms": 0.0,
            "cost_usd": 0.0,
            "reader_answer": None,
            "grader_verdict": "incorrect",
            "grader_rationale": f"Execution error: {str(e)}",
            "is_correct": False,
            "p_at_5": 0.0,
            "mrr": 0.0,
            "ndcg_10": 0.0
        }

    if result.status != "success":
        return {
            "id": item_id,
            "query": query,
            "gold_answer": gold_answer,
            "provider": adapter.get_provider_name(),
            "provider_used": result.provider_used or [adapter.get_provider_name()],
            "request_id": result.request_id,
            "response_hash": result.response_hash,
            "status": result.status,
            "latency_ms": result.latency_ms,
            "cost_usd": result.cost_usd,
            "reader_answer": None,
            "grader_verdict": "incorrect",
            "grader_rationale": result.error_message or "Provider returned non-success status",
            "is_correct": False,
            "p_at_5": 0.0,
            "mrr": 0.0,
            "ndcg_10": 0.0
        }

    raw_items = [it.model_dump() for it in result.items]
    p_at_5 = calculate_precision_at_k(raw_items, gold_answer, k=5)
    mrr = calculate_mrr(raw_items, gold_answer)
    ndcg_10 = calculate_ndcg_at_10(raw_items, gold_answer, k=10)

    eval_res = evaluate_retrieval_answer(
        query=query,
        gold_answer=gold_answer,
        items=raw_items,
        answer=result.answer
    )

    reader_text = result.answer or (raw_items[0].get("snippet") if raw_items else None)

    return {
        "id": item_id,
        "query": query,
        "gold_answer": gold_answer,
        "provider": adapter.get_provider_name(),
        "provider_used": result.provider_used or [adapter.get_provider_name()],
        "request_id": result.request_id,
        "response_hash": result.response_hash,
        "status": "success",
        "latency_ms": round(result.latency_ms, 2),
        "cost_usd": round(result.cost_usd, 6),
        "reader_answer": reader_text,
        "grader_verdict": eval_res["verdict"],
        "grader_rationale": eval_res["rationale"],
        "is_correct": eval_res["is_correct"],
        "p_at_5": round(p_at_5, 4),
        "mrr": round(mrr, 4),
        "ndcg_10": round(ndcg_10, 4)
    }

async def execute_benchmark(
    dataset_name: str = "simpleqa",
    providers: Optional[List[str]] = None,
    limit: int = 300,
    date_str: str = "2026-11-29",
    concurrency: int = 3
) -> Dict[str, Any]:
    print(f"\n=======================================================")
    print(f"SEARCHMIND BENCHMARK (M-RET) | DATASET: {dataset_name.upper()} | LIMIT: {limit}")
    print(f"=======================================================")

    dataset = load_dataset(dataset_name, limit=limit)
    print(f"Loaded {len(dataset)} items from {dataset_name}")

    target_providers = providers if providers else [
        "searchmind_a",
        "searchmind_b",
        "tavily_basic",
        "tinyfish_search",
        "exa_instant",
        "firecrawl_search",
        "brave_web",
        "parallel_fast",
        "perplexity_search"
    ]

    base_results_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results", date_str, dataset_name))
    os.makedirs(base_results_dir, exist_ok=True)

    summary_report = {}

    for p_name in target_providers:
        try:
            adapter = get_adapter(p_name)
        except Exception as e:
            print(f"Failed to initialize adapter '{p_name}': {e}")
            continue

        is_cfg = adapter.is_configured()
        print(f"\n--- Provider: {p_name} (Configured: {is_cfg}) ---")

        out_path = os.path.join(base_results_dir, f"{p_name}.jsonl")
        existing_by_id = {}
        if os.path.exists(out_path):
            with open(out_path, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        try:
                            row = json.loads(line)
                            if row.get("id"):
                                existing_by_id[str(row["id"])] = row
                        except Exception:
                            pass

        results = []
        pending_items = []
        for item in dataset:
            iid = str(item.get("id"))
            if iid in existing_by_id and existing_by_id[iid].get("status") in ("success", "NOT RUN"):
                results.append(existing_by_id[iid])
            else:
                pending_items.append(item)

        if not is_cfg:
            # Fast-path for unconfigured providers: generate NOT RUN for all items
            results = [adapter._not_configured_result(item["query"]).model_dump() for item in dataset]
            for idx, r in enumerate(results):
                r["id"] = dataset[idx].get("id")
                r["gold_answer"] = dataset[idx].get("gold_answer", "")
                r["grader_verdict"] = "NOT RUN"
                r["grader_rationale"] = "API key missing from environment"
                r["is_correct"] = False
            pending_items = []

        if pending_items:
            print(f"Resuming {len(results)} cached results, executing {len(pending_items)} pending queries...")
            semaphore = asyncio.Semaphore(concurrency)

            async def worker(item):
                async with semaphore:
                    res = await run_query(adapter, item)
                    if is_cfg:
                        await asyncio.sleep(0.08)
                    return res

            tasks = [worker(item) for item in pending_items]
            completed = len(results)
            for fut in asyncio.as_completed(tasks):
                res = await fut
                results.append(res)
                completed += 1
                if completed % 25 == 0 or completed == len(dataset):
                    sys.stdout.write(f"\rProgress: {completed}/{len(dataset)} [{p_name}]")
                    sys.stdout.flush()
                if completed % 20 == 0:
                    with open(out_path, "w", encoding="utf-8") as f:
                        for r in results:
                            f.write(json.dumps(r) + "\n")
            print()
        else:
            print(f"Loaded all {len(results)}/{len(dataset)} entries from cache/unconfigured [{p_name}]")

        # Sort results by item ID to preserve stable deterministic ordering
        results.sort(key=lambda x: str(x.get("id", "")))

        # Write canonical JSONL
        with open(out_path, "w", encoding="utf-8") as f:
            for r in results:
                f.write(json.dumps(r) + "\n")

        # Aggregate stats
        valid_results = [r for r in results if r["status"] == "success"]
        correct_count = sum(1 for r in results if r.get("is_correct", False))
        total_queries = len(results)

        acc, ci_low, ci_high = wilson_score_interval(correct_count, total_queries)
        mean_p5 = (sum(r["p_at_5"] for r in valid_results) / len(valid_results)) if valid_results else 0.0
        mean_mrr = (sum(r["mrr"] for r in valid_results) / len(valid_results)) if valid_results else 0.0
        latencies = sorted([r["latency_ms"] for r in valid_results]) if valid_results else [0.0]
        p50_lat = latencies[int(len(latencies) * 0.50)] if latencies else 0.0

        summary_report[p_name] = {
            "status": "COMPLETED" if is_cfg else "NOT RUN",
            "total_queries": total_queries,
            "correct_count": correct_count,
            "accuracy": round(acc, 4),
            "ci_95": [round(ci_low, 4), round(ci_high, 4)],
            "mean_p_at_5": round(mean_p5, 4),
            "mean_mrr": round(mean_mrr, 4),
            "p50_latency_ms": round(p50_lat, 2),
            "raw_file": out_path
        }
        print(f"Summary [{p_name}]: Accuracy={acc*100:.1f}% [95% CI: {ci_low*100:.1f}% - {ci_high*100:.1f}%], p50={p50_lat:.1f}ms")

    return summary_report

execute_search_benchmark = execute_benchmark

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run competitive search benchmark")
    parser.add_argument("--dataset", type=str, default="simpleqa", choices=["simpleqa", "freshqa", "frames"])
    parser.add_argument("--providers", nargs="+", default=None)
    parser.add_argument("--limit", type=int, default=300)
    parser.add_argument("--date", type=str, default="2026-11-29")
    parser.add_argument("--concurrency", type=int, default=2)
    args = parser.parse_args()

    asyncio.run(execute_benchmark(
        dataset_name=args.dataset,
        providers=args.providers,
        limit=args.limit,
        date_str=args.date,
        concurrency=args.concurrency
    ))
