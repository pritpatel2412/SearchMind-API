"""
Adapter Registry and Factory for Benchmarking.
Enforces strict variant mapping and returns clean instances.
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

from typing import Dict, Any, Callable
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

ADAPTER_FACTORIES: Dict[str, Callable[..., BaseAdapter]] = {
    # SearchMind variants
    "searchmind": lambda **kw: SearchMindAdapter(variant="a", **kw),
    "searchmind_a": lambda **kw: SearchMindAdapter(variant="a", **kw),
    "searchmind_b": lambda **kw: SearchMindAdapter(variant="b", **kw),
    # Tavily variants
    "tavily": lambda **kw: TavilyAdapter(variant="basic", **kw),
    "tavily_basic": lambda **kw: TavilyAdapter(variant="basic", **kw),
    "tavily_advanced": lambda **kw: TavilyAdapter(variant="advanced", **kw),
    # TinyFish variants
    "tinyfish": lambda **kw: TinyFishAdapter(variant="search", **kw),
    "tinyfish_search": lambda **kw: TinyFishAdapter(variant="search", **kw),
    "tinyfish_fetch": lambda **kw: TinyFishAdapter(variant="fetch", **kw),
    # Exa variants
    "exa": lambda **kw: ExaAdapter(variant="instant", **kw),
    "exa_instant": lambda **kw: ExaAdapter(variant="instant", **kw),
    "exa_fast": lambda **kw: ExaAdapter(variant="fast", **kw),
    "exa_auto": lambda **kw: ExaAdapter(variant="auto", **kw),
    # Firecrawl variants
    "firecrawl": lambda **kw: FirecrawlAdapter(variant="search", **kw),
    "firecrawl_search": lambda **kw: FirecrawlAdapter(variant="search", **kw),
    # Brave variants
    "brave": lambda **kw: BraveAdapter(variant="web", **kw),
    "brave_web": lambda **kw: BraveAdapter(variant="web", **kw),
    "brave_llm_context": lambda **kw: BraveAdapter(variant="llm_context", **kw),
    # SerpAPI
    "serpapi": lambda **kw: SerpApiAdapter(**kw),
    # Parallel variants
    "parallel": lambda **kw: ParallelAdapter(variant="fast", **kw),
    "parallel_fast": lambda **kw: ParallelAdapter(variant="fast", **kw),
    "parallel_basic": lambda **kw: ParallelAdapter(variant="basic", **kw),
    # Perplexity variants
    "perplexity": lambda **kw: PerplexityAdapter(variant="search", **kw),
    "perplexity_search": lambda **kw: PerplexityAdapter(variant="search", **kw),
}

def get_adapter(provider_name: str, **kwargs) -> BaseAdapter:
    """Returns an instantiated adapter for the specified provider or variant."""
    key = provider_name.lower().strip()
    if key not in ADAPTER_FACTORIES:
        raise ValueError(f"Unknown provider '{provider_name}'. Available: {sorted(list(ADAPTER_FACTORIES.keys()))}")
    return ADAPTER_FACTORIES[key](**kwargs)

def get_all_adapters() -> Dict[str, BaseAdapter]:
    """Returns instances of all registered canonical adapters."""
    return {name: factory() for name, factory in ADAPTER_FACTORIES.items()}
