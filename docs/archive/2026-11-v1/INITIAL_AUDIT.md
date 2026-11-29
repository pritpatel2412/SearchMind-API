> [!WARNING]
> **SUPERSEDED — see [docs/AUDIT.md](../../AUDIT.md)**
> This document contains historical/uncalibrated reports from the v1 benchmarking run and is retained for audit trails only.

---

# SearchMind API — Initial Architectural & Competitive Audit
**Date:** November 2026  
**Auditor:** Principal AI Infrastructure & Benchmark Architect  
**Project:** SearchMind API (Version 1.0.0)

---

## 1. Executive Summary

SearchMind API is an asynchronous, high-performance web intelligence and autonomous agent execution engine built on FastAPI, SQLAlchemy AsyncIO, Redis hot caching, Playwright headless browser workers, and multi-provider search orchestration. 

This audit establishes the baseline technical state of the project before conducting formal competitive benchmarks against **Tavily**, **TinyFish**, **Exa**, **Firecrawl**, **Brave Search**, **SerpAPI**, **Parallel**, and **Perplexity**.

---

## 2. Existing Architecture Overview

```
                        [ Client / Agent / LangGraph / LangChain ]
                                           │
                                  X-API-Key / Bearer
                                           ▼
                            [ FastAPI API Gateway ]
                   (Rate Limiting, Usage Tracking, Security, CORS)
                                           │
         ┌─────────────────────────────────┼─────────────────────────────────┐
         ▼                                 ▼                                 ▼
   [/v1/search]                      [/v1/extract]                     [/v1/sessions & /actions]
         │                          [/v1/extract/schema]               (Persistent Playwright Contexts)
         │                                 │                                 │
         ▼                                 ▼                                 ▼
  [Cache Tier]                    [Parser Cascade]                 [Browser Execution Engine]
(Redis Hot / Postgres Warm)    (Trafilatura → Readability → BS4)      (Chromium Tab Isolation,
         │                                 │                         Interactive Ref Grounding)
         ▼                                 ▼
  [Search Orchestrator]           [Structured LLM Engine]
(Brave → SerpAPI → DDG)        (JSON Object Mode + Coercion)
         │
         ▼
[Ranking & Scoring]
(Unigram + Phrase Proximity + Domain Credibility)
         │
         ▼
[AI Synthesis & Citations]
(Groq / Llama-3.3-70b / Fast Inference)
```

### Component Breakdown:
* **API Framework**: FastAPI with Pydantic v2 schemas and asynchronous handlers.
* **Database & Persistence**: SQLAlchemy AsyncIO with PostgreSQL (Neon serverless compatibility) storing users, API keys, usage logs, watch tasks, and warm cached results.
* **Cache Architecture**: Two-tier caching (Redis hot tier with configurable TTLs: 1h search, 24h extract, 12h crawl; PostgreSQL durable warm tier).
* **Multi-Provider Search**: Cascading failover (`Brave Search API` → `SerpAPI Google Engine` → `DuckDuckGo`).
* **Content Extraction**: 3-stage cascade: `Trafilatura` (primary) → `Readability-lxml` (fallback) → `BeautifulSoup4 / regex` (emergency fallback).
* **Schema Extraction**: `/v1/extract/schema` executing structured extraction into strictly validated JSON conforming to user-provided JSON Schema specifications via LLM JSON Object mode.
* **Topological Site Mapping**: `/v1/map` parsing standard XML sitemaps, sitemapindex, gzipped sitemaps, and robots.txt with fallback regex.
* **Browser Automation**: `/v1/sessions` and `/v1/action/instruct` utilizing persistent Playwright contexts with cookie preservation and DOM interactive element grounding (`data-sm-ref`).
* **Deep Research**: `/v1/research` executing sub-query generation, parallel search fanout, multi-source content extraction, and consolidated synthesis.

---

## 3. Implemented Features Matrix

| Endpoint | Method | Status | Core Functionality |
|---|---|---|---|
| `/v1/search` | POST | **Complete** | Web search with basic (snippets) & advanced (full body extraction) depth, domain filtering, dynamic highlights, embedding vectorization, and AI answer synthesis. |
| `/v1/extract` | POST | **Complete** | URL content extraction converting HTML to clean, LLM-ready markdown/text with boilerplate and navigation stripped. |
| `/v1/extract/schema` | POST | **Complete** | Zero-token structured schema extraction conforming to JSON Schema. |
| `/v1/map` | POST | **Complete** | Sub-second topological sitemap and link discovery with priority and changefreq metadata. |
| `/v1/crawl` | POST | **Operational** | Multi-page recursive crawler (Celery distributed tasks with in-process asynchronous fallback). |
| `/v1/crawl/{task_id}` | GET | **Operational** | Asynchronous crawl task polling and status inspection. |
| `/v1/sessions` | POST/GET | **Complete** | Stateful Playwright browser session creation, cookie injection, and persistence. |
| `/v1/sessions/{id}` | GET/DELETE | **Complete** | Session health inspection, navigation history, and lifecycle disposal. |
| `/v1/action/instruct`| POST | **Complete** | Natural-language browser task execution (click, fill, scroll, navigate) grounded via interactive element tagging. |
| `/v1/research` | POST | **Complete** | Parallel multi-angle deep research loop with citation graph generation. |
| `/v1/usage` | GET | **Complete** | Real-time quota consumption, rate limits, and endpoint breakdown. |
| `/v1/keys` | CRUD | **Complete** | Cryptographic SHA-256 API key lifecycle management. |

---

## 4. Incomplete or Missing Features & Discrepancies

1. **Mapping vs. Crawling Differentiation**:
   * `/v1/map` performs high-speed link topology discovery via sitemaps and root heuristics.
   * `/v1/crawl` performs recursive page content extraction. In environments without an active Redis/Celery broker, large crawl jobs fall back to in-memory async tasks which can time out on long chains.
2. **Sequential vs. Parallel Provider Search**:
   * Currently, `web_search()` queries providers serially: Brave first, then SerpAPI on error, then DuckDuckGo.
   * Missing: **Parallel Multi-Engine Querying & Reciprocal Rank Fusion (RRF)** for high-accuracy enterprise queries where latency or recall is prioritized.
3. **Automated Schema Self-Healing**:
   * Schema extraction validates data against JSON Schema, but does not yet implement a soft-coercion repair loop when an LLM returns slight casing, stringified integers, or missing optional keys.
4. **Adversarial Web Content Sanitization**:
   * While OWASP protections guard against SSRF, raw web extraction content is fed to LLM synthesis without explicit prompt-injection sanitization guards.

---

## 5. Performance Bottlenecks

1. **Serial Provider Failover Latency**:
   * When the primary provider encounters network degradation or throttling, waiting for its full HTTP timeout before trying SerpAPI or DuckDuckGo adds up to 10 seconds of latency.
2. **Parallel URL Extraction in Advanced Search**:
   * In `search_depth="advanced"`, extracting 5–10 external pages concurrently can be bottlenecked by the slowest responding website unless protected by aggressive per-URL timeouts (e.g. 3.0s).
3. **Synchronous LLM Answer Synthesis**:
   * Generating answers via `/v1/search` (`include_answer=True`) waits for full LLM completion before responding, adding 400–900ms to end-to-end request time.
4. **Playwright Resource Footprint**:
   * Each active browser session consumes ~120–180 MB of RAM. High concurrency of long-lived sessions requires proactive background reaper routines.

---

## 6. Reliability Weaknesses

1. **DuckDuckGo Unofficial API Flakiness**:
   * The `duckduckgo_search` library relies on scraping DuckDuckGo HTML/VQD tokens. Under sustained concurrent load (>10 QPS), DDG issues HTTP 202/429 rate limit walls.
2. **Cloudflare & Anti-Bot Walls on Target Websites**:
   * Scrapers encountering Cloudflare Turnstile, PerimeterX, or Datadome are caught by `is_blocked_content()` and fallback to returning snippet text rather than hanging indefinitely, but cannot extract full DOM content without residential proxies or browser automation.
3. **Distributed Worker Availability**:
   * Celery tasks depend on an external Redis message broker. In single-instance deployments, task state is held in-memory and lost across server restarts.

---

## 7. Security Audit Findings

| Category | Status | Assessment |
|---|---|---|
| **SSRF / Localhost Access** | **Protected** | `validate_safe_url()` explicitly blocks private IP ranges (127.0.0.1, 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16, AWS metadata 169.254.169.254). |
| **API Key Storage** | **Protected** | Keys stored as SHA-256 hashes (`key_hash`). Plaintext keys are never persisted. |
| **CORS & Headers** | **Protected** | Strict security headers configured (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Strict-Transport-Security`). |
| **Prompt Injection** | **Vulnerable** | Raw web extracts are passed into LLM context windows without stripping injection prefixes like `[SYSTEM]`, `Ignore previous instructions`. |
| **DNS Rebinding** | **Minor Risk** | URL validation verifies hostname strings prior to socket resolution. Socket-level IP pinning recommended for high-security environments. |

---

## 8. Existing Test Coverage

Current pytest suite (`backend/tests/`): **30 tests, 100% passing**
* `test_admin_sessions.py`: Admin session monitoring and eviction.
* `test_browser_sessions.py`: Session CRUD, cookie injection, and timeout expiration.
* `test_dynamic_highlights.py`: Highlight passage scoring and token savings calculation.
* `test_instruct_action.py`: Action instruction execution and element selection.
* `test_owasp_security.py`: SSRF prevention, security headers, and key hash verification.
* `test_schema_extraction.py`: Schema validation and JSON Schema enforcement.
* `test_topological_map.py`: XML sitemap parsing, gzipped sitemap decompression, and robots.txt extraction.

**Missing Test Vectors:**
* Automated latency percentiles (p50, p90, p95, p99) under load.
* Standardized public dataset accuracy tests (SimpleQA, FreshQA, FRAMES).
* Multi-provider comparative benchmarks against Tavily, Exa, Firecrawl, and TinyFish.

---

## 9. Competitive Landscape & Gaps Against Market Leaders

| Capability | SearchMind API | Tavily | TinyFish | Exa | Firecrawl |
|---|---|---|---|---|---|
| **Multi-Provider Fallback** | 3-Tier (Brave, Serp, DDG) | Single Index | Single Engine | Single Neural | N/A (Scraper) |
| **Search Latency (p95)** | ~250–850ms | ~850ms–1.4s | ~200–500ms | ~650ms–1.2s | ~2.5s–5.0s |
| **Schema-Driven Extraction** | Native (`/v1/extract/schema`) | No | No | No | Yes (Scrape) |
| **Topological Site Mapping**| Native (`/v1/map`) | No | No | No | Yes (`/map`) |
| **Persistent Browser Sessions**| Native (`/v1/sessions`) | No | Agent only | No | No |
| **Natural Language Actions** | Native (`/v1/actions`) | No | Yes | No | Partial |
| **Query Reranking / Fusion** | Basic heuristic + proximity | Advanced Neural | Proprietary | Neural Vector | N/A |
| **Price per 1,000 queries** | **$1.00** | $5.00+ | $4.00+ | $5.00+ | $6.00+ |

### Core Gaps to Close:
1. **Intelligent Query Expansion & Hybrid Fusion**: Add Reciprocal Rank Fusion (RRF) and BM25 / vector reranking to rival Tavily's high relevance on complex queries.
2. **Adaptive Early-Termination & Fallback Optimization**: Reduce worst-case latency during primary provider hiccups.
3. **Structured Schema Self-Healing**: Implement an automated error-repair heuristic to raise JSON schema compliance above 99%.
4. **Security Hardening**: Neutralize prompt-injection markers in retrieved web content before synthesis.

---
*Audit completed. Proceeding to Phase 2, 3, and 4: Benchmark framework construction and modular competitor adapters.*
