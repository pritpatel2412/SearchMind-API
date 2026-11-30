"""
Unit Economics and Cost Efficiency Evaluator.
Calculates costs per 100, 1,000, 10,000 requests, token costs, and infrastructure amortizations.
Loads pricing dynamically from canonical benchmark/pricing.yaml.
"""
import os
import yaml
from typing import Dict, Any

PRICING_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "pricing.yaml"))

PROVIDER_KEY_MAP = {
    "searchmind": "searchmind_managed",
    "searchmind_a": "searchmind_self_hosted",
    "searchmind_b": "searchmind_managed",
    "tavily": "tavily",
    "tavily_basic": "tavily",
    "tavily_advanced": "tavily",
    "tinyfish": "tinyfish",
    "tinyfish_search": "tinyfish",
    "tinyfish_fetch": "tinyfish",
    "exa": "exa",
    "exa_instant": "exa",
    "exa_fast": "exa",
    "exa_auto": "exa",
    "firecrawl": "firecrawl",
    "firecrawl_search": "firecrawl",
    "brave": "brave",
    "brave_web": "brave",
    "brave_llm_context": "brave",
    "parallel": "parallel",
    "parallel_fast": "parallel",
    "parallel_basic": "parallel",
    "perplexity": "perplexity",
    "perplexity_search": "perplexity",
    "serpapi": "brave"
}

def load_canonical_pricing() -> Dict[str, Any]:
    if os.path.exists(PRICING_FILE):
        with open(PRICING_FILE, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
            return data.get("providers", {})
    return {}

def calculate_economics(provider: str, total_queries: int, success_count: int) -> Dict[str, Any]:
    """Calculates unit economics and cost per volume for a given provider from pricing.yaml."""
    catalog = load_canonical_pricing()
    canonical_key = PROVIDER_KEY_MAP.get(provider.lower().strip(), "searchmind_managed")
    p_info = catalog.get(canonical_key, {
        "search_per_1k_usd": 1.00,
        "scrape_per_1k_usd": 0.50,
        "pricing_model": "Usage-based"
    })

    rate_1k = float(p_info.get("search_per_1k_usd", 1.00))
    if provider.lower() == "tavily_advanced":
        rate_1k = 16.00  # Tavily advanced search is 2 credits ($0.016 / call)

    cost_100 = round((100 / 1000.0) * rate_1k, 4)
    cost_1k = round(rate_1k, 4)
    cost_10k = round((10000 / 1000.0) * rate_1k, 4)

    success_rate = (success_count / total_queries) if total_queries > 0 else 1.0
    cost_per_successful_search = round((rate_1k / 1000.0) / max(success_rate, 0.01), 6)

    return {
        "provider": provider,
        "rate_per_1k_search_usd": rate_1k,
        "cost_100_requests_usd": cost_100,
        "cost_1k_requests_usd": cost_1k,
        "cost_10k_requests_usd": cost_10k,
        "cost_per_successful_search_usd": cost_per_successful_search,
        "pricing_model": p_info.get("pricing_model", "Usage-based")
    }
