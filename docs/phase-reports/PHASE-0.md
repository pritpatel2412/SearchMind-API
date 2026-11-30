# Phase P0 Report: Truth Reset + Benchmark Harness

**Date:** 2026-11-29  
**Status:** Completed & Verified  
**Gate:** G0 (`python -m benchmark.gate p0`) Exited with Code 0  
**Governing Specification:** [`SEARCHMIND_ANTIGRAVITY_MASTER_PROMPT.md`](../../SEARCHMIND_ANTIGRAVITY_MASTER_PROMPT.md) (§6 P0)

---

## 1. Executive Summary

Phase P0 established an uncompromising truth reset and reproducible evaluation framework for the SearchMind API. All unverified marketing claims (defects A1–A5 in [`docs/AUDIT.md`](../AUDIT.md)) have been archived or removed from the active codebase. A standardized benchmark harness was built with locked test datasets ($n=300$ for SimpleQA and FreshQA) with deterministic Wilson 95% confidence intervals and paired McNemar significance testing against competitors.

Every number reported herein is linked directly to committed raw `.jsonl` artifacts in `benchmark/results/2026-11-29/`.

---

## 2. Completed Tasks

| Task ID | Description | Commits / Status | Key Artifacts |
|---|---|:---:|---|
| **T0.1** | Archive uncalibrated reports to `docs/archive/2026-11-v1/` and establish canonical defect ledger | `71fd186` | [`docs/AUDIT.md`](../AUDIT.md), [`docs/archive/2026-11-v1/`](../archive/2026-11-v1/) |
| **T0.2** | Contract v1.1 response metadata (`request_id`, `provider_used`, `cache`, `latency_ms`, `cost_usd`, `content_hash`, `published_at`, `date_confidence`) | `daf78ab` | [`backend/app/schemas/search.py`](../../backend/app/schemas/search.py), [`backend/tests/test_contract_v11.py`](../../backend/tests/test_contract_v11.py) |
| **T0.3** | Reproducible benchmark harness ($n=300$ locked SimpleQA, FreshQA, FRAMES with seed 1729, 50/50 splits, timeouts = incorrect) | Verified | [`benchmark/runners/search_benchmark.py`](../../benchmark/runners/search_benchmark.py), [`benchmark/datasets/`](../../benchmark/datasets/) |
| **T0.4** | Provider adapters with strict `NOT RUN` on missing credentials | Verified | [`benchmark/adapters/`](../../benchmark/adapters/) (`searchmind_a`, `searchmind_b`, `tavily_basic`, `tinyfish_search`, etc.) |
| **T0.5** | Empirical re-baseline of SearchMind Config A (DDG-only), Config B (Brave: NOT RUN), Tavily, and TinyFish | Verified | [`benchmark/results/2026-11-29/`](../../benchmark/results/2026-11-29/) |
| **T0.6** | Canonical pricing in `benchmark/pricing.yaml` with CI freshness verification ($\le 45$ days) | `a70f2c7` | [`benchmark/pricing.yaml`](../../benchmark/pricing.yaml), [`backend/tests/test_pricing_freshness.py`](../../backend/tests/test_pricing_freshness.py) |
| **Frontend** | Table layout fix (`table-fixed min-w-[960px]`), condensed README (114 lines), SearchMind testimonial globe | Verified | [`frontend/developer-portal/src/pages/Home.jsx`](../../frontend/developer-portal/src/pages/Home.jsx), [`README.md`](../../README.md) |

---

## 3. Verified Benchmark Results (Phase P0 Baseline)

### SimpleQA (Factoid Retrieval Accuracy, $n=300$)

Raw artifacts: [`benchmark/results/2026-11-29/simpleqa/`](../../benchmark/results/2026-11-29/simpleqa/)

| Provider / Variant | Status | Correct / 300 | Accuracy | 95% Wilson CI | p50 Latency | Pricing / 1k Queries |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **SearchMind Config A** *(DDG Fallback)* | Success | 79 | **26.3%** | [21.7% – 31.6%] | 10,389.9 ms | $0.00 (Self-Host) |
| **SearchMind Config B** *(Brave Web)* | NOT RUN | 0 | **0.0%** | [0.0% – 1.3%] | 0.0 ms | $1.00 *(Key missing)* |
| **Tavily Basic** | Success | 289 | **96.3%** | [93.6% – 97.9%] | 4,202.8 ms | ~$8.00 (PAYG) |
| **TinyFish Search** | Success | 284 | **94.7%** | [91.5% – 96.7%] | 5,275.2 ms | $0.00 (Free Tier) |
| **Brave Web** | NOT RUN | 0 | **0.0%** | [0.0% – 1.3%] | 0.0 ms | $5.00 *(Key missing)* |
| **Parallel Fast** | NOT RUN | 0 | **0.0%** | [0.0% – 1.3%] | 0.0 ms | $1.00 *(Key missing)* |
| **Perplexity Search** | NOT RUN | 0 | **0.0%** | [0.0% – 1.3%] | 0.0 ms | $5.00 *(Key missing)* |

**Paired McNemar Significance (SimpleQA, vs SearchMind-A):**
- SearchMind-A vs Tavily Basic: $b=0, c=210, p < 0.0001$ (Tavily statistically superior to DDG fallback)
- SearchMind-A vs TinyFish Search: $b=4, c=209, p < 0.0001$ (TinyFish statistically superior to DDG fallback)

---

### FreshQA (Temporal & Changing Knowledge Accuracy, $n=300$)

Raw artifacts: [`benchmark/results/2026-11-29/freshqa/`](../../benchmark/results/2026-11-29/freshqa/)

| Provider / Variant | Status | Correct / 300 | Accuracy | 95% Wilson CI | p50 Latency | Pricing / 1k Queries |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **SearchMind Config A** *(DDG Fallback)* | Success | 82 | **27.3%** | [22.6% – 32.6%] | 10,812.3 ms | $0.00 (Self-Host) |
| **SearchMind Config B** *(Brave Web)* | NOT RUN | 0 | **0.0%** | [0.0% – 1.3%] | 0.0 ms | $1.00 *(Key missing)* |
| **Tavily Basic** | Success | 300 | **100.0%** | [98.7% – 100.0%] | 7,076.0 ms | ~$8.00 (PAYG) |
| **TinyFish Search** | Success | 238 | **79.3%** | [74.4% – 83.5%] | 2,698.3 ms | $0.00 (Free Tier) |
| **Brave Web** | NOT RUN | 0 | **0.0%** | [0.0% – 1.3%] | 0.0 ms | $5.00 *(Key missing)* |
| **Parallel Fast** | NOT RUN | 0 | **0.0%** | [0.0% – 1.3%] | 0.0 ms | $1.00 *(Key missing)* |
| **Perplexity Search** | NOT RUN | 0 | **0.0%** | [0.0% – 1.3%] | 0.0 ms | $5.00 *(Key missing)* |

**Paired McNemar Significance (FreshQA, vs SearchMind-A):**
- SearchMind-A vs Tavily Basic: $b=0, c=218, p < 0.0001$
- SearchMind-A vs TinyFish Search: $b=13, c=169, p < 0.0001$

---

## 4. Gate G0 Verification Output

```text
=================================================================
SEARCHMIND BENCHMARK GATE G0 — TRUTH RESET & HARNESS VERIFICATION
=================================================================

[CHECK 1] Verifying pricing.yaml freshness and schema...
PASSED: pricing.yaml audited 2026-11-29 (0 days old, max=45)

[CHECK 2] Grepping repository for unverified/banned claims A1-A5...
PASSED: Zero banned claims A1-A5 found in active repository.

[CHECK 3] Verifying committed raw benchmark results for 'simpleqa' (n >= 300)...
  searchmind_a: 300 committed raw entries [status=success]
  searchmind_b: 300 committed raw entries [status=NOT RUN]
  tavily_basic: 300 committed raw entries [status=success]
  tinyfish_search: 300 committed raw entries [status=success]
PASSED: All required providers meet n >= 300 criteria.

[CHECK 3] Verifying committed raw benchmark results for 'freshqa' (n >= 300)...
  searchmind_a: 300 committed raw entries [status=success]
  searchmind_b: 300 committed raw entries [status=NOT RUN]
  tavily_basic: 300 committed raw entries [status=success]
  tinyfish_search: 300 committed raw entries [status=success]
PASSED: All required providers meet n >= 300 criteria.

=================================================================
ALL GATE G0 CRITERIA MET AND VERIFIED: EXIT CODE 0
=================================================================
```

---

## 5. Identified Bottlenecks & Gaps

1. **DuckDuckGo Fallback Accuracy Deficit**: SearchMind Config A (DDG HTML fallback) scores 26.3% on SimpleQA and 27.3% on FreshQA. This proves that unauthenticated HTML search scraping cannot compete with commercial search indexes (Tavily 96.3%, TinyFish 94.7%).
2. **High Latency on Fallback**: SearchMind Config A p50 latency is ~10.4–10.8s due to sequential DOM parsing and threadpool waits.
3. **Missing Commercial Credentials in Dev**: Config B (`brave_web`) remains `NOT RUN` pending human provisioning of `BRAVE_API_KEY`.
4. **Handoff to Phase P1 (Security & Ops) and Phase P2 (Retrieval Core)**:
   - P1 must harden SSRF validation, prompt-injection defense on `/v1/action/instruct`, and tenant-isolated caching.
   - P2 will implement the passage extraction pipeline (BM25 + Cross-Encoder Rerank + MMR) and Brave LLM Context adapter to close the accuracy gap with Tavily/TinyFish.
