#!/usr/bin/env python3
"""
Unified baseline runner that executes all baseline tests.

This script automatically runs all baseline implementations (LLMOnly, ReAct, 
ReActCode, Biomni) against the complete dataset, ensuring each baseline 
processes all test cases. It automatically skips test cases that already have 
results (each case generates only one run_1 folder).

Usage:
    # Run all baselines with default settings
    python run_all_baselines.py
    
    # Run with custom dataset
    python run_all_baselines.py --dataset DataSet/Summary/Complete_Dataset.json
    
    # Run with limit (for testing)
    python run_all_baselines.py --limit 10
    
    # Run without resume (re-run all tests)
    python run_all_baselines.py --no-resume
    
    # Run specific baselines only
    python run_all_baselines.py --baselines LLMOnly ReAct
    
    # Skip specific baselines
    python run_all_baselines.py --skip Biomni
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Set

# Ensure project root on sys.path
# Script is at: TestStruct/BaseLine/run_all_baselines.py
# Project root is 2 levels up (BaseLine -> TestStruct -> BioLLM)
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[1]  # Go up: BaseLine -> TestStruct -> BioLLM
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# Baseline configurations
BASELINE_CONFIGS = {
    "LLMOnly": {
        "script": "LLMOnly/run_llm_baseline.py",
        "results_dir": "LLMOnly/results",
        "description": "Pure LLM baseline (single completion)",
        "requires_package": None,
    },
    "ReAct": {
        "script": "ReAct/run_react_baseline.py",
        "results_dir": "ReAct/results",
        "description": "ReAct baseline (reasoning loop, no code execution)",
        "requires_package": None,
    },
    "ReActCode": {
        "script": "ReActCode/run_react_code_baseline.py",
        "results_dir": "ReActCode/results",
        "description": "ReAct baseline with code execution",
        "requires_package": None,
    },
    "Biomni": {
        "script": "Biomni/run_biomni_baseline.py",
        "results_dir": "Biomni/results",
        "description": "Full Biomni agent baseline",
        "requires_package": "biomni",
    },
}


def check_package_available(package_name: str) -> bool:
    """Check if a required package is installed."""
    try:
        __import__(package_name)
        return True
    except ImportError:
        return False


def count_dataset_entries(dataset_path: Path) -> int:
    """Count total entries in the dataset."""
    try:
        with open(dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        entries = data.get('entries', data if isinstance(data, list) else [])
        return len(entries)
    except Exception as e:
        print(f"⚠️  Warning: Could not count dataset entries: {e}")
        return 0


def count_completed_tests(results_dir: Path) -> int:
    """Count completed test cases in results directory."""
    if not results_dir.exists():
        return 0
    
    completed = 0
    for entry_dir in results_dir.iterdir():
        if entry_dir.is_dir():
            run_1 = entry_dir / "run_1"
            if run_1.exists():
                # Check if output file exists (indicates completion)
                if (run_1 / "10_output.json").exists() or (run_1 / "10_output.txt").exists():
                    completed += 1
    
    return completed


def run_baseline(
    baseline_name: str,
    config: dict,
    base_dir: Path,
    dataset_path: Path,
    resume: bool = True,
    limit: Optional[int] = None,
    extra_args: Optional[List[str]] = None,
) -> dict:
    """
    Run a single baseline and return execution statistics.
    
    Returns:
        dict with keys: success, completed_before, completed_after, elapsed_seconds, error
    """
    script_path = base_dir / config["script"]
    results_dir = base_dir / config["results_dir"]
    
    if not script_path.exists():
        return {
            "success": False,
            "error": f"Script not found: {script_path}",
            "completed_before": 0,
            "completed_after": 0,
            "elapsed_seconds": 0,
        }
    
    # Check package requirement
    if config["requires_package"]:
        if not check_package_available(config["requires_package"]):
            return {
                "success": False,
                "error": f"Required package '{config['requires_package']}' not installed",
                "completed_before": 0,
                "completed_after": 0,
                "elapsed_seconds": 0,
            }
    
    # Count completed tests before
    completed_before = count_completed_tests(results_dir)
    
    # Build command
    cmd = [
        sys.executable,
        str(script_path),
        "--dataset", str(dataset_path),
        "--output", str(results_dir),
    ]
    
    if resume:
        # Resume is default, don't add --no-resume
        pass
    else:
        cmd.append("--no-resume")
    
    if limit:
        cmd.extend(["--limit", str(limit)])
    
    # Biomni-specific optimizations: skip data lake download to speed up initialization
    # This prevents downloading all 76 data lake files, significantly reducing startup time.
    # Files will be downloaded on-demand if needed by specific tools.
    # NOTE: This does NOT affect network access for model downloads - run_python_repl has network access.
    # The --skip-datalake-download flag only prevents pre-downloading Biomni's internal data lake files.
    if baseline_name == "Biomni":
        cmd.append("--skip-datalake-download")
    
    if extra_args:
        cmd.extend(extra_args)
    
    # Run baseline
    start_time = time.time()
    try:
        print(f"   Command: {' '.join(cmd[-6:])}")  # Show last few args
        result = subprocess.run(
            cmd,
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=None,  # No timeout for now
        )
        elapsed = time.time() - start_time
        
        if result.returncode == 0:
            completed_after = count_completed_tests(results_dir)
            new_completed = completed_after - completed_before
            return {
                "success": True,
                "completed_before": completed_before,
                "completed_after": completed_after,
                "new_completed": new_completed,
                "elapsed_seconds": elapsed,
                "error": None,
            }
        else:
            return {
                "success": False,
                "error": f"Return code {result.returncode}: {result.stderr[:200]}",
                "completed_before": completed_before,
                "completed_after": completed_before,
                "elapsed_seconds": elapsed,
            }
    except Exception as e:
        elapsed = time.time() - start_time
        return {
            "success": False,
            "error": str(e),
            "completed_before": completed_before,
            "completed_after": completed_before,
            "elapsed_seconds": elapsed,
        }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run all baseline tests against the complete dataset.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    
    parser.add_argument(
        "--dataset",
        type=Path,
        default=None,
        help="Path to the complete dataset JSON file (default: DataSet/Summary/Complete_Dataset.json).",
    )
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=PROJECT_ROOT / "TestStruct/BaseLine",
        help="Base directory containing baseline scripts (default: TestStruct/BaseLine).",
    )
    parser.add_argument(
        "--baselines",
        nargs="+",
        choices=list(BASELINE_CONFIGS.keys()),
        default=None,
        help="Specific baselines to run (default: all).",
    )
    parser.add_argument(
        "--skip",
        nargs="+",
        choices=list(BASELINE_CONFIGS.keys()),
        default=None,
        help="Baselines to skip.",
    )
    parser.add_argument(
        "--no-resume",
        action="store_true",
        help="Disable resume mode (re-run all tests, overwrite existing results).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit number of entries to run per baseline (for testing).",
    )
    parser.add_argument(
        "--skip-unavailable",
        action="store_true",
        help="Skip baselines that are unavailable (e.g., missing packages) instead of failing.",
    )
    
    args = parser.parse_args()
    
    # Determine which baselines to run
    baselines_to_run = args.baselines or list(BASELINE_CONFIGS.keys())
    if args.skip:
        baselines_to_run = [b for b in baselines_to_run if b not in args.skip]
    
    # Set default dataset path if not provided
    if args.dataset is None:
        args.dataset = Path("DataSet/Summary/Complete_Dataset.json")
    
    # Resolve paths - always resolve relative to PROJECT_ROOT
    if args.dataset.is_absolute():
        dataset_path = args.dataset.resolve()
    else:
        # Resolve relative to PROJECT_ROOT
        dataset_path = (PROJECT_ROOT / args.dataset).resolve()
    
    if args.base_dir.is_absolute():
        base_dir = args.base_dir.resolve()
    else:
        base_dir = (PROJECT_ROOT / args.base_dir).resolve()
        # If still doesn't exist, use script directory
        if not base_dir.exists():
            base_dir = SCRIPT_DIR.resolve()
    
    # Validate dataset exists
    if not dataset_path.exists():
        print(f"❌ Error: Dataset file not found: {dataset_path}")
        sys.exit(1)
    
    # Count dataset entries
    total_entries = count_dataset_entries(dataset_path)
    
    # Print header
    print("=" * 80)
    print("Unified Baseline Runner")
    print("=" * 80)
    print(f"Dataset: {dataset_path}")
    print(f"Total entries: {total_entries}")
    print(f"Resume mode: {'OFF' if args.no_resume else 'ON (skip existing results)'}")
    if args.limit:
        print(f"⚠️  Test mode: limiting to {args.limit} entries per baseline")
    print(f"Baselines to run: {', '.join(baselines_to_run)}")
    print("=" * 80)
    print()
    
    # Run each baseline
    results = {}
    start_time = time.time()
    
    for baseline_name in baselines_to_run:
        config = BASELINE_CONFIGS[baseline_name]
        
        print(f"\n[{baseline_name}] {config['description']}")
        print("-" * 80)
        
        # Check package requirement
        if config["requires_package"]:
            if not check_package_available(config["requires_package"]):
                error_msg = f"Required package '{config['requires_package']}' not installed"
                if args.skip_unavailable:
                    print(f"⏭️  SKIP: {error_msg}")
                    results[baseline_name] = {
                        "success": False,
                        "skipped": True,
                        "error": error_msg,
                    }
                    continue
                else:
                    print(f"❌ {error_msg}")
                    results[baseline_name] = {
                        "success": False,
                        "error": error_msg,
                    }
                    continue
        
        # Run baseline
        result = run_baseline(
            baseline_name=baseline_name,
            config=config,
            base_dir=base_dir,
            dataset_path=dataset_path,
            resume=not args.no_resume,
            limit=args.limit,
        )
        results[baseline_name] = result
        
        # Print result summary
        if result["success"]:
            print(f"✅ Success")
            print(f"   Completed tests: {result['completed_before']} → {result['completed_after']} (+{result['new_completed']})")
            print(f"   Elapsed time: {result['elapsed_seconds']:.1f}s")
            if result["new_completed"] > 0:
                print(f"   Average time per test: {result['elapsed_seconds'] / result['new_completed']:.1f}s")
        else:
            print(f"❌ Failed: {result['error']}")
            if result["completed_after"] > 0:
                print(f"   Completed tests before failure: {result['completed_after']}")
    
    # Print final summary
    total_elapsed = time.time() - start_time
    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    
    for baseline_name in baselines_to_run:
        result = results.get(baseline_name, {})
        status = "✅" if result.get("success") else ("⏭️" if result.get("skipped") else "❌")
        completed = result.get("completed_after", 0)
        elapsed = result.get("elapsed_seconds", 0)
        
        print(f"{status} {baseline_name:12} | Completed: {completed:3}/{total_entries} | Time: {elapsed:6.1f}s")
        
        if not result.get("success") and result.get("error"):
            print(f"     Error: {result['error'][:60]}")
    
    print("-" * 80)
    print(f"Total time: {total_elapsed:.1f}s ({total_elapsed/60:.1f} minutes)")
    print("=" * 80)
    
    # Save summary to JSON
    summary_file = base_dir / "baseline_summary.json"
    summary_data = {
        "timestamp": datetime.now().isoformat(),
        "dataset": str(dataset_path),
        "total_entries": total_entries,
        "resume_mode": not args.no_resume,
        "limit": args.limit,
        "baselines_run": baselines_to_run,
        "results": results,
        "total_elapsed_seconds": total_elapsed,
    }
    
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary_data, f, indent=2, ensure_ascii=False)
    
    print(f"\nSummary saved to: {summary_file}")
    
    # Exit with appropriate code
    failed_baselines = [name for name, result in results.items() if not result.get("success") and not result.get("skipped")]
    if failed_baselines:
        print(f"\n⚠️  {len(failed_baselines)} baseline(s) failed: {', '.join(failed_baselines)}")
        sys.exit(1)
    else:
        print("\n✅ All baselines completed successfully!")
        sys.exit(0)


if __name__ == "__main__":
    main()

