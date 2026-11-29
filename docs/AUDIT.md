# SearchMind API — Competitive Audit & Truth Reset

**Date:** 2026-11-29  
**Status:** Canonical Audit Baseline  
**Governing Standard:** Antigravity Master Specification (§2)

This document establishes the canonical defect log and audit of claims found in prior reports, benchmarks, and landing page matrices. Every item represents an identified discrepancy, unsubstantiated claim, or methodology defect slated for rigorous resolution in Phase P0 and P1.

---

## Audit of Supplied Reports (Defect Ledger)

**Severity Codes:**
- `B` = Blocker (Fundamental credibility / metric conflict / uncalibrated claim)
- `H` = High (Security, structural gap, unproven performance under load)
- `M` = Medium (Missing verification, unvalidated weighting, documentation debt)

| ID | Sev | Claim in Reports / Matrices | Problem | Resolution / Fix Plan |
|:---|:---:|:---|:---|:---|
| **A1** | **B** | Report 2 §8 gate: SimpleQA 100% PASS, FreshQA 80% PASS | Contradicts same report's Tables 1–2 (30%, 70%). | Deleted fabricated summary gate; regenerate every table directly from committed raw `.jsonl` files. |
| **A2** | **B** | Report 2 summary #2: FreshQA "matching Firecrawl 100%, Tavily 100%, TinyFish 90%" at 70%. | False; mathematically contradicts benchmark figures. | Report "trails" until measured otherwise with statistical significance. |
| **A3** | **B** | Tavily $5/1k, TinyFish $4/1k search + $3/1k scrape, Exa $5/1k; "80% cheaper than TinyFish". | Stale/wrong: Tavily ≈ $8/1k PAYG; TinyFish Search/Fetch free since May 2026; Exa ≈ $7/1k; Parallel $1/1k exists. | Created `benchmark/pricing.yaml` with `as_of` + source URL per row; CI freshness gate fails if stale (> 45 days). |
| **A4** | **B** | Matrix claims: Tavily has no site mapping; Firecrawl has no native search; TinyFish is "single engine", no stateful browser, no structured extraction; Exa has no schema. | Inaccurate: Tavily has Map/Crawl; Firecrawl has `/search` (AA 73); TinyFish has TinyBrowser (Playwright/CDP), TinyProfiles, JSON fetch, TinySet; Exa Agent returns schema-validated output. | Regenerate competitive matrix from verified market facts; mark unknowns with `?`. |
| **A5** | **H** | "Tavily wins: standalone reranker endpoint"; "TinyFish wins: Go/Rust microsecond latency". | Unsourced developer assertion. | Removed from official positioning unless backed by empirical profiling. |
| **A6** | **B** | $n = 10$ queries per dataset. | Wilson confidence intervals overlap on FreshQA (70% [39.7–89.2] vs 100% [72.2–100]) and FRAMES (20% [5.7–51.0] vs 70% [39.7–89.2]); only SimpleQA 30% vs 100% separates. | Expand to $n \ge 300$ per dataset with locked test split and paired McNemar significance tests (§7). |
| **A7** | **B** | Upstream search engine attribution omitted in benchmarks. | Brave/SerpAPI listed as NOT CONFIGURED; latency test notes "without commercial API credentials", indicating results measured DuckDuckGo scraping, not commercial 3-tier fallback. | Added `provider_used[]` to every response object and benchmark row; re-run with live Brave API key. |
| **A8** | **H** | "Sub-250 ms p95 cache latency: Yes (Redis)"; "<250 ms in production". | Never measured under controlled concurrency; actual cold c=1 p50 was 4.3s / p95 was 5.9s. | Require explicit warm-cache load measurement at $c=25$ before publishing latency claims. |
| **A9** | **H** | Load test degradation: c=1 p50 4.3s → c=5 10.2s → c=25 23.9s; QPS 0.22 → 0.76. | Superlinear degradation was attributed to upstream IP queueing without flamegraphs. TinyFish ≈ 0.49s, Exa instant ≈ 0.4s, Parallel turbo ≈ 0.33s. | Profile execution with py-spy and async debug (P3 hypotheses H1–H7). |
| **A10** | **H** | "53–62% token reduction". | Measured on only two toy pages (1,241 and 836 chars). Comparing example.com (171 chars) is statistically meaningless; fewer characters does not equate to higher information density. | Test on $\ge 200$ real URLs measuring answer-bearing content retention rate alongside raw token reduction. |
| **A11** | **H** | "100% schema validity, 0 hallucinated fields". | Sample size $n$ unstated; `response_format=json_object` is JSON mode, not grammar-constrained decoding. | Enforce strict `json_schema` where supported; evaluate on $\ge 100$ pages with human/ground-truth gold labels. |
| **A12** | **H** | `/v1/action/instruct` labeled "Native". | Tests used `DISABLE_PLAYWRIGHT` and ephemeral action mocks; feature unproven against live Chromium. | Implement real E2E tests executing in headless Chromium against fixture sites (P1). |
| **A13** | **M** | "Native SDK" for LangChain/LangGraph. | Packages not verified as published on PyPI or npm. | Provide local verifiable packages; mark external registry releases as "planned" until published. |
| **A14** | **M** | "36 tests pass in 1.10 s". | Unit and mocked tests only; Hypothesis property-based testing disabled via `-p no:hypothesispytest`. | Setup Linux CI, remove `-p no:hypothesispytest`, add true integration and E2E coverage. |
| **A15** | **H** | Redis circuit breaker "fails open to in-memory buckets". | Per-process in-memory buckets mean $N$ workers yield $N \times \text{limit}$; quota gating must fail conservatively. | Enforce per-process scaled limit: $\lceil \text{limit} / \text{WORKERS} \rceil$ + global cap (P1-T1.4). |
| **A16** | **H** | SSRF protection verified on 4 vectors (IP ranges, metadata, localhost regex). | Hostname regex checks miss DNS rebinding, redirects, IPv6 variants, decimal/octal/hex IP formats, 100.64.0.0/10, IPv6 metadata, and Playwright sub-resource requests. | Centralize `safe_fetch` validating all resolved IPs; route-intercept Playwright sub-requests (P1-T1.1/T1.2). |
| **A17** | **H** | Natural language actions and synthesis read untrusted web page text. | No explicit prompt-injection defense stated for browser automation instructions. | Structure planner inputs: page text marked as `UNTRUSTED_CONTENT`, strict action enum, python validator on grounded element references (P1-T1.3). |
| **A18** | **M** | Cache isolation design. | No tenant isolation declared; authenticated pages or requests with cookie vaults risk shared cache poisoning. | Include `tenant_id` in cache keys; force bypass on any request containing session credentials or cookies (P1-T1.5). |
| **A19** | **M** | Ranking: hand-tuned linear formula with static domain prior of 0.25. | Unvalidated scoring; snippet-only evidence is a major root cause of SimpleQA misses. | Implement passage extraction + BM25 + cross-encoder reranking pipeline with component ablation (P2). |
| **A20** | **M** | "ONNX cross-encoder scores top-20 in <15 ms". | Unmeasured on host infrastructure. | Measure and gate cross-encoder inference on host CPU (p95 $\le 120$ ms for 40 passages) (P2-T2.8). |
| **A21** | **H** | Legal and ToS exposure. | DuckDuckGo HTML scraping, SerpAPI resale, and Brave caching/redistribution terms not formally audited. | Demote DDG HTML scraping to opt-in self-host only; audit upstream commercial license terms (§9-H1/H3). |

---

## Archival Index

The following historical documents have been moved to [`docs/archive/2026-11-v1/`](archive/2026-11-v1/) and are superseded by this audit:
1. `benchmark/reports/SEARCHMIND_COMPETITIVE_BENCHMARK.md` → `docs/archive/2026-11-v1/SEARCHMIND_COMPETITIVE_BENCHMARK.md`
2. `benchmark/reports/COMPETITIVE_POSITIONING.md` → `docs/archive/2026-11-v1/COMPETITIVE_POSITIONING.md`
3. `benchmark/reports/TECHNICAL_ANALYSIS.md` → `docs/archive/2026-11-v1/TECHNICAL_ANALYSIS.md`
4. `benchmark/docs/INITIAL_AUDIT.md` → `docs/archive/2026-11-v1/INITIAL_AUDIT.md`
5. `docs/PRODUCT_FUNCTIONALITIES_AND_COMPETITOR_ANALYSIS.md` → `docs/archive/2026-11-v1/PRODUCT_FUNCTIONALITIES_AND_COMPETITOR_ANALYSIS.md`
