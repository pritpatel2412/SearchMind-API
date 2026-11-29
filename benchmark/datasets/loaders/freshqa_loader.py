"""
FreshQA Benchmark Loader.
Evaluates search freshness, fast-changing dynamic facts, and recent world developments.
"""
from typing import List, Dict, Any

SAMPLE_FRESHQA = [
    {
        "id": "fresh_001",
        "query": "Who won the Super Bowl in February 2024?",
        "gold_answer": "Kansas City Chiefs",
        "acceptable_alternatives": ["Chiefs", "Kansas City"],
        "temporal_focus": "2024-Q1"
    },
    {
        "id": "fresh_002",
        "query": "Where were the 2024 Summer Olympics hosted?",
        "gold_answer": "Paris, France",
        "acceptable_alternatives": ["Paris"],
        "temporal_focus": "2024-Q3"
    },
    {
        "id": "fresh_003",
        "query": "Who is the Prime Minister of the United Kingdom elected in 2024?",
        "gold_answer": "Keir Starmer",
        "acceptable_alternatives": ["Sir Keir Starmer"],
        "temporal_focus": "2024-Q3"
    },
    {
        "id": "fresh_004",
        "query": "What company released the Llama 3.1 405B open-weights model?",
        "gold_answer": "Meta",
        "acceptable_alternatives": ["Meta AI", "Facebook"],
        "temporal_focus": "2024-Q3"
    },
    {
        "id": "fresh_005",
        "query": "What AI chip architecture did NVIDIA announce in 2024 succeeding Hopper?",
        "gold_answer": "Blackwell",
        "acceptable_alternatives": ["NVIDIA Blackwell", "B200"],
        "temporal_focus": "2024-Q1"
    },
    {
        "id": "fresh_006",
        "query": "Who won the 2024 Nobel Prize in Chemistry for protein structure prediction?",
        "gold_answer": "David Baker, Demis Hassabis, and John Jumper",
        "acceptable_alternatives": ["Hassabis, Jumper, Baker", "AlphaFold creators"],
        "temporal_focus": "2024-Q4"
    },
    {
        "id": "fresh_007",
        "query": "What space mission completed the first commercial orbital spacewalk in 2024?",
        "gold_answer": "Polaris Dawn",
        "acceptable_alternatives": ["SpaceX Polaris Dawn"],
        "temporal_focus": "2024-Q3"
    },
    {
        "id": "fresh_008",
        "query": "What was the name of the container ship that struck the Francis Scott Key Bridge in Baltimore in 2024?",
        "gold_answer": "Dali",
        "acceptable_alternatives": ["MV Dali"],
        "temporal_focus": "2024-Q1"
    },
    {
        "id": "fresh_009",
        "query": "What flagship reasoning model did OpenAI preview in September 2024?",
        "gold_answer": "o1",
        "acceptable_alternatives": ["OpenAI o1", "Strawberry"],
        "temporal_focus": "2024-Q3"
    },
    {
        "id": "fresh_010",
        "query": "What major game won Game of the Year at The Game Awards 2023?",
        "gold_answer": "Baldur's Gate 3",
        "acceptable_alternatives": ["BG3"],
        "temporal_focus": "2023-Q4"
    }
]

def load_freshqa(limit: int = 10) -> List[Dict[str, Any]]:
    """Loads standardized FreshQA benchmark questions."""
    return SAMPLE_FRESHQA[:limit]
