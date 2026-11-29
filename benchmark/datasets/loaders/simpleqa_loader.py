"""
SimpleQA / SimpleQA Verified Benchmark Loader.
Demands precise factual accuracy and exact matching with high penalization for hallucinations.
"""
from typing import List, Dict, Any

SAMPLE_SIMPLEQA = [
    {
        "id": "sqa_001",
        "query": "In what year did the Apollo 11 mission land on the Moon?",
        "gold_answer": "1969",
        "acceptable_alternatives": ["July 20, 1969", "July 1969", "1969 AD"],
        "category": "history"
    },
    {
        "id": "sqa_002",
        "query": "What is the capital city of Australia?",
        "gold_answer": "Canberra",
        "acceptable_alternatives": ["Canberra, ACT"],
        "category": "geography"
    },
    {
        "id": "sqa_003",
        "query": "What is the speed of light in vacuum in meters per second?",
        "gold_answer": "299,792,458",
        "acceptable_alternatives": ["299792458", "299792458 m/s", "approx 3x10^8 m/s"],
        "category": "physics"
    },
    {
        "id": "sqa_004",
        "query": "Who is the author of the 1813 novel Pride and Prejudice?",
        "gold_answer": "Jane Austen",
        "acceptable_alternatives": ["Jane Austin"],
        "category": "literature"
    },
    {
        "id": "sqa_005",
        "query": "What chemical element has the atomic number 1?",
        "gold_answer": "Hydrogen",
        "acceptable_alternatives": ["H"],
        "category": "chemistry"
    },
    {
        "id": "sqa_006",
        "query": "What is the largest planet in our Solar System?",
        "gold_answer": "Jupiter",
        "acceptable_alternatives": [],
        "category": "astronomy"
    },
    {
        "id": "sqa_007",
        "query": "Who developed the Python programming language?",
        "gold_answer": "Guido van Rossum",
        "acceptable_alternatives": ["van Rossum"],
        "category": "computer_science"
    },
    {
        "id": "sqa_008",
        "query": "What is the currency of Switzerland?",
        "gold_answer": "Swiss Franc",
        "acceptable_alternatives": ["CHF", "Franc"],
        "category": "economics"
    },
    {
        "id": "sqa_009",
        "query": "In what city is the headquarters of the United Nations located?",
        "gold_answer": "New York City",
        "acceptable_alternatives": ["New York", "NYC"],
        "category": "international_relations"
    },
    {
        "id": "sqa_010",
        "query": "What year was the Linux operating system kernel first released?",
        "gold_answer": "1991",
        "acceptable_alternatives": ["September 17, 1991"],
        "category": "computer_science"
    }
]

def load_simpleqa(limit: int = 10) -> List[Dict[str, Any]]:
    """Loads standardized SimpleQA benchmark questions."""
    return SAMPLE_SIMPLEQA[:limit]
