"""
Unit Economics and Cost Efficiency Evaluator.
Calculates costs per 100, 1,000, 10,000 requests, token costs, and infrastructure amortizations.
"""
from typing import Dict, Any

PROVIDER_PRICING_CATALOG = {
    "searchmind": {
        "search_per_1k": 1.00,
        "extract_per_1k": 0.50,
        "schema_per_1k": 1.50,
        "action_per_1k": 2.00,
        "free_tier_credits": 500
    },
    "tavily": {
        "search_per_1k": 5.00,
        "extract_per_1k": 4.00,
        "schema_per_1k": 8.00,
        "action_per_1k": 10.00,
        "free_tier_credits": 1000
    },
    "tinyfish": {
        "search_per_1k": 4.00,
        "extract_per_1k": 3.00,
        "schema_per_1k": 6.00,
        "action_per_1k": 5.00,
        "free_tier_credits": 500
    },
    "exa": {
        "search_per_1k": 5.00,
        "extract_per_1k": 3.00,
        "schema_per_1k": 8.00,
        "action_per_1k": 10.00,
        "free_tier_credits": 1000
    },
    "firecrawl": {
        "search_per_1k": 0.00,
        "extract_per_1k": 6.00,
        "schema_per_1k": 7.00,
        "action_per_1k": 8.00,
        "free_tier_credits": 500
    },
    "brave": {
        "search_per_1k": 3.00,
        "extract_per_1k": 0.00,
        "schema_per_1k": 0.00,
        "action_per_1k": 0.00,
        "free_tier_credits": 2000
    },
    "serpapi": {
        "search_per_1k": 15.00,
        "extract_per_1k": 0.00,
        "schema_per_1k": 0.00,
        "action_per_1k": 0.00,
        "free_tier_credits": 100
    },
    "parallel": {
        "search_per_1k": 4.50,
        "extract_per_1k": 3.50,
        "schema_per_1k": 6.00,
        "action_per_1k": 5.00,
        "free_tier_credits": 500
    },
    "perplexity": {
        "search_per_1k": 5.00,
        "extract_per_1k": 5.00,
        "schema_per_1k": 5.00,
        "action_per_1k": 10.00,
        "free_tier_credits": 0
    }
}

def calculate_economics(provider: str, total_queries: int, success_count: int) -> Dict[str, Any]:
    """Calculates unit economics and cost per volume for a given provider."""
    p_info = PROVIDER_PRICING_CATALOG.get(provider.lower(), PROVIDER_PRICING_CATALOG["searchmind"])
    rate_1k = p_info["search_per_1k"]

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
        "free_tier_credits": p_info["free_tier_credits"]
    }
