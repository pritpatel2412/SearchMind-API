#!/usr/bin/env python3
"""
Validates benchmark/pricing.yaml schema, required fields, and freshness.
Fails with exit code 1 if any entry is older than 45 days.
"""

import os
import sys
import yaml
from datetime import datetime, timezone, timedelta

PRICING_FILE = os.path.join(os.path.dirname(__file__), "pricing.yaml")

def validate_pricing_freshness(file_path: str = PRICING_FILE) -> bool:
    if not os.path.exists(file_path):
        print(f"ERROR: Pricing file not found at {file_path}", file=sys.stderr)
        return False

    with open(file_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not data or "providers" not in data:
        print("ERROR: Invalid pricing.yaml structure (missing 'providers')", file=sys.stderr)
        return False

    max_stale_days = data.get("metadata", {}).get("max_stale_days", 45)
    now = datetime.now(timezone.utc)
    max_delta = timedelta(days=max_stale_days)

    required_fields = ["provider", "search_per_1k_usd", "unit", "as_of", "source_url"]
    all_valid = True

    for p_id, p_info in data["providers"].items():
        for field in required_fields:
            if field not in p_info:
                print(f"ERROR: Provider '{p_id}' missing required field '{field}'", file=sys.stderr)
                all_valid = False

        as_of_str = p_info.get("as_of")
        if as_of_str:
            try:
                as_of_dt = datetime.strptime(str(as_of_str), "%Y-%m-%d").replace(tzinfo=timezone.utc)
                age = now - as_of_dt
                if age > max_delta:
                    print(
                        f"ERROR: Provider '{p_id}' pricing is stale! as_of={as_of_str} (age={age.days} days > {max_stale_days} days)",
                        file=sys.stderr
                    )
                    all_valid = False
            except ValueError as ve:
                print(f"ERROR: Invalid date format for '{p_id}': {as_of_str} ({ve})", file=sys.stderr)
                all_valid = False

    return all_valid

if __name__ == "__main__":
    is_ok = validate_pricing_freshness()
    if is_ok:
        print("SUCCESS: All competitor pricing records are valid and fresh (<= 45 days).")
        sys.exit(0)
    else:
        print("FAILURE: Pricing validation failed.", file=sys.stderr)
        sys.exit(1)
