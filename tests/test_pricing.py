from types import SimpleNamespace

import pytest
from kitchen.pricing import UnknownModelError, cost_from_usage, cost_usd, estimate_usd


def test_sonnet_per_million_rates():
    # $2/M input, $10/M output
    assert cost_usd("claude-sonnet-5-5", 1_000_000, 0) == pytest.approx(2.00)
    assert cost_usd("claude-sonnet-5-5", 0, 1_000_000) == pytest.approx(10.00)


def test_opus_and_haiku_rates():
    assert cost_usd("claude-opus-5-5", 1_000_000, 1_000_000) == pytest.approx(24.00)
    assert cost_usd("claude-haiku-4-5-20251001", 1_000_000, 1_000_000) == pytest.approx(6.00)


def test_regression_g30_not_1000x_low():
    # Old runner logged 3,859 Sonnet tokens as $0.000025. The real order of magnitude is cents.
    cost = cost_usd("claude-sonnet-5-5", 2701, 1158)
    assert 0.01 < cost < 0.05


def test_cache_tokens_are_priced():
    base = cost_usd("claude-sonnet-5-5", 1000, 100)
    with_cache = cost_usd("claude-sonnet-5-5", 1000, 100, cache_read_input_tokens=10_000)
    assert with_cache - base == pytest.approx(10_000 * 0.20 / 1_000_000)


def test_cost_from_sdk_usage_object():
    usage = SimpleNamespace(input_tokens=1000, output_tokens=500,
                            cache_read_input_tokens=None, cache_creation_input_tokens=0)
    assert cost_from_usage("claude-sonnet-5-5", usage) == pytest.approx(0.002 + 0.005)


def test_unknown_model_fails_loud():
    with pytest.raises(UnknownModelError):
        cost_usd("gpt-4o-mini", 10, 10)


def test_per_bake_cap_estimate_is_about_a_dollar():
    # D-018: a full 120K-token Sonnet bake should cost roughly $0.50, not hundreds of dollars.
    assert 0.3 < estimate_usd(120_000) < 1.0
