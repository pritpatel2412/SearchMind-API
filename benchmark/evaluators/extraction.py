"""
Web Content Extraction and Token Efficiency Evaluator.
Measures content retention, boilerplate stripping, and token reduction percentage.
"""
import re
from typing import Dict, Any

def evaluate_extraction_quality(raw_html: str, extracted_markdown: str) -> Dict[str, Any]:
    """
    Computes extraction metrics:
    - Token efficiency / reduction ratio
    - Boilerplate elimination
    - Markdown structure preservation (headings, lists, links)
    """
    raw_len = len(raw_html)
    clean_len = len(extracted_markdown)

    # Reduction ratio
    reduction_pct = max(0.0, (raw_len - clean_len) / raw_len * 100.0) if raw_len > 0 else 0.0

    # Boilerplate detection (presence of nav/footer/script remnants)
    has_script_residue = bool(re.search(r"<(script|style|nav|footer)[^>]*>", extracted_markdown, re.I))
    has_html_tags = bool(re.search(r"<[a-z/][^>]*>", extracted_markdown, re.I))

    # Markdown structure markers
    has_headings = bool(re.search(r"^#{1,6}\s+", extracted_markdown, re.M))
    has_code_blocks = "```" in extracted_markdown or "`" in extracted_markdown
    has_bullet_points = bool(re.search(r"^\s*[-*+]\s+", extracted_markdown, re.M))

    return {
        "raw_characters": raw_len,
        "extracted_characters": clean_len,
        "token_reduction_percentage": round(reduction_pct, 2),
        "has_script_residue": has_script_residue,
        "has_html_tags": has_html_tags,
        "has_headings": has_headings,
        "has_code_blocks": has_code_blocks,
        "has_bullet_points": has_bullet_points,
        "is_clean_markdown": not has_script_residue and clean_len > 100
    }
