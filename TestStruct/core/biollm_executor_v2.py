#!/usr/bin/env python3
"""
BioLLM Executor V2 - Correct implementation following actual BioLLM app flow

This module executes the actual BioLLM workflow for evaluation:
1. Use SimpleAIAgent to generate CoreTable.txt from text input
2. Use model_picker to parse model_name from CoreTable.txt (Section 2)
3. Parse task_type from CoreTable.txt (Section 1)
4. Call ExperimentCore.execute_experiment() directly
5. Record all intermediate outputs and results

Key points:
- CoreTable is kept as TXT format, not JSON
- Use existing model_picker and task type parsing utilities
- Follow exact same flow as langgraph experiment_node
"""

import os
import sys
import json
import re
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

# Add parent directories to path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir.parent.parent))

try:
    from main import SimpleAIAgent
    from BioLLM.experiment_core import get_experiment_core
    from BioLLM.agent.model_picker import get_model_picker
    REAL_BIOLLM = True
    print("✅ BioLLM modules imported successfully")
except ImportError as e:
    print(f"❌ Could not import BioLLM modules: {e}")
    print("Evaluation requires real BioLLM modules")
    REAL_BIOLLM = False

# Import evaluation modules
from core.result_extractor import ResultExtractor
from core.result_validator import ResultValidator
from core.task_type_mapping import (
    TASK_TYPE_KEYWORDS,
    validate_mapping,
    get_task_type_name,
    get_biollm_task_type
)


class BioLLMExecutorV2:
    """
    Execute BioLLM workflow following the actual app implementation.
    
    Workflow:
    1. SimpleAIAgent generates CoreTable.txt from input text
    2. Parse CoreTable.txt to get model_name and task_type (using existing utilities)
    3. ExperimentCore.execute_experiment() runs the analysis
    4. Collect all generated files for evaluation
    """
    
    def __init__(self, output_dir: str = "TestResult"):
        """
        Initialize BioLLM executor.
        
        Args:
            output_dir: Base directory for test results
        """
        if not REAL_BIOLLM:
            raise RuntimeError("Real BioLLM modules are required for evaluation")
        
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize BioLLM components
        print("Initializing BioLLM components...")
        
        # Load Table Filling Prompt with absolute path
        project_root = Path(__file__).parent.parent.parent
        prompt_path = project_root / "BioLLM" / "Agent Prompts" / "System Prompts" / "Table Filling Prompt.txt"
        
        if prompt_path.exists():
            with open(prompt_path, 'r', encoding='utf-8') as f:
                table_filling_prompt = f.read()
            print(f"✅ Table Filling Prompt loaded: {len(table_filling_prompt)} chars")
        else:
            print(f"⚠️  Table Filling Prompt not found at: {prompt_path}")
            table_filling_prompt = None
        
        # Initialize SimpleAIAgent with the prompt
        self.simple_agent = SimpleAIAgent(system_prompt=table_filling_prompt)
        self.experiment_core = get_experiment_core()
        self.model_picker = get_model_picker()
        
        # Initialize evaluation components
        self.result_extractor = ResultExtractor()
        self.result_validator = ResultValidator()
        print("✅ BioLLM executor initialized successfully")
    
    def execute_test_entry(self, test_entry: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a single test entry through the complete BioLLM workflow.
        
        Args:
            test_entry: Test entry from generated_test_set.json
            
        Returns:
            Dict containing execution results and all outputs
        """
        test_id = test_entry["test_entry_id"]
        print(f"\n{'='*60}")
        print(f"Executing test: {test_id}")
        print(f"{'='*60}")
        
        # Create result directory for this test
        # test_id format: {entry_id}/run_{number}
        result_dir = self.output_dir / test_id
        result_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize execution result
        execution_result = {
            "test_entry_id": test_id,
            "experiment_type": test_entry["experiment_type"],
            "start_time": datetime.now().isoformat(),
            "stages": {},
            "success": False,
            "error": None
        }
        
        try:
            # Stage 1: Generate CoreTable.txt using SimpleAIAgent
            stage1_result = self._execute_simple_agent(
                test_entry=test_entry,
                result_dir=result_dir
            )
            execution_result["stages"]["simple_agent"] = stage1_result
            
            if not stage1_result.get("success"):
                execution_result["error"] = stage1_result.get("error", "Simple Agent failed")
                self._save_execution_result(execution_result, result_dir)
                return execution_result
            
            # Stage 2: Parse CoreTable.txt to get model_name and task_type
            stage2_result = self._parse_coretable(result_dir=result_dir)
            execution_result["stages"]["parse_coretable"] = stage2_result
            
            if not stage2_result.get("success"):
                execution_result["error"] = stage2_result.get("error", "CoreTable parsing failed")
                self._save_execution_result(execution_result, result_dir)
                return execution_result
            
            # Validate task type mapping
            parsed_task_type = stage2_result["outputs"]["task_type"]
            experiment_type = test_entry.get("experiment_type")
            if experiment_type:
                try:
                    expected_task_type = get_biollm_task_type(experiment_type)
                    if parsed_task_type != expected_task_type:
                        print(f"⚠️  WARNING: Task type mismatch!")
                        print(f"   Expected {expected_task_type} for {experiment_type}")
                        print(f"   Got {parsed_task_type} from CoreTable")
                    else:
                        print(f"✅ Task type correctly mapped: {experiment_type} → {parsed_task_type}")
                except ValueError as e:
                    print(f"⚠️  Cannot validate mapping: {e}")
            
            # Stage 3: Execute experiment using ExperimentCore
            stage3_result = self._execute_experiment(
                model_name=stage2_result["outputs"]["model_name"],
                task_type=stage2_result["outputs"]["task_type"],
                result_dir=result_dir
            )
            execution_result["stages"]["experiment"] = stage3_result
            
            if not stage3_result.get("success"):
                execution_result["error"] = stage3_result.get("error", "Experiment execution failed")
                self._save_execution_result(execution_result, result_dir)
                return execution_result
            
            # Stage 4: Collect generated files
            stage4_result = self._collect_generated_files(
                model_name=stage2_result["outputs"]["model_name"],
                task_type=stage2_result["outputs"]["task_type"],
                experiment_result=stage3_result["outputs"]["experiment_result"],
                result_dir=result_dir
            )
            execution_result["stages"]["collect_files"] = stage4_result
            
            # Stage 5: Extract results (with timeout)
            # CRITICAL FIX: Use actual task_type from experiment execution, not dataset experiment_type
            # This handles cases where LLM classifies differently than dataset label
            actual_task_type_id = stage2_result["outputs"]["task_type"]
            task_type_map = {
                1: 'FBA',
                2: 'GeneKnockout',
                3: 'PhenotypePrediction',
                4: 'PathwayAnalysis',
                5: 'EvolutionaryAnalysis',
                6: 'ConstraintBasedAnalysis'
            }
            actual_experiment_type = task_type_map.get(actual_task_type_id, test_entry["experiment_type"])
            
            print(f"   Dataset experiment_type: {test_entry['experiment_type']}")
            print(f"   Actual task_type: {actual_task_type_id} ({actual_experiment_type})")
            if test_entry["experiment_type"] != actual_experiment_type:
                print(f"   ⚠️  Type mismatch detected - using actual type for extraction")
            
            # Stage 5: Extract results
            stage5_result = self._extract_results(
                experiment_type=actual_experiment_type,
                result_dir=result_dir,
                test_entry=test_entry,
            )
            execution_result["stages"]["extract_results"] = stage5_result
            
            # Stage 6: Validate results
            # Priority: use top-level expected_results (corrected), fallback to original_entry
            expected_results = test_entry.get("expected_results") or \
                             test_entry.get("original_entry", {}).get("expected_results", {})
            
            stage6_result = self._validate_results(
                experiment_type=actual_experiment_type,
                expected_results=expected_results,
                actual_results=stage5_result,
                result_dir=result_dir
            )
            execution_result["stages"]["validate_results"] = stage6_result
            execution_result["evaluation"] = stage6_result
            
            # Mark as successful
            execution_result["success"] = True
            execution_result["end_time"] = datetime.now().isoformat()
            
        except Exception as e:
            execution_result["error"] = str(e)
            execution_result["end_time"] = datetime.now().isoformat()
            print(f"❌ Error executing {test_id}: {e}")
            import traceback
            traceback.print_exc()
        
        # Save execution result
        self._save_execution_result(execution_result, result_dir)
        
        return execution_result
    
    def _save_execution_result(self, execution_result: Dict[str, Any], result_dir: Path):
        """Save execution result to JSON file."""
        result_file = result_dir / "execution_result.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(execution_result, f, indent=2, ensure_ascii=False)
    
    def _execute_simple_agent(self, test_entry: Dict[str, Any], result_dir: Path) -> Dict[str, Any]:
        """
        Stage 1: Execute SimpleAIAgent to generate CoreTable.txt
        
        Args:
            test_entry: Test entry data
            result_dir: Directory for saving outputs
            
        Returns:
            Dict with stage results
        """
        print(f"\n{'='*60}")
        print("Stage 1: SimpleAIAgent - Generate CoreTable.txt")
        print(f"{'='*60}")
        
        stage_result = {
            "stage": "simple_agent",
            "success": False,
            "outputs": {},
            "error": None
        }
        
        try:
            # CRITICAL: Clear agent memory before each test to prevent cross-contamination
            print("🧹 Clearing SimpleAgent memory to prevent cross-test contamination...")
            self.simple_agent.memory.history = []
            print("✅ Memory cleared - starting fresh for this test")
            
            # Get input text
            input_text = test_entry["generated_text_input"]
            
            # Save input text
            input_file = result_dir / "01_input_text.txt"
            with open(input_file, 'w', encoding='utf-8') as f:
                f.write(input_text)
            stage_result["outputs"]["input_file"] = str(input_file)
            
            print(f"📝 Input text saved: {input_file}")
            print(f"📏 Input length: {len(input_text)} characters")
            
            # Call SimpleAIAgent - this will generate CoreTable.txt
            print("🤖 Calling SimpleAIAgent.chat()...")
            print(f"📝 System Prompt loaded: {'Yes' if self.simple_agent.system_prompt else 'No'}")
            if self.simple_agent.system_prompt:
                print(f"📏 System Prompt length: {len(self.simple_agent.system_prompt)} chars")
            
            response = self.simple_agent.chat(input_text)
            
            # Save agent response
            response_file = result_dir / "02_simple_agent_response.txt"
            with open(response_file, 'w', encoding='utf-8') as f:
                f.write(response)
            stage_result["outputs"]["response_file"] = str(response_file)
            
            print(f"✅ Agent response saved: {response_file}")
            print(f"📏 Response length: {len(response)} characters")
            
            # Analyze response structure for debugging
            print("\n" + "="*60)
            print("🔍 RESPONSE ANALYSIS (for debugging)")
            print("="*60)
            
            # Check for delimiters
            delimiters_found = []
            system_delimiters = [
                '---SYSTEM CHECKLIST---',
                'Part 2 (System-Facing Checklist)',
                'Part 2 — System Checklist (current form)',
                'Part 2 — System Checklist',
                'Part 2 —',  
                'Part 2:',
                'SYSTEM CHECKLIST',
                '## System Checklist',
                '# System Checklist',
                '====SPLIT====',
                '====split====',
                '==SPLIT==',
                '== SPLIT ==',
                '---SPLIT----'
            ]
            
            for delimiter in system_delimiters:
                if delimiter in response:
                    delimiters_found.append(delimiter)
            
            print(f"Delimiters found: {delimiters_found if delimiters_found else 'NONE'}")
            
            # Check if response has checklist format
            has_section1 = "Section 1:" in response
            has_section2 = "Section 2:" in response
            starts_with_checklist = response.strip().startswith("# Experimental Plan Checklist")
            
            print(f"Has 'Section 1:': {has_section1}")
            print(f"Has 'Section 2:': {has_section2}")
            print(f"Starts with checklist header: {starts_with_checklist}")
            
            # Extract and save parts
            if delimiters_found:
                delimiter = delimiters_found[0]
                parts = response.split(delimiter, 1)
                
                # Save Part 1 (User-facing dialogue)
                part1_file = result_dir / "02a_dialogue_part.txt"
                with open(part1_file, 'w', encoding='utf-8') as f:
                    f.write(parts[0])
                print(f"📄 Part 1 (Dialogue) saved: {part1_file}")
                print(f"   Length: {len(parts[0])} chars")
                
                if len(parts) > 1:
                    # Save Part 2 (System checklist)
                    part2_file = result_dir / "02b_checklist_part.txt"
                    with open(part2_file, 'w', encoding='utf-8') as f:
                        f.write(parts[1])
                    print(f"📄 Part 2 (Checklist) saved: {part2_file}")
                    print(f"   Length: {len(parts[1])} chars")
                    print(f"   Has Section 1: {'Section 1:' in parts[1]}")
                    print(f"   Has Section 2: {'Section 2:' in parts[1]}")
            else:
                print("⚠️  No delimiter found - response may not follow expected format")
                # Save full response as analysis file
                analysis_file = result_dir / "02_response_analysis.txt"
                with open(analysis_file, 'w', encoding='utf-8') as f:
                    f.write("=== FULL RESPONSE ===\n\n")
                    f.write(response)
                    f.write("\n\n=== STRUCTURE ANALYSIS ===\n")
                    f.write(f"Has Section 1: {has_section1}\n")
                    f.write(f"Has Section 2: {has_section2}\n")
                    f.write(f"Starts with checklist: {starts_with_checklist}\n")
                    f.write(f"Delimiters found: {delimiters_found}\n")
                print(f"📄 Response analysis saved: {analysis_file}")
            
            print("="*60 + "\n")
            
            # Copy the generated CoreTable.txt to result directory
            # Use absolute path since SimpleAIAgent saves to project root
            project_root = Path(__file__).parent.parent.parent
            coretable_source = project_root / "BioLLM" / "BaseText" / "CoreTable.txt"
            coretable_dest = result_dir / "03_coretable.txt"
            
            print("\n" + "="*60)
            print("🔍 CORETABLE VALIDATION")
            print("="*60)
            
            if coretable_source.exists():
                with open(coretable_source, 'r', encoding='utf-8') as f:
                    coretable_content = f.read()
                
                print(f"📄 CoreTable.txt exists at: {coretable_source}")
                print(f"📏 CoreTable length: {len(coretable_content)} chars")
                
                # Validate CoreTable contains required sections
                has_section1 = "Section 1:" in coretable_content
                has_section2 = "Section 2:" in coretable_content
                has_header = coretable_content.strip().startswith("# Experimental Plan Checklist")
                
                print(f"✓ Has header: {has_header}")
                print(f"✓ Has Section 1: {has_section1}")
                print(f"✓ Has Section 2: {has_section2}")
                
                if has_section1 and has_section2:
                    shutil.copy2(coretable_source, coretable_dest)
                    print(f"✅ CoreTable.txt is VALID and copied to: {coretable_dest}")
                    
                    # Extract key info for verification
                    model_match = re.search(r'Model selected:\s*(\w+)', coretable_content)
                    carbon_match = re.search(r'Carbon source:\s*([^\n]+)', coretable_content)
                    if model_match:
                        print(f"   Model: {model_match.group(1)}")
                    if carbon_match:
                        print(f"   Carbon source: {carbon_match.group(1).strip()}")
                else:
                    print(f"❌ CoreTable.txt is INVALID (missing required sections)")
                    # Save invalid CoreTable for debugging
                    invalid_file = result_dir / "03_coretable_invalid.txt"
                    shutil.copy2(coretable_source, invalid_file)
                    print(f"   Invalid CoreTable saved to: {invalid_file}")
                    raise ValueError("CoreTable.txt is invalid - missing required sections")
            else:
                print(f"❌ CoreTable.txt NOT FOUND at: {coretable_source}")
                print(f"   This means SimpleAgent._save_core_table_from_response() failed")
                print(f"   Check the response format - it should contain checklist after delimiter")
                raise FileNotFoundError(f"CoreTable.txt not found at: {coretable_source}")
            
            print("="*60 + "\n")
            
            stage_result["outputs"]["coretable_file"] = str(coretable_dest)
            
            stage_result["success"] = True
            
        except Exception as e:
            stage_result["error"] = str(e)
            print(f"❌ SimpleAIAgent stage failed: {e}")
            import traceback
            traceback.print_exc()
        
        return stage_result
    
    def _parse_coretable(self, result_dir: Path) -> Dict[str, Any]:
        """
        Stage 2: Parse CoreTable.txt to extract model_name and task_type
        Uses the same parsing logic as langgraph experiment_node
        
        Args:
            result_dir: Directory for saving outputs
            
        Returns:
            Dict with stage results
        """
        print(f"\n{'='*60}")
        print("Stage 2: Parse CoreTable.txt")
        print(f"{'='*60}")
        
        stage_result = {
            "stage": "parse_coretable",
            "success": False,
            "outputs": {},
            "error": None
        }
        
        try:
            # Use model_picker to parse model name from Section 2
            print("📋 Parsing model name from CoreTable.txt Section 2...")
            model_name = self.model_picker.parse_core_table()
            
            if not model_name:
                stage_result["error"] = "Failed to parse model name from CoreTable.txt Section 2"
                return stage_result
            
            print(f"✅ Parsed model_name: {model_name}")
            
            # Parse task type from Section 1
            print("📋 Parsing task type from CoreTable.txt Section 1...")
            task_type = self._parse_task_type_from_core_table()
            
            if not task_type:
                stage_result["error"] = "Failed to parse task type from CoreTable.txt Section 1"
                return stage_result
            
            task_type_name = get_task_type_name(task_type)
            print(f"✅ Parsed task_type: {task_type} ({task_type_name})")
            
            stage_result["outputs"]["model_name"] = model_name
            stage_result["outputs"]["task_type"] = task_type
            stage_result["success"] = True
            
            # Save parsing result
            parse_result_file = result_dir / "04_parse_result.json"
            with open(parse_result_file, 'w', encoding='utf-8') as f:
                json.dump(stage_result["outputs"], f, indent=2, ensure_ascii=False)
            
        except Exception as e:
            stage_result["error"] = str(e)
            print(f"❌ CoreTable parsing failed: {e}")
            import traceback
            traceback.print_exc()
        
        return stage_result
    
    def _parse_task_type_from_core_table(self) -> Optional[int]:
        """
        Parse task type from CoreTable.txt Section 1
        (Copied from experiment_node.py logic)
        
        Returns:
            Optional[int]: Task type (1-6) or None if parsing fails
        """
        try:
            # Use absolute path
            project_root = Path(__file__).parent.parent.parent
            coretable_path = project_root / "BioLLM" / "BaseText" / "CoreTable.txt"
            if not coretable_path.exists():
                print(f"❌ CoreTable.txt not found at: {coretable_path}")
                return None
            
            with open(coretable_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Use centralized task type keyword mapping
            task_keywords = TASK_TYPE_KEYWORDS
            
            # Find Section 1
            section1_match = content.find('Section 1:')
            if section1_match == -1:
                print("❌ Section 1 not found in CoreTable.txt")
                return None
            
            # Extract Section 1 content (first 1000 chars after "Section 1:")
            section1_content = content[section1_match:section1_match + 1000]
            
            print("📋 Parsing CoreTable.txt Section 1 for task type...")
            
            # Method 1: Look for "Task category" line specifically (most reliable)
            task_category_patterns = [
                r'Task\s+category(?:\(ies\))?[:\s]+([^\n]+)',
                r'Selected\s+category(?:\(ies\))?[:\s]+([^\n]+)',
                r'Task\s+classification[:\s]+([^\n]+)',  # New: handle "Task classification" format
                r'Task\s+\(selected\)[:\s]+([^\n]+)',
                r'Task\s+Type[:\s]+([^\n]+)',  # New: explicit Task Type line
                r'Experiment\s+Type[:\s]+([^\n]+)'  # New: explicit Experiment Type line
            ]
            
            for pattern in task_category_patterns:
                match = re.search(pattern, section1_content, re.IGNORECASE)
                if match:
                    category_line = match.group(1).strip()
                    print(f"   Found task category line: '{category_line}'")
                    
                    # Match against task keywords in specific line
                    for task_type, keywords in task_keywords.items():
                        for keyword in keywords:
                            if keyword.lower() in category_line.lower():
                                print(f"✅ Matched task type {task_type} with keyword '{keyword}'")
                                return task_type
            
            # Method 2: Fallback to general Section 1 search (less precise)
            print("   No specific category line found, trying general Section 1 match...")
            # Match in order of specificity (more specific first)
            ordered_task_types = [2, 3, 4, 5, 6, 1]  # Put FBA last to avoid false matches
            for task_type in ordered_task_types:
                keywords = task_keywords[task_type]
                for keyword in keywords:
                    if keyword.lower() in section1_content.lower():
                        print(f"✅ Matched task type {task_type} with keyword '{keyword}' (fallback)")
                        return task_type
            
            print("❌ No task type keyword matched in Section 1")
            return None
            
        except Exception as e:
            print(f"❌ Error parsing task type: {e}")
            return None
    
    def _execute_experiment(self, model_name: str, task_type: int, result_dir: Path) -> Dict[str, Any]:
        """
        Stage 3: Execute experiment using ExperimentCore
        
        Args:
            model_name: Name of the model
            task_type: Task type (1-6)
            result_dir: Directory for saving outputs
            
        Returns:
            Dict with stage results
        """
        print(f"\n{'='*60}")
        print(f"Stage 3: Execute Experiment")
        print(f"Model: {model_name}, Task Type: {task_type}")
        print(f"{'='*60}")
        
        stage_result = {
            "stage": "experiment",
            "success": False,
            "outputs": {},
            "error": None
        }
        
        try:
            # Call ExperimentCore.execute_experiment()
            print(f"🔬 Calling ExperimentCore.execute_experiment()...")
            experiment_result = self.experiment_core.execute_experiment(
                model_name=model_name,
                task_type=task_type,
                model_location=None  # Let ExperimentCore find the model
            )
            
            # Save experiment result
            experiment_result_file = result_dir / "05_experiment_result.json"
            with open(experiment_result_file, 'w', encoding='utf-8') as f:
                json.dump(experiment_result, f, indent=2, ensure_ascii=False)
            stage_result["outputs"]["experiment_result_file"] = str(experiment_result_file)
            stage_result["outputs"]["experiment_result"] = experiment_result
            
            print(f"✅ Experiment result saved: {experiment_result_file}")
            print(f"📊 Experiment success: {experiment_result.get('success', False)}")
            
            if experiment_result.get('success'):
                stage_result["success"] = True
                if experiment_result.get('report_content'):
                    print(f"📄 Report length: {len(experiment_result['report_content'])} characters")
            else:
                stage_result["error"] = experiment_result.get('error', 'Experiment failed')
                print(f"❌ Experiment error: {stage_result['error']}")
            
        except Exception as e:
            stage_result["error"] = str(e)
            print(f"❌ Experiment execution failed: {e}")
            import traceback
            traceback.print_exc()
        
        return stage_result
    
    def _collect_generated_files(self, model_name: str, task_type: int, 
                                 experiment_result: Dict[str, Any], result_dir: Path) -> Dict[str, Any]:
        """
        Stage 4: Collect all generated files from the experiment
        
        Args:
            model_name: Name of the model
            task_type: Task type (1-6)
            experiment_result: Result from experiment execution
            result_dir: Directory for saving outputs
            
        Returns:
            Dict with stage results
        """
        print(f"\n{'='*60}")
        print("Stage 4: Collect Generated Files")
        print(f"{'='*60}")
        
        stage_result = {
            "stage": "collect_files",
            "success": False,
            "outputs": {},
            "error": None
        }
        
        try:
            collected_files = []
            
            # Save report content if available
            if experiment_result.get('report_content'):
                report_file = result_dir / "06_final_report.txt"
                with open(report_file, 'w', encoding='utf-8') as f:
                    f.write(experiment_result['report_content'])
                collected_files.append("06_final_report.txt")
                print(f"✅ Saved final report: {report_file}")
            
            # Map task_type to result directory names
            task_type_dirs = {
                1: "fba",
                2: "genedeletion",
                3: "phenotypeprediction",
                4: "pathwayanalysis",
                5: "evolutionaryanalysis",
                6: "constraint-based"  # Fixed: matches actual directory name (experiment_core creates "constraint-based_")
            }
            
            task_dir = task_type_dirs.get(task_type, "unknown")
            
            # CRITICAL FIX: Use lowercase model_name to match experiment_core.py output directory
            # experiment_core.py creates: f"results/fba_{model_name.lower()}"
            model_name_lower = model_name.lower()
            
            # Common result locations (with lowercase model names)
            # Added absolute path for project root/results following Gene Knockout optimization
            project_root = Path(__file__).parent.parent.parent
            result_locations = [
                Path(f"results/{task_dir}_{model_name_lower}"),
                Path(f"results/{task_dir}_{model_name}"),  # Fallback to original case
                Path(f"ResultsData/{task_dir}_{model_name_lower}"),
                Path(f"BioLLM/results/{task_dir}_{model_name_lower}"),
                project_root / "results" / f"{task_dir}_{model_name_lower}",  # Absolute path
                project_root / "results" / f"{task_dir}_{model_name}"          # Absolute path, original case
            ]
            
            # CRITICAL FIX: First try to use output_directory from experiment_result
            # This is more reliable than searching multiple paths
            output_directory = experiment_result.get('analysis_results', {}).get('output_directory', '')
            actual_result_dir = None
            
            if output_directory:
                # Try the output directory from experiment result first
                output_path = Path(output_directory)
                if output_path.exists():
                    actual_result_dir = output_path
                    print(f"📁 Using output directory from experiment_result: {output_directory}")
                else:
                    # Try as absolute path if relative doesn't work
                    abs_output_path = project_root / output_directory
                    if abs_output_path.exists():
                        actual_result_dir = abs_output_path
                        print(f"📁 Using absolute path from experiment_result: {abs_output_path}")
            
            # Fallback: Search common locations if output_directory not found
            if not actual_result_dir:
                for loc in result_locations:
                    # Resolve paths to handle relative/absolute matching
                    try:
                        if loc.exists():
                            # Check if this is the same directory (handle both relative and absolute)
                            loc_resolved = loc.resolve()
                            actual_result_dir = loc
                            break
                    except Exception:
                        continue
            
            if actual_result_dir:
                print(f"📁 Found result directory: {actual_result_dir}")
                
                # Copy all files from result directory
                collected_dir = result_dir / "07_experiment_outputs"
                collected_dir.mkdir(parents=True, exist_ok=True)
                
                for item in actual_result_dir.iterdir():
                    if item.is_file():
                        dest = collected_dir / item.name
                        shutil.copy2(item, dest)
                        collected_files.append(f"07_experiment_outputs/{item.name}")
                        print(f"   ✅ Copied: {item.name}")
                
                stage_result["outputs"]["collected_dir"] = str(collected_dir)
            else:
                print(f"⚠️ No result directory found in common locations")
                print(f"   Searched: {result_locations}")
            
            stage_result["outputs"]["collected_files"] = collected_files
            stage_result["outputs"]["file_count"] = len(collected_files)
            stage_result["success"] = True
            
            print(f"✅ Collected {len(collected_files)} files")
            
        except Exception as e:
            stage_result["error"] = str(e)
            print(f"❌ File collection failed: {e}")
            import traceback
            traceback.print_exc()
        
        return stage_result
    
    def _extract_results(self, experiment_type: str, result_dir: Path,
                         test_entry: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Stage 5: Extract results from BioLLM output files
        
        Args:
            experiment_type: Type of experiment
            result_dir: Directory containing experiment results
            test_entry: Optional test entry (used for gene knockout gene lists)
            
        Returns:
            Dict with extracted results
        """
        print(f"\n{'='*60}")
        print("Stage 5: Extract Results")
        print(f"{'='*60}")
        
        extract_kwargs: Dict[str, Any] = {}
        if test_entry and experiment_type == "GeneKnockout":
            setup = test_entry.get("original_entry", {}).get("experimental_setup", {})
            genes = setup.get("gene_knockouts") or test_entry.get("biocase", {}).get("gene_ids")
            if genes:
                extract_kwargs["gene_knockout_list"] = genes
        
        try:
            extracted_results = self.result_extractor.extract(
                experiment_type, result_dir, **extract_kwargs
            )
            
            if extracted_results.get("success"):
                print(f"✅ Results extracted using method: {extracted_results.get('extraction_method')}")
                print(f"📊 Result type: {extracted_results.get('result_type')}")
                print(f"📊 Extracted values: {list(extracted_results.get('value', {}).keys())}")
            else:
                print(f"❌ Result extraction failed: {extracted_results.get('error')}")
            
            return extracted_results
            
        except Exception as e:
            print(f"❌ Error extracting results: {e}")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "error": str(e)
            }
    
    def _validate_results(self, experiment_type: str, expected_results: Dict[str, Any],
                         actual_results: Dict[str, Any], result_dir: Path) -> Dict[str, Any]:
        """
        Stage 6: Validate actual results against expected results
        
        Args:
            experiment_type: Type of experiment
            expected_results: Expected results from dataset
            actual_results: Actual results from extraction
            result_dir: Directory for saving validation results
            
        Returns:
            Dict with validation results
        """
        print(f"\n{'='*60}")
        print("Stage 6: Validate Results")
        print(f"{'='*60}")
        
        try:
            validation_result = self.result_validator.validate(
                experiment_type, expected_results, actual_results
            )
            
            if validation_result.get("success"):
                match = validation_result.get("match", False)
                match_icon = "✅" if match else "❌"
                print(f"{match_icon} Results match: {match}")
                
                # Print details
                for key, detail in validation_result.get("details", {}).items():
                    if isinstance(detail, dict) and "match" in detail:
                        detail_icon = "✅" if detail["match"] else "❌"
                        print(f"  {detail_icon} {key}: {detail['match']}")
                        if "expected" in detail and "actual" in detail:
                            print(f"      Expected: {detail['expected']}")
                            print(f"      Actual: {detail['actual']}")
                
                # Print metrics
                metrics = validation_result.get("metrics", {})
                if metrics:
                    print(f"\n📊 Metrics:")
                    for metric_name, metric_value in metrics.items():
                        if metric_value is not None and metric_value != float('inf'):
                            print(f"    {metric_name}: {metric_value}")
            else:
                print(f"❌ Validation failed: {validation_result.get('error')}")
            
            # Save validation results
            validation_file = result_dir / "08_validation.json"
            with open(validation_file, 'w', encoding='utf-8') as f:
                json.dump(validation_result, f, indent=2, ensure_ascii=False)
            print(f"✅ Validation saved to: {validation_file}")
            
            return validation_result
            
        except Exception as e:
            print(f"❌ Error validating results: {e}")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "error": str(e)
            }


def get_biollm_executor(output_dir: str = "TestResult") -> BioLLMExecutorV2:
    """
    Factory function to get BioLLM executor instance.
    
    Args:
        output_dir: Base directory for test results
        
    Returns:
        BioLLMExecutorV2 instance
    """
    return BioLLMExecutorV2(output_dir=output_dir)
