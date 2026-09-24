#!/usr/bin/env python3
"""
Analyse Agent - Analysis Agent

Complete metabolic model analysis agent including:
1. Identify model name from CoreTable.txt
2. Check and download model files
3. Execute analysis using metabolic_model_analyzer_template
4. Generate analysis report using LLM
"""

import os
import sys
import re
import tempfile
import uuid
from typing import Dict, Any, Optional, List

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from .base import BaseAgent
from .download_tool import DownloadTool
from .code_executor import CodeExecutor
from .model_picker import get_model_picker

# LLM imports
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain.memory import ConversationBufferMemory
from config import API_KEY, BASE_URL, MODEL_NAME

class AnalyseAgent(BaseAgent):
    """
    Complete metabolic model analysis agent
    
    Functions:
    1. Identify model name from CoreTable.txt
    2. Check if corresponding model file exists in downloads folder
    3. If not exists, call download agent to download model file
    4. Execute analysis using metabolic_model_analyzer_template
    5. Generate analysis report using LLM
    """
    
    def __init__(self):
        """Initialize analysis agent"""
        super().__init__()
        self.status = "active"
        
        # Set file paths
        current_file_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_file_dir)  # BioLLM directory
        
        # Set downloads folder path
        self.downloads_dir = os.path.join(os.path.dirname(project_root), "downloads")
        
        # Set template and result file paths
        self.template_path = os.path.join(project_root, "CodeTemplate", "ModelAnalyse", "metabolic_model_analyzer_template.py")
        self.analyse_result_path = os.path.join(project_root, "BaseText", "AnalyseResult.txt")
        self.analyse_report_path = os.path.join(project_root, "ResultExample", "AnalyseReport.txt")
        self.analyse_prompt_path = os.path.join(project_root, "Agent Prompts", "System Prompts", "Analyse Prompt.txt")
        
        # Initialize tools
        self.download_tool = DownloadTool()
        self.code_executor = CodeExecutor()
        
        # Initialize unified LLM client
        from BioLLM.llm_client import get_llm_client
        self.llm = get_llm_client(
            api_key=API_KEY,
            base_url=BASE_URL,
            model_name=MODEL_NAME,
            force_new=True  # Create separate instance for this agent
        )
        self.memory = ConversationBufferMemory(return_messages=True)
        
        # Load analyse prompt
        self._load_analyse_prompt()
    
    def _load_analyse_prompt(self):
        """Load analyse prompt as system prompt"""
        try:
            if os.path.exists(self.analyse_prompt_path):
                with open(self.analyse_prompt_path, 'r', encoding='utf-8') as f:
                    self.analyse_prompt = f.read().strip()
                print("✅ Analyse prompt loaded successfully")
            else:
                self.analyse_prompt = "You are an expert computational biologist and Python programmer."
                print("⚠️ Analyse prompt file not found, using default prompt")
        except Exception as e:
            self.analyse_prompt = "You are an expert computational biologist and Python programmer."
            print(f"❌ Error loading analyse prompt: {e}")
    
    def _call_llm(self, prompt: str, system_prompt: str = None) -> str:
        """Call LLM to generate analysis report"""
        try:
            messages = []
            if system_prompt:
                messages.append(SystemMessagePromptTemplate.from_template(system_prompt))
            history = self.memory.load_memory_variables({})["history"]
            messages.extend(history)
            messages.append(HumanMessagePromptTemplate.from_template("{input}"))
            
            chat_prompt = ChatPromptTemplate.from_messages(messages)
            full_prompt = chat_prompt.format_prompt(input=prompt)
            result = self.llm.invoke(full_prompt.to_messages())
            output = getattr(result, "content", str(result))
            self.memory.save_context({"input": prompt}, {"output": output})
            return output
        except Exception as e:
            error_message = f"Error calling LLM: {str(e)}"
            self.memory.save_context({"input": prompt}, {"output": error_message})
            return error_message
    
    def _prepare_template_with_model(self, model_name: str) -> str:
        """
        Prepare template file with model information
        
        Args:
            model_name: Model name
            
        Returns:
            str: Generated Python script path
        """
        try:
            # Read template file
            with open(self.template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # Get absolute paths for all directories
            current_file_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_file_dir)  # BioLLM directory
            workspace_root = os.path.dirname(project_root)  # Project workspace root
            
            # Replace SLOT parameters with absolute paths
            model_file_path = os.path.join(self.downloads_dir, f"{model_name}.mat")
            output_dir = os.path.join(workspace_root, f"analysis_results_{model_name}")
            basetext_dir = os.path.join(project_root, "BaseText")
            
            # Replace SLOT parameters in template
            template_content = template_content.replace(
                'SLOT_MODEL_PATH = "downloads/your_model_file.xml"',
                f'SLOT_MODEL_PATH = "{model_file_path}"'
            )
            template_content = template_content.replace(
                'SLOT_MODEL_NAME = "Your Model Name"',
                f'SLOT_MODEL_NAME = "{model_name}"'
            )
            template_content = template_content.replace(
                'SLOT_OUTPUT_DIR = "analysis_results"',
                f'SLOT_OUTPUT_DIR = "{output_dir}"'
            )
            template_content = template_content.replace(
                'SLOT_BASETEXT_DIR = "BioLLM/BaseText"',
                f'SLOT_BASETEXT_DIR = "{basetext_dir}"'
            )
            
            print(f"📝 Configuration paths:")
            print(f"   Model file: {model_file_path}")
            print(f"   Output directory: {output_dir}")
            print(f"   BaseText directory: {basetext_dir}")
            # Ensure FBA, fluxmap generation, and report saving are enabled
            template_content = template_content.replace(
                'SLOT_GENERATE_FLUXMAP = True',
                'SLOT_GENERATE_FLUXMAP = True'
            )
            template_content = template_content.replace(
                'SLOT_GENERATE_VISUALIZATIONS = True',
                'SLOT_GENERATE_VISUALIZATIONS = True'
            )
            template_content = template_content.replace(
                'SLOT_SAVE_REPORT = True',
                'SLOT_SAVE_REPORT = True'
            )
            
            # Create temporary Python file
            temp_dir = tempfile.mkdtemp()
            script_path = os.path.join(temp_dir, f"{model_name}_analysis.py")
            
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(template_content)
            
            print(f"✅ Template prepared: {script_path}")
            return script_path
            
        except Exception as e:
            print(f"❌ Error preparing template: {e}")
            return ""
    
    def _execute_template_analysis(self, script_path: str) -> Dict[str, Any]:
        """
        Execute template analysis
        
        Args:
            script_path: Python script path
            
        Returns:
            Dict: Execution result
        """
        try:
            print(f"🚀 Executing template analysis: {script_path}")
            
            # Use code_executor to execute script
            result = self.code_executor._execute_python_with_debug(script_path)
            
            # Check execution success based on output content
            output_text = result[0]
            execution_success = result[1]
            
            # Additional check: look for success indicators in output
            success_indicators = [
                "SUCCESS: Integrated metabolic model analysis completed successfully!",
                "Ultimate analysis with maximum data output complete!",
                "Generated visualization:",
                "Generated flux visualization:",
                "Generated fluxmap:",
                "Generated heatmap:",
                "Analysis results written to AnalyseResult.txt"  # New indicator from template
            ]
            
            has_success_indicators = any(indicator in output_text for indicator in success_indicators)
            
            # Consider execution successful if either code executor says success OR we see success indicators
            final_success = execution_success or has_success_indicators
            
            print(f"🔍 Execution analysis:")
            print(f"   Code executor success: {execution_success}")
            print(f"   Has success indicators: {has_success_indicators}")
            print(f"   Final success: {final_success}")
            
            return {
                'success': final_success,
                'output': output_text,
                'script_path': script_path,
                'execution_success': execution_success,
                'has_success_indicators': has_success_indicators
            }
            
        except Exception as e:
            print(f"❌ Error executing template: {e}")
            return {
                'success': False,
                'error': str(e),
                'script_path': script_path
            }
    
    def _generate_analysis_report(self, model_name: str) -> str:
        """
        Generate analysis report using LLM
        
        Args:
            model_name: Model name
            
        Returns:
            str: Generated report content
        """
        try:
            print("📝 Generating analysis report using LLM...")
            
            # Read AnalyseResult file as code execution result
            if not os.path.exists(self.analyse_result_path):
                return "❌ AnalyseResult.txt not found. Please run the analysis first."
            
            with open(self.analyse_result_path, 'r', encoding='utf-8') as f:
                code_execution_results = f.read()
            
            # Read AnalyseReport as report template
            if not os.path.exists(self.analyse_report_path):
                return "❌ AnalyseReport.txt template not found."
            
            with open(self.analyse_report_path, 'r', encoding='utf-8') as f:
                report_template = f.read()
            
            # Build LLM input
            llm_input = f"""
Code Execution Results:
{code_execution_results}

Report Template:
{report_template}

Background Context:
Model: {model_name}
Analysis completed using metabolic_model_analyzer_template.py
Please generate a comprehensive analysis report based on the above results.
"""
            
            # Call LLM to generate report
            print(f"📝 Calling LLM with input length: {len(llm_input)} characters")
            print(f"📝 Using analyse prompt length: {len(self.analyse_prompt)} characters")
            print(f"⏱️ LLM timeout setting: No timeout - waiting for complete report generation")
            
            import time
            start_time = time.time()
            report = self._call_llm(llm_input, system_prompt=self.analyse_prompt)
            end_time = time.time()
            elapsed_time = end_time - start_time
            
            print(f"⏱️ LLM call completed in {elapsed_time:.2f} seconds")
            
            print(f"✅ Analysis report generated successfully, length: {len(report)} characters")
            if len(report) > 100:
                print(f"📝 Report preview: {report[:200]}...")
            else:
                print(f"⚠️ Report is very short: {report}")
            
            return report
            
        except Exception as e:
            print(f"❌ Error generating analysis report: {e}")
            return ""
    
    def check_model_file_exists(self, model_name: str) -> bool:
        """
        Check if corresponding model file exists in downloads folder
        
        Args:
            model_name: Model name
            
        Returns:
            bool: Whether file exists
        """
        try:
            # Build file path
            model_file_path = os.path.join(self.downloads_dir, f"{model_name}.mat")
            
            # Check if file exists
            if os.path.exists(model_file_path):
                print(f"Model file found: {model_file_path}")
                return True
            else:
                print(f"Model file not found: {model_file_path}")
                return False
                
        except Exception as e:
            print(f"Error checking model file existence: {e}")
            return False
    
    def download_model_if_needed(self, model_name: str) -> bool:
        """
        If model file does not exist, call download agent to download
        
        Args:
            model_name: Model name
            
        Returns:
            bool: Whether download is successful
        """
        try:
            print(f"Downloading model: {model_name}")
            
            # Call download tool to download model
            result = self.download_tool.download_model_from_name(model_name)
            
            if result['success']:
                print(f"✅ Successfully downloaded {model_name}: {result['message']}")
                return True
            else:
                print(f"❌ Failed to download {model_name}: {result['message']}")
                return False
                
        except Exception as e:
            print(f"Error downloading model {model_name}: {e}")
            return False
    
    def parse_core_table(self) -> Optional[str]:
        """
        Parse CoreTable.txt file and extract model name
        Use ModelPicker module for parsing
        
        Returns:
            Optional[str]: Extracted model name, returns None if not found
        """
        return get_model_picker().parse_core_table()
    
    def _collect_analysis_files(self, model_name: str) -> List[str]:
        """
        Collect all generated analysis files for the specified model
        Collects visualization charts and data files, but NOT intermediate files like AnalyseResult.txt
        
        Args:
            model_name (str): Name of the analyzed model
            
        Returns:
            List[str]: List of absolute paths to generated files (images, reports, CSV files)
        """
        generated_files = []
        seen_filenames = set()  # Track seen filenames to avoid duplicates
        
        # Get project root directory
        current_file_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_file_dir)  # BioLLM directory
        workspace_root = os.path.dirname(project_root)  # Project workspace root
        
        print(f"🔍 DEBUG: Searching for analysis files...")
        print(f"   Workspace root: {workspace_root}")
        print(f"   Project root: {project_root}")
        print(f"   Model name: {model_name}")
        
        # Primary search location: workspace_root/analysis_results_{model_name}
        # This is where the template saves files (using absolute path)
        primary_dir = os.path.join(workspace_root, f"analysis_results_{model_name}")
        
        print(f"🔍 Primary search directory: {primary_dir}")
        
        def collect_files_from_directory(dir_path):
            """Helper function to collect files from a directory"""
            if not os.path.exists(dir_path):
                print(f"   ⚠️ Directory does not exist: {dir_path}")
                return
            
            print(f"   📁 Searching in: {dir_path}")
            file_count = 0
            
            for file_name in os.listdir(dir_path):
                file_path = os.path.join(dir_path, file_name)
                
                # Skip if already seen
                if file_name in seen_filenames:
                    continue
                
                # Only collect files (not directories)
                if os.path.isfile(file_path):
                    try:
                        file_size = os.path.getsize(file_path)
                        if file_size > 0:  # File is not empty
                            generated_files.append(file_path)
                            seen_filenames.add(file_name)
                            file_count += 1
                            print(f"      ✅ {file_name} ({file_size:,} bytes)")
                        else:
                            print(f"      ⚠️ Skipping empty file: {file_name}")
                    except OSError as e:
                        print(f"      ⚠️ Error checking file {file_name}: {e}")
            
            if file_count > 0:
                print(f"   ✅ Collected {file_count} files from this directory")
            else:
                print(f"   ℹ️ No valid files found in this directory")
        
        # Search in primary directory (absolute path where template saves files)
        collect_files_from_directory(primary_dir)
        
        # Fallback: Also check current working directory
        if os.getcwd() != workspace_root:
            cwd_dir = os.path.join(os.getcwd(), f"analysis_results_{model_name}")
            if os.path.exists(cwd_dir) and cwd_dir != primary_dir:
                print(f"🔍 Fallback: Checking current working directory...")
                collect_files_from_directory(cwd_dir)
        
        print(f"📊 Total files collected: {len(generated_files)}")
        
        # Debug: Show collected files
        for i, file_path in enumerate(generated_files):
            exists = "✅" if os.path.exists(file_path) else "❌"
            print(f"   {i+1}. {exists} {os.path.basename(file_path)}")
            print(f"      Full path: {file_path}")
        
        # Final validation: ensure all paths are valid files, not directories
        validated_files = []
        for file_path in generated_files:
            if os.path.isfile(file_path) and os.path.exists(file_path):
                validated_files.append(file_path)
            else:
                print(f"   ⚠️ Skipping invalid file path: {file_path}")
        
        # Sort files by type (images first, then text files)
        def file_sort_key(file_path):
            ext = os.path.splitext(file_path)[1].lower()
            if ext in ['.png', '.jpg', '.jpeg', '.svg']:
                return (0, file_path)  # Images first
            elif ext in ['.txt', '.md']:
                return (1, file_path)  # Text files second
            else:
                return (2, file_path)  # Others last
        
        validated_files.sort(key=file_sort_key)
        print(f"📊 Final validated files count: {len(validated_files)}")
        return validated_files
    
    def run(self, prompt: str, memory=None) -> Dict[str, Any]:
        """
        Execute complete metabolic model analysis workflow
        
        Args:
            prompt: User input analysis request
            memory: Conversation memory (optional)
            
        Returns:
            Dict[str, Any]: Structured result with analysis report and file paths
        """
        try:
            print("🔬 Analyse Agent: Starting complete metabolic model analysis workflow...")
            
            # Step 1: Parse CoreTable file and extract model name
            print("📋 Step 1: Parsing CoreTable.txt...")
            selected_model = self.parse_core_table()
            
            if not selected_model:
                print("ℹ️ No model found in CoreTable.txt, returning empty result")
                return {
                    "response": "❌ No model found in CoreTable.txt. Please ensure a valid model is selected.",
                    "analysis_results": {
                        "generated_files": [],
                        "output_directory": "",
                        "model_name": "",
                        "total_files": 0,
                        "success": False,
                        "error": "No model found in CoreTable.txt"
                    }
                }
            
            print(f"✅ Found model: {selected_model}")
            
            # Step 2: Check and download model file
            print("📁 Step 2: Checking model file availability...")
            if not self.check_model_file_exists(selected_model):
                print("📥 Model file not found - downloading...")
                download_success = self.download_model_if_needed(selected_model)
                if not download_success:
                    print(f"ℹ️ Failed to download model '{selected_model}', returning empty result")
                    return {
                        "response": f"❌ Failed to download model '{selected_model}'. Please check network connection.",
                        "analysis_results": {
                            "generated_files": [],
                            "output_directory": "",
                            "model_name": selected_model,
                            "total_files": 0,
                            "success": False,
                            "error": f"Failed to download model '{selected_model}'"
                        }
                    }
            
            print("✅ Model file is available")
            
            # Step 3: Prepare and execute template analysis
            print("⚙️ Step 3: Preparing template analysis...")
            script_path = self._prepare_template_with_model(selected_model)
            if not script_path:
                print("ℹ️ Failed to prepare analysis template, returning empty result")
                return {
                    "response": "❌ Failed to prepare analysis template. Please check template files.",
                    "analysis_results": {
                        "generated_files": [],
                        "output_directory": "",
                        "model_name": selected_model,
                        "total_files": 0,
                        "success": False,
                        "error": "Failed to prepare analysis template"
                    }
                }
            
            # Step 4: Execute template analysis
            print("🚀 Step 4: Executing template analysis...")
            print(f"📄 Executing script: {script_path}")
            execution_result = self._execute_template_analysis(script_path)
            print(f"📊 Execution result: {execution_result}")
            if not execution_result['success']:
                # Even if execution failed, try to collect any existing files
                print("⚠️ Template execution failed, but checking for existing analysis files...")
                generated_files = self._collect_analysis_files(selected_model)
                
                if generated_files:
                    print(f"✅ Found {len(generated_files)} existing analysis files")
                    
                    # Generate a simple report using existing files
                    analysis_report = f"""# 🔬 Metabolic Model Analysis Report

## ⚠️ Analysis Execution Status
Template execution encountered issues, but existing analysis files were found.

**Model**: {selected_model}
**Files Found**: {len(generated_files)}

## 📁 Available Analysis Files
"""
                    for i, file_path in enumerate(generated_files, 1):
                        file_name = os.path.basename(file_path)
                        file_size = "Unknown"
                        if os.path.exists(file_path):
                            try:
                                file_size = f"{os.path.getsize(file_path):,} bytes"
                            except:
                                pass
                        analysis_report += f"{i}. **{file_name}** ({file_size})\n"
                    
                    analysis_report += "\n*Note: These files were generated from previous successful analyses.*"
                    
                    # Return structured result with existing files
                    return {
                        "response": analysis_report,
                        "analysis_results": {
                            "generated_files": generated_files,
                            "output_directory": f"analysis_results_{selected_model}",
                            "model_name": selected_model,
                            "total_files": len(generated_files),
                            "success": True,
                            "note": "Using existing analysis files due to execution issues"
                        }
                    }
                else:
                    return {
                        "response": f"❌ Template execution failed: {execution_result.get('error', 'Unknown error')}",
                        "analysis_results": {
                            "generated_files": [],
                            "output_directory": "",
                            "model_name": selected_model,
                            "total_files": 0,
                            "success": False,
                            "error": execution_result.get('error', 'Unknown error')
                        }
                    }
            
            print("✅ Template analysis completed successfully")
            
            # Step 5: Generate LLM analysis report
            print("📝 Step 5: Generating LLM analysis report...")
            analysis_report = self._generate_analysis_report(selected_model)
            print(f"🔍 DEBUG: analysis_report length after generation: {len(analysis_report) if analysis_report else 0}")
            if analysis_report:
                print(f"🔍 DEBUG: analysis_report preview: {analysis_report[:100]}...")
            else:
                print("🔍 DEBUG: analysis_report is empty or None")
            
            # Step 6: Collect generated files
            print("📁 Step 6: Collecting generated analysis files...")
            generated_files = self._collect_analysis_files(selected_model)
            
            # Clean up only temporary script files, keep analysis results
            try:
                # Only remove the temporary script file, not the results directory
                if os.path.exists(script_path):
                    os.remove(script_path)
                    print("🧹 Cleaned up temporary script file")
                
                # Clean up the temp directory only if it's empty or contains only the script
                temp_dir = os.path.dirname(script_path)
                if os.path.exists(temp_dir):
                    remaining_files = os.listdir(temp_dir)
                    if not remaining_files:  # Only remove if empty
                        os.rmdir(temp_dir)
                        print("🧹 Cleaned up empty temporary directory")
                    else:
                        print(f"📁 Keeping temporary directory with {len(remaining_files)} files")
            except Exception as e:
                print(f"⚠️ Warning: Could not clean up temporary files: {e}")
            
            print("🎉 Complete metabolic model analysis workflow finished successfully!")
            
            # Debug: Check analysis_report before returning
            print(f"🔍 DEBUG: Final analysis_report length: {len(analysis_report) if analysis_report else 0}")
            if not analysis_report or not analysis_report.strip():
                print("🔍 DEBUG: WARNING - analysis_report is empty, this will trigger error message")
            
            # Return structured result
            return {
                "response": analysis_report,
                "analysis_results": {
                    "generated_files": generated_files,
                    "output_directory": f"analysis_results_{selected_model}",
                    "model_name": selected_model,
                    "total_files": len(generated_files),
                    "success": True
                }
            }
                
        except Exception as e:
            print(f"❌ Analyse Agent: Error during complete analysis workflow: {e}")
            return {
                "response": f"❌ Analysis failed: {str(e)}",
                "analysis_results": {
                    "generated_files": [],
                    "output_directory": "",
                    "model_name": "",
                    "total_files": 0,
                    "success": False,
                    "error": str(e)
                }
            }
    
    def chat(self, prompt: str, memory=None) -> Dict[str, Any]:
        """
        Chat interface - Execute complete metabolic model analysis workflow
        
        Args:
            prompt: User input
            memory: Conversation memory (optional)
            
        Returns:
            Dict[str, Any]: Structured result with analysis report and file paths
        """
        return self.run(prompt, memory)
    
    def _placeholder_response(self, user_input: str) -> str:
        """
        Placeholder response
        
        Args:
            user_input: User input
            
        Returns:
            str: Placeholder response string
        """
        return f"""# 🔬 Analysis Agent Placeholder

**Status**: Waiting for implementation  
**User Request**: {user_input}

---

## 📋 Function Description

This analysis agent is currently in placeholder state, waiting for specific functionality implementation.

**Planned Functions**:
- Metabolic model analysis
- Gene expression analysis  
- Pathway analysis
- Data interpretation and visualization
- Result interpretation and recommendations

---

## 🚧 Development Status

- ✅ Basic framework established
- ⏳ Specific implementation pending
- ⏳ Function testing pending
- ⏳ Integration testing pending

---

*This placeholder is provided by AnalyseAgent, waiting for subsequent implementation*"""


# Global instance
analyse_agent = AnalyseAgent()

def get_analyse_agent() -> AnalyseAgent:
    """Get global analyse agent instance"""
    return analyse_agent

def analyze_data(user_input: str, memory=None) -> str:
    """
    Convenience function: Execute complete metabolic model analysis
    
    Args:
        user_input: User input
        memory: Conversation memory (optional)
        
    Returns:
        str: Generated LLM analysis report
    """
    return analyse_agent.run(user_input, memory)

def analyze_specific(analysis_type: str, user_input: str, memory=None) -> str:
    """
    Convenience function: Execute specific type analysis - complete metabolic model analysis
    
    Args:
        analysis_type: Analysis type
        user_input: User input
        memory: Conversation memory (optional)
        
    Returns:
        str: Generated LLM analysis report
    """
    return analyse_agent.run(user_input, memory)


# Test function
if __name__ == "__main__":
    print("=== Analyse Agent Complete Workflow Test ===")
    
    # Create agent instance
    agent = get_analyse_agent()
    
    # Test cases
    test_cases = [
        "Please help me analyze this metabolic model",
        "Execute complete metabolic model analysis",
        "Generate metabolic network analysis report"
    ]
    
    print(f"Agent status: {agent.status}")
    print(f"CoreTable path: {agent.core_table_path}")
    print(f"Downloads path: {agent.downloads_dir}")
    print(f"Template path: {agent.template_path}")
    print(f"AnalyseResult path: {agent.analyse_result_path}")
    print(f"AnalyseReport path: {agent.analyse_report_path}")
    print(f"AnalysePrompt path: {agent.analyse_prompt_path}")
    print("\n" + "="*60)
    
    # Test complete workflow
    print("\n--- Complete Workflow Test ---")
    test_input = "Please execute complete metabolic model analysis"
    print(f"Input: {test_input}")
    
    try:
        result = agent.run(test_input)
        print(f"Output length: {len(result)} characters")
        
        if result.startswith("❌"):
            print("❌ Analysis failed")
            print(f"Error message: {result}")
        else:
            print("✅ Analysis successful")
            print(f"Report preview: {result[:200]}...")
            
    except Exception as e:
        print(f"❌ Exception occurred during testing: {e}")
    
    print("\n🎉 Complete workflow test finished!")
