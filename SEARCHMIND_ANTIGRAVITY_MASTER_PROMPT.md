# SEARCHMIND — AUDIT + COMPETITIVE GAP PLAN + ANTIGRAVITY MASTER PROMPT
Date: 2026-11-29 | Owner: Prit | Executor: Antigravity | Repo: SearchMind monorepo (FastAPI, PG, Redis, Playwright, React)

---

## 0. MASTER PROMPT (agent: read fully, then execute §6 phase by phase)

ROLE: Principal search-infrastructure engineer. Goal: make SearchMind a credible, verifiable alternative to Tavily/TinyFish for AI agents. Honest target = Tavily-basic non-inferiority on identical harness + winning on wedges in §4. NOT "#1 overall".

HARD RULES
1. NO FABRICATION. Every number in any report/README/landing page must come from a committed raw file (`benchmark/results/**/*.jsonl`) produced by the §7 harness. Missing provider/run → `NOT RUN`. Never fill, estimate, or round up.
2. PYTHON OWNS DETERMINISTIC LOGIC: query normalization, routing, dedupe, date extraction, chunking, BM25/feature scoring, SSRF checks, quotas/rate limits, cost accounting, citation-span verification, confidence calibration. MODELS ONLY: (a) classification (intent / NLI label / change-significance), (b) generation (optional answer, sub-query list). Every model call: flag-gated, logged (prompt hash, model, tokens, latency), output validated by Python before return.
3. GATES ARE BLOCKING. Phase N+1 starts only when phase N's gate script exits 0. Gate fails twice → stop, write `docs/blockers/PHASE-N.md` (measured numbers, ranked hypotheses, what you need from the human).
4. ONE COMMIT PER TASK ID. Before each commit: `pytest -q`, `ruff check`, type check if configured. Never disable tests/plugins to go green (remove `-p no:hypothesispytest`, fix env instead).
5. PER-PHASE REPORT `docs/phase-reports/PHASE-N.md`: files changed, before/after metrics (linked to raw files), gate result, known gaps.
6. No new paid dependency without env flag + documented cost. Secrets via env only. Never commit keys.
7. Ask the human ONLY for: API keys, ToS/pricing decisions (§9), hosting limits.
8. Provisional numeric gates below are recalibrated after P0 re-baseline; recalibration must be written to `docs/gates.yaml` with justification, never silently loosened.

---

## 1. VERIFIED MARKET FACTS (as of 2026-11-29; vendor-sourced items flagged V)

| Player | Fact | Implication | Source |
|---|---|---|---|
| TinyFish | Search+Fetch FREE since 2026-05-04: 30 searches/min, 150 URLs/min, no card. Own Chromium fleet. Search ~488 ms P50 (V, Apr 2026). Oct 1 rename: TinySearch/TinyFetch/TinyBrowser/TinyAgent (Access); TinyResearch/TinyMonitor/TinyEnrich/TinySet (Intelligence); TinyVault/TinyProfiles (Identity); Mako model; CLI + agent skill; TinyResearch+TinySet launched 2026-11-05 | $/1k price war on basic search/fetch is over. Cloud-only. Compete on other axes | tinyfish.ai/blog/search-and-fetch-are-now-free-for-every-agent-everywhere ; tinyfish.ai/blog/reintroducing-tinyfish-products ; testingcatalog.com/tinyfish-launches-4-in-1-web-agents-api-suite-for-developers/ |
| Tavily | Acquired by Nebius (announced 2026-02-10, reported ~$275M). PAYG $0.008/credit → basic search ≈ $8/1k, advanced ≈ $16/1k; 1,000 free credits/mo; plans $30–$500 (down to $0.005/credit); students free, startup program 100k credits. Endpoints: Search, Extract, Map, Crawl, Research; MCP, CLI+skills, SDKs. Artificial Analysis (AA) Search Index: Tavily basic = 66 (model-only = 33) | Tavily is mid-pack on agent-loop quality → parity bar is reachable. Our docs' "$5/1k" and "Tavily has no site map" are wrong | keirolabs.cloud/blog/tavily-api-guide-2026 ; usecarly.com/blog/tavily/ ; artificialanalysis.ai/agents/search-api/tavily |
| Exa | >$100M annualized revenue, 2B req/mo, 200k+ teams (Oct 2026). Exa Agent (schema-validated cited output) launched 2026-06-16. instant ≈ 386–447 ms. ≈ $7/1k (independent) | Own neural index + agent layer. Don't fight on semantic discovery | pymnts.com/news/artificial-intelligence/2026/startups-raise-515-million-to-build-ai-agents-their-own-internet/ ; runtimewire.com/article/exa-agent-api-web-research-launch ; openbenchmarks.com/web-search/best-search-apis-and-mcps-for-ai-agents |
| Firecrawl | $75M Series B (Sep 2026). Alexandria: 550+ paid/specialized data sources. Research Index, /agent, /interact, /search, Universal Scrape (2026-10-08). AA index 73 at ~$0.075/task | Moving up-stack to licensed data + agents. HAS native search (our docs say no) | en.wowtale.net/2026/09/23/235198/ ; venturebeat.com/data/firecrawl-launches-alexandria-to-connect-your-ai-agents-to-more-than-550-specialized-data-sources ; the-decoder.com/new-benchmark-ranks-search-apis-for-ai-agents-on-quality-cost-and-speed/ |
| Parallel | $1/1k fast/turbo on own index; turbo ≈ 315–333 ms; AA #1 (75 at launch; 83 in Nov data cited by Parallel, V) | $1/1k is NOT unique to SearchMind | openbenchmarks.com/web-search/best-search-apis-and-mcps-for-ai-agents ; parallel.ai/articles/the-honest-2026-comparison-web-search-apis-for-ai-agents |
| Brave | $5/1k; LLM Context API ≈ 523–630 ms; AA-reported 75 (V via Parallel) | Our primary upstream. Costs $5/1k → selling at $1/1k is below cost (§9-H2) | parallel.ai/articles/best-ai-search-for-agents ; openbenchmarks.com |
| Keenable / Perplexity | Keenable realtime 0.34 s/query, AA 67. Perplexity Search API $5/1k | New fast entrants; latency bar is sub-second | artificialanalysis.ai/articles/search-api |
| AA Search Index | Launched 2026-08-18. Mean of DeepSearchQA F1, BrowseComp, AA-Omniscience. Fixed model (GPT-5.6 Luna medium) in open-source Stirrup harness (web_search + web_fetch, 25 turns). Providers can apply | THE neutral scoreboard. Replicate locally with Stirrup; apply when ready | artificialanalysis.ai/methodology/search-api ; the-decoder.com (above) |
| Cloudflare | Web Bot Auth (signed agent requests), Markdown for Agents (2026-02-12), x402, Pay-Per-Crawl→Pay-Per-Use, Wallets (2026-08-04) | Agent-web citizenship + cheap markdown fetch is becoming table stakes | blog.cloudflare.com/the-agentic-internet/ ; searchenginejournal.com/cloudflare-gives-ai-agents-wallets-that-pay-for-what-they-access/584959/ |
| Legal | Google v. SerpApi: DMCA claims dismissed 2026-07-20; Google amended 2026-08-10; renewed complaint again found deficient 2026-11-10. Dismissal ≠ ruling that scraping is lawful; Reddit v. SerpApi pending; customers can be named at pleading stage | SERP scraping (DDG HTML, SerpAPI) = live legal + fragility risk | thenextweb.com/news/google-serpapi-dmca-scraping-lawsuit-dismissed ; law360.com/articles/2548600 ; dev.to/breachprotocol/google-loses-its-dmca-claim-against-a-search-scraper-il5 |
| Date coverage (V) | Share of results with a date: Perplexity 100%, Brave 63%, Exa 48% | Date/freshness metadata is a measurable wedge — verify yourself in P4 | cloro.dev/blog/best-search-api/ |

---

## 2. AUDIT OF SUPPLIED REPORTS (defects; fix in P0/P1)

Severity: B = blocker (credibility), H = high, M = medium.

| ID | Sev | Claim in reports | Problem | Fix |
|---|---|---|---|---|
| A1 | B | Report 2 §8 gate: SimpleQA 100% PASS, FreshQA 80% PASS | Contradicts same report's Tables 1–2 (30%, 70%) | Delete; regenerate every table from raw files |
| A2 | B | Report 2 summary #2: FreshQA "matching Firecrawl 100%, Tavily 100%, TinyFish 90%" at 70% | False | Say "trails" until measured otherwise |
| A3 | B | Tavily $5/1k, TinyFish $4/1k search + $3/1k scrape, Exa $5/1k; "80% cheaper than TinyFish" | Stale/wrong: Tavily ≈ $8/1k PAYG; TinyFish Search/Fetch free; Exa ≈ $7/1k; Parallel $1/1k exists | `benchmark/pricing.yaml` with `as_of` + URL per row; CI fails if `as_of` > 45 days |
| A4 | B | Matrix: Tavily no site mapping; Firecrawl no native search; TinyFish "single engine", no stateful browser, no structured extraction; Exa no schema | Tavily has Map/Crawl; Firecrawl has /search (AA 73); TinyFish has TinyBrowser (Playwright/CDP), TinyProfiles, JSON fetch, TinySet; Exa Agent returns schema-validated output | Regenerate matrix from sourced facts (§1); mark unknowns `?` |
| A5 | H | "Tavily wins: standalone reranker endpoint"; "TinyFish wins: Go/Rust microsecond latency" | Unsourced | Delete unless sourced |
| A6 | B | n = 10 queries per dataset | Wilson CIs overlap on FreshQA (70% [39.7–89.2] vs 100% [72.2–100]) and FRAMES (20% [5.7–51.0] vs 70% [39.7–89.2]); only SimpleQA 30% vs 100% separates | n ≥ 300 per dataset, locked test split, paired tests (§7) |
| A7 | B | Which engine answered SearchMind queries? | Brave/SerpAPI listed NOT CONFIGURED; latency test says "without commercial API credentials" → results may measure DuckDuckGo scraping, not the "3-tier failover" | Add `provider_used` to every response + benchmark row; re-run with Brave key |
| A8 | H | "Sub-250 ms p95 cache latency: Yes (Redis)"; "<250 ms in production" | Never measured. Measured: c=1 p50 4.3 s / p95 5.9 s | Delete or measure warm-cache at c=25 |
| A9 | H | Load: c=1 p50 4.3 s → c=5 10.2 s → c=25 23.9 s; QPS 0.22 → 0.76 | Superlinear degradation blamed on upstream IP queueing — unproven. TinyFish ≈ 0.49 s, Exa instant ≈ 0.4 s, Parallel turbo ≈ 0.33 s, Tavily basic ≈ 1.7 s (third-party) → ≈ 9× slower than TinyFish | Profile first (P3 hypotheses H1–H7) |
| A10 | H | "53–62% token reduction" | Measured on two toy pages (1,241 and 836 chars). example.com (171 chars) latency compare is meaningless; fewer chars ≠ better (Firecrawl returned 959 chars) | ≥ 200 real URLs; metric = answer-in-content rate + tokens |
| A11 | H | "100% schema validity, 0 hallucinated fields" | n unstated; `response_format=json_object` is JSON mode, not constrained decoding | Use strict `json_schema` where supported; eval on ≥ 100 pages with gold |
| A12 | H | `/v1/action/instruct` "Native" | `DISABLE_PLAYWRIGHT` + "ephemeral action simulations" in tests → feature may be unproven in real Chromium | E2E on fixture site in real Chromium (P1) |
| A13 | M | "Native SDK" for LangChain/LangGraph | Unverified that packages are published | Verify PyPI/npm; else mark "planned" |
| A14 | M | "36 tests pass in 1.10 s" | Unit/mocked only; Hypothesis disabled via `-p no:hypothesispytest` | Linux CI, re-enable plugin, add e2e/integration |
| A15 | H | Redis breaker "fails open to in-memory buckets" | Per-process buckets → N workers = N× limit; quota gating must fail conservative | P1-T1.4 |
| A16 | H | SSRF verified on 4 vectors (IP ranges, metadata, localhost regex) | Hostname/regex checks miss DNS rebinding, redirects, IPv6, decimal/octal/hex IPs, 100.64/10, IPv6 metadata, Playwright sub-requests | P1-T1.1/T1.2 |
| A17 | H | NL actions / synthesis read untrusted page text | No prompt-injection defense stated | P1-T1.3 |
| A18 | M | Cache design | No tenant isolation stated; authenticated pages must never hit shared cache | P1-T1.5 |
| A19 | M | Ranking: hand-tuned linear, domain prior 0.25 | Unvalidated; with snippet-only evidence likely a main cause of SimpleQA misses | P2 passage pipeline + ablation |
| A20 | M | "ONNX cross-encoder scores top-20 in <15 ms" | Unmeasured | Gate in P2 (measure on target host) |
| A21 | H | Legal/ToS | DDG HTML scraping, SerpAPI resale, Brave caching/redistribution rights not addressed | §9-H1/H3 |

---

## 3. HONEST FEASIBILITY

REALISTIC (solo, ~8–10 weeks, only if gates pass; UNVERIFIED until measured)
- Tavily-basic non-inferiority on SimpleQA/FreshQA with identical harness. Reason: Tavily basic scores 66 on AA; reported Brave LLM Context ≈ 75; a layer of own fetch + passage rerank on top of Brave can plausibly land in that band.
- Beating Tavily on: date/freshness metadata, claim verification, self-hosting, transparent benchmarking, India/Indic coverage (hypothesis, test in P7).

NOT REALISTIC
- Beating TinyFish on latency, stealth browsing, or price (free). Beating Parallel/Exa on own-index quality. Winning on $/1k (TinyFish $0, Parallel $1). Firecrawl-scale crawling. Cloudflare-grade bot evasion.

STRUCTURAL RISK: SearchMind owns no index → quality ceiling = upstream provider; margin on Brave ($5/1k) at $1/1k sale price is negative unless cache hit rate is very high.

KILL/PIVOT SIGNAL: after P2+P4, if SearchMind is >10 pts behind Tavily basic on M-AGENT AND raw Brave LLM Context ≥ SearchMind on the same harness → the layer adds no value over raw Brave → stop chasing parity; ship wedge-only product (verify + monitor + self-host gateway + benchmarks).

---

## 4. POSITIONING + WEDGES

One line: **"Open-source, self-hostable, verifiable web layer for agents — bring your own provider keys, get evidence receipts, honest benchmarks."**

| Wedge | Why competitors don't cover it | Phase |
|---|---|---|
| W1 Self-host + BYO keys, zero markup | TinyFish free but cloud-only; Tavily now inside Nebius cloud | P6 |
| W2 Deterministic claim verification + evidence receipts (`/v1/verify`) | Others return URLs/snippets/citations; none sell span-level, hash-pinned, re-verifiable receipts | P5 |
| W3 Freshness correctness (date extraction + conflict detection) | Date coverage varies 48–100% across APIs (V) | P4 |
| W4 Cost-per-correct-answer routing with `cost_usd` + `confidence` per call | Others bill per call regardless of answer confidence | P5 |
| W5 Public reproducible benchmark + "where we lose" table | Vendor benchmarks are self-graded (Parallel itself says so) | P7 |
| W6 India/Indic search quality (HYPOTHESIS — test first) | Nobody benchmarks it | P7 |

---

## 5. MoSCoW

| Pri | ID | Item | Phase |
|---|---|---|---|
| MUST | M1 | Truth reset + reproducible harness (n ≥ 300, locked split, CIs) | P0 |
| MUST | M2 | SSRF/prompt-injection/rate-limit/cache-isolation hardening + real e2e + Linux CI | P1 |
| MUST | M3 | `provider_used`, Brave LLM Context adapter, hedged/failover providers | P2 |
| MUST | M4 | Fetch + passage extraction + BM25 + cross-encoder rerank + MMR | P2 |
| MUST | M5 | Latency/concurrency fix by profiling | P3 |
| MUST | M6 | MCP server, CLI, Agent Skill, Python/TS SDKs, LangChain/LangGraph/LlamaIndex/Vercel AI SDK | P6 |
| MUST | M7 | `docker compose up` self-host, BYO keys, cost transparency | P6 |
| MUST | M8 | ToS/legal review of every upstream (human) | §9 |
| SHOULD | S1 | Date extraction + temporal intent + conflict detection | P4 |
| SHOULD | S2 | Query normalizer + variants + RRF (confidence-gated) | P4 |
| SHOULD | S3 | `/v1/verify` + evidence receipts + `include_answer` span validation | P5 |
| SHOULD | S4 | Calibrated `confidence` + cost-aware router | P5 |
| SHOULD | S5 | Open bench repo + AA application + IndiaQA-Fresh | P7 |
| SHOULD | S6 | robots/AI-pref respect, UA contact URL, Web Bot Auth signing, Markdown-for-Agents | P2/P8 |
| SHOULD | S7 | `/v1/monitor` (deterministic diff; model labels significance only) | P8 |
| COULD | C1 | LightGBM LTR from logged features | P8 |
| COULD | C2 | `browser_endpoint` (external CDP) instead of own sessions | P8 |
| COULD | C3 | `/v1/research` agent loop (Groq), verify-gated | P8 |
| COULD | C4 | Embedding semantic cache | P8 |
| WON'T | W1 | Own web index / large-scale crawler | — |
| WON'T | W2 | Stealth/CAPTCHA/residential proxy fleet | — |
| WON'T | W3 | Dataset/enrichment product (TinySet/Alexandria territory) | — |
| WON'T | W4 | Price war below provider cost | — |
| WON'T | W5 | Own web-native model; wallets/x402 (watch only) | — |

---

## 6. EXECUTION PHASES

### P0 — TRUTH RESET + HARNESS (MUST, 2–3 days)
- T0.1 Move old reports to `docs/archive/2026-11-v1/` with banner `SUPERSEDED — see docs/AUDIT.md`. Create `docs/AUDIT.md` from §2.
- T0.2 Add to every `/v1/search` and `/v1/extract` response and benchmark row: `request_id`, `provider_used[]`, `cache` (hit|miss|stale), `latency_ms{provider,fetch,rerank,total}`, `cost_usd`.
- T0.3 Build harness per §7 in `benchmark/`. Failures/timeouts = incorrect (never excluded).
- T0.4 Adapters (each returns `NOT RUN` if key missing): Tavily (basic, advanced), TinyFish (TinySearch, TinyFetch), Exa (instant, fast, auto), Firecrawl (/v2/search), Brave (web, llm_context), Parallel (fast, basic), Perplexity Search.
- T0.5 Re-baseline SearchMind: config A = DDG-only (current behavior), B = Brave web. Commit raw results.
- T0.6 `benchmark/pricing.yaml` (`as_of`, `source_url`, unit) + CI freshness check.
- GATE G0 (`python -m benchmark.gate p0`): raw files committed; n ≥ 300/dataset for SearchMind(A,B), Tavily, TinyFish; Wilson CIs + McNemar p-values emitted; grep finds none of the A1–A5 claims in repo; pricing.yaml fresh.

### P1 — SECURITY + OPS (MUST, 2 days; run parallel to P0)
- T1.1 Central `safe_fetch()` used by httpx AND Playwright: scheme allowlist (http/https) → async resolve all A/AAAA → reject if ANY address in: RFC1918, 127/8, ::1, 169.254/16, 100.64/10, 0/8, 192.0.0.0/24, 198.18/15, 224/4, 240/4, fc00::/7, fe80::/10, IPv4-mapped ::ffff:0:0/96, NAT64 64:ff9b::/96, fd00:ec2::254 → connect to the validated IP (pin; keep Host/SNI) → manual redirects (max 5, re-validate every hop) → size cap 5 MB, content-type allowlist, total timeout. Playwright: `context.route("**/*")` validates every sub-request with the same function; block file:/chrome:/data: navigations.
- T1.2 ≥ 40 parametrized SSRF bypass tests: decimal/octal/hex IPs, `127.1`, `0x7f.0.0.1`, `[::1]`, `localhost.`, `user@127.0.0.1`, IDN, DNS rebinding (mock resolver public→private on 2nd lookup), 302 → 169.254.169.254, IPv4-mapped IPv6, `metadata.google.internal`.
- T1.3 Prompt-injection hardening (`/v1/action/instruct`, any LLM step reading pages): planner input = structured element list (role, name, ref); page text delimited as `UNTRUSTED_CONTENT`, never in instruction channel; action enum {click,type,select,scroll,goto,extract}; Python validator rejects refs not in grounded list and `goto` outside same-origin/allowlist; submit/purchase/delete-class actions need `confirm=true`; log all actions. ≥ 15 injection fixtures (visible text, hidden CSS, aria-label, alt text) → zero out-of-policy actions.
- T1.4 Rate limit/quota on Redis failure: per-process bucket with limit = ceil(limit / WORKERS) + global hard cap; never unlimited. Test with 4 workers.
- T1.5 Cache key includes `tenant_id`; any request with cookies/auth headers/`session_id` bypasses shared cache. Test.
- T1.6 GitHub Actions on Linux: pytest (Hypothesis ON), e2e with real Chromium + local fixture server. Remove `-p no:hypothesispytest`. `DISABLE_PLAYWRIGHT` allowed in unit tests only, forbidden in e2e job.
- GATE G1: all new tests green in CI; e2e `instruct` clicks a real element in Chromium; injection suite = 0 violations.

### P2 — RETRIEVAL CORE (MUST, 7–10 days; biggest quality lever)
Goal: return query-relevant PASSAGES with offsets, not snippets.
- T2.1 `providers/`: `BraveLLMContext` (primary), `BraveWeb`, `SerpAPI`, `DDG` (OPT-IN, off in managed mode). Common `ProviderResult`. Per-provider timeout (default 1500 ms), circuit breaker, quota bucket, `PROVIDER_ORDER` env.
- T2.2 Hedging: after `HEDGE_MS` (default = provider rolling p90, min 400 ms) fire secondary; first valid wins; cancel loser; record both costs. `hedge=false` default in cost-saver mode.
- T2.3 Content acquisition: fetch top `fetch_top_n` (default 5, max 10) via `safe_fetch`, global deadline `FETCH_DEADLINE_MS` (default 1800). Send `Accept: text/markdown, text/html;q=0.9`; if server returns markdown, skip extraction. PDF via pymupdf. Extraction cascade (Trafilatura → Readability → BS4) in `ProcessPoolExecutor`, NEVER on the event loop.
- T2.4 Chunking: heading-aware, 120–220 tokens, 20% overlap, keep tables/code intact; store `start,end` offsets into canonical text; `content_hash = sha256(canonical_text)`.
- T2.5 Passage ranking (pure Python): BM25 over chunks (quoted-phrase boost) → top 40 → cross-encoder rerank (ONNX int8; `ms-marco-MiniLM-L-6-v2` or `bge-reranker-base`, path via env, CPU) → MMR dedupe (λ=0.7, shingle Jaccard) → top `passages_per_result` (default 3). Page score = max passage score + domain prior (default weight 0.05, learned/ablated in P7). Log full feature vector per result (for C1).
- T2.6 Response contract v1.1 (additive, back-compat) per §8.
- T2.7 `benchmark/ablate.py`: toggle {fetch, BM25, rerank, MMR, domain prior}; report Δaccuracy, Δlatency with CI; keep a component only if Δ > 0 (p < 0.1) or cost-neutral.
- T2.8 Measure reranker latency on target host: gate p95 ≤ 120 ms for 40 passages. If host < 2 vCPU → MiniLM-L6 int8 or BM25-only.
- GATE G2 (provisional; recalibrate after P0): M-RET SimpleQA-Verified n=300 locked split: SearchMind ≥ 60% AND ≥ raw Brave LLM Context baseline; FreshQA ≥ 80%; extraction answer-in-content ≥ 90% on 200 real URLs. Final gate after recalibration = non-inferior (paired, margin 5 pts) to Tavily basic. On miss: per-query failure taxonomy {retrieval miss, ranking miss, extraction miss, reader miss} in `PHASE-2.md`.

### P3 — LATENCY + CONCURRENCY (MUST, 3–5 days)
Profile BEFORE fixing (py-spy, pyinstrument, asyncio slow-callback debug > 50 ms). Test hypotheses in order:
H1 CPU-bound lxml/trafilatura on the event loop · H2 sync `duckduckgo_search` client in a small threadpool · H3 single uvicorn worker · H4 PG/Redis awaits on the request path (cache writes must be background) · H5 no connection pooling/HTTP2 (one `httpx.AsyncClient` per provider, keepalive) · H6 global semaphore serializing requests · H7 upstream rate-limit.
Fixes by evidence + : single-flight per cache key, stale-while-revalidate for freshness-insensitive queries, `uvloop`, workers = CPU cores, Brave key.
Targets (harness, c = 1/5/10/25, ≥ 200 req each, cold and warm separately, p50/p95/p99 + error rate):
- search no-fetch uncached: p50 ≤ 800 ms, p95 ≤ 1.8 s
- search + passages (fetch 5): p50 ≤ 2.5 s, p95 ≤ 4.5 s
- extract static: p50 ≤ 1.2 s; JS-render: p50 ≤ 3.5 s
- warm cache: p95 ≤ 250 ms at c=25
- error rate ≤ 0.5% at c=25; p95(c=25) ≤ 3 × p95(c=1)
- GATE G3: all targets met; flamegraph + before/after table committed.

### P4 — FRESHNESS + QUERY INTELLIGENCE (SHOULD, 4–6 days)
- T4.1 `temporal.py` rules-based intent: {none, recent, current_holder, date_specific, historical} (regex/keywords: latest, current, today, now, this week/month/year, 2026, "who is the", price, score, CEO, president…).
- T4.2 Date extraction per result, priority: JSON-LD datePublished/dateModified → meta (article:published_time, og, dc.date) → `<time datetime>` → `htmldate` → URL pattern → provider age. Output `published_at`, `modified_at`, `date_source`, `date_confidence` ∈ {high, med, low, none}.
- T4.3 Recency: score × exp(−Δdays/τ_intent). Conflict detector: same entity+attribute with differing values across dated passages → `meta.conflict=true`, order by date desc.
- T4.4 `query.py` normalizer: drop conversational filler, keep entities/quoted phrases/numbers, ≤ 3 variants {original, keywordized, entity+attribute}; fuse with RRF (k=60) ONLY when top-1 confidence < τ. Optional `decompose=true`: model returns sub-query list (generation); Python validates (≤ 4, dedupe, no URLs).
- T4.5 `depth=1..3`: Python-orchestrated multi-hop (search → entity extraction from top passages → templated follow-ups → stop on budget). No LLM required.
- GATE G4 (provisional): FreshQA ≥ 85% (n ≥ 300); date coverage ≥ 90% on a 200-URL news/blog set; FRAMES M-AGENT ≥ +15 pts vs P2, or documented negative result.

### P5 — VERIFY + EVIDENCE RECEIPTS + ROUTER (SHOULD, 5–7 days; differentiator)
- T5.1 Receipt on every passage: `{url, retrieved_at, content_hash, start, end, quote}`; canonical text stored (`GET /v1/evidence/{hash}`, default 30 days) so receipts are re-verifiable.
- T5.2 `POST /v1/verify {claim, evidence[] | urls[]}`: L1 exact/normalized quote match (NFKC, whitespace, quote folding) → `supported_exact`; L2 deterministic checks (numbers + units + tolerance, dates, entity presence, negation cues) → `supported_partial` | `contradicted_candidate`; L3 optional NLI classifier returning ONLY {entails, contradicts, neutral} + confidence; final status decided by `verify/rules.yaml` in Python. Output per claim: status, spans, method, reasons[].
- T5.3 `include_answer=true`: Groq generation must cite passage IDs; Python verifies each cited quote exists at its offsets; unsupported sentences stripped/flagged; `meta.unsupported_claims` count.
- T5.4 `confidence`: deterministic features (top-k domain agreement, score margin, recency, exact-entity match, conflict flag) → logistic/isotonic calibration (scikit-learn) trained on P0/P2 logs; publish reliability diagram.
- T5.5 Cost-aware router: stop if confidence ≥ τ; else escalate (variants → second provider → deeper fetch). Report `cost_usd`, `escalations`. Headline metric = cost per correct answer.
- GATE G5 (provisional): 300 labeled (claim, source) pairs (gold answers + corrupted variants): precision(`supported_*`) ≥ 0.95, recall(`contradicted_candidate`) ≥ 0.80; ECE ≤ 0.08.

### P6 — DISTRIBUTION + SELF-HOST (MUST, 4–6 days)
- T6.1 MCP server (stdio + streamable HTTP): search, extract, map, crawl, verify. Publish to MCP registry.
- T6.2 CLI `searchmind` (search, extract, map, verify, bench) that writes outputs to files so agents read only what they need + `SKILL.md` Agent Skill (Claude Code / Cursor / Antigravity).
- T6.3 SDKs: Python (`searchmind`), TypeScript (`@searchmind/sdk`), LangChain tool, LangGraph node, LlamaIndex tool, Vercel AI SDK tool, CrewAI/AutoGen examples; each has a CI smoke test against a local container.
- T6.4 `docker compose up` (API + Redis + PG + worker), `.env.example`, BYO keys (Brave, SerpAPI, Groq), health endpoints, Prometheus `/metrics`.
- T6.5 `GET /v1/usage` + per-request `cost_usd` = provider cost + markup (0 on self-host).
- T6.6 Docs: 5-minute quickstart, `llms.txt`; comparison page GENERATED from `pricing.yaml` + raw results (no hand-typed numbers).
- GATE G6: clean machine → `docker compose up` → first successful search ≤ 5 min (logged); MCP works in Claude Desktop, Cursor, Antigravity; SDK smoke tests green.

### P7 — OPEN BENCHMARK + TRUST (SHOULD, 3–5 days then recurring)
- T7.1 Publish `searchmind-bench`: harness, seeds, raw JSONL, `make bench PROVIDERS=...`.
- T7.2 Stirrup M-AGENT runs (fixed model; web_search + web_fetch; 25 turns); report accuracy, cost/task, time/task, searches/task with CIs + paired tests. Add DeepSearchQA/BrowseComp subsets only if licensing allows.
- T7.3 Apply to Artificial Analysis Search Index after G2–G3 pass.
- T7.4 `IndiaQA-Fresh` (n ≥ 200): fresh questions needing Indian sources (govt notifications/schemes, NSE/BSE corporate actions, exam dates, state news, Hindi/Gujarati phrasing); gold from official pages; publish method. TEST the hypothesis that US-centric APIs underperform; add `country`/`lang` params.
- T7.5 Auto-generated "Where we lose" table in README.
- GATE G7: public repo reproducible by an outside person with one command; AA application submitted.

### P8 — LATER (SHOULD/COULD)
- S6 Citizenship: obey robots.txt + AI preferences by default, UA string with contact URL, Web Bot Auth HTTP-message-signature signing + key directory.
- S7 `/v1/monitor`: scheduled fetch → canonical text → deterministic diff (difflib + structure) → model labels significance only {price_change, new_item, removed_item, cosmetic} → webhook; cost-capped.
- C1 LightGBM LTR on logged features (offline train, ONNX inference). C2 `browser_endpoint` (external CDP). C3 `/v1/research` (verify-gated). C4 embedding semantic cache.

---

## 7. BENCHMARK HARNESS SPEC

DATASETS (fixed seed 1729; 50/50 dev/test split; TUNE ON DEV ONLY, REPORT ON TEST)
- SimpleQA-Verified n=300 · FreshQA n ≥ 300 (answer-can-change subset) · FRAMES n=200 (M-AGENT only) · IndiaQA-Fresh n ≥ 200 (P7) · DeepSearchQA/BrowseComp subsets (P7, if licensed).

MODES
- M-RET (retrieval): each provider returns k=5; a FIXED reader model answers using ONLY returned text; grader model family ≠ reader family. Metrics: accuracy, judged P@5, MRR.
- M-AGENT: Stirrup loop (web_search, web_fetch, finish; 25 turns), fixed model, only provider swapped. SearchMind fetch = `/v1/extract`; others use own fetch if exists, else a common neutral fetcher (document it).

GRADING: Python normalized exact match first; LLM grader only for non-exact (rubric + rationale logged); human spot-check 5% → `benchmark/audits/`.

STATS: Wilson 95% CI; paired McNemar exact on identical questions; bootstrap CI on deltas; always print n. Claim "better/worse" only if CI excludes 0, else "no detectable difference". Timeouts (30 s) and errors = incorrect.

COST: `cost_per_1k_queries` from `pricing.yaml`; `cost_per_correct_answer` = (search + fetch + reader tokens) / #correct.

LATENCY: client wall-clock, same region, 3 runs, cold vs warm, p50/p95/p99, c = 1/5/10/25.

ARTIFACTS: `benchmark/results/{date}/{dataset}/{provider}.jsonl` with request, response hash, provider_used, latency, cost, reader answer, grader verdict + rationale. Tables in docs are generated from these only.

---

## 8. API CONTRACT v1.1 (additive; keep old fields)

`POST /v1/search` new params: `include_passages=true`, `passages_per_result=3`, `fetch_top_n=5`, `freshness={intent:auto|none|recent, as_of:date}`, `country`, `lang`, `include_answer=false`, `depth=1`, `providers=[]`, `budget_ms`, `budget_usd`.

```json
{
  "request_id": "…",
  "results": [{
    "url": "", "title": "", "domain": "",
    "published_at": "2026-11-02", "date_confidence": "high",
    "score": 0.0,
    "passages": [{"id": "p1", "text": "", "start": 0, "end": 0, "score": 0.0}],
    "content_hash": "sha256:…", "retrieved_at": "…", "provider": "brave_llm_context"
  }],
  "answer": null,
  "meta": {
    "provider_used": ["brave_llm_context"], "cache": "miss",
    "latency_ms": {"provider": 0, "fetch": 0, "rerank": 0, "total": 0},
    "cost_usd": 0.0, "confidence": 0.0, "conflict": false,
    "escalations": 0, "unsupported_claims": 0, "warnings": []
  }
}
```

---

## 9. HUMAN DECISIONS / BLOCKERS (agent must surface, not guess)

- H1 Brave API key; confirm plan terms permit caching/storing results, AI use, and redistribution in a managed service. Do the same check for SerpAPI.
- H2 Pricing: Brave ≈ $5/1k. Build `finance/margin.py` (inputs: cache hit rate, provider mix, fetch cost). Default recommendation: free BYO-key self-host; managed plan = pass-through cost + markup. Prit decides.
- H3 DuckDuckGo HTML scraping: demote to opt-in self-host provider; not in managed default (ToS + fragility; SerpApi litigation shows live legal risk and customers can be named).
- H4 Host CPU for cross-encoder (≥ 2 vCPU / 2 GB) — else MiniLM int8 or BM25-only.
- H5 Competitor keys: Tavily (1,000 free credits/mo — one n=300 pass per dataset consumes most of it; apply to student/startup program or stagger), TinyFish (free), Exa, Firecrawl, Parallel, Perplexity, Brave.

---

## 10. DEFINITION OF DONE

v1.0 = G0, G1, G2, G3, G6 pass AND (Tavily-basic non-inferiority on M-RET + M-AGENT SimpleQA/FreshQA OR a published honest gap with causes). v1.1 = G4, G5, G7. Apply §3 kill/pivot signal at the end of P4.

MARKETING CLAIM RULES: only numbers from raw files; every comparison row carries `as_of` + source; "Where we lose" section mandatory; no "#1", "beats", "cheaper" unless the paired test and pricing.yaml support it that day.

---

## 11. SOURCES (retrieved 2026-11-29)
- tinyfish.ai/blog/search-and-fetch-are-now-free-for-every-agent-everywhere
- tinyfish.ai/blog/reintroducing-tinyfish-products
- testingcatalog.com/tinyfish-launches-4-in-1-web-agents-api-suite-for-developers/
- keirolabs.cloud/blog/tavily-api-guide-2026 · usecarly.com/blog/tavily/ · parallel.ai/articles/tavily-alternatives
- artificialanalysis.ai/methodology/search-api · artificialanalysis.ai/agents/search-api · the-decoder.com/new-benchmark-ranks-search-apis-for-ai-agents-on-quality-cost-and-speed/
- openbenchmarks.com/web-search/best-search-apis-and-mcps-for-ai-agents · parallel.ai/articles/the-honest-2026-comparison-web-search-apis-for-ai-agents · cloro.dev/blog/best-search-api/
- pymnts.com (Exa/Firecrawl/Parallel funding) · runtimewire.com/article/exa-agent-api-web-research-launch · en.wowtale.net/2026/09/23/235198/ · venturebeat.com (Firecrawl Alexandria)
- blog.cloudflare.com/the-agentic-internet/ · searchenginejournal.com (Cloudflare Wallets)
- thenextweb.com/news/google-serpapi-dmca-scraping-lawsuit-dismissed · law360.com/articles/2548600 · dev.to/breachprotocol/google-loses-its-dmca-claim-against-a-search-scraper-il5
