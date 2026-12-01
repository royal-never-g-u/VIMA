#!/usr/bin/env python3
"""
Entry point for the pure LLM baseline.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

# Ensure project root on sys.path when script executed directly
PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from TestStruct.BaseLine.LLMOnly.agent import LLMOnlyAgent
from TestStruct.BaseLine.common.baseline_runner import BaseBaselineRunner

try:
    from BioLLM import config as biollm_config  # type: ignore
except ImportError:
    biollm_config = None


class LLMOnlyBaselineRunner(BaseBaselineRunner):
    def __init__(
        self,
        dataset_path: Path,
        output_root: Path,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        system_prompt: Optional[str] = None,
        use_text_generator: bool = True,
        resume: bool = True,
        limit: Optional[int] = None,
    ) -> None:
        super().__init__(
            dataset_path=dataset_path,
            output_root=output_root,
            use_text_generator=use_text_generator,
            resume=resume,
            limit=limit,
        )
        self.agent = LLMOnlyAgent(
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
            system_prompt=system_prompt,
        )

    def run_agent(self, prompt_text: str, entry) -> str:  # type: ignore[override]
        return self.agent.run(prompt_text)


def parse_args() -> argparse.Namespace:
    default_provider = getattr(biollm_config, "PROVIDER", "anthropic") if biollm_config else "anthropic"
    default_model = getattr(biollm_config, "MODEL_NAME", None) if biollm_config else None
    default_base_url = getattr(biollm_config, "BASE_URL", None) if biollm_config else None

    parser = argparse.ArgumentParser(description="Run the pure LLM baseline.")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=Path("/Users/wjgy/PycharmProjects/BioLLM/DataSet/Summary/Complete_Dataset.json"),
        help="Absolute path to the dataset JSON file.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("/Users/wjgy/PycharmProjects/BioLLM/TestStruct/BaseLine/LLMOnly/results"),
        help="Output directory for baseline results.",
    )
    parser.add_argument(
        "--provider",
        type=str,
        default=default_provider,
        choices=["anthropic", "openai", "azure", "openai-compatible", "qwen"],
        help="LLM provider to use.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=default_model,
        help="Optional model name override.",
    )
    parser.add_argument(
        "--api-key",
        type=str,
        default=None,
        help="Optional API key override (otherwise read from BioLLM.config / environment).",
    )
    parser.add_argument(
        "--base-url",
        type=str,
        default=default_base_url,
        help="Optional base URL for OpenAI-compatible endpoints.",
    )
    parser.add_argument(
        "--system-prompt",
        type=str,
        default=None,
        help="Optional custom system prompt.",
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
        help="Limit number of entries to run (for smoke testing).",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    runner = LLMOnlyBaselineRunner(
        dataset_path=args.dataset,
        output_root=args.output,
        provider=args.provider,
        model=args.model,
        api_key=args.api_key,
        base_url=args.base_url,
        system_prompt=args.system_prompt,
        use_text_generator=not args.no_text_generator,
        resume=not args.no_resume,
        limit=args.limit,
    )
    runner.run()


if __name__ == "__main__":
    main()


