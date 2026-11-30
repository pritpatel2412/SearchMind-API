"""
Unit tests for the Benchmark Harness, Adapters, and Statistical Estimators.
"""
import pytest
from benchmark.adapters import get_adapter
from benchmark.gate import wilson_interval, mcnemar_test, check_pricing_freshness
import os

def test_adapter_variants_instantiation():
    """Verify all requested adapter variants instantiate properly."""
    variants = [
        ("searchmind_a", "searchmind_a"),
        ("searchmind_b", "searchmind_b"),
        ("tavily_basic", "tavily_basic"),
        ("tavily_advanced", "tavily_advanced"),
        ("tinyfish_search", "tinyfish_search"),
        ("tinyfish_fetch", "tinyfish_fetch"),
        ("exa_instant", "exa_instant"),
        ("firecrawl_search", "firecrawl_search"),
        ("brave_web", "brave_web"),
        ("brave_llm_context", "brave_llm_context"),
        ("parallel_fast", "parallel_fast"),
        ("perplexity_search", "perplexity_search"),
    ]
    for key, expected_name in variants:
        adapter = get_adapter(key)
        assert adapter.get_provider_name() == expected_name

def test_unconfigured_adapter_returns_not_run():
    """Verify that adapters without API keys return status='NOT RUN' cleanly."""
    adapter = get_adapter("brave_web", api_key="")
    assert not adapter.is_configured()
    res = adapter._not_configured_result("test query")
    assert res.status == "NOT RUN"
    assert res.grader_verdict == "NOT RUN"
    assert res.is_correct is False
    assert res.latency_ms == 0.0

def test_wilson_confidence_interval():
    """Verify Wilson score 95% interval calculation against known textbook values."""
    # 50 out of 100 successes -> p=0.50, CI ≈ [0.4038, 0.5962]
    p, low, high = wilson_interval(50, 100)
    assert p == 0.50
    assert 0.40 < low < 0.41
    assert 0.59 < high < 0.60

    # Boundary cases
    p_zero, low_zero, high_zero = wilson_interval(0, 100)
    assert p_zero == 0.0
    assert low_zero == 0.0
    assert high_zero > 0.0

    p_full, low_full, high_full = wilson_interval(100, 100)
    assert p_full == 1.0
    assert low_full < 1.0
    assert high_full == pytest.approx(1.0)

def test_mcnemar_test_significance():
    """Verify paired McNemar significance test on discordant pairs."""
    # Identical performance: b=0, c=0 -> p=1.0
    identical_pairs = [(True, True)] * 50 + [(False, False)] * 50
    res_ident = mcnemar_test(identical_pairs)
    assert res_ident["p_value"] == 1.0
    assert res_ident["b"] == 0
    assert res_ident["c"] == 0

    # Highly discordant: b=30, c=5 -> chi2 = (25-1)^2 / 35 = 576 / 35 ≈ 16.45, p < 0.001
    discordant_pairs = [(True, False)] * 30 + [(False, True)] * 5 + [(True, True)] * 65
    res_disc = mcnemar_test(discordant_pairs)
    assert res_disc["b"] == 30
    assert res_disc["c"] == 5
    assert res_disc["p_value"] < 0.001
    assert res_disc["significant_p05"] is True
