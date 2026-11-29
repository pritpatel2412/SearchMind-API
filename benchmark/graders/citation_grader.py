"""
Citation and Source Authority Grader.
Verifies URL structure, known domain authority, and HTTPS security.
"""
from urllib.parse import urlparse
from typing import List, Dict, Any

HIGH_AUTHORITY_DOMAINS = {
    "wikipedia.org": 0.92,
    "github.com": 0.95,
    "arxiv.org": 0.98,
    "python.org": 0.99,
    "stackoverflow.com": 0.94,
    "nist.gov": 0.99,
    "nasa.gov": 0.98,
    "w3.org": 0.97,
    "nature.com": 0.98,
    "science.org": 0.98,
    "fastapi.tiangolo.com": 0.96,
    "redis.io": 0.96,
    "postgresql.org": 0.97,
    "docs.python.org": 0.99
}

def evaluate_citations(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Evaluates citation validity, HTTPS adherence, and domain authority score."""
    if not items:
        return {
            "valid_citation_rate": 0.0,
            "https_rate": 0.0,
            "mean_authority_score": 0.0,
            "total_citations": 0
        }

    valid_urls = 0
    https_count = 0
    authority_scores = []

    for it in items:
        url = it.get("url", "")
        if not url:
            continue
        try:
            parsed = urlparse(url)
            if parsed.scheme in ["http", "https"] and parsed.netloc:
                valid_urls += 1
                if parsed.scheme == "https":
                    https_count += 1
                
                domain = parsed.netloc.lower().replace("www.", "")
                score = HIGH_AUTHORITY_DOMAINS.get(domain, 0.70)
                authority_scores.append(score)
        except Exception:
            pass

    total = len(items)
    return {
        "valid_citation_rate": round(valid_urls / total, 4) if total > 0 else 0.0,
        "https_rate": round(https_count / total, 4) if total > 0 else 0.0,
        "mean_authority_score": round(sum(authority_scores) / len(authority_scores), 4) if authority_scores else 0.0,
        "total_citations": total
    }
