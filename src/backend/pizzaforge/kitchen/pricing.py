"""
Pricing — the only place token usage is converted to USD.

Rates come from `.claude/config.yaml` → `unit_costs_usd` (USD per million tokens).
Callers pass the real `usage` numbers from the API response; never estimate a
70/30 input/output split.
"""

from kitchen.paths import CONFIG_FILE
from kitchen.settings import load_config

CACHE_WRITE_MULTIPLIER = 1.25
# Only for *estimates* made before a call; real costs always use response.usage.
ESTIMATE_OUTPUT_SHARE = 0.3
DEFAULT_ESTIMATE_MODEL = "claude-sonnet-5-5"


class UnknownModelError(KeyError):
    """Raised when a model has no rate in config.yaml (fail loud, never price at $0)."""


def load_rates() -> dict:
    return load_config().get("unit_costs_usd", {})


def cost_usd(
    model: str,
    input_tokens: int,
    output_tokens: int,
    cache_read_input_tokens: int = 0,
    cache_creation_input_tokens: int = 0,
) -> float:
    """USD cost of one request, from the usage fields of an Anthropic response."""
    rates = load_rates().get(model)
    if not rates:
        raise UnknownModelError(f"No rate for model '{model}' in {CONFIG_FILE}")
    per_token_in = rates["input_per_mtok"] / 1_000_000
    per_token_out = rates["output_per_mtok"] / 1_000_000
    per_token_cache_read = rates.get("cache_read_per_mtok", rates["input_per_mtok"]) / 1_000_000
    return (
        input_tokens * per_token_in
        + output_tokens * per_token_out
        + cache_read_input_tokens * per_token_cache_read
        + cache_creation_input_tokens * per_token_in * CACHE_WRITE_MULTIPLIER
    )


def cost_from_usage(model: str, usage) -> float:
    """USD cost from an `anthropic` SDK `response.usage` object."""
    return cost_usd(
        model,
        usage.input_tokens,
        usage.output_tokens,
        getattr(usage, "cache_read_input_tokens", 0) or 0,
        getattr(usage, "cache_creation_input_tokens", 0) or 0,
    )


def estimate_usd(tokens: int, model: str = DEFAULT_ESTIMATE_MODEL) -> float:
    """Pre-call USD estimate for a token count (assumes a 70/30 input/output split)."""
    output_tokens = int(tokens * ESTIMATE_OUTPUT_SHARE)
    return cost_usd(model, tokens - output_tokens, output_tokens)
