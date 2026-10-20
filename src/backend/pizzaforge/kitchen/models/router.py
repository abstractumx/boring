"""
ModelRouter — Unified interface to multiple LLM providers.

Supports Anthropic (Claude) and OpenAI (GPT) models.
Routes agent calls to the correct provider based on configuration.
"""

import os
from typing import Optional, Any
from pydantic import BaseModel
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain_core.language_models import LLM
from langchain_core.messages import HumanMessage, SystemMessage


class ModelConfig(BaseModel):
    """Configuration for an agent's LLM."""
    provider: str      # "anthropic" or "openai"
    model: str         # e.g. "claude-sonnet-5-5"
    # None = API default. Opus 5.5 / Sonnet 5.5 reject non-default sampling (HTTP 400).
    temperature: Optional[float] = None
    max_tokens: int = 16000


class ModelRouter:
    """Routes agent calls to the correct LLM provider."""

    DEFAULT_CONFIGS = {
        "maestro": ModelConfig(provider="anthropic", model="claude-sonnet-5-5"),
        "prep": ModelConfig(provider="anthropic", model="claude-haiku-4-5-20251001", max_tokens=2048),
        "crust": ModelConfig(provider="anthropic", model="claude-haiku-4-5-20251001", max_tokens=2048),
        "probe": ModelConfig(provider="anthropic", model="claude-haiku-4-5-20251001", max_tokens=2048),
        "clock": ModelConfig(provider="anthropic", model="claude-haiku-4-5-20251001", max_tokens=1024),
        "dev": ModelConfig(provider="anthropic", model="claude-sonnet-5-5"),
        "dev_1": ModelConfig(provider="anthropic", model="claude-sonnet-5-5"),
        "dev_2": ModelConfig(provider="anthropic", model="claude-sonnet-5-5"),
        "dev_3": ModelConfig(provider="anthropic", model="claude-sonnet-5-5"),
    }

    def __init__(self, custom_configs: Optional[dict[str, ModelConfig]] = None):
        """
        Initialize router with default or custom configs.

        Args:
            custom_configs: Override default configs for specific agents.
        """
        self.configs = self.DEFAULT_CONFIGS.copy()
        if custom_configs:
            self.configs.update(custom_configs)

        self.clients_cache = {}

    def get_client(self, agent: str) -> LLM:
        """Get (or create and cache) the LLM client for an agent."""
        if agent in self.clients_cache:
            return self.clients_cache[agent]

        config = self.configs.get(agent)
        if not config:
            raise ValueError(f"Unknown agent: {agent}")

        sampling = {} if config.temperature is None else {"temperature": config.temperature}
        if config.provider == "anthropic":
            client = ChatAnthropic(
                model=config.model,
                max_tokens=config.max_tokens,
                api_key=os.getenv("ANTHROPIC_API_KEY"),
                **sampling,
            )
        elif config.provider == "openai":
            client = ChatOpenAI(
                model=config.model,
                max_tokens=config.max_tokens,
                api_key=os.getenv("OPENAI_API_KEY"),
                **sampling,
            )
        else:
            raise ValueError(f"Unknown provider: {config.provider}")

        self.clients_cache[agent] = client
        return client

    async def call(
        self,
        agent: str,
        system: str,
        user_message: str,
        dry_run: bool = False,
    ) -> str:
        """
        Call an agent's LLM with system and user messages.

        Args:
            agent: Agent name (maestro, prep, crust, probe, clock, dev)
            system: System prompt
            user_message: User message / query
            dry_run: If True, return a mock response without calling API

        Returns:
            LLM response text
        """
        if dry_run or os.getenv("PIZZAFORGE_DRY_RUN"):
            return f"[DRY-RUN] {agent} response to: {user_message[:50]}..."

        client = self.get_client(agent)

        messages = [
            SystemMessage(content=system),
            HumanMessage(content=user_message),
        ]

        response = await client.ainvoke(messages)

        # With thinking on (default for Sonnet/Opus 5.5) content is a list of blocks.
        if isinstance(response.content, str):
            return response.content
        return "".join(
            block.get("text", "")
            for block in response.content
            if isinstance(block, dict) and block.get("type") == "text"
        )

    def get_config(self, agent: str) -> ModelConfig:
        """Get the config for a specific agent."""
        return self.configs.get(agent, self.DEFAULT_CONFIGS[agent])

    def set_config(self, agent: str, config: ModelConfig) -> None:
        """Override config for a specific agent."""
        self.configs[agent] = config
        # Invalidate cache for this agent
        if agent in self.clients_cache:
            del self.clients_cache[agent]
