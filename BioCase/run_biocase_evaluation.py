#!/usr/bin/env python3
"""
Run BioCase evaluation with the same LLM as TestStruct/Gpt baseline.

Pins BioLLM.config.MODEL_NAME to openai/gpt-5-mini (OpenRouter) before any
executor imports, matching run_complete_dataset_test.py -> TestStruct/Gpt.

Usage:
    # All 9 cases -> BioCase/Gpt/
    python BioCase/run_biocase_evaluation.py --all -y

    # Single case
    python BioCase/run_biocase_evaluation.py Fischer2004_Exp1/run_1

    # Custom output (still uses GPT)
    python BioCase/run_biocase_evaluation.py --all -y --output BioCase/Gpt
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIOCASE_DIR = Path(__file__).resolve().parent
DEFAULT_TEST_SET = BIOCASE_DIR / "biocase_test_set.json"
DEFAULT_OUTPUT = BIOCASE_DIR / "Gpt"

sys.path.insert(0, str(ROOT))

# Pin LLM to TestStruct/Gpt baseline before BioLLM/TestStruct imports.
import BioLLM.config as config_module
from BioLLM.config import (
    BASE_URL,
    GPT5_MODEL_OPENROUTER,
    PROVIDER,
)

config_module.MODEL_NAME = GPT5_MODEL_OPENROUTER
if PROVIDER != "openrouter":
    config_module.PROVIDER = "openrouter"
    from BioLLM.config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL

    config_module.API_KEY = OPENROUTER_API_KEY
    config_module.BASE_URL = OPENROUTER_BASE_URL

sys.path.insert(0, str(ROOT / "TestStruct"))


def _print_llm_banner() -> None:
    print("=" * 60)
    print("BioCase evaluation — LLM pinned to TestStruct/Gpt baseline")
    print(f"  provider : {config_module.PROVIDER}")
    print(f"  model    : {config_module.MODEL_NAME}")
    print(f"  base_url : {config_module.BASE_URL}")
    print("=" * 60)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Run BioCase tests with TestStruct/Gpt LLM (openai/gpt-5-mini)"
    )
    parser.add_argument(
        "test_ids",
        nargs="*",
        help="Test entry IDs (e.g. Fischer2004_Exp1/run_1). Omit with --all.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all entries in biocase_test_set.json",
    )
    parser.add_argument(
        "--test-set",
        type=Path,
        default=DEFAULT_TEST_SET,
        help="Path to biocase_test_set.json",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Output directory (default: BioCase/Gpt, mirrors TestStruct/Gpt)",
    )
    parser.add_argument(
        "--types",
        nargs="+",
        choices=[
            "FBA",
            "GeneKnockout",
            "PhenotypePrediction",
            "PathwayAnalysis",
            "ConstraintBasedAnalysis",
        ],
        help="Filter by experiment type (batch mode only)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Max number of tests (batch mode only)",
    )
    parser.add_argument("-y", "--yes", action="store_true", help="Auto-confirm batch run")

    args = parser.parse_args()
    _print_llm_banner()

    test_set = args.test_set if args.test_set.is_absolute() else ROOT / args.test_set
    output = args.output if args.output.is_absolute() else ROOT / args.output

    if not test_set.exists():
        print(f"Error: test set not found: {test_set}")
        sys.exit(1)

    if args.all or not args.test_ids:
        if not args.all:
            parser.error("Provide test_ids or use --all")
        from run_batch_evaluation import BatchEvaluator

        evaluator = BatchEvaluator(output_dir=str(output))
        batch_result = evaluator.run_batch(
            test_set_path=str(test_set),
            experiment_types=args.types,
            limit=args.limit,
            auto_confirm=args.yes,
        )
        success_rate = (
            batch_result["summary"]["successful_executions"]
            / max(batch_result["summary"]["total_tests"], 1)
        )
        sys.exit(0 if success_rate >= 0.8 else 1)

    from run_specific_tests import SpecificTestRunner

    runner = SpecificTestRunner(output_dir=str(output))
    test_results = runner.run_tests(
        test_ids=args.test_ids,
        test_set_path=str(test_set),
    )
    success_rate = (
        test_results["summary"]["successful_executions"]
        / max(test_results["summary"]["total_tests"], 1)
    )
    sys.exit(0 if success_rate >= 0.8 else 1)


if __name__ == "__main__":
    main()
