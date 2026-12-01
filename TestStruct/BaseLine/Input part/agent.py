#!/usr/bin/env python3
"""
Input Part Baseline Agent.

This agent performs an ablation study of the input processing part:
1. Uses InputProcessor to process raw input (generates CoreTable and config)
2. Combines InputProcessor output with original input
3. Sends combined prompt to LLM (using default GPT, similar to LLMOnly)
4. Returns LLM response for validation
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional, Dict, Any

# Add project root to path
import sys
current_dir = Path(__file__).parent
project_root = current_dir.parents[3]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from TestStruct.BaseLine.common.llm_client import BaselineLLMClient
from TestStruct.core.separate_parts import get_input_processor


class InputPartAgent:
    """
    Agent that uses InputProcessor for input processing, then sends
    processed output + original input to LLM.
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
        Initialize InputPartAgent.
        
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
        
        # Initialize InputProcessor
        self.input_processor = get_input_processor()
        
        # System prompt for LLM
        self.system_prompt = system_prompt or (
            "You are a concise biomedical modelling assistant. "
            "You have been provided with processed input information including "
            "an experimental plan (CoreTable) and configuration details. "
            "Read the user request and the processed information, then produce a direct answer. "
            "Do not mention tools or code execution."
        )

    def run(self, prompt: str, save_intermediate_dir: Optional[Path] = None) -> str:
        """
        Process input through InputProcessor, then send to LLM.
        
        Args:
            prompt: Original input text
            save_intermediate_dir: Optional directory to save intermediate files
            
        Returns:
            LLM response text
        """
        # Step 1: Process input using InputProcessor
        print("\n" + "=" * 60)
        print("InputPartAgent: Processing input with InputProcessor")
        print("=" * 60)
        
        input_result = self.input_processor.process_input(
            input_text=prompt,
            save_intermediate=save_intermediate_dir is not None
        )
        
        if not input_result.get("success"):
            error_msg = input_result.get("error", "Input processing failed")
            print(f"❌ Input processing failed: {error_msg}")
            # Return error message as response (will be handled by validation)
            return f"Error: Input processing failed - {error_msg}"
        
        # Step 2: Load processed files
        coretable_data = input_result.get("coretable_data", {})
        config_file_path = input_result.get("config_file_path")
        
        # Load CoreTable content
        coretable_path = Path(coretable_data.get("coretable_path", ""))
        coretable_content = ""
        if coretable_path.exists():
            with open(coretable_path, 'r', encoding='utf-8') as f:
                coretable_content = f.read()
        
        # Load config file content
        config_content = ""
        if config_file_path and Path(config_file_path).exists():
            with open(config_file_path, 'r', encoding='utf-8') as f:
                config_content = f.read()
        
        # Step 3: Combine processed information with original prompt
        combined_prompt = self._build_combined_prompt(
            original_prompt=prompt,
            coretable_content=coretable_content,
            config_content=config_content,
            coretable_data=coretable_data
        )
        
        # Save intermediate files if requested
        if save_intermediate_dir:
            self._save_intermediate_files(
                save_intermediate_dir,
                input_result,
                coretable_content,
                config_content,
                combined_prompt
            )
        
        # Step 4: Send combined prompt to LLM
        print("\n" + "=" * 60)
        print("InputPartAgent: Sending combined prompt to LLM")
        print("=" * 60)
        
        llm_response = self.client.complete(combined_prompt, system_prompt=self.system_prompt)
        
        return llm_response
    
    def _build_combined_prompt(
        self,
        original_prompt: str,
        coretable_content: str,
        config_content: str,
        coretable_data: Dict[str, Any]
    ) -> str:
        """
        Build combined prompt from original input and processed information.
        
        Args:
            original_prompt: Original user input
            coretable_content: Content of CoreTable.txt
            config_content: Content of generated config file
            coretable_data: Parsed CoreTable data (model_name, task_type, etc.)
            
        Returns:
            Combined prompt string
        """
        parts = []
        
        # Header
        parts.append("=" * 60)
        parts.append("ORIGINAL USER REQUEST")
        parts.append("=" * 60)
        parts.append(original_prompt)
        parts.append("")
        
        # Processed information header
        parts.append("=" * 60)
        parts.append("PROCESSED INFORMATION (from InputProcessor)")
        parts.append("=" * 60)
        parts.append("")
        
        # CoreTable information
        if coretable_data:
            parts.append("--- Experimental Plan (CoreTable) ---")
            parts.append(f"Model: {coretable_data.get('model_name', 'Unknown')}")
            parts.append(f"Task Type: {coretable_data.get('task_type_name', 'Unknown')} (ID: {coretable_data.get('task_type', 'Unknown')})")
            parts.append("")
        
        # CoreTable content
        if coretable_content:
            parts.append("--- CoreTable.txt Content ---")
            parts.append(coretable_content)
            parts.append("")
        
        # Config file information
        if config_content:
            parts.append("--- Generated Configuration File ---")
            parts.append("The following configuration file was generated based on the experimental plan:")
            parts.append("")
            parts.append(config_content)
            parts.append("")
        
        # Instructions
        parts.append("=" * 60)
        parts.append("INSTRUCTIONS")
        parts.append("=" * 60)
        parts.append("Based on the original request and the processed information above, ")
        parts.append("provide a direct answer to the user's question.")
        parts.append("")
        
        return "\n".join(parts)
    
    def _save_intermediate_files(
        self,
        output_dir: Path,
        input_result: Dict[str, Any],
        coretable_content: str,
        config_content: str,
        combined_prompt: str
    ):
        """Save intermediate files for debugging."""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save input processing result
        input_result_file = output_dir / "03_input_processing_result.json"
        with open(input_result_file, 'w', encoding='utf-8') as f:
            json.dump(input_result, f, indent=2, ensure_ascii=False)
        
        # Save CoreTable content
        if coretable_content:
            coretable_file = output_dir / "04_coretable_content.txt"
            with open(coretable_file, 'w', encoding='utf-8') as f:
                f.write(coretable_content)
        
        # Save config content
        if config_content:
            config_file = output_dir / "05_config_content.py"
            with open(config_file, 'w', encoding='utf-8') as f:
                f.write(config_content)
        
        # Save combined prompt
        combined_prompt_file = output_dir / "06_combined_prompt.txt"
        with open(combined_prompt_file, 'w', encoding='utf-8') as f:
            f.write(combined_prompt)


__all__ = ["InputPartAgent"]

