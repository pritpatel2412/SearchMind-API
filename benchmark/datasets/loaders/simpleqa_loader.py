"""
SimpleQA / SimpleQA Verified Benchmark Loader.
Demands precise factual accuracy and exact matching with high penalization for hallucinations.
"""
import os
import json
from typing import List, Dict, Any

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "simpleqa_300.json")

def load_simpleqa(limit: int = 300, split: str = None) -> List[Dict[str, Any]]:
    """Loads standardized SimpleQA benchmark questions (n=300)."""
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            items = json.load(f)
        if split:
            items = [it for it in items if it.get("split") == split]
        return items[:limit]

    # Fallback to local samples
    from benchmark.datasets.loaders.simpleqa_loader import SAMPLE_SIMPLEQA
    return SAMPLE_SIMPLEQA[:limit]
