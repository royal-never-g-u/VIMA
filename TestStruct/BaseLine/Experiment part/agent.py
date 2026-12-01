#!/usr/bin/env python3
"""
Experiment Part Baseline Agent.

This agent performs an ablation study of the experiment execution part:
1. Takes input text and config template as input
2. Uses LLM to generate config.py file (similar to LLMOnly, but with input + config template)
3. Parses model_name and task_type from input or LLM response
4. Executes experiment using ExperimentExecutor
5. Validates results using ResultValidationPart
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional, Dict, Any

# Add project root to path
import sys
current_dir = Path(__file__).resolve().parent
# Path structure: TestStruct/BaseLine/Experiment part/agent.py
# project_root should be 2 levels up: TestStruct -> BaseLine -> Experiment part
project_root = current_dir.parents[2]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from TestStruct.BaseLine.common.llm_client import BaselineLLMClient
from TestStruct.core.separate_parts import get_experiment_executor, get_result_validator
from TestStruct.core.task_type_mapping import (
    get_task_type_name,
    get_biollm_task_type,
    TASK_TYPE_KEYWORDS
)


class ExperimentPartAgent:
    """
    Agent that uses LLM to generate config file, then executes experiment
    and validates results.
    """

    def __init__(
        self,
        provider: str = "openai-compatible",
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        system_prompt: Optional[str] = None,
    ) -> None:
        """
        Initialize ExperimentPartAgent.
        
        Args:
            provider: LLM provider (default: openai-compatible for OpenRouter)
            model: Model name (default: from config, uses GPT-5-mini)
            api_key: API key (default: from config)
            base_url: Base URL (default: from config)
            system_prompt: System prompt for LLM
        """
        # Initialize LLM client (using default GPT from config)
        self.client = BaselineLLMClient(
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
        )
        
        # Initialize experiment executor and validator
        self.experiment_executor = get_experiment_executor()
        self.result_validator = get_result_validator()
        
        # Get project root for file paths
        self.project_root = project_root
        self.biollm_root = project_root / "BioLLM"
        
        # System prompt for config generation
        self.system_prompt = system_prompt or self._load_default_system_prompt()

    def _load_default_system_prompt(self) -> str:
        """Load default system prompt for config generation."""
        checklist_prompt_path = self.biollm_root / "Agent Prompts" / "System Prompts" / "ChecklistToCode.txt"
        if checklist_prompt_path.exists():
            with open(checklist_prompt_path, 'r', encoding='utf-8') as f:
                return f.read()
        return (
            "You are a biomedical modeling assistant. "
            "Generate configuration files for metabolic modeling experiments. "
            "Extract parameters from the user input and fill in the config template."
        )

    def run(self, prompt: str, entry: Any, save_intermediate_dir: Optional[Path] = None) -> Dict[str, Any]:
        """
        Process input, generate config, execute experiment, and validate results.
        
        Args:
            prompt: Original input text
            entry: ConvertedEntry object (for accessing experiment_type, entry_id, etc.)
            save_intermediate_dir: Optional directory to save intermediate files
            
        Returns:
            Dict containing execution and validation results
        """
        result = {
            "success": False,
            "config_generation": {},
            "experiment_execution": {},
            "validation": {},
            "error": None
        }
        
        try:
            # Step 1: Parse experiment type and get config template
            print("\n" + "=" * 60)
            print("ExperimentPartAgent: Step 1 - Parse Input and Load Config Template")
            print("=" * 60)
            
            experiment_type = getattr(entry, 'experiment_type', None) or self._parse_experiment_type(prompt)
            if not experiment_type:
                result["error"] = "Could not determine experiment type from input"
                return result
            
            # Map experiment type to task type
            try:
                task_type = get_biollm_task_type(experiment_type)
            except ValueError:
                result["error"] = f"Unknown experiment type: {experiment_type}"
                return result
            
            # Get config template path
            config_template_path = self._get_config_template_path(task_type)
            if not config_template_path or not config_template_path.exists():
                result["error"] = f"Config template not found for task type {task_type}"
                return result
            
            # Load config template
            with open(config_template_path, 'r', encoding='utf-8') as f:
                config_template = f.read()
            
            print(f"✅ Experiment type: {experiment_type}")
            print(f"✅ Task type: {task_type} ({get_task_type_name(task_type)})")
            print(f"✅ Config template: {config_template_path}")
            
            # Step 2: Generate config file using LLM
            print("\n" + "=" * 60)
            print("ExperimentPartAgent: Step 2 - Generate Config File with LLM")
            print("=" * 60)
            
            config_result = self._generate_config_with_llm(
                prompt=prompt,
                config_template=config_template,
                task_type=task_type,
                save_dir=save_intermediate_dir
            )
            
            if not config_result.get("success"):
                result["error"] = config_result.get("error", "Config generation failed")
                return result
            
            result["config_generation"] = config_result
            config_file_path = config_result["config_file_path"]
            
            # Step 3: Parse model_name from entry, input, or config
            print("\n" + "=" * 60)
            print("ExperimentPartAgent: Step 3 - Parse Model Name")
            print("=" * 60)
            
            # Try to get model name from entry first (most reliable)
            model_name = None
            if hasattr(entry, 'original_entry'):
                original_entry = entry.original_entry
                model_info = original_entry.get('model', {})
                if isinstance(model_info, dict):
                    model_name = model_info.get('name')
            
            # Fallback to parsing from prompt or config
            if not model_name:
                model_name = self._parse_model_name(prompt, config_result.get("config_content", ""), entry=entry)
            
            if not model_name:
                result["error"] = "Could not determine model name from input"
                return result
            
            print(f"✅ Parsed model_name: {model_name}")
            
            # Step 4: Execute experiment
            print("\n" + "=" * 60)
            print("ExperimentPartAgent: Step 4 - Execute Experiment")
            print("=" * 60)
            
            experiment_result = self.experiment_executor.execute_experiment(
                config_file_path=config_file_path,
                model_name=model_name,
                task_type=task_type,
                output_dir=save_intermediate_dir
            )
            
            if not experiment_result.get("success"):
                result["error"] = experiment_result.get("error", "Experiment execution failed")
                return result
            
            result["experiment_execution"] = experiment_result
            
            # Step 5: Validate results
            print("\n" + "=" * 60)
            print("ExperimentPartAgent: Step 5 - Validate Results")
            print("=" * 60)
            
            # Get expected results from entry
            expected_results = getattr(entry, 'original_entry', {}).get('expected_results', {})
            if not expected_results and hasattr(entry, 'original_entry'):
                # Try to get from original_entry
                original_entry = entry.original_entry
                expected_results = original_entry.get('expected_results', {})
            
            # Map task_type to experiment_type for validation
            task_type_to_experiment_type = {
                1: "FBA",
                2: "GeneKnockout",
                3: "PhenotypePrediction",
                4: "PathwayAnalysis",
                5: "EvolutionaryAnalysis",
                6: "ConstraintBasedAnalysis"
            }
            validation_experiment_type = task_type_to_experiment_type.get(task_type, experiment_type)
            
            validation_result = self.result_validator.validate_results(
                output_directory=experiment_result["output_directory"],
                experiment_type=validation_experiment_type,
                expected_results=expected_results,
                result_dir=save_intermediate_dir
            )
            
            if not validation_result.get("success"):
                result["error"] = validation_result.get("error", "Validation failed")
                return result
            
            result["validation"] = validation_result
            result["success"] = True
            
            return result
            
        except Exception as e:
            result["error"] = str(e)
            import traceback
            traceback.print_exc()
            return result
    
    def _parse_experiment_type(self, prompt: str) -> Optional[str]:
        """Parse experiment type from prompt text."""
        prompt_lower = prompt.lower()
        
        # Check for explicit experiment type mentions
        type_patterns = {
            "FBA": ["fba", "flux balance analysis", "flux balance"],
            "GeneKnockout": ["gene knockout", "gene deletion", "knockout", "gene essentiality"],
            "PhenotypePrediction": ["phenotype prediction", "phenotype", "growth prediction"],
            "PathwayAnalysis": ["pathway analysis", "pathway", "metabolic pathway"],
            "EvolutionaryAnalysis": ["evolutionary analysis", "evolution", "phylogenetic"],
            "ConstraintBasedAnalysis": ["constraint-based", "constraint based", "parameter variation"]
        }
        
        for exp_type, keywords in type_patterns.items():
            for keyword in keywords:
                if keyword in prompt_lower:
                    return exp_type
        
        return None
    
    def _get_config_template_path(self, task_type: int) -> Optional[Path]:
        """Get config template path for given task type."""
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
            return None
        
        template_path = self.biollm_root / "CodeTemplate" / template_dir / "config_template.py"
        return template_path if template_path.exists() else None
    
    def _generate_config_with_llm(
        self,
        prompt: str,
        config_template: str,
        task_type: int,
        save_dir: Optional[Path] = None
    ) -> Dict[str, Any]:
        """
        Generate config file using LLM.
        
        Args:
            prompt: Original input text
            config_template: Config template content
            task_type: Task type (1-6)
            save_dir: Optional directory to save intermediate files
            
        Returns:
            Dict with success, config_file_path, config_content, and optional error
        """
        result = {
            "success": False,
            "config_file_path": None,
            "config_content": None,
            "error": None
        }
        
        try:
            # Load task-specific instructions if available
            task_type_dirs = {
                1: "FBA",
                2: "GeneDeletion",
                3: "PhenotypePrediction",
                4: "PathwayAnalysis",
                5: "EvolutionaryAnalysis",
                6: "Constraint-Based Analysis"
            }
            
            template_dir = task_type_dirs.get(task_type)
            system_prompt = self.system_prompt
            
            if template_dir:
                task_instructions_path = self.biollm_root / "Agent Prompts" / "System Prompts" / "Task Instructions" / f"{template_dir}_instructions.txt"
                if task_instructions_path.exists():
                    with open(task_instructions_path, 'r', encoding='utf-8') as f:
                        task_instructions = f.read()
                    system_prompt = f"{system_prompt}\n\n{task_instructions}"
            
            # Escape template slots
            escaped_template = config_template.replace('{{', '{{{{').replace('}}', '}}}}')
            
            # Build input prompt
            input_prompt = f"""User Request:
{prompt}

{template_dir} Analysis Code Settings Template:
{escaped_template}

Please generate the modified config file following all instructions in the system prompt above.
Extract all required parameters from the user request."""
            
            # Call LLM
            config_code = self.client.complete(input_prompt, system_prompt=system_prompt)
            
            # Save generated config file
            config_file_path = self.biollm_root / "CodeTemplate" / template_dir / "config_code.py"
            config_file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(config_file_path, 'w', encoding='utf-8') as f:
                f.write(config_code)
            
            print(f"✅ Config file generated: {config_file_path}")
            
            # Save intermediate files if requested
            if save_dir:
                save_dir.mkdir(parents=True, exist_ok=True)
                config_save_path = save_dir / "03_generated_config.py"
                with open(config_save_path, 'w', encoding='utf-8') as f:
                    f.write(config_code)
                
                prompt_save_path = save_dir / "02_config_generation_prompt.txt"
                with open(prompt_save_path, 'w', encoding='utf-8') as f:
                    f.write(input_prompt)
            
            result["success"] = True
            result["config_file_path"] = str(config_file_path)
            result["config_content"] = config_code
            
            return result
            
        except Exception as e:
            result["error"] = str(e)
            import traceback
            traceback.print_exc()
            return result
    
    def _parse_model_name(self, prompt: str, config_content: str = "", entry: Any = None) -> Optional[str]:
        """
        Parse model name from entry, prompt, or config content.
        
        Args:
            prompt: Original input text
            config_content: Generated config file content
            entry: ConvertedEntry object (optional)
            
        Returns:
            Model name or None if not found
        """
        # Priority 1: Try to get from entry (most reliable)
        if entry and hasattr(entry, 'original_entry'):
            original_entry = entry.original_entry
            model_info = original_entry.get('model', {})
            if isinstance(model_info, dict):
                model_name = model_info.get('name')
                if model_name:
                    return model_name
        
        # Priority 2: Try to extract from config content
        if config_content:
            # Look for MODEL_NAME or MODEL_FILE patterns
            model_patterns = [
                r'MODEL_NAME\s*=\s*["\']([^"\']+)["\']',
                r'MODEL_FILE\s*=\s*["\']([^"\']+)["\']',
                r'model_name\s*=\s*["\']([^"\']+)["\']',
                r'model_file\s*=\s*["\']([^"\']+)["\']',
            ]
            
            for pattern in model_patterns:
                match = re.search(pattern, config_content, re.IGNORECASE)
                if match:
                    model_name = match.group(1)
                    # Extract just the model name (remove path and extension)
                    model_name = Path(model_name).stem
                    # Handle common formats: iAF1260.mat -> iAF1260, E_coli_Core -> E_coli_Core
                    if model_name:
                        return model_name
        
        # Priority 3: Try to extract from prompt
        # Common model name patterns
        model_patterns = [
            r'\b(iAF\d+|iJO\d+|iND\d+|iMM\d+|iML\d+|Yeast\d+|E_coli_Core|MG1655)\b',
            r'model[:\s]+([A-Za-z0-9_]+)',
        ]
        
        for pattern in model_patterns:
            matches = re.findall(pattern, prompt, re.IGNORECASE)
            if matches:
                return matches[0]
        
        return None


__all__ = ["ExperimentPartAgent"]

