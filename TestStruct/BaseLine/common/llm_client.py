#!/usr/bin/env python3
"""
Lightweight LLM client wrapper used by baseline agents.

Supports Anthropic Claude (default) and OpenAI-compatible endpoints.
"""

from __future__ import annotations

import os
from typing import Optional

try:
    from BioLLM import config as biollm_config  # type: ignore
except ImportError:
    biollm_config = None


class BaselineLLMClient:
    """
    Simple wrapper around Anthropic/OpenAI chat APIs producing plain text.
    """

    def __init__(
        self,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> None:
        default_provider = "anthropic"
        default_model = None
        default_api_key = None
        default_base_url = None

        if biollm_config is not None:
            default_provider = getattr(biollm_config, "PROVIDER", default_provider)
            default_model = getattr(biollm_config, "MODEL_NAME", None)
            default_api_key = getattr(biollm_config, "API_KEY", None)
            default_base_url = getattr(biollm_config, "BASE_URL", None)

        self.provider = (provider or default_provider).lower()
        self.model = model or default_model
        self.api_key = api_key or default_api_key
        self.base_url = base_url or default_base_url

        self._use_responses_api = False

        # Use unified LLM client
        from BioLLM.llm_client import get_llm_client
        
        # Map provider names if needed (baseline uses "openai-compatible" but unified client expects openrouter)
        if self.provider == "openai-compatible" or (self.base_url and "openrouter" in str(self.base_url).lower()):
            # Use OpenRouter if base_url indicates it
            client_base_url = self.base_url or "https://openrouter.ai/api/v1"
            client_model = self.model
        elif self.provider == "openai":
            client_base_url = self.base_url or "https://api.openai.com/v1"
            client_model = self.model
        else:
            # For anthropic or other providers, try to use unified client
            # Note: unified client currently supports OpenRouter/OpenAI, so fallback to OpenAI-compatible
            client_base_url = self.base_url or "https://openrouter.ai/api/v1"
            client_model = self.model or "openai/gpt-5-mini"
        
        self._client = get_llm_client(
            api_key=self.api_key,
            base_url=client_base_url,
            model_name=client_model,
            force_new=True  # Create separate instance for baseline
        )

    # ------------------------------------------------------------------ #
    def complete(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Complete prompt using unified LLM client"""
        return self._client.complete(prompt=prompt, system_prompt=system_prompt)

    # ------------------------------------------------------------------ #
    def _init_anthropic(self):
        try:
            import anthropic  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "Anthropic SDK is required for the baseline LLM client. "
                "Install via `pip install anthropic` or switch provider."
            ) from exc

        api_key = self.api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError("Anthropic API key not provided. Set ANTHROPIC_API_KEY.")

        self.model = self.model or "claude-3-5-sonnet-20241022"
        return anthropic.Anthropic(api_key=api_key)

    def _anthropic_complete(self, prompt: str, system_prompt: Optional[str]) -> str:
        message = self._client.messages.create(
            model=self.model,
            max_tokens=2048,
            system=system_prompt or "You are a helpful biomedical assistant.",
            messages=[{"role": "user", "content": prompt}],
        )
        # Anthropic returns structured objects; flatten to text
        parts = []
        for block in message.content:
            if hasattr(block, "text"):
                parts.append(block.text)
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "\n".join(part for part in parts if part)

    # ------------------------------------------------------------------ #
    def _init_openai(self):
        try:
            from openai import OpenAI  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "OpenAI SDK is required for the baseline LLM client when provider=openai. "
                "Install via `pip install openai` or choose provider='anthropic'."
            ) from exc

        api_key = self.api_key or os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OpenAI API key not provided. Set OPENAI_API_KEY.")

        self.model = self.model or "gpt-4.1"
        self._use_responses_api = self._requires_responses_api(self.model)
        return OpenAI(api_key=api_key, base_url=self.base_url)

    def _openai_complete(self, prompt: str, system_prompt: Optional[str]) -> str:
        system_message = system_prompt or "You are a helpful biomedical assistant."

        if self._use_responses_api:
            response = self._client.responses.create(
                model=self.model,
                input=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt},
                ],
                max_output_tokens=2048,
            )
            # Prefer aggregated helper if available
            aggregated = getattr(response, "output_text", None)
            if aggregated:
                return aggregated

            output_parts = []
            for item in getattr(response, "output", []):
                text_value = getattr(item, "text", None)
                if text_value:
                    output_parts.append(text_value)
                content_blocks = getattr(item, "content", None)
                if content_blocks:
                    for block in content_blocks:
                        block_text = getattr(block, "text", None)
                        if block_text:
                            output_parts.append(block_text)
            return "\n".join(output_parts)

        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt},
            ],
            max_tokens=2048,
        )
        content = response.choices[0].message.content
        if isinstance(content, list):
            parts = []
            for segment in content:
                if isinstance(segment, dict) and "text" in segment:
                    parts.append(segment["text"])
                else:
                    parts.append(str(segment))
            return "\n".join(parts)
        return str(content)

    @staticmethod
    def _requires_responses_api(model_name: str) -> bool:
        lowered = (model_name or "").lower()
        return lowered.startswith("gpt-4.1") or lowered.startswith("gpt-5")


__all__ = ["BaselineLLMClient"]


