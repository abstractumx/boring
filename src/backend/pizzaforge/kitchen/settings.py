"""
Settings — typed accessors for `.claude/config.yaml` (the org's single source of truth).
"""

from functools import lru_cache

import yaml

from kitchen.paths import CONFIG_FILE


@lru_cache(maxsize=1)
def load_config() -> dict:
    with open(CONFIG_FILE) as f:
        return yaml.safe_load(f) or {}


def cost_policy() -> dict:
    return load_config().get("cost_policy", {})


def per_bake_token_cap() -> int:
    """Hard token cap for one bake (D-018)."""
    return int(cost_policy().get("per_bake_token_cap", 120000))


def daily_usd_cap() -> float:
    """Daily spend cap across all agents, in USD (D-018)."""
    return float(cost_policy().get("daily_usd_cap", 10.0))
