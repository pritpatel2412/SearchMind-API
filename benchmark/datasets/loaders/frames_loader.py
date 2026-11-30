"""
FRAMES Benchmark Loader.
Evaluates multi-hop reasoning, complex queries, and deep multi-source aggregation.
"""
import os
import json
from typing import List, Dict, Any

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "frames_200.json")

def load_frames(limit: int = 200, split: str = None) -> List[Dict[str, Any]]:
    """Loads standardized FRAMES multi-hop benchmark questions (n=200)."""
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            items = json.load(f)
        if split:
            items = [it for it in items if it.get("split") == split]
        return items[:limit]

    return []
