#!/usr/bin/env python3
"""
Experiment Agent - New experiment agent that checks CoreTable for model and task type
This agent does not perform actual execution but only validates prerequisites.
"""

import os
import sys
import re
from typing import Dict, Any, Optional, Tuple, List

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from .base import BaseAgent
from .model_picker import get_model_picker
from experiment_core import get_experiment_core


class ExperimentAgent(BaseAgent):
    """
    New experiment agent that validates experiment prerequisites
    
    Functions:
    1. Check CoreTable.txt for valid model name in Section 2
    2. Check CoreTable.txt for valid task type in Section 1
    3. If both exist, proceed with experiment validation
    4. If either is missing, do not perform any operations
    """
    
    def __init__(self):
        """Initialize experiment agent"""
        super().__init__()
        self.status = "active"
        
        # Set file paths
        current_file_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_file_dir)  # BioLLM directory
        
        # Set CoreTable path
        self.core_table_path = os.path.join(project_root, "BaseText", "CoreTable.txt")
        
        # Initialize model picker
        self.model_picker = get_model_picker()
        
        # Initialize experiment core
        self.experiment_core = get_experiment_core()
        
        # Task type mapping
        self.task_type_mapping = {
            'Flux Balance Analysis (FBA)': 1,
            'FBA': 1,
            'Gene Knockout Analysis': 2,
            'Gene Deletion': 2,
            'Phenotype Prediction': 3,
            'Pathway Analysis': 4,
            'Evolutionary Analysis': 5,
            'Constraint-Based Analysis': 6,
            'Constraint Based Analysis': 6
        }
    
    def parse_core_table_for_model(self) -> Optional[str]:
        """
        Parse CoreTable.txt file and extract model name from Section 2
        
        Returns:
            Optional[str]: Extracted model name, returns None if not found
        """
        try:
            print("🔍 Experiment Agent: Parsing CoreTable.txt for model name...")
            model_name = self.model_picker.parse_core_table()
            
            if model_name:
                print(f"✅ Found model name: {model_name}")
                return model_name
            else:
                print("❌ No valid model name found in Section 2")
                return None
                
        except Exception as e:
            print(f"❌ Error parsing CoreTable for model: {e}")
            return None
    
    def parse_core_table_for_task_type(self) -> Optional[int]:
        """
        Parse CoreTable.txt file and extract task type from Section 1
        
        Returns:
            Optional[int]: Extracted task type number, returns None if not found
        """
        try:
            print("🔍 Experiment Agent: Parsing CoreTable.txt for task type...")
            
            if not os.path.exists(self.core_table_path):
                print(f"❌ CoreTable.txt not found at: {self.core_table_path}")
                return None
            
            with open(self.core_table_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Find Section 1 content
            section1_match = re.search(r'Section 1:.*?(?=Section 2:|$)', content, re.DOTALL | re.IGNORECASE)
            if not section1_match:
                print("❌ Section 1 not found in CoreTable.txt")
                return None
            
            section1_content = section1_match.group(0)
            print(f"📋 Section 1 content found: {len(section1_content)} characters")
            
            # Look for selected category patterns
            task_type = None
            
            # Pattern 0: HIGHEST PRIORITY - Look for task type marked as (primary)
            lines = section1_content.split('\n')
            for line in lines:
                if '(primary)' in line.lower():
                    print(f"🎯 Found PRIMARY task type line: {line.strip()}")
                    # Normalize special hyphens (U+2011, U+2013, U+2014) to regular hyphens (U+002D) for matching
                    normalized_line = line.replace('‑', '-').replace('–', '-').replace('—', '-')
                    # Check which task type it is
                    for analysis_type, task_num in self.task_type_mapping.items():
                        if analysis_type.lower() in normalized_line.lower():
                            print(f"✅ Identified PRIMARY task type: {analysis_type} -> {task_num}")
                            return task_num
            
            # Pattern 1: "Selected category: Flux Balance Analysis (FBA)"
            selected_category_match = re.search(r'Selected category:\s*([^-\n]+)', section1_content, re.IGNORECASE)
            if selected_category_match:
                category_text = selected_category_match.group(1).strip()
                print(f"📋 Found selected category: '{category_text}'")
                
                # Map category to task type
                task_type = self._map_category_to_task_type(category_text)
                if task_type:
                    print(f"✅ Mapped category to task type: {task_type}")
                    return task_type
            
            # Pattern 2: Look for specific analysis types mentioned
            for analysis_type, task_num in self.task_type_mapping.items():
                if re.search(re.escape(analysis_type), section1_content, re.IGNORECASE):
                    print(f"✅ Found analysis type '{analysis_type}' in Section 1")
                    return task_num
            
            # Pattern 3: Look for task type numbers directly
            task_type_match = re.search(r'task\s*type\s*[:\-]?\s*(\d+)', section1_content, re.IGNORECASE)
            if task_type_match:
                task_type = int(task_type_match.group(1))
                print(f"✅ Found task type number: {task_type}")
                return task_type
            
            print("❌ No valid task type found in Section 1")
            return None
            
        except Exception as e:
            print(f"❌ Error parsing CoreTable for task type: {e}")
            return None
    
    def _map_category_to_task_type(self, category_text: str) -> Optional[int]:
        """
        Map category text to task type number
        
        Args:
            category_text: Category text from CoreTable
            
        Returns:
            Optional[int]: Task type number, returns None if not found
        """
        try:
            # Clean the category text
            category_text = category_text.strip()
            
            # Direct mapping
            if category_text in self.task_type_mapping:
                return self.task_type_mapping[category_text]
            
            # Fuzzy matching for common variations
            category_lower = category_text.lower()
            
            if 'fba' in category_lower or 'flux balance' in category_lower:
                return 1
            elif 'gene' in category_lower and ('knockout' in category_lower or 'deletion' in category_lower):
                return 2
            elif 'phenotype' in category_lower and 'prediction' in category_lower:
                return 3
            elif 'pathway' in category_lower and 'analysis' in category_lower:
                return 4
            elif 'evolutionary' in category_lower and 'analysis' in category_lower:
                return 5
            elif 'constraint' in category_lower and 'based' in category_lower:
                return 6
            
            print(f"⚠️ Could not map category '{category_text}' to task type")
            return None
            
        except Exception as e:
            print(f"❌ Error mapping category to task type: {e}")
            return None
    
    def _call_explain_agent(self, model_name: str, task_type: int, interactive: bool = True) -> Dict[str, Any]:
        """
        Call explain agent with identified model name and task type
        
        Args:
            model_name (str): Identified model name
            task_type (int): Identified task type
            interactive (bool): Whether to use interactive mode (ignored)
            
        Returns:
            Dict[str, Any]: Explain agent response (full result dictionary)
        """
        try:
            print(f"🔬 Experiment Agent: Calling explain agent...")
            print(f"   Model: {model_name}")
            print(f"   Task Type: {task_type}")
            
            # Import and initialize explain agent
            from .explanation_agent import ExplanationAgent
            explain_agent = ExplanationAgent()
            
            # Create prompt for explain agent
            task_description = self._get_task_type_description(task_type)
            prompt = f"Please explain the experimental setup for {task_description} analysis using the {model_name} metabolic model."
            
            # Call explain agent
            print(f"📝 Generating explanation for {task_description} with {model_name}...")
            explanation_result = explain_agent.generate_explanation(model_name, task_description, interactive=False)
            
            if explanation_result and isinstance(explanation_result, dict) and explanation_result.get('success'):
                print(f"✅ Explain agent completed successfully")
                return {
                    'success': True,
                    'explanation': explanation_result.get('explanation', ''),
                    'model_name': model_name,
                    'task_type': task_type,
                    'task_description': task_description,
                    'raw_result': explanation_result
                }
            else:
                error_msg = 'Explain agent returned empty result'
                if isinstance(explanation_result, dict):
                    error_msg = explanation_result.get('error', error_msg)
                print(f"⚠️ Explain agent failed: {error_msg}")
                return {
                    'success': False,
                    'error': error_msg,
                    'model_name': model_name,
                    'task_type': task_type,
                    'raw_result': explanation_result
                }
                
        except Exception as e:
            print(f"❌ Error calling explain agent: {e}")
            return {
                'success': False,
                'error': str(e),
                'model_name': model_name,
                'task_type': task_type
            }
    
    def _get_task_type_description(self, task_type: int) -> str:
        """
        Convert task type number to description string
        
        Args:
            task_type (int): Task type number
            
        Returns:
            str: Task type description
        """
        task_type_descriptions = {
            1: "Flux Balance Analysis (FBA)",
            2: "Gene Knockout Analysis",
            3: "Phenotype Prediction",
            4: "Pathway Analysis",
            5: "Evolutionary Analysis",
            6: "Constraint-Based Analysis"
        }
        
        return task_type_descriptions.get(task_type, f"Task Type {task_type}")
    
    def _check_user_agreement_from_explain_result(self, explain_result) -> bool:
        """
        Check if user agreed to proceed with experiment from explain agent result
        
        Args:
            explain_result: Result from explain agent (dict or str)
            
        Returns:
            bool: True if user agreed, False otherwise
        """
        try:
            # Check if explain result contains user agreement information
            if isinstance(explain_result, dict):
                # Check for user_agreed field in response_handling
                response_handling = explain_result.get('response_handling', {})
                if isinstance(response_handling, dict):
                    user_agreed = response_handling.get('user_agreed', False)
                    print(f"🔍 User agreement from response_handling: {user_agreed}")
                    return user_agreed
                
                # Fallback: check for user_agreed field directly
                user_agreed = explain_result.get('user_agreed', False)
                print(f"🔍 User agreement from direct field: {user_agreed}")
                return user_agreed
                
            elif isinstance(explain_result, str):
                # If it's a string, look for positive indicators
                positive_indicators = [
                    'user agreed', 'user_agreed', 'agreed to proceed',
                    'proceed with experiment', 'yes', 'y', 'ok', 'okay',
                    'continue', 'start experiment'
                ]
                
                explain_lower = explain_result.lower()
                for indicator in positive_indicators:
                    if indicator in explain_lower:
                        print(f"🔍 Found positive indicator: {indicator}")
                        return True
                
                # Check for negative indicators
                negative_indicators = [
                    'user declined', 'user_declined', 'declined to proceed',
                    'no', 'n', 'stop', 'cancel', 'abort', 'don\'t proceed'
                ]
                
                for indicator in negative_indicators:
                    if indicator in explain_lower:
                        print(f"🔍 Found negative indicator: {indicator}")
                        return False
                
                # If no clear indicators found, assume user agreed (default behavior)
                print(f"🔍 No clear indicators found, defaulting to user agreed")
                return True
            else:
                # If result is neither dict nor string, assume user agreed
                print(f"🔍 Unknown result type, defaulting to user agreed")
                return True
                
        except Exception as e:
            print(f"❌ Error checking user agreement: {e}")
            # On error, assume user agreed to maintain backward compatibility
            return True
    
    def validate_experiment_prerequisites(self) -> Dict[str, Any]:
        """
        Validate experiment prerequisites by checking model and task type
        
        Returns:
            Dict containing validation results
        """
        try:
            print("🔬 Experiment Agent: Validating experiment prerequisites...")
            
            # Check for model name
            model_name = self.parse_core_table_for_model()
            
            # Check for task type
            task_type = self.parse_core_table_for_task_type()
            
            # Determine if both prerequisites are met
            model_valid = model_name is not None
            task_valid = task_type is not None
            
            validation_result = {
                'model_name': model_name,
                'task_type': task_type,
                'model_valid': model_valid,
                'task_valid': task_valid,
                'prerequisites_met': model_valid and task_valid,
                'can_proceed': model_valid and task_valid
            }
            
            if validation_result['prerequisites_met']:
                print(f"✅ Experiment prerequisites validated successfully")
                print(f"   Model: {model_name}")
                print(f"   Task Type: {task_type}")
                
                # Call explain agent with identified parameters (interactive mode)
                print(f"🔬 Experiment Agent: Calling explain agent with identified parameters...")
                explain_result = self._call_explain_agent(model_name, task_type, interactive=True)
                
                # Add explain agent result to validation result
                validation_result['explain_agent_result'] = explain_result
                validation_result['explain_agent_called'] = True
                
            else:
                print(f"❌ Experiment prerequisites not met")
                if not model_valid:
                    print(f"   Missing: Valid model name in Section 2")
                if not task_valid:
                    print(f"   Missing: Valid task type in Section 1")
                
                # Add explain agent info to validation result
                validation_result['explain_agent_result'] = None
                validation_result['explain_agent_called'] = False
            
            return validation_result
            
        except Exception as e:
            print(f"❌ Error validating experiment prerequisites: {e}")
            return {
                'model_name': None,
                'task_type': None,
                'model_valid': False,
                'task_valid': False,
                'prerequisites_met': False,
                'can_proceed': False,
                'error': str(e)
            }
    
    def run(self, prompt: str, memory=None) -> Dict[str, Any]:
        """
        Run experiment agent validation and execution
        
        Args:
            prompt: User input (not used in validation mode)
            memory: Conversation memory (optional)
            
        Returns:
            Dict[str, Any]: Structured result with experiment and explanation
        """
        try:
            print("🔬 Experiment Agent: Starting validation and execution...")
            
            # Validate prerequisites
            validation_result = self.validate_experiment_prerequisites()
            
            if validation_result['prerequisites_met']:
                model_name = validation_result['model_name']
                task_type = validation_result['task_type']
                explain_result = validation_result.get('explain_agent_result', None)
                
                # Check if explain agent was called successfully
                if validation_result.get('explain_agent_called') and explain_result and explain_result.get('success'):
                    # Explain agent succeeded - proceed with experiment execution
                    print(f"🔬 Experiment Agent: Explanation generated, proceeding with experiment execution...")
                    print(f"   Model: {model_name}")
                    print(f"   Task Type: {task_type}")
                    
                    # Execute experiment core immediately (no user confirmation needed)
                    experiment_result = self.experiment_core.execute_experiment(model_name, task_type)
                    
                    # Collect generated files for display
                    generated_files = self._collect_experiment_files(model_name, task_type)
                    
                    # Return structured result
                    return {
                        'response': self._format_combined_response(explain_result, experiment_result),
                        'experiment_results': {
                            'success': experiment_result.get('success', False),
                            'model_name': model_name,
                            'task_type': task_type,
                            'task_description': self._get_task_type_description(task_type),
                            'generated_files': generated_files,
                            'total_files': len(generated_files),
                            'explain_result': explain_result,
                            'experiment_result': experiment_result
                        }
                    }
                else:
                    # Explain agent failed
                    error_msg = explain_result.get('error', 'Explain agent failed') if explain_result else 'Explain agent was not called'
                    print(f"🔬 Experiment Agent: {error_msg}")
                    return {
                        'response': f"❌ Experiment failed: {error_msg}",
                        'experiment_results': {
                            'success': False,
                            'error': error_msg,
                            'model_name': model_name,
                            'task_type': task_type,
                            'generated_files': [],
                            'total_files': 0
                        }
                    }
            else:
                # Prerequisites not met
                missing_items = []
                if not validation_result['model_valid']:
                    missing_items.append("Valid model name in Section 2")
                if not validation_result['task_valid']:
                    missing_items.append("Valid task type in Section 1")
                
                error_msg = f"Prerequisites not met: {', '.join(missing_items)}"
                print(f"❌ Experiment Agent: {error_msg}")
                
                return {
                    'response': f"❌ {error_msg}",
                    'experiment_results': {
                        'success': False,
                        'error': error_msg,
                        'model_name': validation_result.get('model_name'),
                        'task_type': validation_result.get('task_type'),
                        'generated_files': [],
                        'total_files': 0,
                        'prerequisites_met': False
                    }
                }
                
        except Exception as e:
            error_msg = f"Experiment agent error: {str(e)}"
            print(f"❌ {error_msg}")
            return {
                'response': f"❌ {error_msg}",
                'experiment_results': {
                    'success': False,
                    'error': error_msg,
                    'generated_files': [],
                    'total_files': 0
                }
            }
    
    def _collect_experiment_files(self, model_name: str, task_type: int) -> List[str]:
        """
        Collect generated experiment files
        
        Args:
            model_name: Name of the model
            task_type: Task type number
            
        Returns:
            List of file paths
        """
        generated_files = []
        
        # Define possible output directories based on task type
        if task_type == 1:  # FBA
            possible_dirs = [
                f"results/fba_{model_name}",  # New FBA template output directory
                f"analysis_results_{model_name}",
                f"model_data/{model_name}",
                f"ResultsData"
            ]
        else:
            possible_dirs = [
                f"analysis_results_{model_name}",
                f"experiment_results_{model_name}"
            ]
        
        # Get current working directory and project paths
        current_dir = os.getcwd()
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        # Search in all possible locations
        for dir_name in possible_dirs:
            # Try different base paths
            for base_path in [current_dir, project_root, os.path.dirname(project_root)]:
                full_dir_path = os.path.join(base_path, dir_name)
                if os.path.exists(full_dir_path):
                    print(f"📁 Found experiment directory: {full_dir_path}")
                    try:
                        for file_name in os.listdir(full_dir_path):
                            file_path = os.path.join(full_dir_path, file_name)
                            if os.path.isfile(file_path):
                                generated_files.append(file_path)
                                print(f"   ✅ Found file: {file_name}")
                    except Exception as e:
                        print(f"   ❌ Error reading directory: {e}")
        
        # Remove duplicates and sort
        generated_files = list(set(generated_files))
        generated_files.sort()
        
        print(f"📊 Total experiment files collected: {len(generated_files)}")
        return generated_files
    
    def _format_combined_response(self, explain_result: Dict[str, Any], experiment_result: Dict[str, Any]) -> str:
        """
        Format combined response from explain agent and experiment core
        
        Args:
            explain_result: Result from explain agent
            experiment_result: Result from experiment core
            
        Returns:
            Formatted response string
        """
        try:
            model_name = explain_result.get('model_name', 'Unknown')
            task_description = explain_result.get('task_description', 'Unknown Task')
            
            # Start with experiment status
            response = f"""# 🔬 Experiment Agent - {task_description}

## ✅ Experiment Execution Completed

**Model**: `{model_name}`
**Task Type**: {task_description}
**Status**: {'✅ Success' if experiment_result.get('success') else '❌ Failed'}

---

## 📚 Experimental Setup Explanation

{explain_result.get('explanation', 'No explanation available')}

---

## 📊 Experiment Results

"""
            
            # Add experiment core results
            if experiment_result.get('success'):
                response += f"""**Execution Status**: ✅ Completed Successfully
**Timestamp**: {experiment_result.get('timestamp', 'Unknown')}
**Completion Time**: {experiment_result.get('completion_timestamp', 'Unknown')}

### 📈 Analysis Results

{experiment_result.get('message', 'No detailed results available')}
"""
                
                # Add analysis results if available
                if experiment_result.get('analysis_results'):
                    analysis_results = experiment_result['analysis_results']
                    if analysis_results.get('final_report'):
                        response += f"""

### 📄 Detailed Analysis Report

{analysis_results['final_report']}
"""
            else:
                response += f"""**Execution Status**: ❌ Failed
**Error**: {experiment_result.get('error', 'Unknown error')}
**Timestamp**: {experiment_result.get('timestamp', 'Unknown')}
"""
            
            response += """

---
*This analysis was performed by the Experiment Agent with integrated Explain Agent and Experiment Core*"""
            
            return response
            
        except Exception as e:
            print(f"❌ Error formatting combined response: {e}")
            return f"❌ Error formatting response: {str(e)}"
    
    def chat(self, prompt: str, memory=None) -> Dict[str, Any]:
        """
        Chat interface - Run experiment validation and execution
        
        Args:
            prompt: User input
            memory: Conversation memory (optional)
            
        Returns:
            Dict[str, Any]: Structured result with experiment and explanation
        """
        return self.run(prompt, memory)
    
    def get_validation_status(self) -> Dict[str, Any]:
        """
        Get current validation status without running full validation
        
        Returns:
            Dict containing current status
        """
        try:
            model_name = self.parse_core_table_for_model()
            task_type = self.parse_core_table_for_task_type()
            
            return {
                'model_name': model_name,
                'task_type': task_type,
                'model_valid': model_name is not None,
                'task_valid': task_type is not None,
                'prerequisites_met': (model_name is not None) and (task_type is not None),
                'status': 'active'
            }
            
        except Exception as e:
            return {
                'model_name': None,
                'task_type': None,
                'model_valid': False,
                'task_valid': False,
                'prerequisites_met': False,
                'status': 'error',
                'error': str(e)
            }


# Global instance
experiment_agent = ExperimentAgent()

def get_experiment_agent() -> ExperimentAgent:
    """Get global experiment agent instance"""
    return experiment_agent

def validate_experiment() -> str:
    """
    Convenience function: Validate experiment prerequisites
    
    Returns:
        str: Validation result message
    """
    return experiment_agent.run("", None)

def check_experiment_status() -> Dict[str, Any]:
    """
    Convenience function: Check experiment status
    
    Returns:
        Dict containing current status
    """
    return experiment_agent.get_validation_status()


# Test function
if __name__ == "__main__":
    print("=== Experiment Agent Test ===")
    
    # Create agent instance
    agent = get_experiment_agent()
    
    print(f"Agent status: {agent.status}")
    print(f"CoreTable path: {agent.core_table_path}")
    print("\n" + "="*60)
    
    # Test validation
    print("\n--- Validation Test ---")
    try:
        result = agent.run("Test validation")
        print(f"Validation result length: {len(result)} characters")
        
        if "✅" in result:
            print("✅ Validation successful")
        else:
            print("❌ Validation failed")
            
    except Exception as e:
        print(f"❌ Exception occurred during testing: {e}")
    
    # Test status check
    print("\n--- Status Check Test ---")
    try:
        status = agent.get_validation_status()
        print(f"Status: {status}")
        
    except Exception as e:
        print(f"❌ Exception occurred during status check: {e}")
    
    print("\n🎉 Experiment Agent test finished!")
