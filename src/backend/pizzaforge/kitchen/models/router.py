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
    model: str         # "claude-sonnet-4-6" or "gpt-4o-mini"
    temperature: float = 0.7
    max_tokens: int = 4096


class ModelRouter:
    """Routes agent calls to the correct LLM provider."""

    DEFAULT_CONFIGS = {
        "maestro": ModelConfig(provider="anthropic", model="claude-sonnet-4-6"),
        "prep": ModelConfig(provider="anthropic", model="claude-haiku-4-5-20251001"),
        "crust": ModelConfig(provider="anthropic", model="claude-haiku-4-5-20251001"),
        "probe": ModelConfig(provider="openai", model="gpt-4o-mini"),
        "clock": ModelConfig(provider="openai", model="gpt-4o-mini"),
        "dev": ModelConfig(provider="anthropic", model="claude-sonnet-4-6"),
        "dev_1": ModelConfig(provider="anthropic", model="claude-sonnet-4-6"),
        "dev_2": ModelConfig(provider="anthropic", model="claude-sonnet-4-6"),
        "dev_3": ModelConfig(provider="anthropic", model="claude-sonnet-4-6"),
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

        if config.provider == "anthropic":
            client = ChatAnthropic(
                model=config.model,
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                api_key=os.getenv("ANTHROPIC_API_KEY"),
            )
        elif config.provider == "openai":
            client = ChatOpenAI(
                model=config.model,
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                api_key=os.getenv("OPENAI_API_KEY"),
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

        return response.content

    def get_config(self, agent: str) -> ModelConfig:
        """Get the config for a specific agent."""
        return self.configs.get(agent, self.DEFAULT_CONFIGS[agent])

    def set_config(self, agent: str, config: ModelConfig) -> None:
        """Override config for a specific agent."""
        self.configs[agent] = config
        # Invalidate cache for this agent
        if agent in self.clients_cache:
            del self.clients_cache[agent]
