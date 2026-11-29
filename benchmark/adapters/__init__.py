"""
Adapter Registry and Factory for Benchmarking.
"""
import os
try:
    from dotenv import load_dotenv
    benchmark_env = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
    if os.path.exists(benchmark_env):
        load_dotenv(benchmark_env)
    else:
        load_dotenv()
except ImportError:
    pass

from typing import Dict, Type
from benchmark.adapters.base import BaseAdapter
from benchmark.adapters.searchmind import SearchMindAdapter
from benchmark.adapters.tavily import TavilyAdapter
from benchmark.adapters.tinyfish import TinyFishAdapter
from benchmark.adapters.exa import ExaAdapter
from benchmark.adapters.firecrawl import FirecrawlAdapter
from benchmark.adapters.brave import BraveAdapter
from benchmark.adapters.serpapi import SerpApiAdapter
from benchmark.adapters.parallel import ParallelAdapter
from benchmark.adapters.perplexity import PerplexityAdapter

ADAPTER_MAP: Dict[str, Type[BaseAdapter]] = {
    "searchmind": SearchMindAdapter,
    "tavily": TavilyAdapter,
    "tinyfish": TinyFishAdapter,
    "exa": ExaAdapter,
    "firecrawl": FirecrawlAdapter,
    "brave": BraveAdapter,
    "serpapi": SerpApiAdapter,
    "parallel": ParallelAdapter,
    "perplexity": PerplexityAdapter,
}

def get_adapter(provider_name: str, **kwargs) -> BaseAdapter:
    """Returns an instantiated adapter for the specified provider."""
    key = provider_name.lower().strip()
    if key not in ADAPTER_MAP:
        raise ValueError(f"Unknown provider '{provider_name}'. Available: {list(ADAPTER_MAP.keys())}")
    return ADAPTER_MAP[key](**kwargs)

def get_all_adapters() -> Dict[str, BaseAdapter]:
    """Returns instances of all registered adapters."""
    return {name: cls() for name, cls in ADAPTER_MAP.items()}
