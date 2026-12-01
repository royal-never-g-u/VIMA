#!/usr/bin/env python3
"""
Separate Parts - Modular BioLLM workflow components

This module separates the BioLLM workflow into three independent parts:
1. InputProcessor: Handles input processing, CoreTable generation, and config file generation
2. ExperimentExecutor: Executes experiments using config files and code templates
3. ResultValidator: Collects and validates experiment results

All parts maintain RAG functionality throughout the workflow.
"""

import os
import sys
import json
import re
import shutil
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime

# Add parent directories to path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir.parent.parent))

try:
    from main import SimpleAIAgent
    from BioLLM.experiment_core import get_experiment_core
    from BioLLM.agent.model_picker import get_model_picker
    REAL_BIOLLM = True
except ImportError as e:
    print(f"❌ Could not import BioLLM modules: {e}")
    REAL_BIOLLM = False

# Import evaluation modules
# Use relative import since we're in TestStruct/core
from .result_extractor import ResultExtractor
from .result_validator import ResultValidator
from .task_type_mapping import (
    TASK_TYPE_KEYWORDS,
    get_task_type_name,
    get_biollm_task_type
)


class InputProcessor:
    """
    Part 1: Input Processing Module
    
    Functions:
    1. Accept raw input text
    2. Generate CoreTable.txt using SimpleAIAgent (with RAG)
    3. Parse CoreTable.txt to extract model_name and task_type
    4. Generate config file based on config template (with RAG)
    
    Input: Raw text input
    Output: Parsed CoreTable data and generated config file
    """
    
    def __init__(self, output_dir: Optional[Path] = None):
        """
        Initialize InputProcessor.
        
        Args:
            output_dir: Optional output directory for saving intermediate files
        """
        if not REAL_BIOLLM:
            raise RuntimeError("Real BioLLM modules are required")
        
        self.output_dir = output_dir
        if self.output_dir:
            self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize components
        project_root = Path(__file__).parent.parent.parent
        prompt_path = project_root / "BioLLM" / "Agent Prompts" / "System Prompts" / "Table Filling Prompt.txt"
        
        if prompt_path.exists():
            with open(prompt_path, 'r', encoding='utf-8') as f:
                table_filling_prompt = f.read()
        else:
            table_filling_prompt = None
        
        # Initialize SimpleAIAgent with RAG support
        self.simple_agent = SimpleAIAgent(system_prompt=table_filling_prompt)
        self.model_picker = get_model_picker()
        
        # Get project root for file paths
        self.project_root = project_root
        self.biollm_root = project_root / "BioLLM"
    
    def process_input(self, input_text: str, save_intermediate: bool = True) -> Dict[str, Any]:
        """
        Process raw input through complete input processing pipeline.
        
        Args:
            input_text: Raw user input text
            save_intermediate: Whether to save intermediate files
            
        Returns:
            Dict containing:
                - success: bool
                - coretable_data: Dict with model_name, task_type, coretable_path
                - config_file_path: Path to generated config file
                - error: Optional error message
        """
        result = {
            "success": False,
            "coretable_data": {},
            "config_file_path": None,
            "error": None
        }
        
        try:
            # Step 1: Generate CoreTable.txt
            print("=" * 60)
            print("Part 1: Input Processing - Generating CoreTable")
            print("=" * 60)
            
            # Clear agent memory to prevent contamination
            self.simple_agent.memory.history = []
            
            # Generate CoreTable using SimpleAIAgent (with RAG)
            response = self.simple_agent.chat(input_text)
            
            # Verify CoreTable was generated
            coretable_path = self.biollm_root / "BaseText" / "CoreTable.txt"
            if not coretable_path.exists():
                result["error"] = "CoreTable.txt was not generated"
                return result
            
            # Step 2: Parse CoreTable.txt
            print("\n" + "=" * 60)
            print("Part 1: Input Processing - Parsing CoreTable")
            print("=" * 60)
            
            parsed_data = self._parse_coretable(coretable_path)
            if not parsed_data.get("success"):
                result["error"] = parsed_data.get("error", "Failed to parse CoreTable")
                return result
            
            model_name = parsed_data["model_name"]
            task_type = parsed_data["task_type"]
            
            print(f"✅ Parsed model_name: {model_name}")
            print(f"✅ Parsed task_type: {task_type} ({get_task_type_name(task_type)})")
            
            # Step 3: Generate config file
            print("\n" + "=" * 60)
            print("Part 1: Input Processing - Generating Config File")
            print("=" * 60)
            
            config_result = self._generate_config_file(model_name, task_type, coretable_path)
            if not config_result.get("success"):
                result["error"] = config_result.get("error", "Failed to generate config file")
                return result
            
            # Save intermediate files if requested
            if save_intermediate and self.output_dir:
                self._save_intermediate_files(input_text, response, coretable_path, parsed_data, config_result)
            
            result["success"] = True
            result["coretable_data"] = {
                "model_name": model_name,
                "task_type": task_type,
                "coretable_path": str(coretable_path),
                "task_type_name": get_task_type_name(task_type)
            }
            result["config_file_path"] = config_result["config_file_path"]
            
            return result
            
        except Exception as e:
            result["error"] = str(e)
            import traceback
            traceback.print_exc()
            return result
    
    def _parse_coretable(self, coretable_path: Path) -> Dict[str, Any]:
        """
        Parse CoreTable.txt to extract model_name and task_type.
        
        Args:
            coretable_path: Path to CoreTable.txt
            
        Returns:
            Dict with success, model_name, task_type, and optional error
        """
        result = {
            "success": False,
            "model_name": None,
            "task_type": None,
            "error": None
        }
        
        try:
            # Parse model name from Section 2
            model_name = self.model_picker.parse_core_table()
            if not model_name:
                result["error"] = "Failed to parse model name from CoreTable Section 2"
                return result
            
            # Parse task type from Section 1
            task_type = self._parse_task_type_from_core_table(coretable_path)
            if not task_type:
                result["error"] = "Failed to parse task type from CoreTable Section 1"
                return result
            
            result["success"] = True
            result["model_name"] = model_name
            result["task_type"] = task_type
            
            return result
            
        except Exception as e:
            result["error"] = str(e)
            return result
    
    def _parse_task_type_from_core_table(self, coretable_path: Path) -> Optional[int]:
        """
        Parse task type from CoreTable.txt Section 1.
        
        Args:
            coretable_path: Path to CoreTable.txt
            
        Returns:
            Task type (1-6) or None if parsing fails
        """
        try:
            with open(coretable_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Find Section 1
            section1_match = content.find('Section 1:')
            if section1_match == -1:
                print("❌ Section 1 not found in CoreTable.txt")
                return None
            
            # Extract Section 1 content
            section1_content = content[section1_match:section1_match + 1000]
            
            # Method 1: Look for specific task category line
            task_category_patterns = [
                r'Task\s+category(?:\(ies\))?[:\s]+([^\n]+)',
                r'Selected\s+category(?:\(ies\))?[:\s]+([^\n]+)',
                r'Task\s+classification[:\s]+([^\n]+)',
                r'Task\s+\(selected\)[:\s]+([^\n]+)',
                r'Task\s+Type[:\s]+([^\n]+)',
                r'Experiment\s+Type[:\s]+([^\n]+)'
            ]
            
            for pattern in task_category_patterns:
                match = re.search(pattern, section1_content, re.IGNORECASE)
                if match:
                    category_line = match.group(1).strip()
                    for task_type, keywords in TASK_TYPE_KEYWORDS.items():
                        for keyword in keywords:
                            if keyword.lower() in category_line.lower():
                                return task_type
            
            # Method 2: Fallback to general search
            ordered_task_types = [2, 3, 4, 5, 6, 1]
            for task_type in ordered_task_types:
                keywords = TASK_TYPE_KEYWORDS[task_type]
                for keyword in keywords:
                    if keyword.lower() in section1_content.lower():
                        return task_type
            
            return None
            
        except Exception as e:
            print(f"❌ Error parsing task type: {e}")
            return None
    
    def _generate_config_file(self, model_name: str, task_type: int, coretable_path: Path) -> Dict[str, Any]:
        """
        Generate config file based on config template and CoreTable.
        Uses LLM with RAG to fill in parameters from CoreTable.
        
        Args:
            model_name: Name of the model
            task_type: Task type (1-6)
            coretable_path: Path to CoreTable.txt
            
        Returns:
            Dict with success, config_file_path, and optional error
        """
        result = {
            "success": False,
            "config_file_path": None,
            "error": None
        }
        
        try:
            # Map task type to template directory
            task_type_dirs = {
                1: "FBA",
                2: "GeneDeletion",
                3: "PhenotypePrediction",
                4: "PathwayAnalysis",
                5: "EvolutionaryAnalysis",
                6: "Constraint-Based Analysis"
            }
            
            template_dir = task_type_dirs.get(task_type)
            if not template_dir:
                result["error"] = f"Unknown task type: {task_type}"
                return result
            
            # Load config template
            config_template_path = self.biollm_root / "CodeTemplate" / template_dir / "config_template.py"
            if not config_template_path.exists():
                result["error"] = f"Config template not found: {config_template_path}"
                return result
            
            with open(config_template_path, 'r', encoding='utf-8') as f:
                config_template = f.read()
            
            # Load CoreTable content
            with open(coretable_path, 'r', encoding='utf-8') as f:
                coretable_content = f.read()
            
            # Load ChecklistToCode system prompt
            checklist_prompt_path = self.biollm_root / "Agent Prompts" / "System Prompts" / "ChecklistToCode.txt"
            if not checklist_prompt_path.exists():
                result["error"] = f"ChecklistToCode prompt not found: {checklist_prompt_path}"
                return result
            
            with open(checklist_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read()
            
            # Load task-specific instructions if available
            task_instructions_path = self.biollm_root / "Agent Prompts" / "System Prompts" / "Task Instructions" / f"{template_dir}_instructions.txt"
            if task_instructions_path.exists():
                with open(task_instructions_path, 'r', encoding='utf-8') as f:
                    task_instructions = f.read()
                system_prompt = f"{system_prompt}\n\n{task_instructions}"
            
            # Escape template slots
            escaped_template = config_template.replace('{{', '{{{{').replace('}}', '}}}}')
            
            # Create input prompt
            input_prompt = f"""Experimental Plan:
{coretable_content}

{template_dir} Analysis Code Settings Template:
{escaped_template}

Please generate the modified config file following all instructions in the system prompt above.
Extract all required parameters from the experimental plan."""
            
            # Call LLM with RAG (using SimpleAIAgent's LLM client)
            config_code = self.simple_agent.llm.complete(
                prompt=input_prompt,
                system_prompt=system_prompt
            )
            
            # Save generated config file
            config_file_path = self.biollm_root / "CodeTemplate" / template_dir / "config_code.py"
            config_file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(config_file_path, 'w', encoding='utf-8') as f:
                f.write(config_code)
            
            print(f"✅ Config file generated: {config_file_path}")
            
            result["success"] = True
            result["config_file_path"] = str(config_file_path)
            
            return result
            
        except Exception as e:
            result["error"] = str(e)
            import traceback
            traceback.print_exc()
            return result
    
    def _save_intermediate_files(self, input_text: str, response: str, 
                                 coretable_path: Path, parsed_data: Dict, 
                                 config_result: Dict):
        """Save intermediate files for debugging."""
        if not self.output_dir:
            return
        
        # Save input
        input_file = self.output_dir / "01_input_text.txt"
        with open(input_file, 'w', encoding='utf-8') as f:
            f.write(input_text)
        
        # Save response
        response_file = self.output_dir / "02_agent_response.txt"
        with open(response_file, 'w', encoding='utf-8') as f:
            f.write(response)
        
        # Copy CoreTable
        coretable_dest = self.output_dir / "03_coretable.txt"
        shutil.copy2(coretable_path, coretable_dest)
        
        # Save parsed data
        parse_file = self.output_dir / "04_parse_result.json"
        with open(parse_file, 'w', encoding='utf-8') as f:
            json.dump(parsed_data, f, indent=2, ensure_ascii=False)
        
        # Copy config file
        if config_result.get("config_file_path"):
            config_src = Path(config_result["config_file_path"])
            config_dest = self.output_dir / "05_config_code.py"
            shutil.copy2(config_src, config_dest)


class ExperimentExecutor:
    """
    Part 2: Experiment Execution Module
    
    Functions:
    1. Accept generated config file as input
    2. Load corresponding code template
    3. Execute complete experiment using config and template
    4. Generate experiment results and files
    
    Input: Config file path, model_name, task_type
    Output: Experiment execution results and generated files
    """
    
    def __init__(self):
        """Initialize ExperimentExecutor."""
        if not REAL_BIOLLM:
            raise RuntimeError("Real BioLLM modules are required")
        
        self.experiment_core = get_experiment_core()
        self.project_root = Path(__file__).parent.parent.parent
        self.biollm_root = self.project_root / "BioLLM"
    
    def execute_experiment(self, config_file_path: str, model_name: str, 
                          task_type: int, output_dir: Optional[Path] = None) -> Dict[str, Any]:
        """
        Execute experiment using config file and code template.
        
        Args:
            config_file_path: Path to generated config file
            model_name: Name of the model
            task_type: Task type (1-6)
            output_dir: Optional output directory for saving results
            
        Returns:
            Dict containing:
                - success: bool
                - experiment_result: Full experiment result from ExperimentCore
                - output_directory: Path to experiment output directory
                - generated_files: List of generated file paths
                - error: Optional error message
        """
        result = {
            "success": False,
            "experiment_result": None,
            "output_directory": None,
            "generated_files": [],
            "error": None
        }
        
        try:
            print("=" * 60)
            print("Part 2: Experiment Execution")
            print(f"Model: {model_name}, Task Type: {task_type}")
            print("=" * 60)
            
            # Verify config file exists
            config_path = Path(config_file_path)
            if not config_path.exists():
                result["error"] = f"Config file not found: {config_file_path}"
                return result
            
            print(f"✅ Config file found: {config_file_path}")
            
            # Execute experiment using ExperimentCore
            # ExperimentCore will automatically use the config_code.py file
            print("🔬 Executing experiment using ExperimentCore...")
            experiment_result = self.experiment_core.execute_experiment(
                model_name=model_name,
                task_type=task_type,
                model_location=None  # Let ExperimentCore find the model
            )
            
            if not experiment_result.get("success"):
                result["error"] = experiment_result.get("error", "Experiment execution failed")
                return result
            
            # Get output directory from experiment result
            output_directory = experiment_result.get("analysis_results", {}).get("output_directory")
            if not output_directory:
                # Try to find output directory using standard pattern
                task_type_dirs = {
                    1: "fba",
                    2: "genedeletion",
                    3: "phenotypeprediction",
                    4: "pathwayanalysis",
                    5: "evolutionaryanalysis",
                    6: "constraint-based"
                }
                task_dir = task_type_dirs.get(task_type, "unknown")
                model_name_lower = model_name.lower()
                output_directory = self.project_root / "results" / f"{task_dir}_{model_name_lower}"
            
            # Convert to Path if string
            if isinstance(output_directory, str):
                output_directory = Path(output_directory)
            
            # Collect generated files
            generated_files = []
            if output_directory.exists():
                for item in output_directory.iterdir():
                    if item.is_file():
                        generated_files.append(str(item))
            
            # Save results if output_dir specified
            if output_dir:
                self._save_execution_results(output_dir, experiment_result, output_directory, generated_files)
            
            result["success"] = True
            result["experiment_result"] = experiment_result
            result["output_directory"] = str(output_directory)
            result["generated_files"] = generated_files
            
            print(f"✅ Experiment completed successfully")
            print(f"📁 Output directory: {output_directory}")
            print(f"📄 Generated {len(generated_files)} files")
            
            return result
            
        except Exception as e:
            result["error"] = str(e)
            import traceback
            traceback.print_exc()
            return result
    
    def _save_execution_results(self, output_dir: Path, experiment_result: Dict,
                                output_directory: Path, generated_files: List[str]):
        """Save execution results to output directory."""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save experiment result
        result_file = output_dir / "06_experiment_result.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(experiment_result, f, indent=2, ensure_ascii=False)
        
        # Save report if available
        if experiment_result.get("report_content"):
            report_file = output_dir / "07_final_report.txt"
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(experiment_result["report_content"])
        
        # Copy generated files
        if output_directory.exists():
            collected_dir = output_dir / "07_experiment_outputs"
            collected_dir.mkdir(parents=True, exist_ok=True)
            
            for file_path in generated_files:
                src = Path(file_path)
                if src.exists():
                    dest = collected_dir / src.name
                    shutil.copy2(src, dest)


class ResultValidationPart:
    """
    Part 3: Result Validation Module
    
    Functions:
    1. Collect experiment results from output directory
    2. Extract structured results from generated files
    3. Validate results against expected values
    4. Generate validation report
    
    Input: Experiment output directory, expected results, experiment type
    Output: Validation results and report
    """
    
    def __init__(self):
        """Initialize ResultValidationPart."""
        self.result_extractor = ResultExtractor()
        self.validator = ResultValidator()
    
    def validate_results(self, output_directory: str, experiment_type: str,
                        expected_results: Dict[str, Any], 
                        result_dir: Optional[Path] = None) -> Dict[str, Any]:
        """
        Collect and validate experiment results.
        
        Args:
            output_directory: Path to experiment output directory
            experiment_type: Type of experiment (FBA, GeneKnockout, etc.)
            expected_results: Expected results from dataset
            result_dir: Optional directory containing collected files (for extraction)
            
        Returns:
            Dict containing:
                - success: bool
                - extracted_results: Structured results from extraction
                - validation_result: Validation against expected results
                - error: Optional error message
        """
        result = {
            "success": False,
            "extracted_results": None,
            "validation_result": None,
            "error": None
        }
        
        try:
            print("=" * 60)
            print("Part 3: Result Validation")
            print("=" * 60)
            
            # Step 1: Extract results
            print("\n📊 Step 1: Extracting results from experiment outputs...")
            
            # Use result_dir if provided, otherwise use output_directory
            extraction_dir = Path(result_dir) if result_dir else Path(output_directory)
            
            extracted_results = self.result_extractor.extract(
                experiment_type=experiment_type,
                result_dir=extraction_dir
            )
            
            if not extracted_results.get("success"):
                result["error"] = extracted_results.get("error", "Result extraction failed")
                return result
            
            print(f"✅ Results extracted using method: {extracted_results.get('extraction_method')}")
            print(f"📊 Result type: {extracted_results.get('result_type')}")
            
            # Step 2: Validate results
            print("\n✅ Step 2: Validating results against expected values...")
            
            validation_result = self.validator.validate(
                experiment_type=experiment_type,
                expected=expected_results,
                actual=extracted_results
            )
            
            if not validation_result.get("success"):
                result["error"] = validation_result.get("error", "Validation failed")
                return result
            
            # Print validation summary
            match = validation_result.get("match", False)
            match_icon = "✅" if match else "❌"
            print(f"{match_icon} Results match: {match}")
            
            # Save validation results if result_dir provided
            if result_dir:
                validation_file = Path(result_dir) / "09_validation.json"
                with open(validation_file, 'w', encoding='utf-8') as f:
                    json.dump(validation_result, f, indent=2, ensure_ascii=False)
                print(f"✅ Validation saved to: {validation_file}")
            
            result["success"] = True
            result["extracted_results"] = extracted_results
            result["validation_result"] = validation_result
            
            return result
            
        except Exception as e:
            result["error"] = str(e)
            import traceback
            traceback.print_exc()
            return result


# Factory functions for easy instantiation
def get_input_processor(output_dir: Optional[Path] = None) -> InputProcessor:
    """Get InputProcessor instance."""
    return InputProcessor(output_dir=output_dir)


def get_experiment_executor() -> ExperimentExecutor:
    """Get ExperimentExecutor instance."""
    return ExperimentExecutor()


def get_result_validator() -> ResultValidationPart:
    """Get ResultValidationPart instance."""
    return ResultValidationPart()

