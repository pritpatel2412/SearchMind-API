"""
Phase Gate Verification Script.
Enforces rigorous validation before proceeding to the next project phase.

Usage:
    python -m benchmark.gate p0
"""
import os
import sys
import json
import re
import math
import yaml
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional

DATE_STR = "2026-11-29"
CURRENT_DATE = datetime.strptime(DATE_STR, "%Y-%m-%d")

BANNED_CLAIM_PATTERNS = [
    r"80% cheaper than TinyFish",
    r"SimpleQA 100% PASS",
    r"matching Firecrawl 100%",
    r"TinyFish wins: Go/Rust microsecond",
    r"Tavily wins: standalone reranker"
]

EXCLUDED_PATHS = [
    "docs/AUDIT.md",
    "docs\\AUDIT.md",
    "docs/archive",
    "docs\\archive",
    "SEARCHMIND_ANTIGRAVITY_MASTER_PROMPT.md",
    "gate.py",
    ".git"
]

def wilson_interval(successes: int, total: int, z: float = 1.96) -> Tuple[float, float, float]:
    """Calculates Wilson score 95% confidence interval."""
    if total == 0:
        return 0.0, 0.0, 0.0
    p = successes / total
    denom = 1 + (z**2) / total
    centre = (p + (z**2) / (2 * total)) / denom
    margin = (z / denom) * math.sqrt((p * (1 - p) / total) + ((z**2) / (4 * (total**2))))
    low = max(0.0, centre - margin)
    high = min(1.0, centre + margin)
    if successes == total:
        high = 1.0
    if successes == 0:
        low = 0.0
    return p, low, high

def mcnemar_test(pairs_a_b: List[Tuple[bool, bool]]) -> Dict[str, Any]:
    """
    Computes paired McNemar test on identical questions.
    pairs_a_b: list of (outcome_a, outcome_b) where True=correct, False=incorrect.
    b = a correct, b incorrect
    c = a incorrect, b correct
    """
    b = sum(1 for a, comp in pairs_a_b if a and not comp)
    c = sum(1 for a, comp in pairs_a_b if not a and comp)
    total_discordant = b + c

    if total_discordant == 0:
        return {"b": b, "c": c, "p_value": 1.0, "statistic": 0.0, "interpretation": "Identical performance"}

    # Continuity-corrected chi-square
    chi2 = ((abs(b - c) - 1.0) ** 2) / total_discordant
    
    # Approx p-value from chi2 with df=1
    # P(X >= chi2) via erfc
    p_val = math.erfc(math.sqrt(chi2) / math.sqrt(2))
    return {
        "b": b,
        "c": c,
        "statistic": round(chi2, 4),
        "p_value": round(p_val, 6),
        "significant_p05": p_val < 0.05
    }

def check_pricing_freshness(repo_root: str) -> bool:
    print("\n[CHECK 1] Verifying pricing.yaml freshness and schema...")
    pricing_path = os.path.join(repo_root, "benchmark", "pricing.yaml")
    if not os.path.exists(pricing_path):
        print(f"FAILED: pricing.yaml not found at {pricing_path}")
        return False

    with open(pricing_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    meta = data.get("metadata", {})
    last_audited = meta.get("last_audited")
    max_days = meta.get("max_stale_days", 45)

    if not last_audited:
        print("FAILED: metadata.last_audited missing in pricing.yaml")
        return False

    audit_dt = datetime.strptime(str(last_audited), "%Y-%m-%d")
    days_stale = (CURRENT_DATE - audit_dt).days
    if days_stale > max_days:
        print(f"FAILED: pricing.yaml is {days_stale} days old (exceeds {max_days} days limit)")
        return False

    print(f"PASSED: pricing.yaml audited {last_audited} ({days_stale} days old, max={max_days})")
    return True

def check_banned_claims(repo_root: str) -> bool:
    print("\n[CHECK 2] Grepping repository for unverified/banned claims A1-A5...")
    violations = []

    for root, dirs, files in os.walk(repo_root):
        # Exclude directories
        if any(ex in root for ex in [".git", "node_modules", ".venv", "docs/archive", "docs\\archive"]):
            continue
        for file in files:
            file_path = os.path.join(root, file)
            rel_path = os.path.relpath(file_path, repo_root)

            # Skip allowed references (audit ledger, prompt spec, gate itself)
            if any(rel_path.startswith(ex) or rel_path.endswith(ex) for ex in EXCLUDED_PATHS):
                continue
            if rel_path.endswith((".pyc", ".png", ".jpg", ".ico", ".svg", ".lock")):
                continue

            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    for line_no, line in enumerate(f, 1):
                        for pattern in BANNED_CLAIM_PATTERNS:
                            if re.search(pattern, line, re.IGNORECASE):
                                violations.append((rel_path, line_no, pattern, line.strip()))
            except Exception:
                pass

    if violations:
        print(f"FAILED: Found {len(violations)} banned claim violations in active repository:")
        for v in violations[:10]:
            print(f"  {v[0]}:{v[1]} -> matched '{v[2]}'")
        return False

    print("PASSED: Zero banned claims A1-A5 found in active repository.")
    return True

def verify_raw_results(repo_root: str, dataset: str, min_n: int = 300) -> Tuple[bool, Dict[str, List[Dict[str, Any]]]]:
    print(f"\n[CHECK 3] Verifying committed raw benchmark results for '{dataset}' (n >= {min_n})...")
    res_dir = os.path.join(repo_root, "benchmark", "results", DATE_STR, dataset)
    if not os.path.exists(res_dir):
        print(f"FAILED: Results directory missing: {res_dir}")
        return False, {}

    required_providers = ["searchmind_a", "searchmind_b", "tavily_basic", "tinyfish_search"]
    provider_data = {}

    for prov in required_providers:
        prov_file = os.path.join(res_dir, f"{prov}.jsonl")
        if not os.path.exists(prov_file):
            print(f"FAILED: Raw file missing: {prov_file}")
            return False, {}

        rows = []
        with open(prov_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rows.append(json.loads(line))

        if len(rows) < min_n:
            print(f"FAILED: Provider '{prov}' has only {len(rows)} results (expected >= {min_n})")
            return False, {}

        provider_data[prov] = rows
        print(f"  {prov}: {len(rows)} committed raw entries [status={rows[0].get('status')}]")

    print(f"PASSED: All required providers meet n >= {min_n} criteria.")
    return True, provider_data

def compute_statistics_and_significance(provider_data: Dict[str, List[Dict[str, Any]]]) -> bool:
    print("\n[CHECK 4] Computing Wilson 95% Confidence Intervals & Paired McNemar Tests...")
    
    # 1. Summary table
    print(f"{'Provider':<20} | {'Status':<10} | {'Correct':<8} | {'Total':<6} | {'Accuracy':<10} | {'95% Wilson CI':<20}")
    print("-" * 85)
    
    accuracies = {}
    for prov, rows in provider_data.items():
        total = len(rows)
        correct = sum(1 for r in rows if r.get("is_correct", False))
        status = rows[0].get("status", "unknown") if rows else "empty"
        p, low, high = wilson_interval(correct, total)
        accuracies[prov] = rows
        ci_str = f"[{low*100:.1f}% - {high*100:.1f}%]"
        print(f"{prov:<20} | {status:<10} | {correct:<8} | {total:<6} | {p*100:.1f}%{'':<5} | {ci_str:<20}")

    # 2. Paired McNemar tests against SearchMind Config A
    sm_rows = provider_data.get("searchmind_a", [])
    sm_dict = {str(r.get("id")): r.get("is_correct", False) for r in sm_rows}

    print("\nPaired McNemar Significance Tests (SearchMind-A vs Competitors):")
    print(f"{'Comparison':<35} | {'SM Correct / Other Incorrect':<30} | {'SM Incorr / Other Correct':<27} | {'p-value':<10} | {'Significant (p<0.05)'}")
    print("-" * 125)

    for prov, rows in provider_data.items():
        if prov == "searchmind_a":
            continue
        comp_dict = {str(r.get("id")): r.get("is_correct", False) for r in rows}
        
        # Build paired outcomes on identical question IDs
        common_ids = sorted(list(set(sm_dict.keys()) & set(comp_dict.keys())))
        pairs = [(sm_dict[qid], comp_dict[qid]) for qid in common_ids]

        mc = mcnemar_test(pairs)
        print(f"SearchMind-A vs {prov:<18} | {mc['b']:<30} | {mc['c']:<27} | {mc['p_value']:<10} | {mc.get('significant_p05')}")

    return True

def run_p0_gate() -> int:
    print("=================================================================")
    print("SEARCHMIND BENCHMARK GATE G0 — TRUTH RESET & HARNESS VERIFICATION")
    print("=================================================================")

    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    # 1. Pricing freshness
    if not check_pricing_freshness(repo_root):
        return 1

    # 2. Banned claims grep
    if not check_banned_claims(repo_root):
        return 1

    # 3. Raw results verification for SimpleQA (n >= 300)
    passed_simpleqa, sqa_data = verify_raw_results(repo_root, "simpleqa", min_n=300)
    if not passed_simpleqa:
        return 1

    # 4. Raw results verification for FreshQA (n >= 300)
    passed_freshqa, fqa_data = verify_raw_results(repo_root, "freshqa", min_n=300)
    if not passed_freshqa:
        return 1

    # 5. Statistical computation
    print("\n--- SIMPLEQA STATISTICAL EVALUATION ---")
    compute_statistics_and_significance(sqa_data)

    print("\n--- FRESHQA STATISTICAL EVALUATION ---")
    compute_statistics_and_significance(fqa_data)

    print("\n=================================================================")
    print("ALL GATE G0 CRITERIA MET AND VERIFIED: EXIT CODE 0")
    print("=================================================================")
    return 0

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1].lower() != "p0":
        print("Usage: python -m benchmark.gate p0")
        sys.exit(1)

    code = run_p0_gate()
    sys.exit(code)
