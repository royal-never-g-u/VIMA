#!/usr/bin/env python3
"""
Calculate Test Result Statistics

This script analyzes test results from TestStruct/TestResult and calculates
various statistical metrics including success rates, match rates, and error rates.

Output: statistics_report.json
"""

import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict


class TestResultAnalyzer:
    """Analyze test results and calculate statistics."""
    
    def __init__(self, result_dir: str = "../TestResult", dataset_path: str = "../../DataSet/Summary/Complete_Dataset.json"):
        """
        Initialize analyzer.
        
        Args:
            result_dir: Path to TestResult directory (relative to this script)
            dataset_path: Path to Complete_Dataset.json (for expected values)
        """
        self.script_dir = Path(__file__).parent
        self.result_dir = (self.script_dir / result_dir).resolve()
        self.dataset_path = (self.script_dir / dataset_path).resolve()
        
        if not self.result_dir.exists():
            raise FileNotFoundError(f"Result directory not found: {self.result_dir}")
        
        # Load expected values from dataset
        self.expected_by_entry = self._load_expected_values()
        
        # Statistics containers
        self.total_runs = 0
        self.code_execution_errors = 0
        self.validation_success_false = 0
        self.validation_success_true = 0
        self.validation_exists = 0
        
        # All entries (for new metric)
        self.all_entries = {}  # {entry_id: {run_N: validation_success}}
        self.all_entries_exec = {}  # {entry_id: {run_N: code_execution_success}}
        
        # Non-FBA specific
        self.non_fba_entries = {}  # {entry_id: {run_N: {success, match}}}
        
        # Task type tracking for detailed breakdown
        self.stats_by_type = {}  # {task_type: {...}}
    
    def analyze(self):
        """Run complete analysis."""
        print("="*80)
        print("Analyzing Test Results")
        print("="*80)
        print(f"Result directory: {self.result_dir}")
        
        self._scan_all_results()
        stats = self._calculate_statistics()
        
        return stats
    
    def _scan_all_results(self):
        """Scan all test result directories."""
        print("\nScanning test results...")
        
        for entry_dir in self.result_dir.iterdir():
            if not entry_dir.is_dir() or entry_dir.name in ['small_set']:
                continue
            
            # Extract task type
            parts = entry_dir.name.split('_')
            task_type = parts[1] if len(parts) >= 2 else 'Unknown'
            entry_id = entry_dir.name
            
            # Initialize task type stats
            if task_type not in self.stats_by_type:
                self.stats_by_type[task_type] = {
                    'total_runs': 0,
                    'code_errors': 0,
                    'validation_success_true': 0,
                    'validation_success_false': 0,
                    'entries': {},  # {entry_id: {run_N: {success, match}}}
                }
            
            # Initialize entry tracking
            if entry_id not in self.all_entries:
                self.all_entries[entry_id] = {}
            if entry_id not in self.all_entries_exec:
                self.all_entries_exec[entry_id] = {}
            if entry_id not in self.stats_by_type[task_type]['entries']:
                self.stats_by_type[task_type]['entries'][entry_id] = {}
            
            # Process each run
            for run_dir in entry_dir.glob('run_*'):
                self.total_runs += 1
                self.stats_by_type[task_type]['total_runs'] += 1
                
                # Check code execution success (from experiment_result)
                exec_success = self._get_experiment_success(run_dir)
                self.all_entries_exec[entry_id][run_dir.name] = exec_success
                
                # Check for code execution errors
                has_error = self._has_code_execution_error(run_dir)
                if has_error:
                    self.code_execution_errors += 1
                    self.stats_by_type[task_type]['code_errors'] += 1
                
                # Check validation results
                validation_data = self._get_validation_data(run_dir)
                if validation_data is not None:
                    self.validation_exists += 1
                    success = validation_data.get('success', False)
                    match = validation_data.get('match', False)
                    
                    if success:
                        self.validation_success_true += 1
                        self.stats_by_type[task_type]['validation_success_true'] += 1
                    else:
                        self.validation_success_false += 1
                        self.stats_by_type[task_type]['validation_success_false'] += 1
                    
                    # Track all entries for new metric
                    self.all_entries[entry_id][run_dir.name] = success
                    
                    # Calculate judge success and accuracy for FBA
                    judge_success = False
                    accuracy_success = False
                    relative_error = None
                    if task_type == 'FBA' and success:
                        judge_success, accuracy_success = self._calculate_judge_and_accuracy(
                            entry_id, validation_data
                        )
                        # Extract relative_error for FBA
                        details = validation_data.get('details', {})
                        growth_rate_info = details.get('growth_rate', {})
                        relative_error = growth_rate_info.get('relative_error')
                    
                    # Track by type (include exec_success, judge_success, accuracy_success, and relative_error)
                    self.stats_by_type[task_type]['entries'][entry_id][run_dir.name] = {
                        'exec_success': exec_success,
                        'success': success,
                        'match': match,
                        'judge_success': judge_success,
                        'accuracy_success': accuracy_success,
                        'relative_error': relative_error
                    }
                
                # Track non-FBA entries
                if task_type != 'FBA':
                    if entry_id not in self.non_fba_entries:
                        self.non_fba_entries[entry_id] = {}
                    
                    if validation_data is not None:
                        self.non_fba_entries[entry_id][run_dir.name] = {
                            'success': validation_data.get('success', False),
                            'match': validation_data.get('match', False)
                        }
        
        print(f"✅ Scanned {self.total_runs} test runs")
    
    def _load_expected_values(self) -> dict:
        """Load expected values from dataset for judge calculation."""
        expected_by_entry = {}
        
        if not self.dataset_path.exists():
            print(f"⚠️  Dataset not found: {self.dataset_path}")
            return expected_by_entry
        
        try:
            with open(self.dataset_path) as f:
                dataset = json.load(f)
            
            for entry in dataset['entries']:
                entry_id = entry['entry_id']
                expected_results = entry.get('expected_results', {})
                value = expected_results.get('value', {})
                
                if entry['experiment_type'] == 'FBA':
                    expected_by_entry[entry_id] = value.get('growth_rate')
            
            print(f"✅ Loaded expected values for {len(expected_by_entry)} FBA entries")
        except Exception as e:
            print(f"⚠️  Failed to load dataset: {e}")
        
        return expected_by_entry
    
    def _get_experiment_success(self, run_dir: Path) -> bool:
        """Get code execution success from experiment_result."""
        exp_file = run_dir / '05_experiment_result.json'
        
        if not exp_file.exists():
            return False
        
        try:
            with open(exp_file) as f:
                exp_data = json.load(f)
            return exp_data.get('success', False)
        except:
            return False
    
    def _has_code_execution_error(self, run_dir: Path) -> bool:
        """Check if a run has code execution error."""
        exp_file = run_dir / '05_experiment_result.json'
        
        if not exp_file.exists():
            return False
        
        try:
            with open(exp_file) as f:
                exp_data = json.load(f)
            
            if not exp_data.get('success', True):
                error_msg = exp_data.get('error', '').lower()
                code_error_keywords = [
                    'code execution failed',
                    'execution failed',
                    'syntax error',
                    'python error',
                    'template execution failed',
                    'failed to execute'
                ]
                return any(keyword in error_msg for keyword in code_error_keywords)
        except:
            pass
        
        return False
    
    def _get_validation_data(self, run_dir: Path) -> dict:
        """Get validation data from a run directory."""
        val_file = run_dir / '08_validation.json'
        
        if not val_file.exists():
            return None
        
        try:
            with open(val_file) as f:
                return json.load(f)
        except:
            return None
    
    def _calculate_judge_and_accuracy(self, entry_id: str, validation_data: dict) -> tuple:
        """
        Calculate judge success and accuracy for FBA entries.
        
        Judge Rule:
        - If expected=0 and actual=0 → Success
        - If expected≠0 and actual≠0 → Success
        - Otherwise → Failure
        
        Accuracy Rule (only if judge success):
        - If relative_error < 0.3 → Success
        - Otherwise → Failure
        
        Args:
            entry_id: Entry ID
            validation_data: Validation data from 08_validation.json
            
        Returns:
            Tuple of (judge_success, accuracy_success)
        """
        # Get expected value
        expected = self.expected_by_entry.get(entry_id)
        if expected is None:
            return False, False
        
        # Get actual value
        details = validation_data.get('details', {})
        growth_rate_info = details.get('growth_rate', {})
        actual = growth_rate_info.get('actual')
        relative_error = growth_rate_info.get('relative_error')
        
        if actual is None:
            return False, False
        
        # Step 1: Apply judge rule
        expected_is_zero = (expected == 0 or expected == 0.0)
        actual_is_zero = (actual == 0 or actual == 0.0)
        
        judge_success = False
        if expected_is_zero and actual_is_zero:
            judge_success = True  # Both zero
        elif not expected_is_zero and not actual_is_zero:
            judge_success = True  # Both non-zero
        
        # Step 2: Apply accuracy rule (only if judge success)
        accuracy_success = False
        if judge_success and relative_error is not None:
            if relative_error < 0.3:
                accuracy_success = True
        
        return judge_success, accuracy_success
    
    def _calculate_statistics(self) -> dict:
        """Calculate all required statistics."""
        print("\nCalculating statistics...")
        
        stats = {
            "metadata": {
                "analysis_date": datetime.now().isoformat(),
                "result_directory": str(self.result_dir),
                "total_runs_analyzed": self.total_runs
            },
            "metrics": {}
        }
        
        # Metric 1: Code execution error rate
        stats["metrics"]["1_code_execution_error_rate"] = {
            "description": "Code execution errors / Total runs",
            "numerator": self.code_execution_errors,
            "denominator": self.total_runs,
            "rate": self.code_execution_errors / self.total_runs if self.total_runs > 0 else 0,
            "percentage": f"{self.code_execution_errors / self.total_runs * 100:.2f}%" if self.total_runs > 0 else "0.00%"
        }
        
        # Metric 1b: At least one code execution success per entry
        total_entries = len(self.all_entries_exec)
        at_least_one_exec_success = sum(
            1 for runs in self.all_entries_exec.values() 
            if runs and any(runs.values())
        )
        
        stats["metrics"]["1b_at_least_one_code_execution_success"] = {
            "description": "Entries with at least one code execution success / Total entries",
            "numerator": at_least_one_exec_success,
            "denominator": total_entries,
            "rate": at_least_one_exec_success / total_entries if total_entries > 0 else 0,
            "percentage": f"{at_least_one_exec_success / total_entries * 100:.2f}%" if total_entries > 0 else "0.00%"
        }
        
        # Metric 2: Validation failure rate
        stats["metrics"]["2_validation_failure_rate"] = {
            "description": "Validation success=false / Total runs",
            "numerator": self.validation_success_false,
            "denominator": self.total_runs,
            "rate": self.validation_success_false / self.total_runs if self.total_runs > 0 else 0,
            "percentage": f"{self.validation_success_false / self.total_runs * 100:.2f}%" if self.total_runs > 0 else "0.00%"
        }
        
        # Metric 2b: At least one validation success per entry
        at_least_one_validation_success = sum(1 for runs in self.all_entries.values() if any(runs.values()))
        
        stats["metrics"]["2b_at_least_one_validation_success"] = {
            "description": "Entries with at least one validation success=true / Total entries",
            "numerator": at_least_one_validation_success,
            "denominator": total_entries,
            "rate": at_least_one_validation_success / total_entries if total_entries > 0 else 0,
            "percentage": f"{at_least_one_validation_success / total_entries * 100:.2f}%" if total_entries > 0 else "0.00%"
        }
        
        # Calculate non-FBA statistics
        total_non_fba_entries = len(self.non_fba_entries)
        
        # Count run_1 statistics
        run_1_match_true = 0
        run_1_success_true = 0
        
        for entry_id, runs in self.non_fba_entries.items():
            if 'run_1' in runs:
                if runs['run_1']['success']:
                    run_1_success_true += 1
                if runs['run_1']['match']:
                    run_1_match_true += 1
        
        # Count any run statistics
        any_run_match_true = 0
        any_run_success_true = 0
        
        for entry_id, runs in self.non_fba_entries.items():
            has_match = False
            has_success = False
            
            for run_name, data in runs.items():
                if data['success']:
                    has_success = True
                if data['match']:
                    has_match = True
            
            if has_success:
                any_run_success_true += 1
            if has_match:
                any_run_match_true += 1
        
        # Metric 3: Non-FBA run_1 match rate (vs total entries)
        stats["metrics"]["3_non_fba_run1_match_vs_total"] = {
            "description": "Non-FBA run_1 match entries / Total non-FBA entries",
            "numerator": run_1_match_true,
            "denominator": total_non_fba_entries,
            "rate": run_1_match_true / total_non_fba_entries if total_non_fba_entries > 0 else 0,
            "percentage": f"{run_1_match_true / total_non_fba_entries * 100:.2f}%" if total_non_fba_entries > 0 else "0.00%"
        }
        
        # Metric 4: Non-FBA run_1 match rate (vs success entries)
        stats["metrics"]["4_non_fba_run1_match_vs_success"] = {
            "description": "Non-FBA run_1 match entries / run_1 success=true entries",
            "numerator": run_1_match_true,
            "denominator": run_1_success_true,
            "rate": run_1_match_true / run_1_success_true if run_1_success_true > 0 else 0,
            "percentage": f"{run_1_match_true / run_1_success_true * 100:.2f}%" if run_1_success_true > 0 else "0.00%"
        }
        
        # Metric 5: Non-FBA any run match rate (vs total entries)
        stats["metrics"]["5_non_fba_any_run_match_vs_total"] = {
            "description": "Non-FBA entries with at least one match / Total non-FBA entries",
            "numerator": any_run_match_true,
            "denominator": total_non_fba_entries,
            "rate": any_run_match_true / total_non_fba_entries if total_non_fba_entries > 0 else 0,
            "percentage": f"{any_run_match_true / total_non_fba_entries * 100:.2f}%" if total_non_fba_entries > 0 else "0.00%"
        }
        
        # Metric 6: Non-FBA any run match rate (vs success entries)
        stats["metrics"]["6_non_fba_any_run_match_vs_success"] = {
            "description": "Non-FBA entries with at least one match / Entries with at least one success=true",
            "numerator": any_run_match_true,
            "denominator": any_run_success_true,
            "rate": any_run_match_true / any_run_success_true if any_run_success_true > 0 else 0,
            "percentage": f"{any_run_match_true / any_run_success_true * 100:.2f}%" if any_run_success_true > 0 else "0.00%"
        }
        
        # Additional summary statistics
        stats["summary"] = {
            "total_runs": self.total_runs,
            "total_entries": total_entries,
            "entries_with_at_least_one_exec_success": at_least_one_exec_success,
            "entries_with_at_least_one_validation_success": at_least_one_validation_success,
            "code_execution_errors": self.code_execution_errors,
            "validation_success_true": self.validation_success_true,
            "validation_success_false": self.validation_success_false,
            "validation_exists": self.validation_exists,
            "non_fba_entries": {
                "total": total_non_fba_entries,
                "run_1_match_true": run_1_match_true,
                "run_1_success_true": run_1_success_true,
                "any_run_match_true": any_run_match_true,
                "any_run_success_true": any_run_success_true
            }
        }
        
        # Calculate metrics by task type
        stats["metrics_by_task_type"] = self._calculate_metrics_by_type()
        
        return stats
    
    def _calculate_metrics_by_type(self) -> dict:
        """Calculate all metrics broken down by task type."""
        metrics_by_type = {}
        
        for task_type in ['FBA', 'GK', 'PP', 'PA', 'CA']:
            if task_type not in self.stats_by_type:
                continue
            
            type_stats = self.stats_by_type[task_type]
            total_runs = type_stats['total_runs']
            total_entries = len(type_stats['entries'])
            
            # Skip if no data
            if total_runs == 0:
                continue
            
            metrics = {}
            
            # Metric 1: Code execution error rate
            metrics["1_code_execution_error_rate"] = {
                "numerator": type_stats['code_errors'],
                "denominator": total_runs,
                "percentage": f"{type_stats['code_errors'] / total_runs * 100:.2f}%" if total_runs > 0 else "0.00%"
            }
            
            # Metric 1b: At least one code execution success per entry
            at_least_one_exec_success = sum(
                1 for entry_runs in type_stats['entries'].values()
                if any(run.get('exec_success', False) for run in entry_runs.values())
            )
            metrics["1b_at_least_one_code_execution_success"] = {
                "numerator": at_least_one_exec_success,
                "denominator": total_entries,
                "percentage": f"{at_least_one_exec_success / total_entries * 100:.2f}%" if total_entries > 0 else "0.00%"
            }
            
            # Metric 2: Validation failure rate
            metrics["2_validation_failure_rate"] = {
                "numerator": type_stats['validation_success_false'],
                "denominator": total_runs,
                "percentage": f"{type_stats['validation_success_false'] / total_runs * 100:.2f}%" if total_runs > 0 else "0.00%"
            }
            
            # Metric 2b: At least one validation success per entry
            at_least_one_validation_success = sum(
                1 for entry_runs in type_stats['entries'].values()
                if any(run['success'] for run in entry_runs.values())
            )
            metrics["2b_at_least_one_validation_success"] = {
                "numerator": at_least_one_validation_success,
                "denominator": total_entries,
                "percentage": f"{at_least_one_validation_success / total_entries * 100:.2f}%" if total_entries > 0 else "0.00%"
            }
            
            # Metrics 3-6: Type-specific metrics
            if task_type == 'FBA':
                # FBA-specific metrics: validation success rates
                # (FBA is numeric, so we track success rather than match)
                
                # Count run_1 success
                fba_run_1_success = sum(
                    1 for entry_runs in type_stats['entries'].values()
                    if 'run_1' in entry_runs and entry_runs['run_1']['success']
                )
                
                # Count at least one success
                fba_any_success = sum(
                    1 for entry_runs in type_stats['entries'].values()
                    if any(run['success'] for run in entry_runs.values())
                )
                
                metrics["7_fba_run1_success_vs_total"] = {
                    "numerator": fba_run_1_success,
                    "denominator": total_entries,
                    "percentage": f"{fba_run_1_success / total_entries * 100:.2f}%" if total_entries > 0 else "0.00%"
                }
                
                metrics["8_fba_at_least_one_success_vs_total"] = {
                    "numerator": fba_any_success,
                    "denominator": total_entries,
                    "percentage": f"{fba_any_success / total_entries * 100:.2f}%" if total_entries > 0 else "0.00%"
                }
                
                # FBA Judge metrics (qualitative growth prediction)
                fba_run_1_judge = sum(
                    1 for entry_runs in type_stats['entries'].values()
                    if 'run_1' in entry_runs and entry_runs['run_1'].get('judge_success', False)
                )
                
                fba_any_judge = sum(
                    1 for entry_runs in type_stats['entries'].values()
                    if any(run.get('judge_success', False) for run in entry_runs.values())
                )
                
                metrics["9_fba_run1_judge_vs_total"] = {
                    "numerator": fba_run_1_judge,
                    "denominator": total_entries,
                    "percentage": f"{fba_run_1_judge / total_entries * 100:.2f}%" if total_entries > 0 else "0.00%"
                }
                
                metrics["10_fba_at_least_one_judge_vs_total"] = {
                    "numerator": fba_any_judge,
                    "denominator": total_entries,
                    "percentage": f"{fba_any_judge / total_entries * 100:.2f}%" if total_entries > 0 else "0.00%"
                }
                
                # FBA Judge metrics with run_1 validation success as denominator
                # Count entries where run_1 has validation success=true
                fba_run_1_validation_success = sum(
                    1 for entry_runs in type_stats['entries'].values()
                    if 'run_1' in entry_runs and entry_runs['run_1']['success']
                )
                
                metrics["11_fba_run1_judge_vs_run1_validation_success"] = {
                    "numerator": fba_run_1_judge,
                    "denominator": fba_run_1_validation_success,
                    "percentage": f"{fba_run_1_judge / fba_run_1_validation_success * 100:.2f}%" if fba_run_1_validation_success > 0 else "0.00%"
                }
                
                metrics["12_fba_at_least_one_judge_vs_validation_success"] = {
                    "numerator": fba_any_judge,
                    "denominator": fba_any_success,
                    "percentage": f"{fba_any_judge / fba_any_success * 100:.2f}%" if fba_any_success > 0 else "0.00%"
                }
                
                # FBA Accuracy metrics (judge success + relative_error < 0.3)
                fba_run_1_accuracy = sum(
                    1 for entry_runs in type_stats['entries'].values()
                    if 'run_1' in entry_runs and entry_runs['run_1'].get('accuracy_success', False)
                )
                
                fba_any_accuracy = sum(
                    1 for entry_runs in type_stats['entries'].values()
                    if any(run.get('accuracy_success', False) for run in entry_runs.values())
                )
                
                metrics["13_fba_run1_accuracy_vs_total"] = {
                    "numerator": fba_run_1_accuracy,
                    "denominator": total_entries,
                    "percentage": f"{fba_run_1_accuracy / total_entries * 100:.2f}%" if total_entries > 0 else "0.00%"
                }
                
                metrics["14_fba_at_least_one_accuracy_vs_total"] = {
                    "numerator": fba_any_accuracy,
                    "denominator": total_entries,
                    "percentage": f"{fba_any_accuracy / total_entries * 100:.2f}%" if total_entries > 0 else "0.00%"
                }
                
                # FBA Accuracy metrics with run_1 validation success as denominator
                metrics["15_fba_run1_accuracy_vs_run1_validation_success"] = {
                    "numerator": fba_run_1_accuracy,
                    "denominator": fba_run_1_validation_success,
                    "percentage": f"{fba_run_1_accuracy / fba_run_1_validation_success * 100:.2f}%" if fba_run_1_validation_success > 0 else "0.00%"
                }
                
                metrics["16_fba_at_least_one_accuracy_vs_validation_success"] = {
                    "numerator": fba_any_accuracy,
                    "denominator": fba_any_success,
                    "percentage": f"{fba_any_accuracy / fba_any_success * 100:.2f}%" if fba_any_success > 0 else "0.00%"
                }
                
                # FBA Accuracy metrics with run_1 judge success as denominator
                # Count entries where run_1 has judge success=true
                fba_run_1_judge_count = sum(
                    1 for entry_runs in type_stats['entries'].values()
                    if 'run_1' in entry_runs and entry_runs['run_1'].get('judge_success', False)
                )
                
                metrics["17_fba_run1_accuracy_vs_run1_judge_success"] = {
                    "numerator": fba_run_1_accuracy,
                    "denominator": fba_run_1_judge_count,
                    "percentage": f"{fba_run_1_accuracy / fba_run_1_judge_count * 100:.2f}%" if fba_run_1_judge_count > 0 else "0.00%"
                }
                
                metrics["18_fba_at_least_one_accuracy_vs_judge_success"] = {
                    "numerator": fba_any_accuracy,
                    "denominator": fba_any_judge,
                    "percentage": f"{fba_any_accuracy / fba_any_judge * 100:.2f}%" if fba_any_judge > 0 else "0.00%"
                }
                
                # FBA Average relative_error for judge=true entries
                # Metric 19: Average of run_1 relative_error (where run_1 judge=true)
                run_1_errors = [
                    runs['run_1']['relative_error']
                    for runs in type_stats['entries'].values()
                    if 'run_1' in runs 
                    and runs['run_1'].get('judge_success', False)
                    and runs['run_1'].get('relative_error') is not None
                ]
                
                avg_run_1_error = sum(run_1_errors) / len(run_1_errors) if run_1_errors else None
                
                metrics["19_fba_avg_relative_error_run1_judge_true"] = {
                    "sample_count": len(run_1_errors),
                    "average_relative_error": avg_run_1_error,
                    "percentage": f"{avg_run_1_error * 100:.2f}%" if avg_run_1_error is not None else "N/A"
                }
                
                # Metric 20: Average of minimum relative_error per entry (among judge=true runs)
                min_errors_per_entry = []
                for entry_runs in type_stats['entries'].values():
                    judge_true_errors = [
                        run.get('relative_error')
                        for run in entry_runs.values()
                        if run.get('judge_success', False) 
                        and run.get('relative_error') is not None
                    ]
                    if judge_true_errors:
                        min_errors_per_entry.append(min(judge_true_errors))
                
                avg_min_error = sum(min_errors_per_entry) / len(min_errors_per_entry) if min_errors_per_entry else None
                
                metrics["20_fba_avg_min_relative_error_judge_true"] = {
                    "sample_count": len(min_errors_per_entry),
                    "average_relative_error": avg_min_error,
                    "percentage": f"{avg_min_error * 100:.2f}%" if avg_min_error is not None else "N/A"
                }
                
            else:
                # Non-FBA types: track match rates
                # Count run_1 stats
                run_1_match = sum(
                    1 for entry_runs in type_stats['entries'].values()
                    if 'run_1' in entry_runs and entry_runs['run_1']['match']
                )
                run_1_success = sum(
                    1 for entry_runs in type_stats['entries'].values()
                    if 'run_1' in entry_runs and entry_runs['run_1']['success']
                )
                
                # Count any run stats
                any_run_match = sum(
                    1 for entry_runs in type_stats['entries'].values()
                    if any(run['match'] for run in entry_runs.values())
                )
                any_run_success = sum(
                    1 for entry_runs in type_stats['entries'].values()
                    if any(run['success'] for run in entry_runs.values())
                )
                
                metrics["3_non_fba_run1_match_vs_total"] = {
                    "numerator": run_1_match,
                    "denominator": total_entries,
                    "percentage": f"{run_1_match / total_entries * 100:.2f}%" if total_entries > 0 else "0.00%"
                }
                
                metrics["4_non_fba_run1_match_vs_success"] = {
                    "numerator": run_1_match,
                    "denominator": run_1_success,
                    "percentage": f"{run_1_match / run_1_success * 100:.2f}%" if run_1_success > 0 else "0.00%"
                }
                
                metrics["5_non_fba_any_run_match_vs_total"] = {
                    "numerator": any_run_match,
                    "denominator": total_entries,
                    "percentage": f"{any_run_match / total_entries * 100:.2f}%" if total_entries > 0 else "0.00%"
                }
                
                metrics["6_non_fba_any_run_match_vs_success"] = {
                    "numerator": any_run_match,
                    "denominator": any_run_success,
                    "percentage": f"{any_run_match / any_run_success * 100:.2f}%" if any_run_success > 0 else "0.00%"
                }
            
            metrics_by_type[task_type] = {
                "total_runs": total_runs,
                "total_entries": total_entries,
                "metrics": metrics
            }
        
        return metrics_by_type
    
    def print_report(self, stats: dict):
        """Print statistics report to console."""
        print("\n" + "="*80)
        print("STATISTICS REPORT")
        print("="*80)
        
        print(f"\n📊 Analysis Date: {stats['metadata']['analysis_date']}")
        print(f"📁 Total Runs: {stats['metadata']['total_runs_analyzed']}")
        
        print(f"\n" + "="*80)
        print("KEY METRICS")
        print("="*80)
        
        for key in sorted(stats['metrics'].keys()):
            metric = stats['metrics'][key]
            print(f"\n{key}:")
            print(f"  {metric['description']}")
            print(f"  {metric['numerator']}/{metric['denominator']} = {metric['percentage']}")
        
        print(f"\n" + "="*80)
        print("SUMMARY")
        print("="*80)
        summary = stats['summary']
        print(f"\nTotal runs: {summary['total_runs']}")
        print(f"Code execution errors: {summary['code_execution_errors']}")
        print(f"Validation success=true: {summary['validation_success_true']}")
        print(f"Validation success=false: {summary['validation_success_false']}")
        
        print(f"\nNon-FBA entries: {summary['non_fba_entries']['total']}")
        print(f"  run_1 match=true: {summary['non_fba_entries']['run_1_match_true']}")
        print(f"  run_1 success=true: {summary['non_fba_entries']['run_1_success_true']}")
        print(f"  any run match=true: {summary['non_fba_entries']['any_run_match_true']}")
        print(f"  any run success=true: {summary['non_fba_entries']['any_run_success_true']}")
        
        # Print metrics by task type
        if "metrics_by_task_type" in stats:
            print(f"\n" + "="*80)
            print("METRICS BY TASK TYPE")
            print("="*80)
            
            for task_type in ['FBA', 'GK', 'PP', 'PA', 'CA']:
                if task_type not in stats["metrics_by_task_type"]:
                    continue
                
                type_data = stats["metrics_by_task_type"][task_type]
                print(f"\n{task_type}:")
                print(f"  Total runs: {type_data['total_runs']}")
                print(f"  Total entries: {type_data['total_entries']}")
                
                for metric_key in sorted(type_data['metrics'].keys()):
                    metric = type_data['metrics'][metric_key]
                    # Handle different metric formats
                    if 'numerator' in metric:
                        # Standard ratio metric
                        print(f"  {metric_key}: {metric['numerator']}/{metric['denominator']} = {metric['percentage']}")
                    elif 'average_relative_error' in metric:
                        # Average error metric
                        print(f"  {metric_key}: {metric['percentage']} (n={metric['sample_count']})")
    
    def save_report(self, stats: dict, output_file: str = "statistics_report.json"):
        """Save statistics report to JSON file."""
        output_path = self.script_dir / output_file
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(stats, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Report saved to: {output_path}")
        return output_path


def main():
    """Main entry point."""
    print("Test Result Statistics Calculator")
    print("="*80)
    
    try:
        # Initialize analyzer
        analyzer = TestResultAnalyzer()
        
        # Run analysis
        stats = analyzer.analyze()
        
        # Print report
        analyzer.print_report(stats)
        
        # Save report
        analyzer.save_report(stats)
        
        print("\n" + "="*80)
        print("✅ Analysis complete!")
        print("="*80)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())

