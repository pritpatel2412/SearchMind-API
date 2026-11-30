# SearchMind UI Overhaul & Competitive Alignment — Implementation Plan

**Date**: 2026-11-30  
**Target Applications**: `frontend/developer-portal` (Customer/Developer Facing) & `frontend/admin` (Admin Facing)  
**Engineering Goal**: Bring the entire frontend into lockstep with SearchMind's 2026 positioning, Wedge 1 (Self-Hosted / BYO Keys $0), Contract v1.1 telemetry, transparent $1.00/1k search pricing, and verified benchmark metrics. Ensure all interactive flows (upgrading, coupon redemption, playground testing, key provisioning) function seamlessly end-to-end.

---

## 1. Executive Summary & Problem Diagnosis

### 1.1 Current UI Disconnects
A thorough audit of the live developer portal (`searchmind-api.vercel.app`) and local codebase reveals several discrepancies with the newly established 2026 positioning:

1. **Legacy Pricing Disconnect**:
   - The live pricing page (`Pricing.jsx`) presents legacy plans: Free Sandbox (500 lifetime credits), Developer Pro ($29/mo, 10,000 queries), and Scale Enterprise ($99/mo, 100,000 queries).
   - **Missing Core Wedge**: The foundational competitive differentiator (**Wedge 1: Self-Hosted / BYO Keys at $0 Forever, Docker Compose, 0% markup**) is not featured as a first-class tier on the pricing page.
   - **Cost Transparency Void**: SearchMind Managed's disruptive unit economics ($1.00/1k search queries vs Tavily's $8.00/1k and Exa's $7.00/1k) lack an interactive ROI/savings calculator for prospective engineering teams.
   - **Outdated Quota Allocations**: Free Sandbox is restricted to 500 lifetime queries instead of 1,000 monthly renewable queries; Developer Pro is capped at 10,000 rather than 25,000 queries with $1.00/1k overage.

2. **Playground Missing Contract v1.1 Telemetry & New Endpoints**:
   - The Playground (`Playground.jsx`) supports `/v1/search`, `/v1/extract`, `/v1/research`, and `/v1/crawl`, but lacks interactive panels for `/v1/extract/schema` (Pydantic/JSON schema extraction) and `/v1/map` (topological site mapping).
   - Results display raw JSON or parsed content without the **Contract v1.1 Telemetry HUD** (Request ID, Provider Used breakdown `brave`/`serpapi`/`ddg`, Cache Status `hit`/`miss`/`stale`, Granular Latencies `provider`/`fetch`/`rerank`/`total`, and `cost_usd`).
   - Guest visitors and users testing with self-hosted configurations encounter restrictive gating unless properly handled.

3. **Dashboard Metrics & Accrued Cost Tracking**:
   - The Developer Dashboard (`Dashboard.jsx`) tracks remaining quota against fixed caps, but lacks real-time cost accrual tracking under the $1.00/1k model ($0.50/1k for scrapes).
   - Live activity logs do not expose upstream provider attribution or latency breakdowns.

4. **Home Page & Documentation Alignment**:
   - While the 6-column comparison table was widened in Phase 0, the typewriter hero terminal and documentation examples still reflect v1.0 responses without `request_id`, `provider_used`, `cost_usd`, and latency component dictionaries.
   - Testimonial Globe and ecosystem orbits require seamless responsiveness and verification.

5. **Admin Portal User Management**:
   - `frontend/admin/src/pages/Users.jsx` only lists `free`, `starter`, `pro`, and `enterprise`, omitting `self_hosted` and using obsolete quota presets (500 / 10k / 100k).

---

## 2. Proposed Architecture & Unified State Flow

```mermaid
graph TD
    subgraph Customer Portal ["frontend/developer-portal"]
        Home["Home.jsx<br/>(Hero Typewriter, G0 Matrix, Testimonials)"]
        Pricing["Pricing.jsx<br/>(Self-Hosted BYO + Managed Tiers + Savings Slider)"]
        Playground["Playground.jsx<br/>(Contract v1.1 HUD + Schema + Map Tabs)"]
        Dashboard["Dashboard.jsx<br/>(Keys, Quota, Cost Accrual, Telemetry Feed)"]
        Docs["Docs.jsx<br/>(Contract v1.1 Schemas + SDK Snippets)"]
    end

    subgraph State & Storage ["Local / API State Synchronization"]
        AppState["App.jsx Context<br/>{ user, token, apiKey, plan }"]
        LocalStorage["Browser Storage<br/>(sm_token, sm_user, sm_api_key)"]
        BackendAPI["FastAPI Backend :8000<br/>(/v1/*, /admin/*, /auth/*)"]
    end

    subgraph Admin Portal ["frontend/admin"]
        AdminUsers["Users.jsx<br/>(self_hosted, free, pro, enterprise)"]
        AdminAnalytics["Analytics.jsx<br/>(Unit Cost & Usage Analytics)"]
        AdminCoupons["Coupons.jsx<br/>(Code Generation & Redemption Tracking)"]
    end

    Pricing -->|Instant Upgrade / Coupon| AppState
    AppState <-->|Sync| LocalStorage
    AppState <-->|REST JWT / Key| BackendAPI
    Playground -->|Execute Query + Telemetry HUD| BackendAPI
    Dashboard -->|Read Usage + Manage Keys| BackendAPI
    AdminUsers -->|Update User Tier & Limits| BackendAPI
```

---

## 3. Detailed Phase-by-Phase Implementation Plan

### Phase 1: Pricing Page Overhaul & Cost-Savings Calculator (`Pricing.jsx`)

#### 1.1 Four-Tier Architecture
We will restructure `Pricing.jsx` to feature 4 distinct tiers:
1. **Tier 0: Self-Hosted / BYO Keys ($0 Forever — Open Source)**
   - Badge: `OPEN SOURCE`
   - Price: `$0` free forever
   - Description: "Deploy on your own infrastructure with Docker Compose. Bring your own Brave, SerpAPI, or DuckDuckGo keys with zero markup."
   - Features:
     - Full source code access (MIT License)
     - `docker compose up` single-command deployment
     - Unlimited queries (governed only by your upstream keys)
     - Direct Redis & PostgreSQL local caching
     - Complete data privacy (zero logs leave your VPC)
     - Full access to `/v1/search`, `/v1/extract`, `/v1/extract/schema`, `/v1/map`
   - Primary CTA: "View GitHub Repo" (links to repo) or "Copy Docker Command"
2. **Tier 1: Free Sandbox ($0/month — Managed Cloud)**
   - Badge: `HOBBY`
   - Price: `$0`
   - Description: "Ideal for initial prototyping, integration testing, and evaluation."
   - Features:
     - 1,000 monthly search & extract queries (renewable every month)
     - 10 requests per minute rate limit
     - Full access to `/v1/search` and standard `/v1/extract`
     - Contract v1.1 response telemetry included
     - Dual-tier cache lookup (Redis + PostgreSQL)
     - Community Discord & GitHub support
   - Primary CTA: "Start for Free"
3. **Tier 2: Developer Pro ($29/month — Managed Cloud, RECOMMENDED)**
   - Badge: `STARTER` (RECOMMENDED)
   - Price: `$29/mo` ($24/mo annually, 20% discount)
   - Description: "Engineered for operational AI agents, production RAG pipelines, and scaling workloads."
   - Features:
     - 25,000 queries per month included
     - Transparent overage: **$1.00 per 1k search queries**, **$0.50 per 1k scrapes**
     - 60 requests per minute rate limit
     - Access to `/v1/extract/schema` and `/v1/map`
     - Playwright headless browser fallback
     - Priority API email support
   - Primary CTA: "Subscribe Now"
4. **Tier 3: Scale Enterprise ($99/month — Managed Cloud)**
   - Badge: `ENTERPRISE`
   - Price: `$99/mo` ($79/mo annually)
   - Description: "For high-throughput multi-agent swarms, recursive site extraction, and team deployments."
   - Features:
     - 100,000+ queries per month included
     - Volume overage: **$0.90 per 1k search queries**, **$0.45 per 1k scrapes**
     - 240+ requests per minute limit
     - Full access including `/v1/research` autonomous loops
     - Multi-tenant API key management & custom quotas
     - Dedicated residential proxy routing & custom egress
     - 99.98% Uptime SLA & dedicated Slack channel
   - Primary CTA: "Contact Enterprise" or "Upgrade Now"

#### 1.2 Interactive Volume & Cost Savings Calculator
Below the tier cards, embed an interactive slider allowing developers to specify their anticipated monthly query volume (e.g. from 10,000 to 1,000,000 queries/month) and immediately visualize cost comparisons:
- **SearchMind Self-Hosted**: **$0** (zero platform fee)
- **SearchMind Managed**: Calculated at base + $1.00/1k
- **Tavily (PAYG $0.008/credit)**: ~$8.00 per 1k (highlights up to **87.5% cost reduction**)
- **Exa**: ~$7.00 per 1k
- **Firecrawl**: ~$5.00 per 1k

#### 1.3 Upgrade Modal & Coupon Redemption Polish
- Upgrade modal handles both authenticated users (updates user state in context and triggers backend plan update) and unauthenticated users (smooth redirect to Auth with target plan preserved).
- Coupon redemption input offers instant visual feedback, clear error handling, and automatically updates the active plan badge in the header without needing a hard page refresh.

---

### Phase 2: Home Page Verification & Visual Polish (`Home.jsx`)

1. **Comparison Table Layout & Data Integrity**:
   - Verify the table renders with zero horizontal collisions on mobile, tablet, and desktop (`table-fixed min-w-[960px]`).
   - Highlight SearchMind's key advantages:
     - 3-Tier Multi-Engine Fallback (Brave + SerpAPI + DDG)
     - Sub-250ms p95 cached latency
     - Native Schema-Driven Pydantic Extraction (`/v1/extract/schema`)
     - Native Topological Domain Mapping (`/v1/map`)
     - Persistent Multi-Turn Browser Sessions (`/v1/sessions`)
     - Disruptive Pricing: **$1.00/1k queries** vs Tavily $8.00/1k, Firecrawl $5.00/1k.
2. **Hero Terminal Animation**:
   - Update typewriter sequence to display Contract v1.1 telemetry response:
     ```json
     {
       "request_id": "req_01h8q7k...",
       "query": "LangGraph multi-agent systems 2026",
       "answer": "Multi-agent architectures in LangGraph...",
       "provider_used": ["brave"],
       "cache": "miss",
       "latency_ms": { "provider": 142, "fetch": 110, "rerank": 35, "total": 298 },
       "cost_usd": 0.0010
     }
     ```
3. **Testimonial Globe Verification**:
   - Ensure the Cobe interactive WebGL globe rotates smoothly with all 10 curated developer testimonials and accurate geo-coordinates.

---

### Phase 3: Interactive Playground & Contract v1.1 HUD (`Playground.jsx`)

1. **Add Endpoints**:
   - `/v1/search` — Web search with query-conditioned highlights & answers.
   - `/v1/extract` — Web extraction to clean markdown with JS-rendering toggle.
   - `/v1/extract/schema` — Schema-driven JSON extraction conforming to user-provided JSON Schema.
   - `/v1/map` — Topological domain sitemap resolver without crawling overhead.
   - `/v1/research` — Multi-hop autonomous research loop.
   - `/v1/crawl` — Recursive domain indexer.

2. **Contract v1.1 Telemetry Heads-Up Display (HUD)**:
   - Positioned above the response output viewer:
     - **Request ID**: Monospace badge with click-to-copy.
     - **Provider Used**: Badge pill (e.g. `Brave Search`, `SerpAPI Fallback`, or `DuckDuckGo`).
     - **Cache Status**: Pill indicator with color code: `HIT` (green), `MISS` (amber), `STALE` (blue).
     - **Latency Breakdown**: Pill displaying total latency with tooltip/expansion showing `provider: Xms | fetch: Yms | rerank: Zms`.
     - **Cost USD**: Micro-badge displaying calculated cost (e.g. `$0.0010` for search).

3. **Resilient Mock/Live Fallback**:
   - When the backend API is live on `:8000`, dispatch real requests.
   - If the backend is unreachable or local development keys are absent, provide realistic simulated Contract v1.1 responses so visitors can evaluate all features without blocking.

4. **Self-Hosted & Plan Authorization**:
   - Allow users with `self_hosted`, `enterprise`, or `pro` plans unrestricted access to all endpoints.

---

### Phase 4: Developer Dashboard Quotas & Cost Tracking (`Dashboard.jsx`)

1. **Metric Cards Overhaul**:
   - **Remaining Monthly Quota**: Dynamically computed based on active plan (Free: 1,000 / Pro: 25,000 / Enterprise: 100,000 / Self-Hosted: Unlimited).
   - **Accrued Cost Meter**: Real-time dollar value calculation based on query volume ($1.00/1k search, $0.50/1k scrape).
   - **Cache Efficiency**: Percentage of queries served from Redis/Postgres hot cache (saving latency and upstream API costs).
   - **Active API Keys**: Count of provisioned keys with fast inline creation and revocation.

2. **Telemetry Activity Stream**:
   - Display the 10 most recent requests with Contract v1.1 fields: Endpoint, Target Query/URL, Latency, Upstream Provider, and Cache hit status.

---

### Phase 5: Documentation & API Reference Contract v1.1 (`Docs.jsx`)

1. **Update Endpoint Documentation**:
   - Update all cURL and Python SDK response examples to demonstrate Contract v1.1 structure:
     - `/v1/search`: Include `request_id`, `provider_used`, `cache`, `latency_ms`, and `cost_usd`.
     - `/v1/extract/schema`: Document `schema` parameter structure and typed extraction response.
     - `/v1/map`: Document domain topology exploration and link resolution.
2. **SDK & Self-Hosting Guide**:
   - Include clear `docker compose up` instructions for developers deploying SearchMind locally.

---

### Phase 6: Admin Portal Alignment (`frontend/admin`)

1. **Users Management (`Users.jsx`)**:
   - Add `self_hosted` to the plan filter tabs and edit plan modal dropdown.
   - Update preset quota caps:
     - `self_hosted`: Unlimited (or 999,999,999)
     - `free`: 1,000 monthly queries
     - `pro`: 25,000 queries
     - `enterprise`: 100,000 queries
   - Display corresponding badge colors in the user table.
2. **System Health & Analytics**:
   - Align unit cost calculation constants to $1.00/1k queries.

---

## 4. Implementation Steps & Verification Gates

| Step | Action Item | Target File(s) | Verification Criteria |
| :--- | :--- | :--- | :--- |
| **S1** | Overhaul Pricing Page | `frontend/developer-portal/src/pages/Pricing.jsx` | 4 tiers displayed, savings slider interactive, upgrade modal updates user context, coupon redemption works. |
| **S2** | Polish Home Page & Typewriter | `frontend/developer-portal/src/pages/Home.jsx` | Fixed table layout clean, Contract v1.1 typewriter sequence active, Testimonial globe verified. |
| **S3** | Enhance Playground with v1.1 HUD | `frontend/developer-portal/src/pages/Playground.jsx` | Contract v1.1 HUD visible, `/v1/extract/schema` and `/v1/map` tabs functional, fallback resilient. |
| **S4** | Update Dashboard Metrics & Costs | `frontend/developer-portal/src/pages/Dashboard.jsx` | Quotas match new plans, accrued cost tracker works, key management intact. |
| **S5** | Align Documentation Examples | `frontend/developer-portal/src/pages/Docs.jsx` | All examples include Contract v1.1 telemetry fields and self-hosted instructions. |
| **S6** | Update Admin User Management | `frontend/admin/src/pages/Users.jsx` | `self_hosted` option supported, updated quotas functional. |
| **S7** | Production Build & Gate Test | Monorepo root | `npm run build` exits 0 for both frontends, `python -m pytest` passes 44 tests, `gate.py p0` exits 0. |

---

## 5. Decision Points for User Approval

Before proceeding with the code edits, please review the following architectural decisions:
1. **Pricing Layout**: Four distinct cards on desktop (`Self-Hosted $0`, `Free Sandbox $0`, `Developer Pro $29/mo` [Recommended], `Scale Enterprise $99/mo`) plus the interactive ROI savings calculator.
2. **Telemetry HUD in Playground**: Placed directly above the output viewer showing live status of Request ID, Upstream Provider, Cache, Latency breakdown, and Cost.
3. **Simulated State in Developer Portal**: If the backend is in standalone mode or credentials are not yet saved, the UI provides realistic responses so developers and evaluators experience zero broken screens.
