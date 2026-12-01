#!/usr/bin/env python3
"""
Run Fixed PathwayAnalysis Test Cases

Re-run all PathwayAnalysis tests that were fixed in the dataset
to verify they now pass validation.
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from run_specific_tests import SpecificTestRunner


def main():
    """Run all fixed PathwayAnalysis test cases."""
    print("=" * 80)
    print("Running Fixed PathwayAnalysis Test Cases")
    print("=" * 80)
    
    # All 3 PathwayAnalysis tests (including the one that failed)
    test_ids = [
        "TEST_PathwayAnalysis_010",  # Yeast5 - TCA_Cycle (was passing)
        "TEST_PathwayAnalysis_011",  # Yeast5 - Sterol_Biosynthesis (was passing)
        "TEST_PathwayAnalysis_012",  # iJO1366 - Glyoxylate_Shunt (was FAILING - now fixed)
    ]
    
    print(f"\n📋 Will run {len(test_ids)} PathwayAnalysis tests:")
    for test_id in test_ids:
        status = "✗ FAILING" if test_id == "TEST_PathwayAnalysis_012" else "✓ passing"
        print(f"   - {test_id} (was {status})")
    
    print("\n⚠️  Note: Existing results will be overwritten")
    print("\n✅ Starting test execution (this may take several minutes)...")
    print()
    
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
    print(f"   Successful Executions: {summary['successful_executions']}/{summary['total_tests']}")
    print(f"   Validation Matches: {summary['validation_matches']}/{summary['total_tests']}")
    
    print(f"\n📁 Results Location:")
    for test_id in test_ids:
        result_dir = Path("TestResult") / test_id
        if result_dir.exists():
            print(f"   - {result_dir}/")
    
    # Detailed validation status
    print(f"\n📋 Validation Details:")
    for test_id in test_ids:
        validation_file = Path("TestResult") / test_id / "08_validation.json"
        if validation_file.exists():
            import json
            with open(validation_file, 'r') as f:
                validation = json.load(f)
            match_status = "✓ MATCH" if validation.get('match') else "✗ MISMATCH"
            print(f"   {test_id}: {match_status}")
        else:
            print(f"   {test_id}: ⚠️  No validation file")
    
    # Exit with appropriate code
    if summary['validation_matches'] == summary['total_tests']:
        print("\n🎉 SUCCESS: All tests passed validation!")
        sys.exit(0)
    else:
        print(f"\n⚠️  WARNING: {summary['total_tests'] - summary['validation_matches']} test(s) failed validation")
        sys.exit(1)


if __name__ == "__main__":
    main()

