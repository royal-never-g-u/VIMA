#!/usr/bin/env python3
"""
Explanation Agent for Biological Metabolic Network Analysis

This agent provides detailed explanations about parameter settings, optimization goals,
and advantages of using specific metabolic models for particular analysis tasks.
"""

import os
import sys
import json
from typing import Dict, Any, Optional
from pathlib import Path

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from bio_task import get_current_task
try:
    from common_types import get_analysis_type_description
except ImportError:
    from analysis_types import get_analysis_type_description


class ExplanationAgent:
    """
    Agent for explaining metabolic model analysis parameters and procedures
    """
    
    def __init__(self):
        """Initialize the ExplanationAgent"""
        # Load explain prompt from file
        self._load_explain_prompt()
    
    def _load_explain_prompt(self):
        """Load explain prompt from System Prompts file"""
        try:
            # Set file path
            current_file_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_file_dir)  # BioLLM directory
            explain_prompt_path = os.path.join(project_root, "Agent Prompts", "System Prompts", "Explain Prompt.txt")
            
            if os.path.exists(explain_prompt_path):
                with open(explain_prompt_path, 'r', encoding='utf-8') as f:
                    self.base_prompt = f.read().strip()
                print("✅ Explain prompt loaded successfully")
            else:
                # Fallback to default prompt if file not found
                self.base_prompt = """You are a computational biology expert with extensive knowledge of various biological metabolic network models and experimental procedures. When using a particular model for a specific task, what are the commonly used parameter settings, what is the optimization goal, and what are the advantages and characteristics of using this metabolic model for this task?"""
                print("⚠️ Explain prompt file not found, using default prompt")
        except Exception as e:
            # Fallback to default prompt on error
            self.base_prompt = """You are a computational biology expert with extensive knowledge of various biological metabolic network models and experimental procedures. When using a particular model for a specific task, what are the commonly used parameter settings, what is the optimization goal, and what are the advantages and characteristics of using this metabolic model for this task?"""
            print(f"❌ Error loading explain prompt: {e}, using default prompt")
        
    def generate_explanation(self, model_name: str = None, task_type: str = None, interactive: bool = True) -> Dict[str, Any]:
        """
        Generate explanation for a specific model and task type
        
        Args:
            model_name (str, optional): Name of the metabolic model. If None, reads from bio_task
            task_type (str, optional): Type of analysis task as string. If None, reads from bio_task
            interactive (bool, optional): Whether to listen for user input after explanation. Default True
            
        Returns:
            Dict containing explanation result
        """
        try:
            # Get current task if parameters not provided
            if model_name is None or task_type is None:
                try:
                    current_task = get_current_task()
                    model_name = model_name or current_task.model_name
                    # Convert task_type to string if it's an integer
                    if hasattr(current_task, 'task_type') and isinstance(current_task.task_type, int):
                        try:
                            task_type = task_type or get_analysis_type_description(current_task.task_type)
                        except:
                            task_type = task_type or f"Task Type {current_task.task_type}"
                    else:
                        task_type = task_type or str(current_task.task_type)
                except Exception as e:
                    return {
                        'success': False,
                        'error': f'Failed to read bio_task: {str(e)}',
                        'explanation': None
                    }
            
            # Enhanced validation with model file checking and download
            model_validation = self._validate_model_and_ensure_availability(model_name)
            if not model_validation['valid']:
                return {
                    'success': False,
                    'error': f"Model validation failed: {model_validation['error']}",
                    'explanation': None,
                    'model_validation': model_validation
                }
            
            # Enhanced task type validation
            task_validation = self._validate_task_type(task_type)
            if not task_validation['valid']:
                return {
                    'success': False,
                    'error': f"Task type validation failed: {task_validation['error']}",
                    'explanation': None,
                    'task_validation': task_validation
                }
            
            # Use validated parameters
            validated_model_name = model_validation['model_name']
            validated_task_type = task_validation['task_type']
            
            # Create prompt with slots filled using validated parameters
            filled_prompt = self._create_filled_prompt(validated_model_name, validated_task_type)
            
            # Generate explanation using LLM with RAG
            explanation = self._generate_llm_response(filled_prompt)
            
            # Set classify flag to False (no longer need user confirmation)
            self._set_classify_flag(False)
            
            # Initialize result dictionary
            result = {
                'success': True,
                'model_name': validated_model_name,
                'task_type': validated_task_type,
                'explanation': explanation,
                'prompt_used': filled_prompt,
                'interactive': interactive,
                'model_validation': model_validation,
                'task_validation': task_validation
            }
            
            # Handle interactive mode (Streamlit integration)
            if interactive:
                try:
                    # For Streamlit integration, we don't handle user input here
                    # User input will be handled by the Streamlit interface
                    # through the state machine system
                    
                    # Add metadata for Streamlit to handle the confirmation
                    result.update({
                        'requires_confirmation': True,
                        'confirmation_type': 'experiment',
                        'streamlit_integration': True,
                        'user_input': None,  # Will be filled by Streamlit
                        'response_handling': None  # Will be handled by state machine
                    })
                    
                except Exception as e:
                    print(f"⚠️  Interactive mode setup failed: {e}")
                    result['interactive_error'] = str(e)
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'explanation': None
            }
    
    def _create_filled_prompt(self, model_name: str, task_description: str) -> str:
        """
        Create filled prompt by replacing slots with actual values
        
        Args:
            model_name (str): Name of the metabolic model
            task_description (str): Description of the analysis task
            
        Returns:
            str: Filled prompt
        """
        # Replace placeholders in the base prompt
        filled_prompt = self.base_prompt.replace("{model_name}", model_name)
        filled_prompt = filled_prompt.replace("{task_type}", task_description)
        
        return filled_prompt
    
    def _generate_llm_response(self, prompt: str) -> str:
        """
        Generate LLM response for the given prompt using LLM with RAG
        
        Args:
            prompt (str): The prompt to send to LLM
            
        Returns:
            str: LLM response
        """
        try:
            # Import required modules
            from langchain.chat_models import init_chat_model
            from langchain.prompts import (
                ChatPromptTemplate,
                SystemMessagePromptTemplate,
                HumanMessagePromptTemplate
            )
            from config import API_KEY, BASE_URL, MODEL_NAME
            from .rag_tool import RAGTool
            
            # Initialize LLM
            llm = init_chat_model(
                MODEL_NAME,
                model_provider="openai",
                api_key=API_KEY,
                base_url=BASE_URL
            )
            
            # Initialize RAG skill
            try:
                from BioLLM.agent.rag_skill import RAGSkill
                import os
                
                knowledge_base_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge_base")
                if os.path.exists(knowledge_base_path):
                    rag_skill = RAGSkill(
                        knowledge_base_path=knowledge_base_path,
                        api_key=API_KEY
                    )
                else:
                    rag_skill = None
            except Exception as e:
                print(f"⚠️  RAG initialization failed: {e}")
                rag_skill = None
            
            # Extract model name and task type from prompt for search
            model_name = self._extract_model_name_from_prompt(prompt)
            task_type = self._extract_task_type_from_prompt(prompt)
            
            # Use Explain Prompt as system prompt, but replace placeholders first
            # We need to replace all placeholders in the system prompt before using it
            system_prompt = self.base_prompt.replace("{model_name}", model_name).replace("{task_type}", task_type)
            
            # Search knowledge base for relevant information
            try:
                # Create search query
                search_query = f"{model_name} {task_type} metabolic model analysis"
                
                # Search knowledge base
                if rag_skill and rag_skill.is_available():
                    knowledge_results = rag_skill.search(search_query, top_k=3)
                else:
                    knowledge_results = []
                
                # Enhance prompt with knowledge base content
                if knowledge_results:
                    context = "\n\n".join([
                        f"Source: {result.get('title', 'Unknown')}\n{result.get('content', '')}"
                        for result in knowledge_results
                        if isinstance(result, dict)
                    ])
                    
                    enhanced_prompt = f"""Based on the following relevant information from the knowledge base:

{context}

Please provide a comprehensive explanation for the following request:

{prompt}"""
                else:
                    enhanced_prompt = prompt
                    
            except Exception as e:
                print(f"Warning: RAG search failed: {e}")
                enhanced_prompt = prompt
            
            # Create prompt template
            messages = [
                SystemMessagePromptTemplate.from_template(system_prompt),
                HumanMessagePromptTemplate.from_template("{input}")
            ]
            chat_prompt = ChatPromptTemplate.from_messages(messages)
            
            # Format and invoke LLM
            full_prompt = chat_prompt.format_prompt(input=enhanced_prompt)
            result = llm.invoke(full_prompt.to_messages())
            
            # Extract response content
            if hasattr(result, 'content'):
                raw_response = result.content
            elif hasattr(result, 'text'):
                raw_response = result.text
            elif isinstance(result, str):
                raw_response = result
            else:
                raw_response = str(result)
            
            # Filter out content that should not be shown to users
            filtered_response = self._filter_user_response(raw_response)
            return filtered_response
            
        except Exception as e:
            print(f"❌ Error generating LLM response: {e}")
            # Fallback to simple response
            return f"Error generating explanation: {str(e)}"
    
    def _filter_user_response(self, response: str) -> str:
        """
        Filter out content that should not be shown to users
        
        Args:
            response (str): Raw LLM response
            
        Returns:
            str: Filtered response with code template content removed
        """
        import re
        
        # Split response into lines for line-by-line processing
        lines = response.split('\n')
        filtered_lines = []
        skip_section = False
        
        for line in lines:
            line_lower = line.lower()
            
            # Check if this line starts a section we want to filter
            if any(pattern in line_lower for pattern in [
                'model-specific parameter settings',
                'code examples',
                'code example',
                'parameter settings a.',
                'for the e_coli_core model'
            ]):
                skip_section = True
                continue
            
            # Check if we're entering a new section (and should stop skipping)
            if line.startswith('###') or line.startswith('##') or line.startswith('#'):
                if skip_section and not any(pattern in line_lower for pattern in [
                    'model-specific parameter settings',
                    'code examples',
                    'code example'
                ]):
                    skip_section = False
            
            # Check for code blocks
            if line.strip().startswith('```'):
                skip_section = not skip_section  # Toggle skip state for code blocks
                continue
            
            # Skip lines that contain template-specific content
            if any(pattern in line_lower for pattern in [
                'code template',
                'template use',
                'for template',
                'template only'
            ]):
                continue
            
            # If we're not skipping, add the line
            if not skip_section:
                filtered_lines.append(line)
        
        # Join lines back together
        filtered_response = '\n'.join(filtered_lines)
        
        # Additional cleanup with regex
        # Remove any remaining model-specific parameter sections
        filtered_response = re.sub(
            r'(?:^|\n).*?model-specific parameter settings.*?(?=\n#|\Z)',
            '',
            filtered_response,
            flags=re.DOTALL | re.IGNORECASE
        )
        
        # Remove any remaining code example sections
        filtered_response = re.sub(
            r'(?:^|\n).*?code examples?.*?(?=\n#|\Z)',
            '',
            filtered_response,
            flags=re.DOTALL | re.IGNORECASE
        )
        
        # Remove excessive whitespace and clean up
        filtered_response = re.sub(r'\n{3,}', '\n\n', filtered_response)
        filtered_response = filtered_response.strip()
        
        return filtered_response
    
    def _extract_model_name_from_prompt(self, prompt: str) -> str:
        """Extract model name from the filled prompt"""
        try:
            import re
            match = re.search(r'Model Name.*?:\s*([^\n]+)', prompt)
            if match:
                return match.group(1).strip()
        except:
            pass
        return "metabolic model"
    
    def _extract_task_type_from_prompt(self, prompt: str) -> str:
        """Extract task type from the filled prompt"""
        try:
            import re
            match = re.search(r'Task Type.*?:\s*([^\n]+)', prompt)
            if match:
                return match.group(1).strip()
        except:
            pass
        return "analysis task"
    
    def _set_classify_flag(self, enabled: bool) -> None:
        """
        Dynamically set the ENABLE_CLASSIFY_AGENT flag in config.py
        
        Args:
            enabled (bool): True to enable classify agent, False to disable
        """
        try:
            # Get the path to config.py
            current_file_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_file_dir)  # BioLLM directory
            config_path = os.path.join(project_root, "config.py")
            
            if not os.path.exists(config_path):
                print(f"⚠️ Config file not found at {config_path}")
                return
            
            # Read current config
            with open(config_path, 'r', encoding='utf-8') as f:
                config_content = f.read()
            
            # Replace the ENABLE_CLASSIFY_AGENT value
            import re
            pattern = r'ENABLE_CLASSIFY_AGENT\s*=\s*(True|False)'
            replacement = f'ENABLE_CLASSIFY_AGENT = {enabled}'
            
            if re.search(pattern, config_content):
                new_config_content = re.sub(pattern, replacement, config_content)
                
                # Write back to file
                with open(config_path, 'w', encoding='utf-8') as f:
                    f.write(new_config_content)
                
                print(f"✅ Classify agent flag set to {enabled}")
                
                # Reload the config module to apply changes
                self._reload_config_module()
                
            else:
                print(f"⚠️ Could not find ENABLE_CLASSIFY_AGENT in config file")
                
        except Exception as e:
            print(f"❌ Error setting classify flag: {e}")
    
    def _reload_config_module(self) -> None:
        """
        Reload the config module to apply changes
        """
        try:
            import importlib
            import config
            importlib.reload(config)
            print("✅ Config module reloaded")
        except Exception as e:
            print(f"⚠️ Could not reload config module: {e}")
    
    
    def _listen_for_user_input(self) -> str:
        """
        Listen for user input (legacy method, no longer used)
        
        This method is designed for Streamlit integration where user input
        is handled through the web interface, not console input.
        
        Returns:
            str: User's input (empty string for Streamlit integration)
        """
        # For Streamlit integration, this method should not block
        # User input will be handled through the web interface
        # Return empty string to indicate no console input required
        return ""
    
    def _handle_user_response(self, user_input: str, model_name: str, task_type: str) -> Dict[str, Any]:
        """
        Handle user response using judge agent
        
        Args:
            user_input (str): User's input
            model_name (str): Model name for experiment
            task_type (str): Task type for experiment
            
        Returns:
            Dict containing response handling result
        """
        try:
            # Import judge agent
            from .judge_agent import judge_user_response
            
            # Judge user response
            is_positive = judge_user_response(user_input)
            
            if is_positive:
                print("✅ User agreed to proceed with experiment!")
                print(f"   Model: {model_name}")
                print(f"   Task: {task_type}")
                
                # Execute experiment core (placeholder for now)
                experiment_result = self.experiment_core(model_name, task_type)
                
                return {
                    'user_agreed': True,
                    'experiment_executed': True,
                    'experiment_result': experiment_result,
                    'model_name': model_name,
                    'task_type': task_type
                }
            else:
                print("❌ User declined to proceed with experiment")
                # Reset classify flag to True when user declines
                self._set_classify_flag(True)
                return {
                    'user_agreed': False,
                    'experiment_executed': False,
                    'experiment_result': None,
                    'model_name': model_name,
                    'task_type': task_type
                }
                
        except Exception as e:
            print(f"❌ Error handling user response: {e}")
            return {
                'user_agreed': False,
                'experiment_executed': False,
                'experiment_result': None,
                'error': str(e)
            }
    
    def experiment_core(self, model_name: str, task_type: str) -> Dict[str, Any]:
        """
        Execute experiment core functionality
        
        Args:
            model_name (str): Name of the metabolic model
            task_type (str): Type of analysis task
            
        Returns:
            Dict containing experiment result
        """
        # TODO: Implement experiment core functionality
        # This method is a placeholder for future implementation
        
        print(f"🔬 Experiment Core - Placeholder Implementation")
        print(f"   Model: {model_name}")
        print(f"   Task: {task_type}")
        print("   Status: Method signature ready, implementation pending")
        
        return {
            'status': 'placeholder',
            'message': 'Experiment core method signature ready, implementation pending',
            'model_name': model_name,
            'task_type': task_type,
            'timestamp': self._get_timestamp()
        }
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def _validate_model_and_ensure_availability(self, model_name: str) -> Dict[str, Any]:
        """
        Validate model and ensure file availability
        
        Args:
            model_name (str): Model name to validate
            
        Returns:
            Dict: Validation result with model information
        """
        validation_result = {
            'valid': False,
            'model_name': model_name,
            'file_exists': False,
            'download_attempted': False,
            'download_success': False,
            'error': None
        }
        
        try:
            # 1. Check if model_name is empty
            if not model_name or not model_name.strip():
                validation_result['error'] = "Model name is required"
                return validation_result
            
            # 2. Validate model_name against supported models
            from .download_tool import DownloadTool
            download_tool = DownloadTool()
            
            is_valid, corrected_name, similarity = download_tool.validate_model_name(model_name)
            if not is_valid:
                validation_result['error'] = f"Model '{model_name}' is not a valid model name. Supported models: {', '.join(download_tool.get_valid_models())}"
                return validation_result
            
            # Use corrected model name
            model_name = corrected_name
            validation_result['model_name'] = model_name
            
            # 3. Check if model file exists
            model_file_path = self._get_model_file_path(model_name)
            if os.path.exists(model_file_path):
                validation_result['file_exists'] = True
                validation_result['valid'] = True
                print(f"✅ Model file found: {model_file_path}")
                return validation_result
            
            # 4. File doesn't exist, attempt to download
            print(f"📥 Model file not found, attempting to download: {model_name}")
            validation_result['download_attempted'] = True
            
            # Call download tool to download the model
            download_result = download_tool.run()  # This will download based on CoreTable.txt
            
            # Re-check file existence after download (file path might have changed case)
            model_file_path = self._get_model_file_path(model_name)
            if os.path.exists(model_file_path):
                validation_result['download_success'] = True
                validation_result['file_exists'] = True
                validation_result['valid'] = True
                print(f"✅ Model downloaded successfully: {model_name}")
            else:
                validation_result['error'] = f"Failed to download model '{model_name}'. Please check the model name and try again."
                print(f"❌ Model download failed: {model_name}")
            
            return validation_result
            
        except Exception as e:
            validation_result['error'] = f"Error validating model: {str(e)}"
            print(f"❌ Model validation error: {e}")
            return validation_result
    
    def _get_model_file_path(self, model_name: str) -> str:
        """Get model file path"""
        current_file_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_file_dir)  # BioLLM directory
        project_root = os.path.dirname(project_root)  # Go up one more level to BioLLM project root
        downloads_dir = os.path.join(project_root, "downloads")
        
        # Try both original case and lowercase (download tool uses lowercase)
        original_path = os.path.join(downloads_dir, f"{model_name}.mat")
        lowercase_path = os.path.join(downloads_dir, f"{model_name.lower()}.mat")
        
        # Return the path that exists, or original if neither exists
        if os.path.exists(original_path):
            return original_path
        elif os.path.exists(lowercase_path):
            return lowercase_path
        else:
            return original_path  # Return original for error reporting
    
    def _validate_task_type(self, task_type: str) -> Dict[str, Any]:
        """
        Validate task_type against the 6 defined types
        
        Args:
            task_type (str): Task type to validate
            
        Returns:
            Dict: Validation result with task information
        """
        validation_result = {
            'valid': False,
            'task_type': task_type,
            'task_id': None,
            'error': None
        }
        
        try:
            # 1. Check if task_type is empty
            if not task_type or not task_type.strip():
                validation_result['error'] = "Task type is required"
                return validation_result
            
            # 2. Get valid task types from analysis_types
            from analysis_types import ANALYSIS_TYPES
            valid_task_types = list(ANALYSIS_TYPES.values())
            
            # 3. Check if it's a valid task type
            if task_type in valid_task_types:
                # Find corresponding ID
                for task_id, task_desc in ANALYSIS_TYPES.items():
                    if task_desc == task_type:
                        validation_result['task_id'] = task_id
                        break
                validation_result['valid'] = True
                print(f"✅ Valid task type: {task_type}")
                return validation_result
            
            # 4. Try fuzzy matching for suggestions
            from difflib import get_close_matches
            close_matches = get_close_matches(task_type, valid_task_types, n=1, cutoff=0.8)
            
            if close_matches:
                validation_result['error'] = f"Task type '{task_type}' not found. Did you mean '{close_matches[0]}'? Valid types are: {', '.join(valid_task_types)}"
            else:
                validation_result['error'] = f"Task type '{task_type}' is not valid. Valid types are: {', '.join(valid_task_types)}"
            
            print(f"❌ Invalid task type: {task_type}")
            return validation_result
            
        except Exception as e:
            validation_result['error'] = f"Error validating task type: {str(e)}"
            print(f"❌ Task type validation error: {e}")
            return validation_result


def generate_model_explanation(model_name: str = None, task_type: str = None, interactive: bool = True) -> str:
    """
    Global function to generate model explanation
    
    Args:
        model_name (str, optional): Name of the metabolic model
        task_type (str, optional): Type of analysis task as string
        interactive (bool, optional): Whether to listen for user input after explanation. Default True
        
    Returns:
        str: Generated explanation
    """
    agent = ExplanationAgent()
    result = agent.generate_explanation(model_name, task_type, interactive)
    
    if result['success']:
        return result['explanation']
    else:
        return f"Error generating explanation: {result.get('error', 'Unknown error')}"


def get_explanation_agent() -> ExplanationAgent:
    """
    Get an instance of ExplanationAgent
    
    Returns:
        ExplanationAgent: Agent instance
    """
    return ExplanationAgent()


if __name__ == "__main__":
    # Test the new explain agent implementation
    print("🧪 Testing Extended Explain Agent Implementation")
    print("=" * 70)
    
    try:
        agent = ExplanationAgent()
        print("✅ Agent instantiated successfully")
        
        # Test with string inputs (non-interactive mode for testing)
        print("\n📊 Testing with string inputs (non-interactive mode)...")
        result = agent.generate_explanation("E_coli_Core", "Flux Balance Analysis (FBA)", interactive=False)
        
        if result['success']:
            print("✅ Explanation generated successfully")
            print(f"   Model: {result['model_name']}")
            print(f"   Task: {result['task_type']}")
            print(f"   Explanation length: {len(result['explanation'])} characters")
            print(f"   Contains experiment prompt: {'Do you want to experiment like this?' in result['explanation']}")
            print(f"   Interactive mode: {result.get('interactive', False)}")
        else:
            print(f"❌ Error: {result.get('error', 'Unknown error')}")
        
        # Test experiment core method
        print("\n🔬 Testing experiment_core method...")
        experiment_result = agent.experiment_core("E_coli_Core", "Flux Balance Analysis (FBA)")
        print(f"   Status: {experiment_result['status']}")
        print(f"   Message: {experiment_result['message']}")
        print(f"   Timestamp: {experiment_result['timestamp']}")
        
        print("\n🎉 Test completed!")
        print("\n💡 To test interactive mode, run:")
        print("   agent.generate_explanation('E_coli_Core', 'Flux Balance Analysis (FBA)', interactive=True)")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
