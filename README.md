# SearchMind API

> Open-source, self-hostable, verifiable web layer for AI agents — bring your own provider keys, get evidence receipts, and run reproducible benchmarks.

[![CI Status](https://github.com/pritpatel2412/SearchMind-API/actions/workflows/ci.yml/badge.svg)](https://github.com/pritpatel2412/SearchMind-API/actions)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-blue)](https://www.python.org/)

---

## Live Deployments & Documentation

- **Developer Portal**: [searchmind-api.vercel.app](https://searchmind-api.vercel.app/)
- **API Gateway**: [searchmind-api.onrender.com](https://searchmind-api.onrender.com)
- **OpenAPI Documentation**: [searchmind-api.onrender.com/docs](https://searchmind-api.onrender.com/docs)
- **Benchmark Ledger & Audit**: [`docs/AUDIT.md`](docs/AUDIT.md)

---

## Competitive Pricing & Capabilities (Verified 2026-11-29)

Canonical rates tracked in [`benchmark/pricing.yaml`](benchmark/pricing.yaml):

| Capability / Metric | SearchMind API | Tavily | TinyFish | Exa | Firecrawl |
|---|:---:|:---:|:---:|:---:|:---:|
| **Price / 1,000 Searches** | **$1.00** *(BYO: $0)* | ~$8.00 (PAYG) | $0.00 (Free Tier) | ~$7.00 | $5.00 |
| **Price / 1,000 Scrapes** | **$0.50** *(BYO: $0)* | ~$8.00 | $0.00 (Free Tier) | ~$3.00 | $6.00 |
| **Multi-Engine Failover** | **3-Tier Cascade** | Single Provider | Single Engine | Neural Only | Scraping + Alexandria |
| **Schema JSON Extraction**| **Native (/v1/extract/schema)** | No | No | Exa Agent | LLM Schema |
| **Topological Site Mapping**| **Native (/v1/map)** | Map/Crawl | No | No | /map |
| **Persistent Sessions** | **Native (/v1/sessions)** | Stateless | TinyBrowser | Stateless | Stateless |
| **Self-Healing Actions** | **Native (/v1/action/instruct)** | No | Yes | No | Partial |
| **Deployment Model** | **Self-Host & Cloud** | Cloud Only | Cloud Only | Cloud Only | Self-Host & Cloud |

---

## Quickstart

### 1. Docker Compose (Self-Hosted)

```bash
git clone https://github.com/pritpatel2412/SearchMind-API.git
cd SearchMind-API
cp backend/.env.example backend/.env
docker compose up -d
```

### 2. Python SDK

```python
from searchmind import SearchMindClient

client = SearchMindClient(api_key="sm_live_your_key_here")

# Structured AI search with provider attribution & latency breakdown
res = client.search("FastAPI production deployment patterns", num_results=5)
print(f"Provider: {res.provider_used} | Cost: ${res.cost_usd} | Status: {res.status}")
for item in res.results:
    print(f"- {item.title}: {item.url}")
```

### 3. LangGraph / LangChain Integration

```python
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from searchmind import SearchMindClient
from searchmind.langgraph_tool import create_searchmind_tools

client = SearchMindClient(api_key="sm_live_your_key_here")
tools = create_searchmind_tools(client)
agent = create_react_agent(ChatOpenAI(model="gpt-4o-mini", temperature=0), tools)

response = agent.invoke({"messages": [("user", "Summarize latest 2026 AI agent frameworks")]})
```

---

## Core API Endpoints (`/v1`)

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/v1/search` | Web search with provider attribution, ranking, and metadata |
| `POST` | `/v1/extract` | Clean Markdown conversion with vision and schema extraction |
| `POST` | `/v1/extract/schema` | Type-safe JSON Schema constrained extraction |
| `POST` | `/v1/map` | Zero-crawl topological sitemap and route discovery |
| `POST` | `/v1/sessions` | Persistent stateful Playwright browser session management |
| `POST` | `/v1/action/instruct` | Grounded DOM actions with ARIA accessibility self-healing |
| `POST` | `/v1/research` | Multi-query research synthesis and topic brief generation |
| `GET` | `/v1/usage` | Consumption inspection and per-call cost tracking |

---

## Reproducible Benchmarks & Verification

SearchMind enforces strict reproducibility: every published metric is derived directly from raw JSONL outputs in `benchmark/results/`.

```bash
# Run unit and security tests
pytest -q

# Run Phase Gate verification
python -m benchmark.gate p0
```

---

## Contributing & Governance

All contributions require passing tests and gate verifications. PRs must branch from `main` and satisfy CI security and regression checks.

Refer to [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.
