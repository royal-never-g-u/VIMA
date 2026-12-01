#!/usr/bin/env python3
"""
Run Specific Test Cases - Execute selected test entries

This script runs specific test cases by their test IDs,
useful for debugging or re-running failed tests.
Results will overwrite existing results in the same directory.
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


class SpecificTestRunner:
    """Run specific test cases by test ID."""
    
    def __init__(self, output_dir: str = "TestResult"):
        """
        Initialize test runner.
        
        Args:
            output_dir: Base directory for test results
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.executor = None
    
    def run_tests(self, test_ids: List[str], test_set_path: str = "TestSet/generated_test_set.json") -> Dict[str, Any]:
        """
        Run specific tests by their IDs.
        
        Args:
            test_ids: List of test IDs to run (e.g., ["TEST_FBA_001", "TEST_FBA_002"])
            test_set_path: Path to test set JSON file
            
        Returns:
            Dict containing test results
        """
        print("=" * 80)
        print("SPECIFIC TEST RUNNER - BioLLM Test Suite")
        print("=" * 80)
        
        # Load test set
        test_set_file = Path(test_set_path)
        if not test_set_file.exists():
            print(f"❌ Error: Test set file not found: {test_set_path}")
            sys.exit(1)
        
        with open(test_set_file, 'r', encoding='utf-8') as f:
            test_set = json.load(f)
        
        # Find matching test entries
        all_entries = test_set.get("entries", [])
        selected_entries = []
        
        for test_id in test_ids:
            found = False
            for entry in all_entries:
                if entry.get("test_entry_id") == test_id:
                    selected_entries.append(entry)
                    found = True
                    break
            if not found:
                print(f"⚠️  Warning: Test ID not found: {test_id}")
        
        if not selected_entries:
            print(f"❌ Error: No matching test entries found")
            sys.exit(1)
        
        print(f"\n📊 Test Configuration:")
        print(f"   Total tests to run: {len(selected_entries)}")
        
        # Show test list
        print(f"\n📋 Tests to run:")
        for i, entry in enumerate(selected_entries, 1):
            test_id = entry['test_entry_id']
            exp_type = entry['experiment_type']
            result_dir = self.output_dir / test_id
            
            status = "🔄 Will overwrite" if result_dir.exists() else "🆕 New"
            print(f"   {i}. {test_id} ({exp_type}) - {status}")
        
        # Initialize executor
        print("\n🚀 Initializing BioLLM executor...")
        self.executor = get_biollm_executor(output_dir=str(self.output_dir))
        
        # Run tests
        test_results = {
            "start_time": datetime.now().isoformat(),
            "test_ids": test_ids,
            "total_tests": len(selected_entries),
            "results": [],
            "summary": {}
        }
        
        print("\n" + "=" * 80)
        print("EXECUTING TESTS")
        print("=" * 80)
        
        for i, entry in enumerate(selected_entries, 1):
            test_id = entry["test_entry_id"]
            exp_type = entry["experiment_type"]
            
            print(f"\n{'='*80}")
            print(f"Test {i}/{len(selected_entries)}: {test_id} ({exp_type})")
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
                
                test_results["results"].append(test_result)
                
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
                            print(f"   MAPE: N/A")
                    if "accuracy" in metrics:
                        print(f"   Accuracy: {metrics['accuracy']*100:.1f}%")
                
                # Show result location
                result_dir = self.output_dir / test_id
                print(f"📁 Results saved to: {result_dir}/")
                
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
                test_results["results"].append(test_result)
        
        # Generate summary
        test_results["end_time"] = datetime.now().isoformat()
        test_results["summary"] = self._generate_summary(test_results["results"])
        
        # Print summary
        self._print_summary(test_results)
        
        return test_results
    
    def _generate_summary(self, results: List[Dict]) -> Dict[str, Any]:
        """Generate summary statistics."""
        summary = {
            "total_tests": len(results),
            "successful_executions": 0,
            "failed_executions": 0,
            "validation_matches": 0,
            "validation_mismatches": 0,
            "metrics": {
                "average_mape": [],
                "average_accuracy": [],
                "average_execution_time": []
            }
        }
        
        for result in results:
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
        
        # Calculate averages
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
        
        return summary
    
    def _print_summary(self, test_results: Dict[str, Any]):
        """Print test results summary."""
        summary = test_results["summary"]
        
        print("\n" + "=" * 80)
        print("TEST EXECUTION SUMMARY")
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
        
        print(f"\n📋 Individual Test Results:")
        for result in test_results["results"]:
            test_id = result["test_id"]
            success = result["execution_success"]
            match = result.get("validation", {}).get("match", False)
            
            success_icon = "✅" if success else "❌"
            match_icon = "✅" if match else "❌"
            
            print(f"   {success_icon} {test_id}: Execution {success_icon} | Validation {match_icon}")
        
        print("\n" + "=" * 80)


def main():
    """Main function for running specific tests."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run specific test cases by test ID")
    parser.add_argument(
        "test_ids",
        nargs="+",
        help="Test IDs to run (e.g., TEST_FBA_001 TEST_FBA_002)"
    )
    parser.add_argument(
        "--test-set",
        default="TestSet/generated_test_set.json",
        help="Path to test set JSON file"
    )
    parser.add_argument(
        "--output",
        default="TestResult",
        help="Output directory for results"
    )
    
    args = parser.parse_args()
    
    # Run specific tests
    runner = SpecificTestRunner(output_dir=args.output)
    test_results = runner.run_tests(
        test_ids=args.test_ids,
        test_set_path=args.test_set
    )
    
    # Exit with appropriate code
    success_rate = test_results["summary"]["successful_executions"] / test_results["summary"]["total_tests"]
    if success_rate == 1.0:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()

