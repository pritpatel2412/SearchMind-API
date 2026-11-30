"""
Unified dataset loading interface for SearchMind benchmarks.
"""
import os
import json
from typing import List, Dict, Any
from benchmark.datasets.loaders.simpleqa_loader import load_simpleqa
from benchmark.datasets.loaders.freshqa_loader import load_freshqa
from benchmark.datasets.loaders.frames_loader import load_frames

def load_dataset(dataset_name: str, limit: int = None, split: str = None) -> List[Dict[str, Any]]:
    """
    Loads benchmark dataset by key:
    'simpleqa', 'freshqa', 'frames', or 'searchmind_eval_200'.
    """
    name = dataset_name.lower().strip()
    if name in ["simpleqa", "simple_qa"]:
        data = load_simpleqa(limit or 300, split=split)
    elif name in ["freshqa", "fresh_qa"]:
        data = load_freshqa(limit or 300, split=split)
    elif name in ["frames"]:
        data = load_frames(limit or 200, split=split)
    elif name in ["custom", "searchmind_eval_200", "eval_200", "all"]:
        custom_path = os.path.join(os.path.dirname(__file__), "custom", "searchmind_eval_200.json")
        if not os.path.exists(custom_path):
            raise FileNotFoundError(f"Custom dataset not found at {custom_path}")
        with open(custom_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if limit:
            data = data[:limit]
    else:
        raise ValueError(f"Unknown dataset name: '{dataset_name}'. Available: simpleqa, freshqa, frames, searchmind_eval_200")

    return data
