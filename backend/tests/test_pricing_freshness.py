import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from benchmark.check_pricing import validate_pricing_freshness, PRICING_FILE

def test_pricing_yaml_freshness():
    assert os.path.exists(PRICING_FILE), f"pricing.yaml must exist at {PRICING_FILE}"
    assert validate_pricing_freshness(PRICING_FILE) is True, "pricing.yaml must be fresh and adhere to required schema"
