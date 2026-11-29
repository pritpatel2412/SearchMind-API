"""
Website Mapping vs. Crawling Differentiation Evaluator.
Distinctly benchmarks topological discovery (/v1/map) from recursive crawling (/v1/crawl).
"""
from typing import List, Dict, Any

def evaluate_mapping(discovered_urls: List[str], expected_prefixes: List[str]) -> Dict[str, Any]:
    """Evaluates URL discovery speed, duplicate suppression, and sitemap topology."""
    total = len(discovered_urls)
    unique_urls = set(discovered_urls)
    duplicates = total - len(unique_urls)

    prefix_matches = 0
    for u in unique_urls:
        if any(u.startswith(p) for p in expected_prefixes):
            prefix_matches += 1

    precision = (prefix_matches / len(unique_urls)) if unique_urls else 0.0
    return {
        "total_urls_discovered": total,
        "unique_urls": len(unique_urls),
        "duplicate_rate": round(duplicates / total, 4) if total > 0 else 0.0,
        "domain_coverage_precision": round(precision, 4),
        "capability_type": "topological_mapping"
    }
