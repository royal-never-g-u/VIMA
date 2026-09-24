#!/usr/bin/env python3
"""
Complete Dataset Testing Script
Tests all entries from DataSet/Summary/Complete_Dataset.json
Outputs results in the same format as TestStruct/{LLM_NAME}
Supports resume functionality (skips already completed tests)

Output Directory:
    The output directory is automatically determined based on the LLM model in config.py:
    - GPT models (openai/gpt-*) -> TestStruct/Gpt
    - Gemini models (google/gemini-*) -> TestStruct/Gemini
    - Claude models (anthropic/claude-*) -> TestStruct/Claude
    - Qwen models (qwen/*) -> TestStruct/Qwen
    - Custom output can be specified with --output flag

Usage:
    # Test all entries with resume support (auto-detects output directory from LLM model)
    python run_complete_dataset_test.py
    
    # Test all entries without resume (re-run everything)
    python run_complete_dataset_test.py --no-resume
    
    # Test only first 10 entries (for testing)
    python run_complete_dataset_test.py --limit 10
    
    # Use custom dataset (still uses auto-detected output directory)
    python run_complete_dataset_test.py --dataset DataSet/Summary/FBA_all.json
    
    # Use custom output directory (overrides auto-detection)
    python run_complete_dataset_test.py --output TestStruct/CustomOutput
    
    # Use skip mode 2 (skip if folder exists, regardless of success)
    python run_complete_dataset_test.py --skip-mode 2

Skip Modes:
    - Mode 1 (default): Skip only tests that completed successfully (validation success = True)
    - Mode 2: Skip entries that have ANY existing test results (prioritize untested entries)

Test naming format:
    - Input: MG1655_FBA_001 from dataset
    - Output: TestStruct/{LLM_NAME}/MG1655_FBA_001/run_1/ (entry_id + run number)
    - Multiple runs: MG1655_FBA_001/run_1, MG1655_FBA_001/run_2, etc.
"""

import json
import sys
import time
import signal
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
    
    # Set up signal handler in this process
    signal.signal(signal.SIGALRM, test_timeout_handler)
    signal.alarm(timeout)
    
    try:
        # Import here to avoid issues with multiprocessing
        from core.biollm_executor_v2 import BioLLMExecutorV2
        
        # Create executor in this process
        executor = BioLLMExecutorV2(str(output_dir))
        
        # Suppress verbose output
        import io
        import contextlib
        
        with contextlib.redirect_stdout(io.StringIO()):
            result = executor.execute_test_entry(test_entry)
        
        signal.alarm(0)  # Cancel alarm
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


class CompleteDatasetTester:
    """Test runner for Complete Dataset with resume support"""
    
    def __init__(self, dataset_path: Path, output_dir: Path, skip_mode: int = 1):
        self.dataset_path = dataset_path
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.skip_mode = skip_mode  # 1: skip only successful tests, 2: skip any existing folder
        
        self.executor = BioLLMExecutorV2(str(output_dir))
        self.extractor = ResultExtractor()
        self.validator = ResultValidator()
        
        # Initialize text generator for creating detailed input texts
        self.text_generator = TextGenerator()
        
        # Statistics
        self.stats = {
            'total': 0,
            'skipped': 0,
            'success': 0,
            'failed': 0,
            'error': 0,
            'timeout': 0,
            'stage_timeout': 0,  # New: stage-level timeouts
            'match': 0,
            'mismatch': 0
        }
        
        # Track timeout and error tests for reporting
        self.timeout_tests = []
        self.stage_timeout_tests = []  # New: stage timeout details
        self.error_tests = []
        
        # Track test numbering for each task type
        self.task_counters = self._scan_existing_tests()
    
    def _scan_existing_tests(self) -> Dict[str, Dict[str, int]]:
        """
        Scan TestResult directory to find existing test runs for each entry_id
        Returns: Dict[entry_id, Dict[str, int]] -> {entry_id: {'count': N, 'max_run': N}}
        
        Supports multiple formats:
        1. New format: {entry_id}/run_{number}/ (current)
        2. Old format: {entry_id}_{number}/ (backward compatibility)
        3. Very old format: TEST_{entry_id}_{number}/ (backward compatibility)
        """
        import re
        entry_counters = {}
        
        if not self.output_dir.exists():
            return entry_counters
        
        for item in self.output_dir.iterdir():
            if not item.is_dir():
                continue
            
            # Skip special directories
            if item.name in ['small_set'] or item.name.startswith('organize_') or item.name.startswith('rename_'):
                continue
            
            entry_id = None
            run_num = None
            
            # Check if this is the new format: {entry_id}/run_{number}/
            run_dirs = list(item.glob('run_*'))
            if run_dirs:
                # New format: entry_id directory containing run_N subdirectories
                entry_id = item.name
                run_numbers = []
                for run_dir in run_dirs:
                    try:
                        num = int(run_dir.name.replace('run_', ''))
                        run_numbers.append(num)
                    except ValueError:
                        pass
                if run_numbers:
                    run_num = max(run_numbers)
                    entry_counters[entry_id] = {
                        'count': len(run_numbers),
                        'max_run': run_num
                    }
                continue
            
            # Old format: {entry_id}_{run_number} or TEST_{entry_id}_{run_number}
            parts = item.name.split('_')
            
            # Handle both old (TEST_...) and intermediate format
            if item.name.startswith('TEST_'):
                # Very old format: TEST_{entry_id}_{run_number}
                if len(parts) >= 3:
                    entry_id = '_'.join(parts[1:-1])
                    try:
                        run_num = int(parts[-1])
                    except ValueError:
                        continue
                else:
                    continue
            else:
                # Intermediate format: {entry_id}_{run_number}
                if len(parts) >= 2:
                    # Last part should be run number
                    try:
                        run_num = int(parts[-1])
                        entry_id = '_'.join(parts[:-1])
                    except ValueError:
                        # Not in expected format, skip
                        continue
                else:
                    continue
            
            # Record this entry (old format)
            if entry_id:
                if entry_id not in entry_counters:
                    entry_counters[entry_id] = {'count': 0, 'max_run': 0}
                entry_counters[entry_id]['count'] += 1
                entry_counters[entry_id]['max_run'] = max(entry_counters[entry_id]['max_run'], run_num)
        
        return entry_counters
    
    def _get_next_test_id(self, entry_id: str) -> str:
        """
        Get next available test ID for given entry_id
        Format: {entry_id}/run_{run_number}
        
        Returns:
            Path relative to output_dir in format: {entry_id}/run_{run_number}
        """
        if entry_id not in self.task_counters:
            self.task_counters[entry_id] = {'count': 0, 'max_run': 0}
        
        # Increment run number
        next_run = self.task_counters[entry_id]['max_run'] + 1
        self.task_counters[entry_id]['max_run'] = next_run
        self.task_counters[entry_id]['count'] += 1
        
        # New format: {entry_id}/run_{run_number}
        return f"{entry_id}/run_{next_run}"
        
    def load_dataset(self) -> List[Dict[str, Any]]:
        """Load entries from Complete_Dataset.json"""
        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        entries = data.get('entries', data if isinstance(data, list) else [])
        print(f"Loaded {len(entries)} entries from {self.dataset_path.name}")
        return entries
    
    def convert_entry_to_test_entry(self, entry: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert Complete_Dataset entry to BioLLMExecutorV2 test_entry format.
        
        CRITICAL FIX: Generate detailed, structured input text using TextGenerator
        instead of using simple task_description. This ensures:
        - LLM can accurately classify task type
        - Generated code has all necessary parameters
        - Results are accurate and complete
        """
        experiment_type = entry.get('experiment_type', '')
        entry_id = entry.get('entry_id', '')
        
        # Generate test_id in new format: {entry_id}/run_{run_number}
        test_id = self._get_next_test_id(entry_id)
        
        # CRITICAL FIX: Generate detailed, structured input text using TextGenerator
        # Old method: task_description = entry.get('task_description', '')  # Simple one-liner
        # New method: Use TextGenerator to create comprehensive input with all parameters
        try:
            generated_text_input = self.text_generator.generate_text(entry)
            print(f"   ✅ Generated detailed input text ({len(generated_text_input)} chars)")
        except Exception as e:
            # Fallback to task_description if generation fails
            generated_text_input = entry.get('task_description', '')
            print(f"   ⚠️  TextGenerator failed, using task_description: {e}")
        
        # Convert to test_entry format expected by BioLLMExecutorV2
        test_entry = {
            'test_entry_id': test_id,
            'experiment_type': experiment_type,
            'generated_text_input': generated_text_input,  # Use generated detailed text
            'original_entry': entry,  # Keep original for validation
            'expected_results': entry.get('expected_results', {}),
            'source_entry_id': entry_id  # Keep original entry_id for reference
        }
        
        return test_entry
    
    def is_test_completed(self, test_id: str, entry_id: str = None) -> bool:
        """
        Check if test has been completed based on skip_mode
        
        Mode 1 (default): Skip if ANY run of this entry_id has validation success = True
        Mode 2: Skip if ANY test result exists for this entry_id (focus on untested entries)
        
        Args:
            test_id: Specific test directory name ({entry_id}/run_{number})
            entry_id: Entry ID from dataset
        """
        # Mode 2: Skip if ANY result exists for this entry_id
        if self.skip_mode == 2 and entry_id:
            # Check if this entry_id has any existing test results
            return entry_id in self.task_counters and self.task_counters[entry_id]['count'] > 0
        
        # Mode 1: Check if ANY run of this entry has successful validation
        if self.skip_mode == 1 and entry_id:
            entry_dir = self.output_dir / entry_id
            
            # If entry directory doesn't exist, not completed
            if not entry_dir.exists():
                return False
            
            # Check all run directories for successful validation
            for run_dir in entry_dir.glob('run_*'):
                validation_file = run_dir / "08_validation.json"
                if validation_file.exists():
                    try:
                        with open(validation_file, 'r', encoding='utf-8') as f:
                            validation_data = json.load(f)
                            # If any run has success=True, consider entry completed
                            if validation_data.get('success', False):
                                return True
                    except:
                        continue
            
            # No successful run found
            return False
        
        # Fallback: shouldn't reach here normally
        return False
    
    def run_single_test(self, entry: Dict[str, Any], timeout: int = 600) -> Dict[str, Any]:
        """
        Run a single test case with timeout protection using multiprocessing
        
        Args:
            entry: Test entry from dataset
            timeout: Maximum execution time in seconds (default: 600 = 10 minutes)
        """
        test_entry = self.convert_entry_to_test_entry(entry)
        test_id = test_entry['test_entry_id']
        experiment_type = test_entry['experiment_type']
        
        result = {
            'test_id': test_id,
            'success': False,
            'match': False,
            'error': None,
            'timeout': False
        }
        
        # Use multiprocessing to run test in separate process
        # This allows each process to have its own signal handler
        # Pass output_dir as string to avoid pickling issues
        result_queue = multiprocessing.Queue()
        
        process = multiprocessing.Process(
            target=run_test_in_process,
            args=(str(self.output_dir), test_entry, result_queue, timeout)
        )
        
        try:
            process.start()
            process.join(timeout + 5)  # Wait slightly longer than internal timeout
            
            if process.is_alive():
                # Process still running - force terminate
                print(f"⏱️ TIMEOUT ({timeout}s) - Force terminating process")
                process.terminate()
                process.join(timeout=5)
                
                if process.is_alive():
                    process.kill()
                    process.join()
                
                result['timeout'] = True
                result['error'] = f'Test execution timed out after {timeout}s'
                
                # Save timeout marker
                try:
                    test_dir = self.output_dir / test_id
                    test_dir.mkdir(parents=True, exist_ok=True)
                    timeout_file = test_dir / "TIMEOUT.txt"
                    with open(timeout_file, 'w', encoding='utf-8') as f:
                        f.write(f"Test execution timed out after {timeout} seconds\n")
                        f.write(f"Timestamp: {datetime.now().isoformat()}\n")
                        f.write(f"Entry ID: {entry.get('entry_id', 'unknown')}\n")
                except:
                    pass
                
                print(f"⏱️ Skipping to next test")
                
            else:
                # Process completed - get result from queue
                try:
                    status, exec_result = result_queue.get(timeout=2)
                    
                    if status == 'timeout':
                        result['timeout'] = True
                        result['error'] = f'Test execution timed out after {timeout}s'
                        print(f"⏱️ TIMEOUT ({timeout}s)")
                        
                    elif status == 'error':
                        result['error'] = exec_result
                        print(f"❌ {str(exec_result)[:60]}")
                        
                    elif status == 'success':
                        result['success'] = exec_result.get('success', False)
                        result['error'] = exec_result.get('error')
                        
                        # Check validation result
                        if 'stages' in exec_result and 'validate_results' in exec_result['stages']:
                            validation = exec_result['stages']['validate_results']
                            result['match'] = validation.get('match', False)
                            
                            if result['match']:
                                print("✅")
                            else:
                                print("✗")
                        elif not result['success']:
                            error_msg = result['error'] if result['error'] else 'Unknown error'
                            print(f"❌ {error_msg[:60]}")
                        else:
                            print("⚠️ No validation")
                
                except:
                    # Queue empty or timeout - treat as error
                    result['error'] = 'Failed to retrieve result from process'
                    print("❌ No result from process")
        
        except KeyboardInterrupt:
            # User interrupt - clean up process and re-raise
            if process.is_alive():
                process.terminate()
                process.join(timeout=2)
                if process.is_alive():
                    process.kill()
            print("\n\n⚠️ Test run interrupted by user")
            raise
            
        except Exception as e:
            # Unexpected error
            if process.is_alive():
                process.terminate()
                process.join(timeout=2)
            
            result['error'] = str(e)
            result['success'] = False
            print(f"❌ {str(e)[:50]}")
        
        return result
    
    def run_all_tests(self, skip_completed: bool = True):
        """Run all tests from the dataset"""
        entries = self.load_dataset()
        self.stats['total'] = len(entries)
        
        print("=" * 80)
        print("Complete Dataset Testing")
        print("=" * 80)
        print(f"Total entries: {len(entries)}")
        print(f"Output directory: {self.output_dir}")
        print(f"Resume mode: {'ON' if skip_completed else 'OFF'}")
        if skip_completed:
            if self.skip_mode == 1:
                skip_mode_desc = "Skip only successful tests"
            else:
                skip_mode_desc = "Skip entries with ANY existing results (prioritize untested entries)"
            print(f"Skip mode: {self.skip_mode} ({skip_mode_desc})")
        
        # Show initial state of entry counters
        if self.task_counters:
            print(f"\nExisting tests found:")
            total_tests = sum(info['count'] for info in self.task_counters.values())
            print(f"  Total unique entries with tests: {len(self.task_counters)}")
            print(f"  Total test runs: {total_tests}")
            # Show top 10 most tested entries
            top_entries = sorted(self.task_counters.items(), 
                               key=lambda x: x[1]['count'], 
                               reverse=True)[:10]
            if top_entries:
                print(f"\n  Top tested entries:")
                for entry_id, info in top_entries:
                    print(f"    {entry_id}: {info['count']} runs")
        
        print("=" * 80)
        print()
        
        start_time = time.time()
        
        for idx, entry in enumerate(entries, 1):
            entry_id = entry.get('entry_id', 'unknown')
            experiment_type = entry.get('experiment_type', 'unknown')
            model_name = entry.get('model', {}).get('name', 'unknown')
            
            # Preview the test_id that will be generated
            if entry_id not in self.task_counters:
                next_run = 1
            else:
                next_run = self.task_counters[entry_id]['max_run'] + 1
            next_test_id = f"{entry_id}/run_{next_run}"
            
            print(f"[{idx}/{len(entries)}] {entry_id} -> {next_test_id} ({model_name})...", end=' ', flush=True)
            
            # Check if this test should be skipped
            if skip_completed and self.is_test_completed(next_test_id, entry_id):
                if self.skip_mode == 2:
                    print(f"⏭️  SKIP (entry already tested {self.task_counters[entry_id]['count']} time(s))")
                else:
                    print("⏭️  SKIP")
                self.stats['skipped'] += 1
                # Don't increment counter in mode 2 since we're not creating a new test
                continue
            
            # Run test (this will also increment the counter)
            result = self.run_single_test(entry)
            
            # Update statistics
            if result.get('timeout', False):
                self.stats['timeout'] += 1
                self.timeout_tests.append({
                    'entry_id': entry_id,
                    'test_id': result['test_id'],
                    'experiment_type': experiment_type
                })
            elif result.get('stage_timeout', False):
                # New: track stage-level timeouts
                self.stats['stage_timeout'] += 1
                self.stage_timeout_tests.append({
                    'entry_id': entry_id,
                    'test_id': result['test_id'],
                    'experiment_type': experiment_type,
                    'stage': result.get('timeout_stage', 'unknown'),
                    'error': result.get('error', 'Stage timeout')
                })
            elif result['success']:
                self.stats['success'] += 1
                if result['match']:
                    self.stats['match'] += 1
                else:
                    self.stats['mismatch'] += 1
            else:
                self.stats['error'] += 1
                self.error_tests.append({
                    'entry_id': entry_id,
                    'test_id': result['test_id'],
                    'experiment_type': experiment_type,
                    'error': result.get('error', 'Unknown error')
                })
        
        elapsed_time = time.time() - start_time
        
        # Print summary
        print()
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"Total entries: {self.stats['total']}")
        print(f"Skipped (already completed): {self.stats['skipped']}")
        print(f"Executed: {self.stats['total'] - self.stats['skipped']}")
        print(f"  ✅ Match: {self.stats['match']}")
        print(f"  ✗ Mismatch: {self.stats['mismatch']}")
        print(f"  ❌ Error: {self.stats['error']}")
        print(f"  ⏱️ Timeout (total): {self.stats['timeout']}")
        print(f"  ⏱️ Timeout (stage): {self.stats['stage_timeout']}")
        print(f"  Failed: {self.stats['failed']}")
        print(f"\nElapsed time: {elapsed_time:.2f}s")
        print(f"Average time per test: {elapsed_time / max(self.stats['total'] - self.stats['skipped'], 1):.2f}s")
        
        # Show timeout details if any
        if self.timeout_tests:
            print(f"\n⏱️ Tests that timed out - Total test timeout ({len(self.timeout_tests)}):")
            for test in self.timeout_tests:
                print(f"  - {test['entry_id']} ({test['experiment_type']}) -> {test['test_id']}")
        
        # Show stage timeout details if any
        if self.stage_timeout_tests:
            print(f"\n⏱️ Tests with stage timeouts ({len(self.stage_timeout_tests)}):")
            for test in self.stage_timeout_tests:
                print(f"  - {test['entry_id']} ({test['experiment_type']}) -> {test['test_id']}")
                print(f"    Stage: {test['stage']}, Error: {test['error'][:60]}")
        
        # Show error details if any
        if self.error_tests:
            print(f"\n❌ Tests with errors ({len(self.error_tests)}):")
            for test in self.error_tests[:10]:  # Show first 10 errors
                error_msg = test['error'][:60] if len(test['error']) > 60 else test['error']
                print(f"  - {test['entry_id']} ({test['experiment_type']}) -> {test['test_id']}")
                print(f"    Error: {error_msg}")
            if len(self.error_tests) > 10:
                print(f"  ... and {len(self.error_tests) - 10} more errors")
        
        print("=" * 80)
        
        # Save summary
        summary_file = self.output_dir / "test_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'dataset': str(self.dataset_path),
                'statistics': self.stats,
                'elapsed_time': elapsed_time,
                'timeout_tests': self.timeout_tests,
                'stage_timeout_tests': self.stage_timeout_tests,
                'error_tests': self.error_tests
            }, f, indent=2)
        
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
    
    parser = argparse.ArgumentParser(description='Test Complete Dataset with Qwen Model')
    parser.add_argument('--dataset', type=str, 
                       default='DataSet/Summary/Complete_Dataset.json',
                       help='Path to Complete_Dataset.json')
    parser.add_argument('--output', type=str,
                       default=None,
                       help='Output directory for test results (default: auto-detect based on LLM model)')
    parser.add_argument('--no-resume', action='store_true',
                       help='Disable resume mode (re-run all tests)')
    parser.add_argument('--skip-mode', type=int, default=1, choices=[1, 2],
                       help='Skip mode: 1=skip only successful tests (default), 2=skip any existing folder')
    parser.add_argument('--limit', type=int, default=None,
                       help='Limit number of tests to run (for testing)')
    parser.add_argument('--timeout', type=int, default=600,
                       help='Timeout in seconds for each test (default: 600)')
    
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
    
    # Run tests
    tester = CompleteDatasetTester(dataset_path, output_dir, skip_mode=args.skip_mode)
    
    # For testing: limit number of entries
    if args.limit:
        print(f"⚠️  Test mode: limiting to {args.limit} entries")
        original_load = tester.load_dataset
        tester.load_dataset = lambda: original_load()[:args.limit]
    
    # Override timeout if specified
    if args.timeout != 600:
        print(f"⚠️  Using custom timeout: {args.timeout}s")
        original_run_single = tester.run_single_test
        tester.run_single_test = lambda entry: original_run_single(entry, timeout=args.timeout)
    
    tester.run_all_tests(skip_completed=not args.no_resume)


if __name__ == '__main__':
    # Required for multiprocessing on some platforms
    # Use spawn to avoid inheriting parent process state
    try:
        multiprocessing.set_start_method('spawn')
    except RuntimeError:
        # Already set, ignore
        pass
    main()

