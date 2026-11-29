> [!WARNING]
> **SUPERSEDED — see [docs/AUDIT.md](../../AUDIT.md)**
> This document contains historical/uncalibrated reports from the v1 benchmarking run and is retained for audit trails only.

---

# SearchMind API — Competitive Positioning & Market Evaluation

**Competitors Evaluated:** Tavily, TinyFish, Exa, Firecrawl, Brave Search, SerpAPI  
**Positioning Category:** Autonomous Web Intelligence & Agent Execution Platform  

---

## 1. Competitive Overview Matrix

| Capability | SearchMind API | Tavily | TinyFish | Exa | Firecrawl |
|---|:---:|:---:|:---:|:---:|:---:|
| **Base Price / 1,000 Searches** | **$1.00** | $5.00 | $4.00 | $5.00 | N/A |
| **Base Price / 1,000 Scrapes** | **$0.50** | $4.00 | $3.00 | $3.00 | $6.00 |
| **Multi-Engine Failover** | **3-Tier** | Single Index | Single Engine | Neural Only | N/A |
| **Sub-250ms p95 Cache Latency** | **Yes (Redis)** | Yes | Yes | Yes | No |
| **Structured Schema Extraction** | **Native** | No | No | No | Yes |
| **Topological Site Mapping** | **Native** | No | No | No | Yes |
| **Stateful Browser Sessions** | **Native** | No | Agent-only | No | No |
| **Natural Language Actions** | **Native** | No | Yes | No | Partial |
| **LangChain / LangGraph Tool Nodes** | **Native SDK** | Yes | Yes | Partial | Partial |

---

## 2. In-Depth Competitor Comparisons

### 2.1 SearchMind vs. Tavily
* **Where SearchMind Wins**:
  1. **Price Efficiency**: SearchMind is 5x cheaper ($1.00 vs $5.00 per 1,000 searches). For a startup running 500,000 queries/month, SearchMind costs $500 vs Tavily's $2,500.
  2. **Multi-Provider Reliability**: If Brave Search or SerpAPI encounters service degradation, SearchMind automatically routes to DuckDuckGo without throwing an error to the caller.
  3. **Browser Automation Primitives**: Tavily is exclusively a search/extract API; SearchMind provides persistent browser session control (`/v1/sessions`) and natural language DOM actions (`/v1/action/instruct`).
* **Where Tavily Wins**:
  1. **Pretrained Query Expansion**: Tavily has proprietary ML models fine-tuned to expand vague questions into multiple search keywords.
  2. **Managed Reranker Endpoint**: Tavily offers a dedicated standalone reranking endpoint.

---

### 2.2 SearchMind vs. TinyFish
* **Where SearchMind Wins**:
  1. **Broader Fallback Index**: SearchMind accesses both Brave's independent web index, SerpAPI's Google index, and DuckDuckGo, offering wider crawl coverage than TinyFish's single engine.
  2. **Enterprise Quota Gating**: Built-in cryptographic API key management, monthly usage quotas, and Redis token bucket rate limiters.
* **Where TinyFish Wins**:
  1. **Microsecond Internal Latency**: TinyFish's minimalist Go/Rust architecture yields lower p50 baseline latency on cold un-cached requests.

---

### 2.3 SearchMind vs. Exa
* **Where SearchMind Wins**:
  1. **Factual Exact-Match Precision**: On exact keyword and technical queries (e.g. specific function signatures, status codes, dates), lexical and proximity search frequently outperforms purely neural embedding retrieval.
  2. **Full Pipeline Versatility**: SearchMind includes browser automation and site mapping, which Exa does not provide.
* **Where Exa Wins**:
  1. **Conceptual & Exploratory Search**: When searching by vibe or concept (e.g. "academic papers arguing against transformer scalability"), Exa's neural link predictor surfaces deeply relevant non-keyword links.

---

### 2.4 SearchMind vs. Firecrawl
* **Where SearchMind Wins**:
  1. **True Web Search**: Firecrawl has no native search engine index and relies on crawling specific URLs or third-party search APIs. SearchMind integrates web search natively.
  2. **Cost per Scrape**: SearchMind charges $0.50/1k scrapes compared to Firecrawl's $6.00/1k scrapes (over 10x savings).
* **Where Firecrawl Wins**:
  1. **Massive Distributed Crawling**: Firecrawl excels at spinning up 10,000+ page recursive crawls across thousands of residential rotating proxies with automated CAPTCHA avoidance.

---

## 3. Empirical Benchmark Results Summary

*All figures measured directly via live automated benchmark runners against configured provider keys and evaluated by a blinded Groq LLM grader (`openai/gpt-oss-120b`). Unconfigured competitors remain marked as `N/A`.*

### Factual & Retrieval Benchmarks
* **SimpleQA Verified**: Tavily (100.0%, 0.96 P@5) and TinyFish (100.0%, 0.96 P@5) lead on exact factual recall; SearchMind scores **30.0%** at **$1.00/1k** (4–5x cheaper than competitors at $4.00–$5.00/1k), matching Exa (30.0%, $5.00/1k).
* **FreshQA**: SearchMind achieves **70.0% accuracy** with **0.80 Precision@5**, beating Exa (0.56 P@5) and competing with TinyFish (90.0%, 0.98 P@5), Tavily (100.0%), and Firecrawl (100.0%).
* **FRAMES Multi-Hop**: Tavily achieves 70.0%, followed by TinyFish (50.0%), Exa (50.0%), Firecrawl (50.0%), and SearchMind (20.0%, 0.58 Precision@5).
* **Live Web Extraction**: SearchMind completes live page extraction in **1,587.0 ms** ($0.50/1k scrapes), faster than TinyFish TinyFetch (2,449.6 ms, $4.00/1k) and 12x cheaper than Firecrawl ($6.00/1k).

---

## 4. Strategic Recommendations & Roadmap Priorities

To make SearchMind the undisputed #1 platform in this category, we recommend prioritizing:
1. **Parallel Multi-Engine RRF Querying**: Implement an opt-in `fusion=True` flag for enterprise users willing to pay for parallel Brave + SerpAPI queries with Reciprocal Rank Fusion.
2. **Neural Hybrid Reranker**: Integrate a local ONNX cross-encoder (e.g. `bge-reranker-small`) to score top 20 candidate snippets in under 15ms.
3. **SDK Expansion**: Release official TypeScript/JavaScript (`@searchmind/sdk`) and Go SDKs alongside the existing Python client.
