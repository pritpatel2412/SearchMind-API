# SearchMind API — Benchmark Suite & Reproduction Guide

A reproducible, industry-grade benchmarking suite for evaluating **SearchMind API** against leading search and web intelligence engines (**Tavily**, **TinyFish**, **Exa**, **Firecrawl**, **Brave Search**, **SerpAPI**, **Parallel**, **Perplexity**).

---

## 1. Directory Structure

```
benchmark/
├── README.md                 # This reproduction guide
├── .env.example              # Template for API keys
├── requirements.txt          # Benchmark test dependencies
├── config/
│   ├── benchmark.yaml        # Concurrency, timeout, and quality gate thresholds
│   ├── providers.yaml        # Competitor pricing, endpoints, and credentials
│   └── datasets.yaml         # Dataset specifications
├── adapters/                 # Modular provider adapters
│   ├── base.py               # Abstract base adapter interface & BenchmarkResult schema
│   ├── searchmind.py         # SearchMind adapter (HTTP & in-process)
│   ├── tavily.py             # Tavily API adapter
│   ├── tinyfish.py           # TinyFish API adapter
│   ├── exa.py                # Exa neural search adapter
│   ├── firecrawl.py          # Firecrawl scraping & search adapter
│   ├── brave.py              # Brave Search API adapter
│   ├── serpapi.py            # SerpAPI Google engine adapter
│   ├── parallel.py           # Parallel API adapter
│   └── perplexity.py         # Perplexity Sonar API adapter
├── datasets/
│   ├── loaders/              # Standard loaders (SimpleQA, FreshQA, FRAMES)
│   └── custom/               # SearchMind 200 custom evaluation suite
├── evaluators/               # Metrics engines (relevance, accuracy, schema, economics)
├── graders/                  # Graders (deterministic exact match, MRR, NDCG, Wilson CI)
├── runners/                  # Runnable CLI benchmarks
│   ├── search_benchmark.py   # Multi-dataset search evaluator
│   ├── extraction_benchmark.py # Markdown extraction & schema validator
│   └── load_test.py          # Multi-concurrency load & latency profiler
├── dashboard/
│   └── index.html            # Standalone visual dashboard
├── reports/                  # Comprehensive engineering reports
│   ├── SEARCHMIND_COMPETITIVE_BENCHMARK.md
│   ├── TECHNICAL_ANALYSIS.md
│   └── COMPETITIVE_POSITIONING.md
└── results/                  # Raw JSON logs and CSV summary leaderboards
```

---

## 2. Quickstart & Installation

### Step 1: Install Dependencies
```bash
python -m pip install -r benchmark/requirements.txt
```

### Step 2: Configure Environment (Optional Competitor Keys)
Copy `.env.example` to `.env` or set environment variables:
```bash
# SearchMind credentials
export SEARCHMIND_API_KEY="sm_live_..."
export SEARCHMIND_API_URL="http://localhost:8000"

# Competitor credentials (optional; unconfigured providers are marked NOT CONFIGURED)
export TAVILY_API_KEY=""
export TINYFISH_API_KEY=""
export EXA_API_KEY=""
export FIRECRAWL_API_KEY=""
export BRAVE_API_KEY=""
export SERPAPI_API_KEY=""
```

---

## 3. Running Benchmarks

### A. Run Search Quality Benchmark
Run SimpleQA Verified evaluation (5 questions):
```bash
python -m benchmark.runners.search_benchmark --dataset simpleqa --limit 5
```

Run FreshQA (Temporal & 2024 recent events):
```bash
python -m benchmark.runners.search_benchmark --dataset freshqa --limit 5
```

Run FRAMES (Multi-hop reasoning):
```bash
python -m benchmark.runners.search_benchmark --dataset frames --limit 5
```

Run SearchMind 200 Custom Suite:
```bash
python -m benchmark.runners.search_benchmark --dataset eval_200 --limit 20
```

### B. Run Extraction & Schema Adherence Benchmark
```bash
python -m benchmark.runners.extraction_benchmark
```
*Measures token reduction percentage, boilerplate removal, and JSON Schema Draft-7 validation.*

### C. Run Multi-Concurrency Load & Latency Profiling
```bash
python -m benchmark.runners.load_test
```
*Measures throughput (QPS), p50, p90, p95, p99 latency across concurrency levels 1, 5, 10, and 25.*

### D. Run Security Tests
```bash
python -m pytest benchmark/tests/test_security_benchmark.py
```
*Verifies SSRF blocking, private IP prevention, cloud metadata isolation, and API key protection.*

---

## 4. Viewing Benchmark Results & Dashboard

All benchmark executions output:
1. Per-query raw logs: `benchmark/results/raw_<provider>_<dataset>.json`
2. Summary CSV leaderboards: `benchmark/results/leaderboard_<dataset>.csv`
3. Summary JSON profiles: `benchmark/results/summary_<dataset>.json`

To view the visual interactive leaderboard and charts:
Open `benchmark/dashboard/index.html` in any web browser.

---

## 5. Non-Negotiable Rules Followed
* **Zero Fabrication**: Unconfigured providers are recorded as `NOT CONFIGURED` with zero synthetic scores.
* **Reproducibility**: All dataset queries, gold answers, and deterministic grading algorithms are version-controlled in the repository.
* **Failure Accounting**: Failed requests count against success rates and accuracy metrics, ensuring scientific integrity.
