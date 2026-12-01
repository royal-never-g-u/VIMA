#!/usr/bin/env python3
"""
Biomni baseline runner leveraging the shared baseline framework.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Any, Dict, Optional

# Ensure project root on sys.path when script executed directly
PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from TestStruct.BaseLine.common.baseline_runner import BaseBaselineRunner

try:
    from BioLLM import config as biollm_config  # type: ignore
except ImportError:
    biollm_config = None

try:
    from biomni.agent import A1  # type: ignore
except Exception as exc:  # pragma: no cover - runtime dependency check
    raise RuntimeError(
        "Failed to import biomni.agent.A1. Ensure Biomni is installed and accessible.\n"
        "Install via `pip install biomni --upgrade` within the active environment."
    ) from exc


class BiomniAgentWrapper:
    """Thin wrapper around Biomni's A1 agent."""

    def __init__(self, agent_kwargs: Optional[Dict[str, Any]] = None) -> None:
        default_kwargs: Dict[str, Any] = {
            "path": os.environ.get("BIOMNI_STORAGE_PATH", "./biomni_runs"),
        }
        if agent_kwargs:
            default_kwargs.update(agent_kwargs)

        self.agent = A1(**default_kwargs)  # type: ignore[arg-type]

    def run(self, prompt: str) -> Any:
        return self.agent.go(prompt)


class BiomniBaselineRunner(BaseBaselineRunner):
    """Baseline runner for the full Biomni agent."""

    def __init__(
        self,
        dataset_path: Path,
        output_root: Path,
        use_text_generator: bool = True,
        resume: bool = True,
        limit: Optional[int] = None,
        agent_kwargs: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            dataset_path=dataset_path,
            output_root=output_root,
            use_text_generator=use_text_generator,
            resume=resume,
            limit=limit,
        )
        self.agent_wrapper = BiomniAgentWrapper(agent_kwargs=agent_kwargs)

    def run_agent(self, prompt_text: str, entry) -> Any:  # type: ignore[override]
        return self.agent_wrapper.run(prompt_text)


def parse_args() -> argparse.Namespace:
    # Get default values from BioLLM config (consistent with other baselines)
    default_provider = getattr(biollm_config, "PROVIDER", "openrouter") if biollm_config else "openrouter"
    default_model = getattr(biollm_config, "MODEL_NAME", None) if biollm_config else None
    default_base_url = getattr(biollm_config, "BASE_URL", None) if biollm_config else None
    default_api_key = getattr(biollm_config, "API_KEY", None) if biollm_config else None
    
    # Map provider to Biomni source parameter
    # NOTE: Use "Custom" source for OpenAI-compatible APIs (including OpenRouter) because
    # Biomni's get_llm() only properly passes api_key and base_url to ChatOpenAI when source="Custom".
    # When source="OpenAI", it relies on environment variables instead.
    provider_to_source = {
        "openrouter": "Custom",  # Use Custom to pass api_key and base_url explicitly
        "openai": "Custom",      # Use Custom to pass api_key and base_url explicitly
        "anthropic": "Anthropic",
        "azure": "AzureOpenAI",
    }
    default_source = provider_to_source.get(default_provider, "Custom")
    
    parser = argparse.ArgumentParser(description="Run Biomni baseline against the BioLLM dataset.")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=Path("/Users/wjgy/PycharmProjects/BioLLM/DataSet/Summary/Complete_Dataset.json"),
        help="Absolute path to the dataset JSON file.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("/Users/wjgy/PycharmProjects/BioLLM/TestStruct/BaseLine/Biomni/results"),
        help="Directory where Biomni baseline outputs will be saved.",
    )
    parser.add_argument(
        "--no-text-generator",
        action="store_true",
        help="Disable TextGenerator usage and rely solely on task_description text.",
    )
    parser.add_argument(
        "--no-resume",
        action="store_true",
        help="Disable resume behaviour (re-run entries even if outputs exist).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit the number of dataset entries processed (useful for smoke tests).",
    )
    parser.add_argument(
        "--llm",
        type=str,
        default=default_model,
        help="Override the LLM/model name passed to Biomni's A1 agent (default: from BioLLM.config).",
    )
    parser.add_argument(
        "--source",
        type=str,
        default=default_source,
        choices=["OpenAI", "AzureOpenAI", "Anthropic", "Ollama", "Gemini", "Bedrock", "Custom"],
        help="LLM source provider (default: mapped from BioLLM.config PROVIDER).",
    )
    parser.add_argument(
        "--base-url",
        type=str,
        default=default_base_url,
        help="Optional custom base URL for Biomni agent (default: from BioLLM.config).",
    )
    parser.add_argument(
        "--api-key",
        type=str,
        default=default_api_key,
        help="Optional API key override (default: from BioLLM.config).",
    )
    parser.add_argument(
        "--skip-datalake-download",
        action="store_true",
        help="Skip downloading Biomni data lake files. This speeds up initialization "
             "but may cause errors if tools require specific data files. "
             "Use this option to test quickly and only download files on demand.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Build agent_kwargs from arguments (consistent with BioLLM config defaults)
    # Always pass LLM configuration to ensure Biomni uses the correct settings
    agent_kwargs: Dict[str, Any] = {}
    
    # LLM configuration (defaults from BioLLM.config if not specified via args)
    # Always pass these values to Biomni, even if they are defaults
    if args.llm is not None:
        agent_kwargs["llm"] = args.llm
    if args.source is not None:
        agent_kwargs["source"] = args.source
    if args.base_url is not None:
        agent_kwargs["base_url"] = args.base_url
    if args.api_key is not None:
        agent_kwargs["api_key"] = args.api_key
    
    # Data lake download control
    # When skip_datalake_download is True, set expected_data_lake_files to empty list
    # This prevents Biomni from downloading all 76 data lake files during initialization,
    # significantly speeding up the startup time. Files will be downloaded on-demand
    # when needed by specific tools, but may cause errors if tools require files not available.
    if args.skip_datalake_download:
        agent_kwargs["expected_data_lake_files"] = []
        print("⚠️  Skipping data lake download. Files will be downloaded on-demand if needed.")
    
    # NOTE: When using source="Custom", Biomni's get_llm() properly passes api_key and base_url
    # directly to ChatOpenAI, so we don't need to set environment variables.
    # This ensures compatibility with OpenRouter and other OpenAI-compatible APIs without
    # relying on environment variables (consistent with other baselines).

    runner = BiomniBaselineRunner(
        dataset_path=args.dataset,
        output_root=args.output,
        use_text_generator=not args.no_text_generator,
        resume=not args.no_resume,
        limit=args.limit,
        agent_kwargs=agent_kwargs,
    )

    runner.run()


if __name__ == "__main__":
    main()


