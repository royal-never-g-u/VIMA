#!/usr/bin/env python3
"""
Pure LLM baseline agent.

This agent sends the dataset prompt directly to a chat LLM without invoking
external tools or executing code.
"""

from __future__ import annotations

from typing import Optional

from TestStruct.BaseLine.common.llm_client import BaselineLLMClient


class LLMOnlyAgent:
    """
    Minimal agent that performs a single chat completion per task.
    """

    def __init__(
        self,
        provider: str = "anthropic",
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        system_prompt: Optional[str] = None,
    ) -> None:
        self.client = BaselineLLMClient(
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
        )
        self.system_prompt = system_prompt or (
            "You are a concise biomedical modelling assistant. "
            "Read the user request and produce a direct answer. "
            "Do not mention tools or code execution."
        )

    def run(self, prompt: str) -> str:
        return self.client.complete(prompt, system_prompt=self.system_prompt)


__all__ = ["LLMOnlyAgent"]


