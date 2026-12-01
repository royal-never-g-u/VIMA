#!/usr/bin/env python3
"""
Entry point for the Experiment Part baseline.

This baseline performs an ablation study:
1. Takes input text and config template
2. Uses LLM to generate config.py file
3. Executes experiment using ExperimentExecutor
4. Validates results using ResultValidationPart
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional, Dict, Any

# Ensure project root on sys.path when script executed directly
PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import with space in folder name - use importlib
import importlib.util
_experiment_part_agent_path = Path(__file__).parent / "agent.py"
_spec = importlib.util.spec_from_file_location("experiment_part_agent", _experiment_part_agent_path)
_agent_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_agent_module)
ExperimentPartAgent = _agent_module.ExperimentPartAgent
from TestStruct.BaseLine.common.baseline_runner import BaseBaselineRunner

try:
    from BioLLM import config as biollm_config  # type: ignore
except ImportError:
    biollm_config = None


class ExperimentPartBaselineRunner(BaseBaselineRunner):
    """
    Baseline runner for Experiment Part ablation study.
    
    Uses LLM to generate config file, then ExperimentExecutor and ResultValidationPart.
    """
    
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
        self.agent = ExperimentPartAgent(
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
            system_prompt=system_prompt,
        )

    def run_agent(self, prompt_text: str, entry) -> Any:  # type: ignore[override]
        """
        Run agent with config generation, experiment execution, and validation.
        
        Args:
            prompt_text: Original input text
            entry: ConvertedEntry object
            
        Returns:
            Dict containing execution and validation results (saved to 10_output.json)
        """
        # Get entry-specific output directory for saving intermediate files
        entry_id = getattr(entry, 'entry_id', 'unknown')
        run_dir = self.output_root / entry_id / "run_1"
        run_dir.mkdir(parents=True, exist_ok=True)
        
        # Run agent
        result = self.agent.run(prompt_text, entry=entry, save_intermediate_dir=run_dir)
        
        # Return result dict (baseline_runner will save it as JSON if it's a dict)
        # The full result contains all execution and validation details
        return result


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    default_provider = getattr(biollm_config, "PROVIDER", "openai-compatible") if biollm_config else "openai-compatible"
    default_model = getattr(biollm_config, "MODEL_NAME", None) if biollm_config else None
    default_base_url = getattr(biollm_config, "BASE_URL", None) if biollm_config else None

    parser = argparse.ArgumentParser(description="Run the Experiment Part baseline (ablation study).")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=Path("/Users/wjgy/PycharmProjects/BioLLM/DataSet/Summary/Complete_Dataset.json"),
        help="Absolute path to the dataset JSON file.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("/Users/wjgy/PycharmProjects/BioLLM/TestStruct/BaseLine/Experiment part/results"),
        help="Output directory for baseline results (default: results/).",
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
        help="Optional model name override (default: uses GPT-5-mini from config).",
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
    """Main entry point."""
    args = parse_args()

    runner = ExperimentPartBaselineRunner(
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

