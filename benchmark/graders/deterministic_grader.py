"""
Deterministic Evaluation and Statistical Metrics Engine.
Computes P@k, Recall@k, MRR, NDCG@10, Duplicate Rate, and Wilson Confidence Intervals.
Uses pure standard library math for rock-solid reproducibility.
"""
import math
import re
from typing import List, Dict, Any, Tuple
from urllib.parse import urlparse

def tokenize(text: str) -> List[str]:
    """Basic lowercased alphanumeric tokenizer."""
    return re.findall(r"[a-z0-9]+", text.lower())

def calculate_precision_at_k(items: List[Dict[str, Any]], gold_keywords: str, k: int = 5) -> float:
    """Calculates precision at rank k based on keyword presence."""
    if not items or k <= 0:
        return 0.0
    slice_items = items[:k]
    key_tokens = set(tokenize(gold_keywords))
    if not key_tokens:
        return 0.0

    relevant_count = 0
    for it in slice_items:
        text = f"{it.get('title', '')} {it.get('snippet', '')} {it.get('content', '')}".lower()
        item_tokens = set(tokenize(text))
        if key_tokens & item_tokens:
            relevant_count += 1

    return relevant_count / min(len(slice_items), k)

def calculate_mrr(items: List[Dict[str, Any]], gold_answer: str) -> float:
    """Calculates Mean Reciprocal Rank (1 / first_relevant_rank)."""
    if not items or not gold_answer:
        return 0.0
    target = gold_answer.lower().strip()
    target_tokens = set(tokenize(target))

    for rank, it in enumerate(items, 1):
        text = f"{it.get('title', '')} {it.get('snippet', '')} {it.get('content', '')}".lower()
        if target in text or (target_tokens and target_tokens.issubset(set(tokenize(text)))):
            return 1.0 / rank
    return 0.0

def calculate_ndcg_at_10(items: List[Dict[str, Any]], gold_answer: str, k: int = 10) -> float:
    """Calculates Normalized Discounted Cumulative Gain at k."""
    if not items:
        return 0.0
    target = gold_answer.lower().strip()
    target_tokens = set(tokenize(target))

    dcg = 0.0
    relevance_scores = []
    for i, it in enumerate(items[:k]):
        text = f"{it.get('title', '')} {it.get('snippet', '')} {it.get('content', '')}".lower()
        if target in text:
            rel = 2.0
        elif target_tokens and (target_tokens & set(tokenize(text))):
            rel = 1.0
        else:
            rel = 0.0
        relevance_scores.append(rel)
        dcg += (2**rel - 1) / math.log2(i + 2)

    ideal_scores = sorted(relevance_scores, reverse=True)
    idcg = sum((2**rel - 1) / math.log2(i + 2) for i, rel in enumerate(ideal_scores))
    if idcg == 0.0:
        return 0.0
    return dcg / idcg

def calculate_duplicate_rate(items: List[Dict[str, Any]]) -> float:
    """Calculates the proportion of duplicate URLs in the result set."""
    if not items:
        return 0.0
    urls = [it.get("url", "").strip().lower() for it in items if it.get("url")]
    if not urls:
        return 0.0
    unique_count = len(set(urls))
    return (len(urls) - unique_count) / len(urls)

def calculate_domain_diversity(items: List[Dict[str, Any]]) -> float:
    """Calculates the ratio of unique domains to total valid results."""
    if not items:
        return 0.0
    domains = set()
    total = 0
    for it in items:
        url = it.get("url", "")
        if url:
            domain = urlparse(url).netloc.lower()
            if domain:
                domains.add(domain)
                total += 1
    if total == 0:
        return 0.0
    return len(domains) / total

def wilson_score_interval(successes: int, total: int, confidence: float = 0.95) -> Tuple[float, float, float]:
    """
    Calculates Wilson score interval for binomial proportions.
    Returns: (point_estimate, lower_bound, upper_bound)
    """
    if total == 0:
        return 0.0, 0.0, 0.0
    z = 1.96 if confidence == 0.95 else 2.576 # 95% or 99%
    p = successes / total
    denominator = 1 + z**2 / total
    centre_adjusted_probability = p + z**2 / (2 * total)
    adjusted_standard_deviation = math.sqrt((p * (1 - p) + z**2 / (4 * total)) / total)
    
    lower_bound = (centre_adjusted_probability - z * adjusted_standard_deviation) / denominator
    upper_bound = (centre_adjusted_probability + z * adjusted_standard_deviation) / denominator
    return p, max(0.0, lower_bound), min(1.0, upper_bound)
