#!/usr/bin/env python3
"""
Self-Evolution Testing Script with ReviewAgent Integration

This script extends the complete dataset testing with intelligent review and correction:
- Run 1: Normal execution
- Review: LLM analyzes Run 1 and generates corrected configuration
- Run 2: Execute with corrected configuration (if improvement needed)
- Run 3 (skip mode 3 only): If Run 2 not match, review Run 2 and execute Run 3
- Select best result

Output Directory:
    The output directory is automatically determined based on the LLM model in config.py:
    - GPT models (openai/gpt-*) -> TestStruct/Gpt
    - Gemini models (google/gemini-*) -> TestStruct/Gemini
    - Claude models (anthropic/claude-*) -> TestStruct/Claude
    - Qwen models (qwen/*) -> TestStruct/Qwen
    - Custom output can be specified with --output flag

Skip Modes:
- Mode 1: Skip entries with any successful validation
- Mode 2: Skip when run_1 matched or run_2 already exists
- Mode 3: Skip when run_1 or run_2 matched, execute run_3 if run_2 not match

Usage:
    python test_self_evolution.py --skip-mode 1 --limit 10
    python test_self_evolution.py --skip-mode 2 --limit 10
    python test_self_evolution.py --skip-mode 3 --limit 10
    python test_self_evolution.py --dataset DataSet/Summary/Complete_Dataset.json
    python test_self_evolution.py --output TestStruct/CustomOutput
"""

import json
import sys
import time
import signal
import shutil
import multiprocessing
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional

# Add TestStruct to path
sys.path.insert(0, str(Path(__file__).parent / "TestStruct"))


def get_llm_output_directory() -> str:
    """
    Get output directory name based on current LLM model configuration.
    
    Returns:
        Output directory path like "TestStruct/Gpt" or "TestStruct/Gemini"
    """
    try:
        from BioLLM.config import MODEL_NAME
        
        # Extract provider/model-name format
        if '/' in MODEL_NAME:
            provider = MODEL_NAME.split('/')[0].lower()
        else:
            provider = MODEL_NAME.lower()
        
        # Map provider to directory name
        if 'openai' in provider or 'gpt' in MODEL_NAME.lower():
            llm_name = "Gpt"
        elif 'google' in provider or 'gemini' in MODEL_NAME.lower():
            llm_name = "Gemini"
        elif 'anthropic' in provider or 'claude' in MODEL_NAME.lower():
            llm_name = "Claude"
        elif 'qwen' in provider or 'qwen' in MODEL_NAME.lower():
            llm_name = "Qwen"
        elif 'deepseek' in provider or 'deepseek' in MODEL_NAME.lower():
            llm_name = "DeepSeek"
        else:
            # Use provider name capitalized as fallback
            llm_name = provider.capitalize() if provider else "TestResult"
        
        return f"TestStruct/{llm_name}"
    except Exception as e:
        # Fallback to default if config cannot be loaded
        print(f"⚠️  Warning: Could not determine LLM model, using default output directory: {e}")
        return "TestStruct/TestResult"


class TestTimeoutError(Exception):
    """Test execution timeout exception"""
    pass


def test_timeout_handler(signum, frame):
    """Signal handler for test timeout"""
    raise TestTimeoutError("Test execution timed out")


def run_test_in_process(output_dir, test_entry, result_queue, timeout):
    """
    Run a single test in a separate process with timeout.
    
    Args:
        output_dir: Output directory path (string)
        test_entry: Test entry data
        result_queue: Queue to return result
        timeout: Timeout in seconds
    """
    # Switch to Qwen model in this subprocess
    try:
        import BioLLM.config as config_module
        from BioLLM.config import QWEN_MODEL_OPENROUTER
        config_module.MODEL_NAME = QWEN_MODEL_OPENROUTER
    except Exception:
        pass  # Continue with default if switching fails
    
    signal.signal(signal.SIGALRM, test_timeout_handler)
    signal.alarm(timeout)
    
    try:
        from core.biollm_executor_v2 import BioLLMExecutorV2
        
        executor = BioLLMExecutorV2(str(output_dir))
        
        import io
        import contextlib
        
        with contextlib.redirect_stdout(io.StringIO()):
            result = executor.execute_test_entry(test_entry)
        
        signal.alarm(0)
        result_queue.put(('success', result))
        
    except TestTimeoutError:
        signal.alarm(0)
        result_queue.put(('timeout', None))
    except Exception as e:
        signal.alarm(0)
        result_queue.put(('error', str(e)))


from core.biollm_executor_v2 import BioLLMExecutorV2
from core.result_extractor import ResultExtractor
from core.result_validator import ResultValidator
from core.text_generator import TextGenerator
from evolution.review_agent import ReviewAgent


class SelfEvolutionTester:
    """
    Test runner with self-evolution capability using ReviewAgent.
    
    Flow:
    1. Run 1: Normal execution
    2. Review: Analyze Run 1, generate corrections
    3. Run 2: Execute with corrected config (if needed)
    4. Select best result
    """
    
    def __init__(self, dataset_path: Path, output_dir: Path, skip_mode: int = 1, enable_evolution: bool = True):
        self.dataset_path = dataset_path
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.skip_mode = skip_mode
        self.enable_evolution = enable_evolution
        
        self.executor = BioLLMExecutorV2(str(output_dir))
        self.extractor = ResultExtractor()
        self.validator = ResultValidator()
        self.text_generator = TextGenerator()
        
        # Initialize ReviewAgent if evolution enabled
        if self.enable_evolution:
            try:
                self.review_agent = ReviewAgent()
                print("✅ ReviewAgent initialized")
            except Exception as e:
                print(f"⚠️  ReviewAgent initialization failed: {e}")
                print("   Continuing without evolution capability")
                self.enable_evolution = False
        
        # Statistics
        self.stats = {
            'total': 0,
            'skipped': 0,
            'run1_only': 0,           # Run 1 was good enough (success + match)
            'run2_executed': 0,       # Run 2 was executed
            'run2_improved': 0,       # Run 2 better than Run 1
            'run2_same': 0,           # Run 2 same as Run 1
            'run2_worse': 0,          # Run 2 worse than Run 1
            'run3_executed': 0,       # Run 3 was executed
            'run3_improved': 0,       # Run 3 better than previous best
            'run3_same': 0,           # Run 3 same as previous best
            'run3_worse': 0,          # Run 3 worse than previous best
            'success': 0,
            'failed': 0,
            'error': 0,
            'timeout': 0,
            'match': 0,
            'mismatch': 0,
            'review_failed': 0        # Review process failed
        }
        
        self.timeout_tests = []
        self.error_tests = []
        self.improvement_cases = []   # Cases where Run 2 helped
        self.task_counters = self._scan_existing_tests()
    
    def _scan_existing_tests(self) -> Dict[str, Dict[str, int]]:
        """Scan TestResult directory to find existing test runs for each entry_id"""
        entry_counters = {}
        
        if not self.output_dir.exists():
            return entry_counters
        
        for item in self.output_dir.iterdir():
            if not item.is_dir():
                continue
            
            if item.name in ['small_set'] or item.name.startswith('organize_') or item.name.startswith('rename_'):
                continue
            
            # Check for new format: {entry_id}/run_{number}/
            run_dirs = list(item.glob('run_*'))
            if run_dirs:
                entry_id = item.name
                run_numbers = []
                runs_info = {}
                for run_dir in run_dirs:
                    try:
                        num = int(run_dir.name.replace('run_', ''))
                        run_numbers.append(num)
                    except ValueError:
                        continue

                    run_info = {
                        'path': run_dir,
                        'validation_success': False,
                        'validation_match': False,
                        'validation_missing': True,
                        'missing_files': [],
                        'incomplete': False
                    }

                    validation_file = run_dir / "08_validation.json"
                    if validation_file.exists():
                        run_info['validation_missing'] = False
                        try:
                            with open(validation_file, 'r', encoding='utf-8') as vf:
                                validation_data = json.load(vf)
                            run_info['validation_success'] = validation_data.get('success', False)
                            # Preserve None value for match (None means not validatable)
                            match_value = validation_data.get('match', False)
                            run_info['validation_match'] = match_value if match_value is not None else None
                        except Exception:
                            # Treat unreadable files as missing to force re-run
                            run_info['validation_missing'] = True

                    essential_files = [
                        "04_parse_result.json",
                        "05_experiment_result.json",
                        "execution_result.json"
                    ]
                    missing = [fname for fname in essential_files if not (run_dir / fname).exists()]
                    if missing:
                        run_info['missing_files'] = missing
                        run_info['incomplete'] = True

                    runs_info[num] = run_info

                if run_numbers:
                    entry_counters[entry_id] = {
                        'count': len(run_numbers),
                        'max_run': max(run_numbers),
                        'runs': runs_info
                    }
        
        return entry_counters
    
    def _get_next_test_id(self, entry_id: str) -> str:
        """Get next available test ID for given entry_id"""
        if entry_id not in self.task_counters:
            self.task_counters[entry_id] = {'count': 0, 'max_run': 0}
        
        next_run = self.task_counters[entry_id]['max_run'] + 1
        self.task_counters[entry_id]['max_run'] = next_run
        self.task_counters[entry_id]['count'] += 1
        
        return f"{entry_id}/run_{next_run}"
    
    def load_dataset(self) -> List[Dict[str, Any]]:
        """Load entries from Complete_Dataset.json"""
        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        entries = data.get('entries', data if isinstance(data, list) else [])
        print(f"Loaded {len(entries)} entries from {self.dataset_path.name}")
        return entries
    
    def convert_entry_to_test_entry(self, entry: Dict[str, Any]) -> Dict[str, Any]:
        """Convert Complete_Dataset entry to BioLLMExecutorV2 test_entry format"""
        experiment_type = entry.get('experiment_type', '')
        entry_id = entry.get('entry_id', '')
        
        test_id = self._get_next_test_id(entry_id)
        
        try:
            generated_text_input = self.text_generator.generate_text(entry)
        except Exception as e:
            generated_text_input = entry.get('task_description', '')
        
        test_entry = {
            'test_entry_id': test_id,
            'experiment_type': experiment_type,
            'generated_text_input': generated_text_input,
            'original_entry': entry,
            'expected_results': entry.get('expected_results', {}),
            'source_entry_id': entry_id
        }
        
        return test_entry
    
    def is_test_completed(self, test_id: str, entry_id: str = None) -> bool:
        """Check if test has been completed based on skip_mode"""
        # For skip mode 3, also check files directly if not in task_counters
        if self.skip_mode == 3 and entry_id:
            # IMPORTANT: If run3 exists, skip regardless of match status
            run3_dir = self.output_dir / entry_id / "run_3"
            if run3_dir.exists() and run3_dir.is_dir():
                # Check if run3 has validation file (indicates it was completed)
                run3_val_file = run3_dir / "08_validation.json"
                if run3_val_file.exists():
                    try:
                        with open(run3_val_file, 'r', encoding='utf-8') as f:
                            run3_val = json.load(f)
                        # If run3 has validation file, skip regardless of match status
                        if run3_val.get('success') is not False:  # Skip if success is True or None
                            return True
                    except Exception:
                        # If validation file exists but can't read it, still skip (run3 was attempted)
                        return True
            
            # Check run1 and run2 validation files directly
            run1_val_file = self.output_dir / entry_id / "run_1" / "08_validation.json"
            run2_val_file = self.output_dir / entry_id / "run_2" / "08_validation.json"
            
            # Check run1
            if run1_val_file.exists():
                try:
                    with open(run1_val_file, 'r', encoding='utf-8') as f:
                        run1_val = json.load(f)
                    run1_match = run1_val.get('match')
                    # Skip if match is True or None (None means not validatable, should skip)
                    if run1_val.get('success') and (run1_match is True or run1_match is None):
                        return True
                except Exception:
                    pass
            
            # Check run2
            if run2_val_file.exists():
                try:
                    with open(run2_val_file, 'r', encoding='utf-8') as f:
                        run2_val = json.load(f)
                    run2_match = run2_val.get('match')
                    # Skip if match is True or None (None means not validatable, should skip)
                    if run2_val.get('success') and (run2_match is True or run2_match is None):
                        return True
                except Exception:
                    pass
        
        if entry_id and entry_id in self.task_counters:
            info = self.task_counters[entry_id]
            runs = info.get('runs', {})

            if self.skip_mode == 3:
                # IMPORTANT: If run3 exists, skip regardless of match status
                run3_info = runs.get(3)
                if run3_info:
                    # If run3 exists and is not incomplete, skip regardless of match status
                    if (
                        run3_info.get('path')
                        and not run3_info.get('incomplete', False)
                    ):
                        return True
                
                # Skip if run1 or run2 has match (True) or is not validatable (None)
                run1_info = runs.get(1)
                if run1_info:
                    run1_match_value = run1_info.get('validation_match')
                    # Check if match is True or None (None means not validatable, should skip)
                    run1_match = (
                        not run1_info.get('validation_missing', True)
                        and run1_info.get('validation_success', False)
                        and (run1_match_value is True or run1_match_value is None)
                        and not run1_info.get('incomplete', False)
                    )
                    if run1_match:
                        return True
                
                run2_info = runs.get(2)
                if run2_info:
                    run2_match_value = run2_info.get('validation_match')
                    # Check if match is True or None (None means not validatable, should skip)
                    run2_match = (
                        not run2_info.get('validation_missing', True)
                        and run2_info.get('validation_success', False)
                        and (run2_match_value is True or run2_match_value is None)
                        and not run2_info.get('incomplete', False)
                    )
                    if run2_match:
                        return True
                
                return False

            if self.skip_mode == 2:
                run1_info = runs.get(1)
                if not run1_info:
                    return False

                run1_match = (
                    not run1_info.get('validation_missing', True)
                    and run1_info.get('validation_success', False)
                    and run1_info.get('validation_match', False)
                    and not run1_info.get('incomplete', False)
                )

                if run1_match:
                    return True

                run2_info = runs.get(2)
                if run2_info and not run2_info.get('incomplete', False):
                    return True

                return False

            if self.skip_mode == 1:
                # Skip if any run has a successful validation
                for run_info in runs.values():
                    if (
                        not run_info.get('validation_missing', True)
                        and run_info.get('validation_success', False)
                        and not run_info.get('incomplete', False)
                    ):
                        return True
                return False
        
        return False
    
    def _load_existing_run_result(self, entry_id: str, run_number: int, run_info: Dict[str, Any]) -> Dict[str, Any]:
        """Load existing run result metadata from disk."""
        result = {
            'test_id': f"{entry_id}/run_{run_number}",
            'success': False,
            'match': False,
            'error': None,
            'timeout': False,
            'incomplete': run_info.get('incomplete', False)
        }

        run_dir = run_info.get('path')
        if not run_dir or not run_dir.exists():
            result['error'] = 'Run directory missing'
            result['incomplete'] = True
            return result

        errors = []

        exec_file = run_dir / "execution_result.json"
        if exec_file.exists():
            try:
                with open(exec_file, 'r', encoding='utf-8') as ef:
                    exec_data = json.load(ef)
                result['success'] = exec_data.get('success', False)
                result['error'] = exec_data.get('error')
                if exec_data.get('timeout_tests'):
                    result['timeout'] = True
            except Exception as exc:
                errors.append(f"Failed to read execution_result.json: {exc}")
        else:
            errors.append('execution_result.json missing')

        validation_file = run_dir / "08_validation.json"
        if validation_file.exists():
            try:
                with open(validation_file, 'r', encoding='utf-8') as vf:
                    validation_data = json.load(vf)
                # Preserve None value for match (None means not validatable)
                match_value = validation_data.get('match', False)
                result['match'] = match_value if match_value is not None else None
                result['validation'] = validation_data
            except Exception as exc:
                errors.append(f"Failed to read 08_validation.json: {exc}")
        else:
            errors.append('08_validation.json missing')

        if run_info.get('missing_files'):
            errors.append(f"Missing files: {', '.join(run_info['missing_files'])}")

        if errors and not result.get('error'):
            result['error'] = '; '.join(errors)
        elif errors:
            result['error'] = f"{result['error']}; " + '; '.join(errors)

        return result

    def run_single_test_with_evolution(self, entry: Dict[str, Any], timeout: int = 600) -> Dict[str, Any]:
        """
        Run a single test with self-evolution capability.
        
        Flow:
        1. Run 1: Normal execution
        2. Check if Run 1 is good enough (success + match) → skip evolution
        3. Review: Analyze Run 1
        4. Run 2: Execute with corrected config (if improvement suggested)
        5. If skip_mode == 3 and Run 2 not match: Review Run 2 and execute Run 3
        6. Select best result
        """
        entry_id = entry.get('entry_id', 'unknown')
        
        existing_runs = self.task_counters.get(entry_id, {}).get('runs', {})
        existing_run1_info = existing_runs.get(1)
        existing_run2_info = existing_runs.get(2)

        if existing_run1_info:
            print("Run 1 (existing)...", end=' ', flush=True)
            run1_result = self._load_existing_run_result(entry_id, 1, existing_run1_info)
            run1_dir = existing_run1_info.get('path', self.output_dir / entry_id / "run_1")
        else:
            # === RUN 1 ===
            print(f"Run 1...", end=' ', flush=True)
            run1_result = self._execute_run1(entry, timeout)
        run1_dir = self.output_dir / entry_id / "run_1"
 
        # Check if Run 1 is good enough (success + match) or not validatable (match is None) → skip evolution
        run1_match = run1_result.get('match')
        if run1_result.get('success') and (run1_match is True or run1_match is None):
            if run1_match is True:
                print("✅ (Run 1 perfect, skip Run 2)")
            else:
                print("⏭️  (Run 1 not validatable, skip Run 2)")
            self.stats['run1_only'] += 1
            return {
                'entry_id': entry_id,
                'final_result': run1_result,
                'selected': 'run_1',
                'reason': 'Run 1 successful and matched/not validatable - no improvement needed',
                'runs': {'run_1': run1_result},
                'evolution_skipped': True
            }

        # If Run 1 mismatch but Run 2 already exists, check if we need Run 3
        if (
            not run1_result.get('match')
            and existing_run2_info
            and existing_run2_info.get('path')
            and not existing_run2_info.get('incomplete', False)
        ):
            run2_result = self._load_existing_run_result(entry_id, 2, existing_run2_info)
            
            # In skip mode 3, if run2 doesn't match, we should execute run3
            if self.skip_mode == 3 and not run2_result.get('match'):
                # Don't skip - jump directly to run3 execution
                print("↺ (Run 2 exists but not match, executing Run 3)")
                # Jump to run3 execution logic (skip run2 execution)
                run2_dir = existing_run2_info.get('path', self.output_dir / entry_id / "run_2")
                return self._execute_run3_from_existing_run2(
                    entry=entry,
                    run1_result=run1_result,
                    run2_result=run2_result,
                    run2_dir=run2_dir,
                    timeout=timeout
                )
            else:
                # Skip mode != 3 or run2 matched, skip re-running
                print("↺ (Run 2 already exists, skip re-run)")
                review_report = None
                review_file = self.output_dir / entry_id / "review" / "review_report.json"
                if review_file.exists():
                    try:
                        with open(review_file, 'r', encoding='utf-8') as rf:
                            review_report = json.load(rf)
                    except Exception:
                        review_report = None

                summary = self._select_best_result(
                    entry=entry,
                    run1=run1_result,
                    run2=run2_result,
                    review=review_report or {},
                    run2_label='run_2'
                )
                summary['reason'] = 'Existing run_2 found - skipping evolution rerun'
                summary['evolution_skipped'] = True
                return summary
        
        if not self.enable_evolution:
            print("✗ (Evolution disabled)")
            return {
                'entry_id': entry_id,
                'final_result': run1_result,
                'selected': 'run_1',
                'runs': {'run_1': run1_result}
            }
 
        entry_counter = self.task_counters.setdefault(entry_id, {'count': 0, 'max_run': 0, 'runs': {}})
        next_run_index = entry_counter.get('max_run', 0) + 1
        entry_counter['max_run'] = next_run_index
        entry_counter['count'] = entry_counter.get('count', 0) + 1
        next_run_id = f"run_{next_run_index}"

        review_dir = self.output_dir / entry_id / "review"
        if review_dir.exists():
            shutil.rmtree(review_dir)
        review_dir.mkdir(parents=True, exist_ok=True)

        run2_dir_path = self.output_dir / entry_id / next_run_id
        if run2_dir_path.exists():
            shutil.rmtree(run2_dir_path)

        base_input_text = ""
        base_input_file = run1_dir / "01_input_text.txt"
        if base_input_file.exists():
            try:
                base_input_text = base_input_file.read_text(encoding='utf-8')
            except Exception:
                base_input_text = ""
        if not base_input_text:
            try:
                base_input_text = self.text_generator.generate_text(entry)
            except Exception:
                base_input_text = entry.get('task_description', '')

        # === REVIEW ===
        print("Review...", end=' ', flush=True)
 
        try:
            review_result = self.review_agent.review_and_fix(
                run1_dir=run1_dir,
                entry=entry
            )
            
            # Save review
            self._save_json(review_dir / "review_report.json", review_result)
            
        except Exception as e:
            print(f"Review failed: {str(e)[:40]}")
            self.stats['review_failed'] += 1
            return {
                'entry_id': entry_id,
                'final_result': run1_result,
                'selected': 'run_1',
                'runs': {'run_1': run1_result},
                'review_error': str(e)
            }
 
        # Check if improvement is suggested
        if not review_result.get('needs_improvement'):
            print("OK (No issues)")
            self.stats['run1_only'] += 1
            return {
                'entry_id': entry_id,
                'final_result': run1_result,
                'selected': 'run_1',
                'reason': 'Review found no issues',
                'runs': {'run_1': run1_result},
                'review': review_result
            }
 
        # Check if corrected config available
        if not review_result.get('corrected_config'):
            print(f"Issues found but no fix ({len(review_result.get('issues_found', []))} issues)")
            return {
                'entry_id': entry_id,
                'final_result': run1_result,
                'selected': 'run_1',
                'runs': {'run_1': run1_result},
                'review': review_result
            }
 
        # === RUN 2 ===
        print(f"Run 2 ({len(review_result['issues_found'])} fixes)...", end=' ', flush=True)
        run2_result = self._execute_run2(
            entry=entry,
            review_result=review_result,
            run_id=next_run_id,
            base_input_text=base_input_text,
            timeout=timeout
        )
 
        self.stats['run2_executed'] += 1

        # === SELECT BEST (Run 1 vs Run 2) ===
        best_after_run2 = self._select_best_result(
            entry=entry,
            run1=run1_result,
            run2=run2_result,
            review=review_result,
            run2_label=next_run_id
        )

        # Print Run 2 result
        if best_after_run2['selected'] == next_run_id:
            if best_after_run2['improvement_type'] == 'better':
                print("✅ (Run 2 improved)")
                self.stats['run2_improved'] += 1
                self.improvement_cases.append({
                    'entry_id': entry_id,
                    'issues_fixed': len(review_result['issues_found']),
                    'score_improvement': best_after_run2['score_diff']
                })
            else:
                print("✓ (Run 2 same)")
                self.stats['run2_same'] += 1
        else:
            print("✗ (Run 1 better)")
            self.stats['run2_worse'] += 1

        # === RUN 3 (only if skip_mode == 3 and Run 2 didn't match) ===
        if self.skip_mode == 3 and not run2_result.get('match'):
            existing_run3_info = existing_runs.get(3)
            
            # Check if Run 3 already exists
            if (
                existing_run3_info
                and existing_run3_info.get('path')
                and not existing_run3_info.get('incomplete', False)
            ):
                print("↺ (Run 3 already exists, skip re-run)")
                run3_result = self._load_existing_run_result(entry_id, 3, existing_run3_info)
                
                review2_file = self.output_dir / entry_id / "review2" / "review_report.json"
                review2_report = None
                if review2_file.exists():
                    try:
                        with open(review2_file, 'r', encoding='utf-8') as rf:
                            review2_report = json.load(rf)
                    except Exception:
                        review2_report = None
                
                # Select best from Run 1, Run 2, Run 3
                best_after_run2['runs']['run_3'] = run3_result
                final_result = self._select_best_result_from_runs(
                    entry=entry,
                    runs=best_after_run2['runs'],
                    review=review2_report or {}
                )
                final_result['reason'] = 'Existing run_3 found - skipping evolution rerun'
                return final_result
            
            # Execute Run 3
            print(f"Run 3...", end=' ', flush=True)
            
            # Get Run 2 directory for review
            run2_dir = self.output_dir / entry_id / next_run_id
            
            # Review Run 2
            review2_dir = self.output_dir / entry_id / "review2"
            if review2_dir.exists():
                shutil.rmtree(review2_dir)
            review2_dir.mkdir(parents=True, exist_ok=True)
            
            print("Review2...", end=' ', flush=True)
            
            try:
                review2_result = self.review_agent.review_and_fix(
                    run1_dir=run2_dir,  # Review Run 2 as the base
                    entry=entry
                )
                
                # Save review2
                self._save_json(review2_dir / "review_report.json", review2_result)
                
            except Exception as e:
                print(f"Review2 failed: {str(e)[:40]}")
                self.stats['review_failed'] += 1
                return best_after_run2
            
            # Check if improvement is suggested
            if not review2_result.get('needs_improvement') or not review2_result.get('corrected_config'):
                print("OK (No fixes for Run 3)")
                return best_after_run2
            
            # Get base input text from Run 2
            run2_input_text = ""
            run2_input_file = run2_dir / "01_input_text.txt"
            if run2_input_file.exists():
                try:
                    run2_input_text = run2_input_file.read_text(encoding='utf-8')
                except Exception:
                    pass
            if not run2_input_text:
                # Fallback to original base_input_text if Run 2 input not available
                run2_input_text = base_input_text
            
            # Calculate next run index
            entry_counter = self.task_counters.setdefault(entry_id, {'count': 0, 'max_run': 0, 'runs': {}})
            run3_index = 3
            run3_id = "run_3"
            entry_counter['max_run'] = max(entry_counter.get('max_run', 0), run3_index)
            entry_counter['count'] += 1
            
            run3_dir_path = self.output_dir / entry_id / run3_id
            if run3_dir_path.exists():
                shutil.rmtree(run3_dir_path)
            
            # Execute Run 3
            print(f"({len(review2_result['issues_found'])} fixes)...", end=' ', flush=True)
            run3_result = self._execute_run2(  # Reuse _execute_run2 logic
                entry=entry,
                review_result=review2_result,
                run_id=run3_id,
                base_input_text=run2_input_text,
                timeout=timeout
            )
            
            self.stats['run3_executed'] += 1
            
            # Select best from all runs
            best_after_run2['runs']['run_3'] = run3_result
            final_result = self._select_best_result_from_runs(
                entry=entry,
                runs=best_after_run2['runs'],
                review=review2_result
            )
            
            # Print Run 3 result
            if final_result['selected'] == 'run_3':
                previous_best = 'run_1' if best_after_run2['selected'] == 'run_1' else next_run_id
                if final_result['improvement_type'] == 'better':
                    print(f"✅ (Run 3 improved from {previous_best})")
                    self.stats['run3_improved'] += 1
                else:
                    print(f"✓ (Run 3 same as {previous_best})")
                    self.stats['run3_same'] += 1
            else:
                print(f"✗ (Previous best {final_result['selected']} better)")
                self.stats['run3_worse'] += 1
            
            return final_result
        else:
            # Skip mode != 3 or Run 2 matched, return best after Run 2
            return best_after_run2
    
    def _execute_run1(self, entry: Dict[str, Any], timeout: int) -> Dict[str, Any]:
        """Execute Run 1 (normal execution)"""
        test_entry = self.convert_entry_to_test_entry(entry)
        test_id = test_entry['test_entry_id']
        
        result = {
            'test_id': test_id,
            'success': False,
            'match': False,
            'error': None,
            'timeout': False
        }
        
        result_queue = multiprocessing.Queue()
        
        process = multiprocessing.Process(
            target=run_test_in_process,
            args=(str(self.output_dir), test_entry, result_queue, timeout)
        )
        
        try:
            process.start()
            process.join(timeout + 5)
            
            if process.is_alive():
                process.terminate()
                process.join(timeout=5)
                if process.is_alive():
                    process.kill()
                    process.join()
                
                result['timeout'] = True
                result['error'] = f'Timeout after {timeout}s'
                
            else:
                try:
                    status, exec_result = result_queue.get(timeout=2)
                    
                    if status == 'timeout':
                        result['timeout'] = True
                        result['error'] = f'Timeout after {timeout}s'
                    elif status == 'error':
                        result['error'] = exec_result
                    elif status == 'success':
                        result['success'] = exec_result.get('success', False)
                        result['error'] = exec_result.get('error')
                        
                        if 'stages' in exec_result and 'validate_results' in exec_result['stages']:
                            validation = exec_result['stages']['validate_results']
                            # Preserve None value for match (None means not validatable)
                            match_value = validation.get('match', False)
                            result['match'] = match_value if match_value is not None else None
                
                except:
                    result['error'] = 'Failed to retrieve result from process'
        
        except Exception as e:
            if process.is_alive():
                process.terminate()
                process.join(timeout=2)
            result['error'] = str(e)
            result['success'] = False
        
        return result
    
    def _execute_run2(self, entry: Dict[str, Any], review_result: Dict[str, Any], run_id: str,
                      base_input_text: str, timeout: int) -> Dict[str, Any]:
        """Execute Run 2 by rerunning the BioLLM pipeline with review corrections."""
        entry_id = entry['entry_id']
        run2_dir = self.output_dir / entry_id / run_id
        run2_dir.mkdir(parents=True, exist_ok=True)

        corrected_config = review_result.get('corrected_config') or {}
        self._save_json(run2_dir / "04_parse_result_corrected.json", corrected_config)

        corrections_text = review_result.get('corrected_instructions')
        if not corrections_text:
            corrections_text = json.dumps(corrected_config, indent=2) if corrected_config else "No explicit configuration changes provided."
            corrections_text = f"Please apply the following adjustments when regenerating the experiment configuration:\n{corrections_text}"

        run2_input_text = self._compose_run2_prompt(base_input_text, corrections_text)

        test_entry = {
            'test_entry_id': f"{entry_id}/{run_id}",
            'experiment_type': entry.get('experiment_type'),
            'generated_text_input': run2_input_text,
            'original_entry': entry,
            'expected_results': entry.get('expected_results', {})
        }

        try:
            execution_result = self.executor.execute_test_entry(test_entry)
        except Exception as exc:
            return {
                'test_id': test_entry['test_entry_id'],
                'success': False,
                'match': False,
                'error': str(exc),
                'timeout': False
            }

        evaluation = execution_result.get('evaluation', {}) or execution_result.get('stages', {}).get('validate_results', {})

        result = {
            'test_id': test_entry['test_entry_id'],
            'success': execution_result.get('success', False),
            # Preserve None value for match (None means not validatable)
            'match': evaluation.get('match', False) if evaluation.get('match') is not None else None,
            'error': execution_result.get('error'),
            'timeout': False,
            'validation': evaluation,
            'execution': execution_result
        }

        try:
            run_index = int(run_id.replace('run_', ''))
        except ValueError:
            run_index = None

        if run_index is not None:
            entry_counter = self.task_counters.setdefault(entry_id, {'count': 0, 'max_run': run_index, 'runs': {}})
            entry_counter.setdefault('runs', {})[run_index] = {
                'path': run2_dir,
                'validation_success': bool(evaluation.get('success', False)),
                # Preserve None value for match (None means not validatable)
                'validation_match': evaluation.get('match', False) if evaluation.get('match') is not None else None,
                'validation_missing': not bool(evaluation),
                'missing_files': [
                    fname for fname in ("05_experiment_result.json", "08_validation.json")
                    if not (run2_dir / fname).exists()
                ],
                'incomplete': not result['success']
            }
            entry_counter['max_run'] = max(entry_counter.get('max_run', 0), run_index)

        return result
    
    def _execute_run3_from_existing_run2(self, entry: Dict[str, Any], run1_result: Dict[str, Any],
                                         run2_result: Dict[str, Any], run2_dir: Path, timeout: int) -> Dict[str, Any]:
        """
        Execute Run 3 when Run 2 already exists but doesn't match.
        
        This method is called when:
        - skip_mode == 3
        - Run 1 doesn't match
        - Run 2 exists but doesn't match
        - Need to execute Run 3
        """
        entry_id = entry.get('entry_id', 'unknown')
        existing_runs = self.task_counters.get(entry_id, {}).get('runs', {})
        existing_run3_info = existing_runs.get(3)
        
        # Check if Run 3 already exists
        if (
            existing_run3_info
            and existing_run3_info.get('path')
            and not existing_run3_info.get('incomplete', False)
        ):
            print("↺ (Run 3 already exists, skip re-run)")
            run3_result = self._load_existing_run_result(entry_id, 3, existing_run3_info)
            
            review2_file = self.output_dir / entry_id / "review2" / "review_report.json"
            review2_report = None
            if review2_file.exists():
                try:
                    with open(review2_file, 'r', encoding='utf-8') as rf:
                        review2_report = json.load(rf)
                except Exception:
                    review2_report = None
            
            # Select best from Run 1, Run 2, Run 3
            runs = {'run_1': run1_result, 'run_2': run2_result, 'run_3': run3_result}
            final_result = self._select_best_result_from_runs(
                entry=entry,
                runs=runs,
                review=review2_report or {}
            )
            final_result['reason'] = 'Existing run_3 found - skipping evolution rerun'
            return final_result
        
        # Execute Run 3
        print(f"Run 3...", end=' ', flush=True)
        
        # Review Run 2
        review2_dir = self.output_dir / entry_id / "review2"
        if review2_dir.exists():
            shutil.rmtree(review2_dir)
        review2_dir.mkdir(parents=True, exist_ok=True)
        
        print("Review2...", end=' ', flush=True)
        
        try:
            review2_result = self.review_agent.review_and_fix(
                run1_dir=run2_dir,  # Review Run 2 as the base
                entry=entry
            )
            
            # Save review2
            self._save_json(review2_dir / "review_report.json", review2_result)
            
        except Exception as e:
            print(f"Review2 failed: {str(e)[:40]}")
            self.stats['review_failed'] += 1
            # Return best of run1 and run2
            best_after_run2 = self._select_best_result(
                entry=entry,
                run1=run1_result,
                run2=run2_result,
                review={},
                run2_label='run_2'
            )
            return best_after_run2
        
        # Check if improvement is suggested
        if not review2_result.get('needs_improvement') or not review2_result.get('corrected_config'):
            print("OK (No fixes for Run 3)")
            best_after_run2 = self._select_best_result(
                entry=entry,
                run1=run1_result,
                run2=run2_result,
                review={},
                run2_label='run_2'
            )
            return best_after_run2
        
        # Get base input text from Run 2
        run2_input_text = ""
        run2_input_file = run2_dir / "01_input_text.txt"
        if run2_input_file.exists():
            try:
                run2_input_text = run2_input_file.read_text(encoding='utf-8')
            except Exception:
                pass
        if not run2_input_text:
            # Fallback to original input
            run1_input_file = self.output_dir / entry_id / "run_1" / "01_input_text.txt"
            if run1_input_file.exists():
                try:
                    run2_input_text = run1_input_file.read_text(encoding='utf-8')
                except Exception:
                    pass
            if not run2_input_text:
                try:
                    run2_input_text = self.text_generator.generate_text(entry)
                except Exception:
                    run2_input_text = entry.get('task_description', '')
        
        # Calculate run3 index
        entry_counter = self.task_counters.setdefault(entry_id, {'count': 0, 'max_run': 0, 'runs': {}})
        run3_index = 3
        run3_id = "run_3"
        entry_counter['max_run'] = max(entry_counter.get('max_run', 0), run3_index)
        entry_counter['count'] += 1
        
        run3_dir_path = self.output_dir / entry_id / run3_id
        if run3_dir_path.exists():
            shutil.rmtree(run3_dir_path)
        
        # Execute Run 3
        print(f"({len(review2_result['issues_found'])} fixes)...", end=' ', flush=True)
        run3_result = self._execute_run2(  # Reuse _execute_run2 logic
            entry=entry,
            review_result=review2_result,
            run_id=run3_id,
            base_input_text=run2_input_text,
            timeout=timeout
        )
        
        self.stats['run3_executed'] += 1
        
        # Select best from all runs
        runs = {'run_1': run1_result, 'run_2': run2_result, 'run_3': run3_result}
        final_result = self._select_best_result_from_runs(
            entry=entry,
            runs=runs,
            review=review2_result
        )
        
        # Print Run 3 result
        if final_result['selected'] == 'run_3':
            previous_best = 'run_1' if run1_result.get('match') else 'run_2'
            if final_result['improvement_type'] == 'better':
                print(f"✅ (Run 3 improved from {previous_best})")
                self.stats['run3_improved'] += 1
            else:
                print(f"✓ (Run 3 same as {previous_best})")
                self.stats['run3_same'] += 1
        else:
            print(f"✗ (Previous best {final_result['selected']} better)")
            self.stats['run3_worse'] += 1
        
        return final_result
    
    def _select_best_result(self, entry: Dict[str, Any], run1: Dict[str, Any], 
                           run2: Dict[str, Any], review: Dict[str, Any], run2_label: str) -> Dict[str, Any]:
        """Select the best result between Run 1 and Run 2"""
        score1 = self._calculate_score(run1)
        score2 = self._calculate_score(run2)
        
        score_diff = score2 - score1
        
        if score2 > score1:
            selected = run2_label
            improvement_type = 'better'
            reason = f'Run 2 improved (score: {score1:.1f} → {score2:.1f})'
        elif score2 == score1:
            selected = run2_label  # Prefer Run 2 if same (corrected version)
            improvement_type = 'same'
            reason = f'Run 2 equivalent (score: {score1:.1f})'
        else:
            selected = 'run_1'
            improvement_type = 'worse'
            reason = f'Run 1 better (score: {score1:.1f} vs {score2:.1f})'
        
        scores = {'run_1': score1}
        scores[run2_label] = score2

        runs_detail = {'run_1': run1}
        runs_detail[run2_label] = run2

        return {
            'entry_id': entry['entry_id'],
            'final_result': run2 if selected == run2_label else run1,
            'selected': selected,
            'improvement_type': improvement_type,
            'reason': reason,
            'scores': scores,
            'score_diff': score_diff,
            'runs': runs_detail,
            'review': review
        }
    
    def _select_best_result_from_runs(self, entry: Dict[str, Any], runs: Dict[str, Any], 
                                      review: Dict[str, Any] = None) -> Dict[str, Any]:
        """Select the best result from multiple runs (Run 1, Run 2, Run 3)"""
        scores = {}
        for run_label, run_result in runs.items():
            scores[run_label] = self._calculate_score(run_result)
        
        # Find best run
        best_label = max(scores.keys(), key=lambda k: scores[k])
        best_score = scores[best_label]
        
        # Determine improvement type
        sorted_runs = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        if len(sorted_runs) > 1:
            second_best_score = sorted_runs[1][1]
            if best_score > second_best_score:
                improvement_type = 'better'
                reason = f'{best_label} is best (score: {best_score:.1f} vs {second_best_score:.1f})'
            else:
                improvement_type = 'same'
                reason = f'{best_label} equivalent to others (score: {best_score:.1f})'
        else:
            improvement_type = 'only'
            reason = f'{best_label} is the only run (score: {best_score:.1f})'
        
        return {
            'entry_id': entry['entry_id'],
            'final_result': runs[best_label],
            'selected': best_label,
            'improvement_type': improvement_type,
            'reason': reason,
            'scores': scores,
            'runs': runs,
            'review': review or {}
        }
    
    def _calculate_score(self, result: Dict[str, Any]) -> float:
        """Calculate result quality score (0-100)"""
        score = 0
        
        if result.get('success'):
            score += 30
        
        if result.get('match'):
            score += 50
        
        if not result.get('error'):
            score += 20
        
        return score

    def _compose_run2_prompt(self, base_input: str, corrections_text: str) -> str:
        base_section = base_input.strip() if base_input else ""
        corrections_section = corrections_text.strip()
        composed = base_section + "\n\n# Review Corrections\n" + corrections_section
        composed += "\n\nRegenerate the experimental checklist and configuration, ensuring all corrections above are applied precisely."
        return composed.strip()
    
    def _save_json(self, filepath: Path, data: Dict[str, Any]):
        """Save JSON data to file"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def run_all_tests(self, skip_completed: bool = True):
        """Run all tests from the dataset with evolution capability"""
        entries = self.load_dataset()
        self.stats['total'] = len(entries)
        
        print("=" * 80)
        print("Self-Evolution Testing" if self.enable_evolution else "Standard Testing")
        print("=" * 80)
        print(f"Total entries: {len(entries)}")
        print(f"Output directory: {self.output_dir}")
        print(f"Evolution: {'ENABLED' if self.enable_evolution else 'DISABLED'}")
        if skip_completed:
            if self.skip_mode == 1:
                skip_mode_desc = "Skip entries with any successful validation"
            elif self.skip_mode == 2:
                skip_mode_desc = "Skip when run_1 matched or run_2 already exists"
            elif self.skip_mode == 3:
                skip_mode_desc = "Skip when run_1 or run_2 matched, execute run_3 if run_2 not match"
            else:
                skip_mode_desc = "Unknown skip mode"
            print(f"Skip mode: {self.skip_mode} ({skip_mode_desc})")
        
        if self.task_counters:
            total_tests = sum(info['count'] for info in self.task_counters.values())
            print(f"\nExisting tests: {len(self.task_counters)} entries, {total_tests} runs")
        
        print("=" * 80)
        print()
        
        start_time = time.time()
        
        for idx, entry in enumerate(entries, 1):
            entry_id = entry.get('entry_id', 'unknown')
            experiment_type = entry.get('experiment_type', 'unknown')
            model_name = entry.get('model', {}).get('name', 'unknown')
            
            if entry_id not in self.task_counters:
                next_run = 1
            else:
                next_run = self.task_counters[entry_id]['max_run'] + 1
            next_test_id = f"{entry_id}/run_{next_run}"
            
            print(f"[{idx}/{len(entries)}] {entry_id} -> {next_test_id} ({model_name})...", end=' ', flush=True)
            
            if skip_completed and self.is_test_completed(next_test_id, entry_id):
                print("⏭️  SKIP (already completed)")
                self.stats['skipped'] += 1
                continue
            
            # Run test with evolution
            result = self.run_single_test_with_evolution(entry)
            
            # Update statistics
            final_result = result['final_result']
            
            if final_result.get('timeout'):
                self.stats['timeout'] += 1
                self.timeout_tests.append({
                    'entry_id': entry_id,
                    'test_id': final_result.get('test_id', entry_id),
                    'experiment_type': experiment_type
                })
            elif final_result.get('success'):
                self.stats['success'] += 1
                if final_result.get('match'):
                    self.stats['match'] += 1
                else:
                    self.stats['mismatch'] += 1
            else:
                self.stats['error'] += 1
                self.error_tests.append({
                    'entry_id': entry_id,
                    'test_id': final_result.get('test_id', entry_id),
                    'experiment_type': experiment_type,
                    'error': final_result.get('error', 'Unknown error')
                })
        
        elapsed_time = time.time() - start_time
        
        # Print summary
        self._print_summary(elapsed_time)
        
        # Save summary
        self._save_summary(elapsed_time)
    
    def _print_summary(self, elapsed_time: float):
        """Print test summary"""
        print()
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"Total entries: {self.stats['total']}")
        print(f"Skipped: {self.stats['skipped']}")
        print(f"Executed: {self.stats['total'] - self.stats['skipped']}")
        
        if self.enable_evolution:
            print(f"\nEvolution Statistics:")
            print(f"  Run 1 only (perfect): {self.stats['run1_only']}")
            print(f"  Run 2 executed: {self.stats['run2_executed']}")
            print(f"    - Improved: {self.stats['run2_improved']}")
            print(f"    - Same: {self.stats['run2_same']}")
            print(f"    - Worse: {self.stats['run2_worse']}")
            if self.skip_mode == 3:
                print(f"  Run 3 executed: {self.stats['run3_executed']}")
                print(f"    - Improved: {self.stats['run3_improved']}")
                print(f"    - Same: {self.stats['run3_same']}")
                print(f"    - Worse: {self.stats['run3_worse']}")
            print(f"  Review failed: {self.stats['review_failed']}")
            
            if self.stats['run2_executed'] > 0:
                improvement_rate = (self.stats['run2_improved'] / self.stats['run2_executed']) * 100
                print(f"\n  Run 2 improvement rate: {improvement_rate:.1f}%")
            
            if self.skip_mode == 3 and self.stats['run3_executed'] > 0:
                improvement_rate = (self.stats['run3_improved'] / self.stats['run3_executed']) * 100
                print(f"  Run 3 improvement rate: {improvement_rate:.1f}%")
        
        print(f"\nResults:")
        print(f"  ✅ Match: {self.stats['match']}")
        print(f"  ✗ Mismatch: {self.stats['mismatch']}")
        print(f"  ❌ Error: {self.stats['error']}")
        print(f"  ⏱️ Timeout: {self.stats['timeout']}")
        
        print(f"\nElapsed time: {elapsed_time:.2f}s")
        executed = self.stats['total'] - self.stats['skipped']
        if executed > 0:
            print(f"Average time per test: {elapsed_time / executed:.2f}s")
        
        if self.improvement_cases:
            print(f"\n✨ Top improvements:")
            for case in sorted(self.improvement_cases, key=lambda x: x['score_improvement'], reverse=True)[:5]:
                print(f"  - {case['entry_id']}: {case['issues_fixed']} issues fixed, +{case['score_improvement']:.1f} score")
        
        print("=" * 80)
    
    def _save_summary(self, elapsed_time: float):
        """Save test summary to JSON file"""
        summary_file = self.output_dir / "evolution_test_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'dataset': str(self.dataset_path),
                'evolution_enabled': self.enable_evolution,
                'statistics': self.stats,
                'elapsed_time': elapsed_time,
                'timeout_tests': self.timeout_tests,
                'error_tests': self.error_tests,
                'improvement_cases': self.improvement_cases
            }, f, indent=2, ensure_ascii=False)
        
        print(f"\nSummary saved to: {summary_file}")


def main():
    """Main entry point"""
    import argparse
    
    # Switch to Qwen model for testing
    try:
        import BioLLM.config as config_module
        from BioLLM.config import QWEN_MODEL_OPENROUTER
        # Temporarily override MODEL_NAME to use Qwen
        original_model = config_module.MODEL_NAME
        config_module.MODEL_NAME = QWEN_MODEL_OPENROUTER
        print(f"✅ Switched to Qwen model: {QWEN_MODEL_OPENROUTER}")
        print(f"   (Original model: {original_model})")
    except Exception as e:
        print(f"⚠️  Warning: Could not switch to Qwen model: {e}")
        print("   Continuing with default model from config.py")
    
    parser = argparse.ArgumentParser(description='Self-Evolution Testing with ReviewAgent (using Qwen Model)')
    parser.add_argument('--dataset', type=str, 
                       default='DataSet/Summary/Complete_Dataset.json',
                       help='Path to Complete_Dataset.json')
    parser.add_argument('--output', type=str,
                       default=None,
                       help='Output directory for test results (default: auto-detect based on LLM model)')
    parser.add_argument('--no-resume', action='store_true',
                       help='Disable resume mode (re-run all tests)')
    parser.add_argument('--skip-mode', type=int, default=1, choices=[1, 2, 3],
                       help='Skip mode: 1=skip successful tests, 2=skip when run_1 matched or run_2 exists, 3=skip when run_1 or run_2 matched, execute run_3 if run_2 not match')
    parser.add_argument('--limit', type=int, default=None,
                       help='Limit number of tests to run')
    parser.add_argument('--timeout', type=int, default=600,
                       help='Timeout in seconds for each test (default: 600)')
    parser.add_argument('--no-evolution', action='store_true',
                       help='Disable evolution (ReviewAgent)')
    
    args = parser.parse_args()
    
    # Setup paths
    base_dir = Path(__file__).parent
    dataset_path = base_dir / args.dataset
    
    # Determine output directory: use provided value or auto-detect from LLM model
    if args.output:
        output_dir = base_dir / args.output
    else:
        output_path = get_llm_output_directory()
        output_dir = base_dir / output_path
        print(f"📁 Auto-detected output directory: {output_path} (based on LLM model)")
    
    if not dataset_path.exists():
        print(f"Error: Dataset file not found: {dataset_path}")
        sys.exit(1)
    
    # Create tester
    tester = SelfEvolutionTester(
        dataset_path, 
        output_dir, 
        skip_mode=args.skip_mode,
        enable_evolution=not args.no_evolution
    )
    
    # Limit entries if specified
    if args.limit:
        print(f"⚠️  Test mode: limiting to {args.limit} entries")
        original_load = tester.load_dataset
        tester.load_dataset = lambda: original_load()[:args.limit]
    
    # Override timeout if specified
    if args.timeout != 600:
        print(f"⚠️  Using custom timeout: {args.timeout}s")
        original_run_single = tester.run_single_test_with_evolution
        tester.run_single_test_with_evolution = lambda entry: original_run_single(entry, timeout=args.timeout)
    
    # Run tests
    tester.run_all_tests(skip_completed=not args.no_resume)


if __name__ == '__main__':
    try:
        multiprocessing.set_start_method('spawn')
    except RuntimeError:
        pass
    main()
