#!/usr/bin/env python3
"""
Batch Evaluation Script - Run multiple test entries and generate aggregate report

This script:
1. Loads test entries from generated_test_set.json
2. Filters by experiment type (optional)
3. Executes all matching tests
4. Generates aggregate statistics and reports
"""

import json
import sys
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from core.biollm_executor_v2 import get_biollm_executor


class BatchEvaluator:
    """Run batch evaluations and generate aggregate reports."""
    
    def __init__(self, output_dir: str = "TestResult"):
        """
        Initialize batch evaluator.
        
        Args:
            output_dir: Base directory for test results
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.executor = None
    
    def run_batch(self, test_set_path: str, experiment_types: List[str] = None,
                  limit: int = None, auto_confirm: bool = False) -> Dict[str, Any]:
        """
        Run batch evaluation on test set.
        
        Args:
            test_set_path: Path to generated_test_set.json
            experiment_types: List of experiment types to include (None = all)
            limit: Maximum number of tests to run (None = no limit)
            
        Returns:
            Dict containing batch evaluation results
        """
        print("=" * 80)
        print("BATCH EVALUATION - BioLLM Test Suite")
        print("=" * 80)
        
        # Load test set
        test_set_file = Path(test_set_path)
        if not test_set_file.exists():
            print(f"❌ Error: Test set file not found: {test_set_path}")
            sys.exit(1)
        
        with open(test_set_file, 'r', encoding='utf-8') as f:
            test_set = json.load(f)
        
        # Filter test entries
        all_entries = test_set.get("entries", [])
        filtered_entries = self._filter_entries(all_entries, experiment_types, limit)
        
        print(f"\n📊 Batch Configuration:")
        print(f"   Total entries in test set: {len(all_entries)}")
        print(f"   Filtered entries to run: {len(filtered_entries)}")
        if experiment_types:
            print(f"   Experiment types: {', '.join(experiment_types)}")
        if limit:
            print(f"   Limit: {limit} tests")
        
        # Show test list
        print(f"\n📋 Tests to run:")
        for i, entry in enumerate(filtered_entries, 1):
            print(f"   {i}. {entry['test_entry_id']} ({entry['experiment_type']})")
        
        # Confirm
        if len(filtered_entries) > 3 and not auto_confirm:
            print(f"\n⚠️  About to run {len(filtered_entries)} tests. This may take a while.")
            response = input("Continue? (y/n): ").strip().lower()
            if response != 'y':
                print("Cancelled.")
                sys.exit(0)
        elif len(filtered_entries) > 3:
            print(f"\n✅ Auto-confirm enabled, proceeding with {len(filtered_entries)} tests...")
        
        # Initialize executor
        print("\n🚀 Initializing BioLLM executor...")
        self.executor = get_biollm_executor(output_dir=str(self.output_dir))
        
        # Run tests
        batch_result = {
            "start_time": datetime.now().isoformat(),
            "total_tests": len(filtered_entries),
            "experiment_types": experiment_types or ["all"],
            "results": [],
            "summary": {}
        }
        
        print("\n" + "=" * 80)
        print("EXECUTING TESTS")
        print("=" * 80)
        
        for i, entry in enumerate(filtered_entries, 1):
            test_id = entry["test_entry_id"]
            exp_type = entry["experiment_type"]
            
            print(f"\n{'='*80}")
            print(f"Test {i}/{len(filtered_entries)}: {test_id} ({exp_type})")
            print(f"{'='*80}")
            
            start_time = time.time()
            
            try:
                # Execute test
                result = self.executor.execute_test_entry(entry)
                
                # Record result
                execution_time = time.time() - start_time
                test_result = {
                    "test_id": test_id,
                    "experiment_type": exp_type,
                    "execution_success": result.get("success", False),
                    "execution_time": execution_time,
                    "validation": result.get("evaluation", {}),
                    "stages_completed": sum(1 for s in result.get("stages", {}).values() if s.get("success")),
                    "total_stages": len(result.get("stages", {}))
                }
                
                batch_result["results"].append(test_result)
                
                # Print summary
                success_icon = "✅" if result.get("success") else "❌"
                print(f"\n{success_icon} Test completed in {execution_time:.2f}s")
                
                # Print validation summary
                validation = result.get("evaluation", {})
                if validation.get("success"):
                    match = validation.get("match", False)
                    match_icon = "✅" if match else "❌"
                    print(f"{match_icon} Validation match: {match}")
                    
                    metrics = validation.get("metrics", {})
                    if "mape" in metrics:
                        mape = metrics["mape"]
                        if mape is not None and mape != float('inf'):
                            print(f"   MAPE: {mape:.2f}%")
                        else:
                            print(f"   MAPE: N/A (expected value = 0 or undefined)")
                    if "accuracy" in metrics:
                        print(f"   Accuracy: {metrics['accuracy']*100:.1f}%")
                
            except Exception as e:
                print(f"❌ Test failed with exception: {e}")
                import traceback
                traceback.print_exc()
                
                test_result = {
                    "test_id": test_id,
                    "experiment_type": exp_type,
                    "execution_success": False,
                    "execution_time": time.time() - start_time,
                    "error": str(e),
                    "stages_completed": 0,
                    "total_stages": 0
                }
                batch_result["results"].append(test_result)
        
        # Generate summary
        batch_result["end_time"] = datetime.now().isoformat()
        batch_result["summary"] = self._generate_summary(batch_result["results"])
        
        # Save batch result
        self._save_batch_result(batch_result)
        
        # Print summary
        self._print_summary(batch_result)
        
        return batch_result
    
    def _filter_entries(self, entries: List[Dict], experiment_types: List[str],
                       limit: int) -> List[Dict]:
        """Filter test entries by experiment type and limit."""
        filtered = entries
        
        # Filter by experiment type
        if experiment_types:
            filtered = [e for e in filtered if e.get("experiment_type") in experiment_types]
        
        # Apply limit
        if limit:
            filtered = filtered[:limit]
        
        return filtered
    
    def _generate_summary(self, results: List[Dict]) -> Dict[str, Any]:
        """Generate aggregate summary statistics."""
        summary = {
            "total_tests": len(results),
            "successful_executions": 0,
            "failed_executions": 0,
            "validation_matches": 0,
            "validation_mismatches": 0,
            "by_experiment_type": {},
            "metrics": {
                "average_mape": [],
                "average_accuracy": [],
                "average_execution_time": []
            }
        }
        
        for result in results:
            exp_type = result["experiment_type"]
            
            # Count successes/failures
            if result["execution_success"]:
                summary["successful_executions"] += 1
            else:
                summary["failed_executions"] += 1
            
            # Count validation matches
            validation = result.get("validation", {})
            if validation.get("success"):
                if validation.get("match"):
                    summary["validation_matches"] += 1
                else:
                    summary["validation_mismatches"] += 1
            
            # Collect metrics
            metrics = validation.get("metrics", {})
            if "mape" in metrics and metrics["mape"] != float('inf'):
                summary["metrics"]["average_mape"].append(metrics["mape"])
            if "accuracy" in metrics:
                summary["metrics"]["average_accuracy"].append(metrics["accuracy"])
            
            summary["metrics"]["average_execution_time"].append(result["execution_time"])
            
            # By experiment type
            if exp_type not in summary["by_experiment_type"]:
                summary["by_experiment_type"][exp_type] = {
                    "total": 0,
                    "successful": 0,
                    "matched": 0,
                    "mape": [],
                    "accuracy": []
                }
            
            type_summary = summary["by_experiment_type"][exp_type]
            type_summary["total"] += 1
            if result["execution_success"]:
                type_summary["successful"] += 1
            if validation.get("match"):
                type_summary["matched"] += 1
            if "mape" in metrics:
                mape = metrics["mape"]
                if mape is not None and mape != float('inf'):
                    type_summary["mape"].append(mape)
            if "accuracy" in metrics:
                type_summary["accuracy"].append(metrics["accuracy"])
        
        # Calculate averages (filter out None values)
        valid_mapes = [m for m in summary["metrics"]["average_mape"] if m is not None]
        if valid_mapes:
            summary["metrics"]["average_mape"] = sum(valid_mapes) / len(valid_mapes)
        else:
            summary["metrics"]["average_mape"] = None
        
        if summary["metrics"]["average_accuracy"]:
            summary["metrics"]["average_accuracy"] = sum(summary["metrics"]["average_accuracy"]) / len(summary["metrics"]["average_accuracy"])
        else:
            summary["metrics"]["average_accuracy"] = None
        
        summary["metrics"]["average_execution_time"] = sum(summary["metrics"]["average_execution_time"]) / len(summary["metrics"]["average_execution_time"])
        
        # Calculate averages by type
        for exp_type, type_data in summary["by_experiment_type"].items():
            if type_data["mape"]:
                type_data["average_mape"] = sum(type_data["mape"]) / len(type_data["mape"])
            else:
                type_data["average_mape"] = None
            
            if type_data["accuracy"]:
                type_data["average_accuracy"] = sum(type_data["accuracy"]) / len(type_data["accuracy"])
            else:
                type_data["average_accuracy"] = None
            
            type_data["success_rate"] = type_data["successful"] / type_data["total"] if type_data["total"] > 0 else 0
            type_data["match_rate"] = type_data["matched"] / type_data["total"] if type_data["total"] > 0 else 0
            
            # Clean up raw lists
            del type_data["mape"]
            del type_data["accuracy"]
        
        return summary
    
    def _save_batch_result(self, batch_result: Dict[str, Any]):
        """Save batch result to JSON file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.output_dir / f"batch_evaluation_{timestamp}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(batch_result, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Batch results saved to: {output_file}")
    
    def _print_summary(self, batch_result: Dict[str, Any]):
        """Print batch evaluation summary."""
        summary = batch_result["summary"]
        
        print("\n" + "=" * 80)
        print("BATCH EVALUATION SUMMARY")
        print("=" * 80)
        
        print(f"\n📊 Overall Statistics:")
        print(f"   Total tests: {summary['total_tests']}")
        print(f"   Successful executions: {summary['successful_executions']} ({summary['successful_executions']/summary['total_tests']*100:.1f}%)")
        print(f"   Failed executions: {summary['failed_executions']}")
        print(f"   Validation matches: {summary['validation_matches']}")
        print(f"   Validation mismatches: {summary['validation_mismatches']}")
        
        print(f"\n📈 Average Metrics:")
        if summary["metrics"]["average_mape"] is not None:
            print(f"   MAPE: {summary['metrics']['average_mape']:.2f}%")
        if summary["metrics"]["average_accuracy"] is not None:
            print(f"   Accuracy: {summary['metrics']['average_accuracy']*100:.1f}%")
        print(f"   Execution time: {summary['metrics']['average_execution_time']:.2f}s per test")
        
        print(f"\n📋 By Experiment Type:")
        for exp_type, type_data in summary["by_experiment_type"].items():
            print(f"\n   {exp_type}:")
            print(f"      Total: {type_data['total']}")
            print(f"      Success rate: {type_data['success_rate']*100:.1f}%")
            print(f"      Match rate: {type_data['match_rate']*100:.1f}%")
            if type_data["average_mape"] is not None:
                print(f"      Average MAPE: {type_data['average_mape']:.2f}%")
            if type_data["average_accuracy"] is not None:
                print(f"      Average Accuracy: {type_data['average_accuracy']*100:.1f}%")
        
        print("\n" + "=" * 80)


def main():
    """Main function for batch evaluation."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run batch evaluation on BioLLM test set")
    parser.add_argument(
        "--test-set",
        default="TestSet/generated_test_set.json",
        help="Path to test set JSON file"
    )
    parser.add_argument(
        "--types",
        nargs="+",
        choices=["FBA", "GeneKnockout", "PhenotypePrediction", "PathwayAnalysis", "ConstraintBasedAnalysis"],
        help="Experiment types to include (default: all)"
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Maximum number of tests to run"
    )
    parser.add_argument(
        "--output",
        default="TestResult",
        help="Output directory for results"
    )
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        help="Auto-confirm batch execution"
    )
    
    args = parser.parse_args()
    
    # Run batch evaluation
    evaluator = BatchEvaluator(output_dir=args.output)
    batch_result = evaluator.run_batch(
        test_set_path=args.test_set,
        experiment_types=args.types,
        limit=args.limit,
        auto_confirm=args.yes
    )
    
    # Exit with appropriate code
    success_rate = batch_result["summary"]["successful_executions"] / batch_result["summary"]["total_tests"]
    if success_rate >= 0.9:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()

