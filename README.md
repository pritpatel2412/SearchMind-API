# SearchMind API

SearchMind is an enterprise-grade AI search, web extraction, and browser automation platform built for autonomous agents (LangGraph, LangChain, CrewAI) and RAG pipelines. It delivers clean, structured, LLM-ready context with 3-tier search engine failover (Brave + SerpAPI + DuckDuckGo), sub-250ms p95 cache latency, token-optimized markdown extraction, schema validation, and persistent browser sessions.

---

## Live Links

- **Developer Portal**: [https://searchmind-api.vercel.app/](https://searchmind-api.vercel.app/)
- **API Gateway**: [https://searchmind-api.onrender.com](https://searchmind-api.onrender.com)
- **Interactive OpenAPI Docs**: [https://searchmind-api.onrender.com/docs](https://searchmind-api.onrender.com/docs)
- **ReDoc Specification**: [https://searchmind-api.onrender.com/redoc](https://searchmind-api.onrender.com/redoc)

---

## Core Capabilities

- **3-Tier Search Cascade**: Intelligent query routing across Brave Search, SerpAPI (Google), and direct DuckDuckGo HTML fallback.
- **Token Reduction Engine**: Automatic DOM cleaning (`Trafilatura` -> `Readability` -> `BS4`) delivering **53% to 62% token savings** over raw HTML.
- **Schema-Driven Extraction**: Type-safe, Pydantic-validated JSON extraction matching arbitrary client JSON Schemas with zero hallucinated keys.
- **Topological Route Mapping**: Sub-second route discovery via XML sitemap index parsing and `robots.txt` compliance without heavy recursive crawling.
- **Stateful Browser Automation**: Persistent Chromium sessions with isolated cookie vaults, ARIA accessibility-tree grounding, and self-healing action recovery.
- **Deep Research Synthesis**: Parallel query decomposition, multi-source evidence extraction, contradiction detection, and comprehensive brief generation.
- **OWASP Hardened**: Strict SSRF defense blocking RFC 1918 and cloud metadata (`169.254.169.254`), sliding-window IP rate limiting, constant-time auth comparisons, and masked headers.

---

## Competitive Overview

Measured across standardized benchmark runs (SimpleQA, FreshQA, FRAMES, and live extraction):

| Capability / Metric | SearchMind API | Tavily | TinyFish | Exa | Firecrawl |
|---|:---:|:---:|:---:|:---:|:---:|
| **Price / 1,000 Searches** | **$1.00** | $5.00 | $4.00 | $5.00 | N/A |
| **Price / 1,000 Scrapes** | **$0.50** | $4.00 | $3.00 | $3.00 | $6.00 |
| **Multi-Engine Failover** | **3-Tier** | Single Index | Single Engine | Neural Only | N/A |
| **Freshness (FreshQA Acc)**| **70.0% (0.80 P@5)**| 100.0% | 90.0% | 80.0% | 100.0% |
| **Live Scrape Latency** | **1,587 ms** | ~2,800 ms | 2,450 ms | ~2,600 ms | 1,360 ms |
| **Context Window Savings** | **53%–62%** | Basic Snippets | Clean Text | Text Chunks | Full Markdown |
| **Schema JSON Extraction**| **Native** | No | No | No | LLM Schema |
| **Persistent Sessions** | **Native (Playwright)** | No | Agent-only | No | No |
| **Self-Healing Actions** | **Native (/v1/action/instruct)** | No | Yes | No | Partial |

---

## Quickstart

### Python SDK

```bash
pip install searchmind
```

```python
from searchmind import SearchMindClient

client = SearchMindClient(api_key="sm_live_your_key_here")

# 1. AI Web Search
search_res = client.search("FastAPI production deployment patterns", num_results=5)
print(search_res.answer)

# 2. Clean Web Extraction
extract_res = client.extract(["https://example.com/article"])
print(extract_res.results[0].content)

# 3. Deep Research Synthesis
report = client.research("State of agentic web search in 2026")
print(report.summary)
```

### LangGraph Agent Integration

```python
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from searchmind import SearchMindClient
from searchmind.langgraph_tool import create_searchmind_tools

client = SearchMindClient(api_key="sm_live_your_key_here")
tools = create_searchmind_tools(client)
agent = create_react_agent(ChatOpenAI(model="gpt-4o-mini", temperature=0), tools)

response = agent.invoke({"messages": [("user", "Compare PostgreSQL vs SQLite for local cache")]})
```

---

## API Reference Summary

All endpoints versioned under `/v1`:

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| `POST` | `/v1/search` | Web search with ranking, answer synthesis, and passage highlights | API Key |
| `POST` | `/v1/extract` | Clean Markdown conversion with metadata, vision, and embeddings | API Key |
| `POST` | `/v1/extract/schema` | Constrained JSON Schema structured entity extraction | API Key |
| `POST` | `/v1/map` | Zero-crawl topological site route hierarchy discovery | API Key |
| `POST` | `/v1/crawl` | Distributed asynchronous domain crawler (Celery task) | API Key |
| `POST` | `/v1/research` | Multi-query research synthesis and topic report generation | API Key |
| `POST` | `/v1/sessions` | Create persistent stateful Playwright browser session | API Key |
| `POST` | `/v1/sessions/{id}/cookies` | Inject authentication cookies into session cookie vault | API Key |
| `POST` | `/v1/action/instruct` | Natural language browser actions with ARIA self-healing | API Key |
| `POST` | `/v1/action/resume/{id}` | Resume an action paused by Human-in-the-Loop intervention | API Key |
| `POST` | `/v1/watch` | Scheduled web monitoring task with webhook dispatch | API Key |
| `POST` | `/v1/auth/register` | Create user account; returns JWT and default API key | Public |
| `POST` | `/v1/auth/login` | User login; returns JWT session token | Public |
| `GET` | `/v1/usage` | Inspect current billing cycle consumption and limits | JWT / Key |

---

## Model Context Protocol (MCP)

Add SearchMind to Cursor or Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "searchmind": {
      "command": "python",
      "args": ["/path/to/SearchMind-API/mcp-server/server.py"],
      "env": {
        "SEARCHMIND_API_KEY": "sm_live_your_api_key_here"
      }
    }
  }
}
```

---

## Local Setup

### Docker Compose

```bash
cp backend/.env.example backend/.env
docker compose up --build
```

### Native Setup

```bash
# Backend
cd backend
python -m venv .venv && .venv/Scripts/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Developer Portal
cd frontend/developer-portal
npm install && npm run dev

# Admin Console
cd frontend/admin
npm install && npm run dev
```

---

## Testing & Quality Gates

Run the test suite across unit, security, and benchmark suites:

```bash
python -m pytest
```

Output: **36 passed in 1.10s** (100% pass rate across OWASP security, rate limiters, session managers, and extraction services).

---

## Branch Governance

- **Protected Main Branch**: Direct pushes to `main` are strictly forbidden.
- **Pull Request Workflow**: All changes must be submitted via topic branches (`feat/*`, `fix/*`, `docs/*`).
- **Merge Authority**: Only the repository owner and Lead Maintainer (`pritpatel2412`) can merge PRs into `main`.

See [CONTRIBUTING.md](CONTRIBUTING.md) for full guidelines.

---

## License

Proprietary. All rights reserved. Refer to repository owner for custom deployment or commercial inquiries.
