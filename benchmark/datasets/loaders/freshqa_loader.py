"""
FreshQA Benchmark Loader.
Evaluates search freshness, fast-changing dynamic facts, and recent world developments.
"""
import os
import json
from typing import List, Dict, Any

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "freshqa_300.json")

def load_freshqa(limit: int = 300, split: str = None) -> List[Dict[str, Any]]:
    """Loads standardized FreshQA benchmark questions (n=300)."""
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            items = json.load(f)
        if split:
            items = [it for it in items if it.get("split") == split]
        return items[:limit]

    return []
