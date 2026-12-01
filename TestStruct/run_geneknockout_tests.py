#!/usr/bin/env python3
"""
Run GeneKnockout Test Cases

This script runs all available GeneKnockout test cases and overwrites existing results.
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from run_specific_tests import SpecificTestRunner


def main():
    """Run all GeneKnockout test cases."""
    print("=" * 80)
    print("Running GeneKnockout Test Cases")
    print("=" * 80)
    
    # Define test IDs
    test_ids = [
        "TEST_GeneKnockout_004",
        "TEST_GeneKnockout_005",
        "TEST_GeneKnockout_006"
    ]
    
    print(f"\n📋 Will run {len(test_ids)} GeneKnockout tests:")
    for test_id in test_ids:
        print(f"   - {test_id}")
    
    print("\n⚠️  Note: Existing results will be overwritten")
    print("\n✅ Starting test execution automatically...")
    
    # Run tests
    runner = SpecificTestRunner(output_dir="TestResult")
    test_results = runner.run_tests(
        test_ids=test_ids,
        test_set_path="TestSet/generated_test_set.json"
    )
    
    # Print final summary
    print("\n" + "=" * 80)
    print("✅ ALL TESTS COMPLETED")
    print("=" * 80)
    
    summary = test_results["summary"]
    success_rate = summary["successful_executions"] / summary["total_tests"] * 100
    
    print(f"\n📊 Final Results:")
    print(f"   Success Rate: {success_rate:.1f}%")
    print(f"   Successful: {summary['successful_executions']}/{summary['total_tests']}")
    print(f"   Validation Matches: {summary['validation_matches']}/{summary['total_tests']}")
    
    print(f"\n📁 Results Location:")
    for test_id in test_ids:
        result_dir = Path("TestResult") / test_id
        if result_dir.exists():
            print(f"   - {result_dir}/")
    
    # Exit with appropriate code
    if success_rate == 100:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()

