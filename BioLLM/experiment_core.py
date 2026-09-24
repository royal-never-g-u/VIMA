#!/usr/bin/env python3
"""
Experiment Core - Core experiment execution system
Different implementations based on task type (6 types total):
1. FBA (Flux Balance Analysis) - task type 1
2. Gene Knockout Analysis - task type 2  
3. Phenotype Prediction - task type 3
4. Pathway Analysis - task type 4
5. Evolutionary Analysis - task type 5
6. Constraint-Based Analysis - task type 6
"""

import os
import sys
from typing import Dict, Any, Optional
from datetime import datetime

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from BioLLM.bio_task import get_current_task


class ExperimentCore:
    """
    Core experiment execution system
    Executes different experiment types based on task type
    """
    
    def __init__(self):
        """Initialize experiment core"""
        self.status = "active"
        
        # Task type mapping
        self.task_type_mapping = {
            1: "Flux Balance Analysis (FBA)",
            2: "Gene Knockout Analysis", 
            3: "Phenotype Prediction",
            4: "Pathway Analysis",
            5: "Evolutionary Analysis",
            6: "Constraint-Based Analysis"
        }
        
        print("🔬 Experiment Core initialized")
        print(f"📋 Supported task types: {list(self.task_type_mapping.keys())}")
    
    def _find_model_file(self, model_name: str) -> str:
        """
        Find model file in common locations
        Supports model name aliases (e.g., Yeast5 → iMM904)
        
        Args:
            model_name: Name of the model
            
        Returns:
            str: Absolute path to model file
        """
        # Model aliases (following TestStruct/config/model_mapping.json)
        model_aliases = {
            'Yeast5': 'iMM904',
            'E_coli_Core': 'e_coli_core',
            'Ecoli_core': 'e_coli_core',
        }
        
        # Check if this is an alias
        actual_model_name = model_aliases.get(model_name, model_name)
        if actual_model_name != model_name:
            print(f"📋 Model alias detected: {model_name} → {actual_model_name}")
            model_name = actual_model_name
        
        # Common model file extensions
        extensions = ['.mat', '.xml', '.json', '.sbml']
        
        # Common search locations (relative to experiment_core.py location)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)  # BioLLM parent directory
        
        search_locations = [
            os.path.join(project_root, "downloads", f"{model_name}"),
            os.path.join(project_root, "BioLLM", "downloads", "models", f"{model_name}"),
            os.path.join(current_dir, "downloads", "models", f"{model_name}"),
            os.path.join(current_dir, "..", "downloads", f"{model_name}"),
        ]
        
        # Search for model file
        for base_path in search_locations:
            for ext in extensions:
                model_path = base_path + ext
                if os.path.exists(model_path):
                    print(f"✅ Found model file: {model_path}")
                    return model_path
        
        # Default fallback (first location with first extension)
        default_path = search_locations[0] + extensions[0]
        print(f"⚠️ Model file not found in common locations, using default: {default_path}")
        return default_path
    
    def _clear_previous_results(self, model_name: str, task_type: int):
        """
        Clear previous experiment results to avoid interference
        
        Args:
            model_name: Name of the model
            task_type: Type of experiment
        """
        try:
            import shutil
            
            # Define results directory patterns based on task type
            task_type_names = {
                1: "fba",
                2: "genedeletion", 
                3: "phenotypeprediction",
                4: "pathwayanalysis",
                5: "evolutionaryanalysis",
                6: "constraint-based"
            }
            
            task_name = task_type_names.get(task_type, f"task{task_type}")
            results_pattern = f"results/{task_name}_{model_name.lower()}"
            
            # Also clear any results with different naming patterns
            results_dir = "results"
            if os.path.exists(results_dir):
                for item in os.listdir(results_dir):
                    item_path = os.path.join(results_dir, item)
                    if os.path.isdir(item_path):
                        # Check if this directory matches our experiment pattern
                        if (task_name in item.lower() and model_name.lower() in item.lower()) or \
                           (item.startswith(f"{task_name}_") and model_name.lower() in item.lower()):
                            print(f"🧹 Clearing previous results: {item_path}")
                            shutil.rmtree(item_path)
                            
            print(f"✅ Previous results cleared for {model_name} - Task Type {task_type}")
            
        except Exception as e:
            print(f"⚠️ Warning: Could not clear previous results: {e}")
    
    def execute_experiment(self, model_name: str = None, task_type: int = None, model_location: str = None) -> Dict[str, Any]:
        """
        Execute experiment based on task type
        
        Args:
            model_name (str): Name of the model to experiment with
            task_type (int): Task type (1-6)
            model_location (str): Optional path to model file
            
        Returns:
            Dict containing execution status and results
        """
        try:
            # Add timestamp
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            print("\n" + "="*80)
            print(f"🔬 EXPERIMENT CORE EXECUTION STARTED")
            print(f"⏰ Timestamp: {timestamp}")
            print(f"🎯 Model: {model_name}")
            print(f"📋 Task Type: {task_type}")
            print("="*80)
            
            # Clear previous results to avoid interference
            self._clear_previous_results(model_name, task_type)
            
            # Validate inputs
            if not model_name:
                return {
                    'success': False,
                    'error': 'Model name is required',
                    'model_name': model_name,
                    'task_type': task_type,
                    'timestamp': timestamp
                }
            
            if task_type is None:
                return {
                    'success': False,
                    'error': 'Task type is required',
                    'model_name': model_name,
                    'task_type': task_type,
                    'timestamp': timestamp
                }
            
            # Check if task type is valid
            if task_type not in self.task_type_mapping:
                return {
                    'success': False,
                    'error': f'Invalid task type: {task_type}. Supported types: {list(self.task_type_mapping.keys())}',
                    'model_name': model_name,
                    'task_type': task_type,
                    'timestamp': timestamp
                }
            
            # Determine model location
            if model_location:
                # Use provided model_location parameter
                final_model_location = model_location
            else:
                # Try to get from bio_task or search for model file
                try:
                    current_task = get_current_task()
                    final_model_location = current_task.model_local
                    # Check if location is valid and is a file (not a directory)
                    if not final_model_location or not os.path.isfile(final_model_location):
                        # bio_task location invalid or is a directory, search for file
                        final_model_location = self._find_model_file(model_name)
                except:
                    # bio_task not available, search for file
                    final_model_location = self._find_model_file(model_name)
            
            # Verify model file exists
            if not os.path.exists(final_model_location):
                return {
                    'success': False,
                    'error': f"Model file not found at: {final_model_location}. Searched locations: downloads/, BioLLM/downloads/models/",
                    'model_name': model_name,
                    'task_type': task_type,
                    'timestamp': timestamp
                }
            
            print(f"🔍 Executing experiment for task type {task_type}...")
            print(f"📁 Model location: {final_model_location}")
            print(f"✅ Model file exists: {os.path.exists(final_model_location)}")
            
            # Execute experiment based on task_type
            if task_type == 1:
                # FBA (Flux Balance Analysis)
                result = self._execute_fba(model_name, final_model_location)
            elif task_type == 2:
                # Gene Deletion Analysis
                result = self._execute_gene_deletion(model_name, final_model_location)
            elif task_type == 3:
                # Phenotype Prediction
                result = self._execute_phenotype_prediction(model_name, final_model_location)
            elif task_type == 4:
                # Pathway Analysis
                result = self._execute_pathway_analysis(model_name, final_model_location)
            elif task_type == 5:
                # Evolutionary Analysis
                result = self._execute_evolutionary_analysis(model_name, final_model_location)
            elif task_type == 6:
                # Constraint-Based Analysis
                result = self._execute_constraint_based(model_name, final_model_location)
            else:
                # Other task types not currently supported
                result = {
                    'success': False,
                    'error': 'This experiment is not currently supported',
                    'model_name': model_name,
                    'task_type': task_type,
                    'model_location': model_location,
                    'message': f'Task type {task_type} ({self.task_type_mapping[task_type]}) is not currently supported. Supported types: FBA (1), Gene Deletion (2), Phenotype Prediction (3), Pathway Analysis (4), Evolutionary Analysis (5), Constraint-Based (6).',
                    'timestamp': timestamp
                }
            
            # Add completion timestamp
            completion_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            result['completion_timestamp'] = completion_timestamp
            
            print("="*80)
            print(f"🎉 EXPERIMENT CORE EXECUTION COMPLETED")
            print(f"⏰ Completion Time: {completion_timestamp}")
            print(f"✅ Success: {result.get('success', False)}")
            print("="*80)
            
            return result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': f'Experiment core execution failed: {str(e)}',
                'model_name': model_name,
                'task_type': task_type,
                'timestamp': timestamp,
                'completion_timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            print("="*80)
            print(f"❌ EXPERIMENT CORE EXECUTION FAILED")
            print(f"⏰ Error Time: {error_result['completion_timestamp']}")
            print(f"❌ Error: {str(e)}")
            print("="*80)
            
            return error_result
    
    def _execute_fba(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """
        Execute FBA analysis (task type 1) - New Implementation
        
        Args:
            model_name (str): Name of the model to experiment with
            model_location (str): Location of the model file
            
        Returns:
            Dict containing execution status and results
        """
        try:
            # Add timestamp and clear call indication
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            print("\n" + "="*80)
            print(f"🔬 EXECUTE_FBA METHOD CALLED - NEW IMPLEMENTATION")
            print(f"⏰ Timestamp: {timestamp}")
            print(f"🎯 Model: {model_name}")
            print(f"📁 Location: {model_location}")
            print(f"🔄 Status: Starting FBA analysis...")
            print("="*80)
            
            print(f"🚀 Starting FBA analysis for model: {model_name}")
            print(f"📁 Model location: {model_location}")
            
            # Verify model file exists
            if not os.path.exists(model_location):
                return {
                    'success': False,
                    'error': f"Model file not found: {model_location}",
                    'model_name': model_name,
                    'model_location': model_location,
                    'task_type': 1,
                    'task_type_name': 'Flux Balance Analysis (FBA)',
                    'timestamp': timestamp
                }
            
            # Step 1: Generate config code using ChecklistToCode + CoreTable + config_template
            print("🔧 Step 1: Generating FBA config code...")
            config_code_result = self._generate_fba_config_code(model_name, model_location)
            
            if not config_code_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to generate FBA config code: {config_code_result['error']}",
                    'model_name': model_name,
                    'model_location': model_location,
                    'task_type': 1,
                    'task_type_name': 'Flux Balance Analysis (FBA)',
                    'timestamp': timestamp
                }
            
            # Step 2: Configure FBA template with model parameters
            print("⚙️ Step 2: Configuring FBA template with model parameters...")
            template_config_result = self._configure_fba_template(model_name, model_location, config_code_result['config_code'])
            
            if not template_config_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to configure FBA template: {template_config_result['error']}",
                    'model_name': model_name,
                    'model_location': model_location,
                    'task_type': 1,
                    'task_type_name': 'Flux Balance Analysis (FBA)',
                    'timestamp': timestamp
                }
            
            # Step 3: Execute configured FBA template
            print("⚗️ Step 3: Executing configured FBA template...")
            execution_result = self._execute_configured_fba_template(template_config_result['configured_template'])
            
            if not execution_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to execute FBA template: {execution_result['error']}",
                    'model_name': model_name,
                    'model_location': model_location,
                    'task_type': 1,
                    'task_type_name': 'Flux Balance Analysis (FBA)',
                    'timestamp': timestamp
                }
            
            # Step 4: Generate comprehensive analysis report
            print("📊 Step 4: Generating comprehensive analysis report...")
            report_result = self._generate_fba_report(model_name)
            
            if not report_result['success']:
                print(f"⚠️ Warning: Failed to generate report: {report_result['error']}")
                # Continue execution even if report generation fails
                report_content = "Report generation failed, but analysis completed successfully."
            else:
                report_content = report_result['report_content']
                print("✅ Comprehensive analysis report generated successfully")
            
            # Step 5: Enable classify agent
            print("🔄 Step 5: Re-enabling classify agent...")
            self._enable_classify_agent()
            
            # Collect generated files for display
            output_directory = f"results/fba_{model_name.lower()}"
            generated_files = []
            
            # Check for generated files in the output directory
            if os.path.exists(output_directory):
                for file_name in os.listdir(output_directory):
                    file_path = os.path.join(output_directory, file_name)
                    if os.path.isfile(file_path):
                        generated_files.append(file_path)
            
            # Add ExperimentResult.txt if it exists
            experiment_result_path = os.path.join(os.path.dirname(__file__), "BaseText", "ExperimentResult.txt")
            if os.path.exists(experiment_result_path):
                generated_files.append(experiment_result_path)
            
            # Success result
            result = {
                'success': True,
                'message': 'FBA analysis completed successfully',
                'model_name': model_name,
                'model_location': model_location,
                'task_type': 1,
                'task_type_name': 'Flux Balance Analysis (FBA)',
                'timestamp': timestamp,
                'analysis_results': {
                    'config_code_generated': config_code_result['success'],
                    'template_configured': template_config_result['success'],
                    'template_executed': execution_result['success'],
                    'report_generated': report_result['success'],
                    'output_directory': output_directory,
                    'generated_files': generated_files,
                    'comprehensive_report': report_content
                }
            }
            
            # Add completion timestamp
            completion_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            result['completion_timestamp'] = completion_timestamp
            
            print(f"✅ FBA analysis completed for {model_name}")
            print(f"📄 Results: {result['message']}")
            print(f"📁 Output directory: {result['analysis_results']['output_directory']}")
            print(f"⏰ Completion Time: {completion_timestamp}")
            
            return result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': f'FBA analysis failed: {str(e)}',
                'model_name': model_name,
                'model_location': model_location,
                'task_type': 1,
                'task_type_name': 'Flux Balance Analysis (FBA)',
                'timestamp': timestamp,
                'completion_timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            print("="*80)
            print(f"❌ FBA ANALYSIS FAILED")
            print(f"⏰ Error Time: {error_result['completion_timestamp']}")
            print(f"❌ Error: {str(e)}")
            print("="*80)
            
            return error_result
    
    def get_supported_task_types(self) -> Dict[int, str]:
        """
        Get supported task types
        
        Returns:
            Dict mapping task type numbers to descriptions
        """
        return self.task_type_mapping.copy()
    
    def is_task_type_supported(self, task_type: int) -> bool:
        """
        Check if a task type is supported
        
        Args:
            task_type (int): Task type to check
            
        Returns:
            bool: True if supported, False otherwise
        """
        return task_type in self.task_type_mapping
    
    def get_task_type_description(self, task_type: int) -> Optional[str]:
        """
        Get description for a task type
        
        Args:
            task_type (int): Task type number
            
        Returns:
            Optional[str]: Task type description, None if not found
        """
        return self.task_type_mapping.get(task_type)
    
    def _generate_fba_config_code(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """
        Generate FBA config code using LLM for user parameters, system will auto-configure paths
        
        Args:
            model_name (str): Name of the model
            model_location (str): Location of the model file
            
        Returns:
            Dict containing config code generation result
        """
        try:
            # Load ChecklistToCode system prompt (general)
            checklist_prompt_path = os.path.join(
                os.path.dirname(__file__), 
                "Agent Prompts", "System Prompts", "ChecklistToCode.txt"
            )
            
            if not os.path.exists(checklist_prompt_path):
                return {
                    'success': False,
                    'error': f"ChecklistToCode prompt not found at: {checklist_prompt_path}"
                }
            
            with open(checklist_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt_general = f.read().strip()
            
            # Load FBA-specific task instructions
            fba_instructions_path = os.path.join(
                os.path.dirname(__file__),
                "Agent Prompts", "System Prompts", "Task Instructions", "FBA_instructions.txt"
            )
            
            if os.path.exists(fba_instructions_path):
                with open(fba_instructions_path, 'r', encoding='utf-8') as f:
                    fba_instructions = f.read().strip()
                print(f"✅ Loaded FBA-specific instructions from: {fba_instructions_path}")
            else:
                print(f"⚠️  FBA instructions not found, using default instructions")
                fba_instructions = ""
            
            # Combine system prompt with task-specific instructions
            system_prompt = f"{system_prompt_general}\n\n{fba_instructions}"
            
            # Load CoreTable.txt as experiment plan
            core_table_path = os.path.join(
                os.path.dirname(__file__), 
                "BaseText", "CoreTable.txt"
            )
            
            if not os.path.exists(core_table_path):
                return {
                    'success': False,
                    'error': f"CoreTable.txt not found at: {core_table_path}"
                }
            
            with open(core_table_path, 'r', encoding='utf-8') as f:
                experiment_plan = f.read().strip()
            
            # Load config template as code setting file
            config_template_path = os.path.join(
                os.path.dirname(__file__), 
                "CodeTemplate", "FBA", "config_template.py"
            )
            
            if not os.path.exists(config_template_path):
                return {
                    'success': False,
                    'error': f"Config template not found at: {config_template_path}"
                }
            
            with open(config_template_path, 'r', encoding='utf-8') as f:
                code_setting_file = f.read().strip()
            
            # Escape template slots {{PARAM}} to prevent LangChain from trying to format them
            # Replace {{ with {{{{ and }} with }}}} for LangChain string formatting
            escaped_config_template = code_setting_file.replace('{{', '{{{{').replace('}}', '}}}}')
            
            # Create simplified input prompt (detailed instructions are now in system prompt)
            input_prompt = f"""Experimental Plan:
{experiment_plan}

FBA Analysis Code Settings Template:
{escaped_config_template}

Please generate the modified config file following all instructions in the system prompt above. 
Extract all required parameters (especially CARBON_SOURCE_EXCHANGE and OXYGEN_AVAILABILITY) from the experimental plan."""
            
            # Call LLM with RAG
            config_code = self._call_llm_with_rag(system_prompt, input_prompt)
            
            # Validate extracted configuration
            if config_code and config_code != "" and not config_code.startswith("Error"):
                try:
                    from BioLLM.validation.config_validator import get_config_validator
                    
                    # Extract parameters from generated code
                    extracted_params = self._extract_config_parameters(config_code)
                    
                    # Validate against CoreTable
                    validator = get_config_validator()
                    validation_result = validator.validate_fba_config(extracted_params, experiment_plan)
                    
                    # Log validation warnings
                    if not validation_result['success']:
                        print(f"\n⚠️  Configuration validation found errors but proceeding with defaults")
                    
                except Exception as e:
                    print(f"⚠️  Configuration validation skipped: {e}")
            else:
                print(f"\n⚠️  LLM config generation failed, using all default parameters")
            
            # Save config code to file
            config_code_path = os.path.join(
                os.path.dirname(__file__), 
                "CodeTemplate", "FBA", "config_code.py"
            )
            
            with open(config_code_path, 'w', encoding='utf-8') as f:
                f.write(config_code)
            
            print(f"📄 Config code saved to: {config_code_path}")
            
            return {
                'success': True,
                'config_code': config_code,
                'config_code_path': config_code_path,
                'model_name': model_name
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Error generating FBA config code: {str(e)}"
            }
    
    def _generate_fba_config(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """
        Generate FBA configuration using ChecklistToCode system prompt
        
        Args:
            model_name (str): Name of the model
            model_location (str): Location of the model file
            
        Returns:
            Dict containing config generation result
        """
        try:
            # Load ChecklistToCode system prompt
            checklist_prompt_path = os.path.join(
                os.path.dirname(__file__), 
                "Agent Prompts", "System Prompts", "ChecklistToCode.txt"
            )
            
            if not os.path.exists(checklist_prompt_path):
                return {
                    'success': False,
                    'error': f"ChecklistToCode prompt not found at: {checklist_prompt_path}"
                }
            
            with open(checklist_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            # Load CoreTable.txt as experiment plan
            core_table_path = os.path.join(
                os.path.dirname(__file__), 
                "BaseText", "CoreTable.txt"
            )
            
            if not os.path.exists(core_table_path):
                return {
                    'success': False,
                    'error': f"CoreTable.txt not found at: {core_table_path}"
                }
            
            with open(core_table_path, 'r', encoding='utf-8') as f:
                experiment_plan = f.read().strip()
            
            # Load config template as code setting file
            config_template_path = os.path.join(
                os.path.dirname(__file__), 
                "CodeTemplate", "FBA", "config_template.py"
            )
            
            if not os.path.exists(config_template_path):
                return {
                    'success': False,
                    'error': f"Config template not found at: {config_template_path}"
                }
            
            with open(config_template_path, 'r', encoding='utf-8') as f:
                code_setting_file = f.read().strip()
            
            # Create input prompt with specific OUTPUT_DIR instruction
            input_prompt = f"""Experimental Plan:
{experiment_plan}

FBA Analysis Code Settings:
{code_setting_file}

Please generate the modified config file based on the experimental plan.

IMPORTANT: Set OUTPUT_DIR to "results/{{MODEL_NAME.lower()}}" to ensure results are saved in the correct directory."""
            
            # Call LLM with RAG
            config_content = self._call_llm_with_rag(system_prompt, input_prompt)
            
            return {
                'success': True,
                'config_content': config_content,
                'model_name': model_name
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Error generating FBA config: {str(e)}"
            }
    
    def _configure_fba_template(self, model_name: str, model_location: str, config_code: str) -> Dict[str, Any]:
        """
        Configure FBA template with model parameters
        
        Args:
            model_name (str): Name of the model
            model_location (str): Location of the model file
            config_code (str): Generated config code content
            
        Returns:
            Dict containing template configuration result
        """
        try:
            # Load FBA analysis template
            template_path = os.path.join(
                os.path.dirname(__file__), 
                "CodeTemplate", "FBA", "fba_analysis_template.py"
            )
            
            if not os.path.exists(template_path):
                return {
                    'success': False,
                    'error': f"FBA analysis template not found at: {template_path}"
                }
            
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # Extract parameters from config code
            config_params = self._extract_config_parameters(config_code)
            
            # ========== CRITICAL: Remove CLOSE_ALL_EXCHANGES if LLM added it ==========
            # This parameter has been removed from the template as it causes infeasibility
            if 'CLOSE_ALL_EXCHANGES' in config_params:
                print("⚠️  Removing CLOSE_ALL_EXCHANGES parameter (deprecated)")
                print("   Carbon source control uses BLOCK_OTHER_CARBON_SOURCES instead")
                del config_params['CLOSE_ALL_EXCHANGES']
            
            # ========== NEW: Add default values for new parameters ==========
            # Note: String values need quotes, numeric and boolean don't
            new_param_defaults = {
                'CARBON_SOURCE_EXCHANGE': 'EX_glc__D_e',
                'CARBON_UPTAKE_RATE': 10.0,  # Standard default for FBA (matches literature values)
                'CARBON_SOURCE_METABOLITE': 'glucose',
                'BLOCK_OTHER_CARBON_SOURCES': True,
                'OXYGEN_AVAILABILITY': 'aerobic',
                'OXYGEN_UPTAKE_RATE': 18.5,
                'OXYGEN_EXCHANGE_ID': 'EX_o2_e',
                'FORCED_ZERO_FLUX_REACTIONS': [],
                'CUSTOM_REACTION_BOUNDS': {},
                'NGAM_VALUE': None,
                'NGAM_REACTION_ID': 'ATPM',
                'GAM_VALUE': None,
                'MEDIUM_TYPE': 'minimal',
                'ALLOW_INORGANIC_EXCHANGES': True,
                'REQUIRED_SUPPLEMENTS': [],
                'VALIDATE_CARBON_SOURCE': True,
                'VALIDATE_OXYGEN_EXCHANGE': True,
                'REPORT_EXCHANGE_FLUXES': False,
                'DEBUG_MODE': False
            }
            
            # Add defaults for ALL parameters (new and old) if not in config_params
            all_param_defaults = {
                # Old parameters
                'GLUCOSE_UPTAKE_RATES': [5, 10, 15, 20, 25],
                'OXYGEN_AVAILABILITY_RATES': [10, 20, 30, 40, 50],
                'SIGNIFICANT_FLUX_THRESHOLD': 0.001,
                'TEST_GENES': ['b0008', 'b0114', 'b1136', 'b2925', 'b0720'],
                'FIGURE_SIZE': (18, 12),
                'DPI': 300,
                # New parameters
                **new_param_defaults
            }
            
            for param_name, default_value in all_param_defaults.items():
                if param_name not in config_params:
                    config_params[param_name] = default_value
                    print(f"   Using default for {param_name}: {repr(default_value)[:50]}")
            
            # Add model-specific parameters (as Python objects, will be converted in replacement)
            # Use absolute path for BASETEXT_DIR to avoid nested directory issues
            basetext_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'BaseText'))
            config_params.update({
                'MODEL_PATH': model_location,  # Will become string in template
                'MODEL_NAME': model_name,
                'MODEL_ID': model_name.lower(),
                'BIOMASS_REACTION_ID': self._get_biomass_reaction_id(model_name),
                'KEY_REACTIONS': self._get_key_reactions(model_name),  # Already a string representation
                'BASETEXT_DIR': basetext_dir,
                'OUTPUT_DIR': f"results/fba_{model_name.lower()}"
            })
            
            print(f"📊 Total parameters to configure: {len(config_params)}")
            
            # Replace template slots with actual values
            configured_template = template_content
            replacement_count = 0
            
            for param_name, param_value in config_params.items():
                slot_pattern = f"{{{{{param_name}}}}}"
                
                # Check if slot exists in template
                if slot_pattern not in configured_template:
                    continue
                
                # Check if the slot is already within quotes in the template
                # Pattern: = "{{PARAM_NAME}}" or = '{{PARAM_NAME}}'
                slot_in_quotes = (f'"{slot_pattern}"' in configured_template or 
                                 f"'{slot_pattern}'" in configured_template)
                
                # Convert value to proper Python syntax string
                if isinstance(param_value, str):
                    # Check if it's already a Python literal representation
                    if (param_value.startswith('"') or param_value.startswith("'") or 
                        param_value.startswith('[') or param_value.startswith('{')):
                        # Already properly formatted (from KEY_REACTIONS etc)
                        value_str = param_value
                    elif slot_in_quotes:
                        # Slot already has quotes, just insert the raw value
                        value_str = param_value
                    else:
                        # Need to add quotes for string values
                        value_str = f'"{param_value}"'
                elif isinstance(param_value, bool):
                    value_str = str(param_value)  # True or False
                elif isinstance(param_value, (int, float)):
                    value_str = str(param_value)
                elif isinstance(param_value, (list, dict)):
                    value_str = str(param_value)
                elif param_value is None:
                    value_str = 'None'
                else:
                    value_str = str(param_value)
                
                # Perform replacement
                configured_template = configured_template.replace(slot_pattern, value_str)
                replacement_count += 1
            
            print(f"🔧 Replaced {replacement_count} template slots")
            
            print(f"🔧 Configured FBA template with {len(config_params)} parameters")
            
            return {
                'success': True,
                'configured_template': configured_template,
                'config_params': config_params,
                'model_name': model_name
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Error configuring FBA template: {str(e)}"
            }
    
    def _extract_config_parameters(self, config_code: str) -> Dict[str, Any]:
        """
        Extract parameters from config code using AST parsing
        Enhanced to extract all parameters including new ones
        """
        import re
        import ast
        
        params = {}
        
        # Try to parse as Python code and extract assignments
        try:
            tree = ast.parse(config_code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            param_name = target.id
                            # Evaluate the value
                            try:
                                param_value = ast.literal_eval(node.value)
                                params[param_name] = param_value
                            except (ValueError, SyntaxError):
                                # Can't evaluate, keep as string representation
                                param_value_str = ast.get_source_segment(config_code, node.value)
                                if param_value_str:
                                    params[param_name] = param_value_str
        except SyntaxError:
            # Fallback to regex if AST parsing fails
            print("⚠️  AST parsing failed, using regex fallback")
            
            # List of all parameters to extract (including new ones)
            param_names = [
                'GLUCOSE_UPTAKE_RATES',
                'OXYGEN_AVAILABILITY_RATES',
                'SIGNIFICANT_FLUX_THRESHOLD',
                'TEST_GENES',
                'FIGURE_SIZE',
                'DPI',
                'KEY_REACTIONS',
                # New parameters
                'CARBON_SOURCE_EXCHANGE',
                'CARBON_UPTAKE_RATE',
                'CARBON_SOURCE_METABOLITE',
                'BLOCK_OTHER_CARBON_SOURCES',
                'OXYGEN_AVAILABILITY',
                'OXYGEN_UPTAKE_RATE',
                'OXYGEN_EXCHANGE_ID',
                'FORCED_ZERO_FLUX_REACTIONS',
                'CUSTOM_REACTION_BOUNDS',
                'NGAM_VALUE',
                'NGAM_REACTION_ID',
                'GAM_VALUE',
                'MEDIUM_TYPE',
                'ALLOW_INORGANIC_EXCHANGES',
                'REQUIRED_SUPPLEMENTS',
                'CLOSE_ALL_EXCHANGES',
                'VALIDATE_CARBON_SOURCE',
                'VALIDATE_OXYGEN_EXCHANGE',
                'REPORT_EXCHANGE_FLUXES',
                'DEBUG_MODE'
            ]
            
            for param_name in param_names:
                pattern = rf'{param_name}\s*=\s*([^#\n]+)'
                match = re.search(pattern, config_code)
                if match:
                    param_value_str = match.group(1).strip()
                    # Try to evaluate the value
                    try:
                        param_value = ast.literal_eval(param_value_str)
                        params[param_name] = param_value
                    except:
                        params[param_name] = param_value_str
        
        return params
        
        for pattern, name in zip(param_patterns, param_names):
            match = re.search(pattern, config_code)
            if match:
                value = match.group(1).strip()
                # Remove any trailing commas or semicolons
                value = value.rstrip(',;')
                params[name] = value
        
        return params
    
    def _get_biomass_reaction_id(self, model_name: str) -> str:
        """Get biomass reaction ID based on model name"""
        # Default biomass reaction IDs for common models
        biomass_reactions = {
            'e_coli_core': 'BIOMASS_Ec_iML1515_core_75p37M',
            'iML1515': 'BIOMASS_Ec_iML1515_core_75p37M',
            'iJO1366': 'BIOMASS_Ec_iJO1366_core_53p95M',
            'iAF1260': 'BIOMASS_Ec_iAF1260_core_59p81M'
        }
        
        model_key = model_name.lower().replace('_', '_')
        return biomass_reactions.get(model_key, 'BIOMASS_reaction')
    
    def _get_key_reactions(self, model_name: str) -> str:
        """Get key reactions list based on model name"""
        # Default key reactions for E. coli models
        if 'e_coli' in model_name.lower() or 'iML' in model_name:
            return "['BIOMASS_Ec_iML1515_core_75p37M', 'EX_glc__D_e', 'EX_o2_e', 'EX_co2_e', 'EX_h2o_e', 'ATPS4rpp', 'CYTBO3_4pp']"
        else:
            return "['BIOMASS_reaction', 'EX_glc__D_e', 'EX_o2_e', 'EX_co2_e', 'EX_h2o_e']"
    
    def _execute_configured_fba_template(self, configured_template: str) -> Dict[str, Any]:
        """
        Execute the configured FBA template
        
        Args:
            configured_template (str): Configured FBA template content
            
        Returns:
            Dict containing execution result
        """
        try:
            # Import code executor
            from BioLLM.agent.code_executor import CodeExecutor
            
            # Create code executor
            executor = CodeExecutor()
            
            print(f"🔧 Executing configured FBA template...")
            print(f"📝 Template content length: {len(configured_template)} characters")
            
            # Execute the configured template
            execution_result = executor.run(configured_template)
            
            # Check if execution was successful
            if "Code execution failed" in execution_result:
                return {
                    'success': False,
                    'error': f"FBA template execution failed: {execution_result}",
                    'execution_output': execution_result
                }
            else:
                return {
                    'success': True,
                    'execution_output': execution_result,
                    'template_content_length': len(configured_template)
                }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Error executing configured FBA template: {str(e)}"
            }
    
    def _execute_fba_code_template(self, config_content: str) -> Dict[str, Any]:
        """
        Execute FBA code template using code executor
        
        Args:
            config_content (str): Generated config content (Python code)
            
        Returns:
            Dict containing execution result
        """
        try:
            # Import code executor
            from BioLLM.agent.code_executor import CodeExecutor
            
            # Create code executor
            executor = CodeExecutor()
            
            print(f"🔧 Executing FBA code template...")
            print(f"📝 Config content length: {len(config_content)} characters")
            
            # Ensure output directory exists before execution
            # Extract model name from config content if available
            import re
            model_match = re.search(r'MODEL_NAME\s*=\s*["\']([^"\']+)["\']', config_content)
            if model_match:
                extracted_model_name = model_match.group(1)
                output_dir = f"results/{extracted_model_name.lower()}"
            else:
                output_dir = f"results/fba_analysis"
            
            os.makedirs(output_dir, exist_ok=True)
            print(f"📁 Created output directory: {output_dir}")
            
            # Execute the generated config content directly
            execution_result = executor.run(config_content)
            
            # Check if execution was successful
            if "Code execution failed" in execution_result:
                return {
                    'success': False,
                    'error': f"FBA code execution failed: {execution_result}",
                    'execution_output': execution_result
                }
            else:
                return {
                    'success': True,
                    'execution_output': execution_result,
                    'config_content_length': len(config_content)
                }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Error executing FBA code template: {str(e)}"
            }
    
    def _generate_fba_report(self, model_name: str) -> Dict[str, Any]:
        """
        Generate FBA report using ResultToReport system prompt
        
        Args:
            model_name (str): Name of the model
            
        Returns:
            Dict containing report generation result
        """
        try:
            # Load ResultToReport system prompt
            report_prompt_path = os.path.join(
                os.path.dirname(__file__), 
                "Agent Prompts", "System Prompts", "ResultToReport.txt"
            )
            
            if not os.path.exists(report_prompt_path):
                return {
                    'success': False,
                    'error': f"ResultToReport prompt not found at: {report_prompt_path}"
                }
            
            with open(report_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            # Load CoreTable.txt as task list
            core_table_path = os.path.join(
                os.path.dirname(__file__), 
                "BaseText", "CoreTable.txt"
            )
            
            with open(core_table_path, 'r', encoding='utf-8') as f:
                task_list = f.read().strip()
            
            # Load ExperimentResult.txt as result
            experiment_result_path = os.path.join(
                os.path.dirname(__file__), 
                "BaseText", "ExperimentResult.txt"
            )
            
            if not os.path.exists(experiment_result_path):
                return {
                    'success': False,
                    'error': f"ExperimentResult.txt not found at: {experiment_result_path}"
                }
            
            with open(experiment_result_path, 'r', encoding='utf-8') as f:
                result_content = f.read().strip()
            
            # Load FBA example as report example
            fba_example_path = os.path.join(
                os.path.dirname(__file__), 
                "ResultExample", "FBA.txt"
            )
            
            if not os.path.exists(fba_example_path):
                return {
                    'success': False,
                    'error': f"FBA example not found at: {fba_example_path}"
                }
            
            with open(fba_example_path, 'r', encoding='utf-8') as f:
                report_example = f.read().strip()
            
            # Create input prompt
            input_prompt = f"""Task List:
{task_list}

Result:
{result_content}

Report Example:
{report_example}

Please generate a comprehensive FBA analysis report based on the task list and results."""
            
            # Call LLM with RAG
            report_content = self._call_llm_with_rag(system_prompt, input_prompt)
            
            return {
                'success': True,
                'report_content': report_content,
                'model_name': model_name
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Error generating FBA report: {str(e)}"
            }
    
    def _call_llm_with_rag(self, system_prompt: str, input_prompt: str) -> str:
        """
        Call LLM with RAG integration
        
        Args:
            system_prompt (str): System prompt
            input_prompt (str): Input prompt
            
        Returns:
            str: LLM response
        """
        try:
            # Import required modules
            from langchain_openai import ChatOpenAI
            from langchain.prompts import ChatPromptTemplate
            from BioLLM.config import API_KEY, BASE_URL, MODEL_NAME
            from BioLLM.agent.rag_skill import RAGSkill
            
            # Initialize unified LLM client
            from BioLLM.llm_client import get_llm_client
            llm = get_llm_client(
                api_key=API_KEY,
                base_url=BASE_URL,
                model_name=MODEL_NAME,
                force_new=True  # Create separate instance for this call
            )
            
            # Initialize RAG skill with knowledge base
            try:
                from BioLLM.config import RAG_ENABLED
                knowledge_base_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge_base")
                rag_skill = RAGSkill(
                    knowledge_base_path=knowledge_base_path,
                    embedding_model="text-embedding-3-small",
                    api_key=API_KEY,
                    max_results=5,
                    max_per_source=3,
                    enabled=RAG_ENABLED  # Use global RAG enabled setting
                )
            except ImportError:
                # If RAG_ENABLED not in config, default to enabled
                try:
                    knowledge_base_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge_base")
                    rag_skill = RAGSkill(
                        knowledge_base_path=knowledge_base_path,
                        embedding_model="text-embedding-3-small",
                        api_key=API_KEY,
                        max_results=5,
                        max_per_source=3,
                        enabled=True  # Default to enabled if config not available
                    )
                except Exception as e:
                    print(f"⚠️  RAG skill initialization failed: {e}, proceeding without RAG")
                    rag_skill = None
            except Exception as e:
                print(f"⚠️  RAG skill initialization failed: {e}, proceeding without RAG")
                rag_skill = None
            
            # Search knowledge base for relevant information (optional enhancement)
            try:
                if rag_skill and rag_skill.is_available():
                    # Enhanced search query based on input prompt content
                    # Check if input mentions carbon source or negative control
                    search_queries = [
                        f"FBA flux balance analysis metabolic modeling",
                        f"carbon source negative control metabolic modeling"
                    ]
                    if "carbon" in input_prompt.lower() or "negative" in input_prompt.lower():
                        search_queries.insert(0, "carbon source biology negative control E. coli")
                    
                    # Try multiple search queries and combine results
                    all_results = []
                    for query in search_queries[:2]:  # Limit to 2 queries
                        results = rag_skill.search(query, top_k=3)
                        all_results.extend(results)
                    
                    # Remove duplicates based on content
                    seen_content = set()
                    knowledge_results = []
                    for result in all_results:
                        content = result.get('content', '') if isinstance(result, dict) else ''
                        if content and content not in seen_content:
                            seen_content.add(content)
                            knowledge_results.append(result)
                            if len(knowledge_results) >= 5:  # Limit total results
                                break
                else:
                    knowledge_results = []
                
                # Safely enhance prompt with knowledge base content
                if knowledge_results and isinstance(knowledge_results, list):
                    context_parts = []
                    for result in knowledge_results:
                        if isinstance(result, dict):
                            title = result.get('title', 'Unknown')
                            content = result.get('content', '')
                            if content:  # Only add if content exists
                                context_parts.append(f"Source: {title}\n{content}")
                    
                    if context_parts:
                        context = "\n\n".join(context_parts)
                        enhanced_input = f"""Based on the following relevant information from the knowledge base:

{context}

Please provide a response for the following request:

{input_prompt}"""
                    else:
                        # No valid context found
                        enhanced_input = input_prompt
                else:
                    enhanced_input = input_prompt
                    
            except Exception as e:
                print(f"⚠️  RAG search failed: {e}, proceeding without knowledge base enhancement")
                enhanced_input = input_prompt
            
            # Create simple prompt template
            prompt_template = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "{input}")
            ])
            
            # Invoke LLM
            print(f"🤖 Calling LLM (model: {MODEL_NAME})...")
            print(f"   System prompt length: {len(system_prompt)} chars")
            print(f"   Input prompt length: {len(enhanced_input)} chars")
            
            try:
                messages = prompt_template.format_messages(input=enhanced_input)
                print(f"   Formatted {len(messages)} messages")
            except Exception as format_error:
                print(f"❌ Error formatting messages: {format_error}")
                raise
            
            # Call LLM using unified client
            result = llm.invoke(messages)
            response_text = result.content if hasattr(result, 'content') else str(result)
            
            return response_text
            
        except Exception as e:
            print(f"❌ Error calling LLM with RAG: {e}")
            print(f"   Error type: {type(e).__name__}")
            import traceback
            print("\n📋 Full traceback:")
            traceback.print_exc()
            
            # Return empty config code
            # This will trigger fallback to defaults in _configure_fba_template
            return ""
    
    def _enable_classify_agent(self):
        """
        Enable classify agent by setting ENABLE_CLASSIFY_AGENT to True
        """
        try:
            # Get the path to config.py
            current_file_dir = os.path.dirname(os.path.abspath(__file__))
            config_path = os.path.join(current_file_dir, "config.py")
            
            if not os.path.exists(config_path):
                print(f"⚠️ Config file not found at {config_path}")
                return
            
            # Read current config
            with open(config_path, 'r', encoding='utf-8') as f:
                config_content = f.read()
            
            # Replace the ENABLE_CLASSIFY_AGENT value to True
            import re
            pattern = r'ENABLE_CLASSIFY_AGENT\s*=\s*(True|False)'
            replacement = 'ENABLE_CLASSIFY_AGENT = True'
            
            if re.search(pattern, config_content):
                new_config_content = re.sub(pattern, replacement, config_content)
                
                # Write back to file
                with open(config_path, 'w', encoding='utf-8') as f:
                    f.write(new_config_content)
                
                print("✅ Classify agent re-enabled")
                
                # Reload the config module to apply changes
                self._reload_config_module()
                
            else:
                print(f"⚠️ Could not find ENABLE_CLASSIFY_AGENT in config file")
                
        except Exception as e:
            print(f"❌ Error enabling classify agent: {e}")
    
    def _reload_config_module(self):
        """
        Reload the config module to apply changes
        """
        try:
            import importlib
            import BioLLM.config as config
            importlib.reload(config)
            print("✅ Config module reloaded")
        except Exception as e:
            print(f"⚠️ Could not reload config module: {e}")


    def _execute_gene_deletion(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """
        Execute Gene Deletion analysis (task type 2) - Similar to FBA Implementation
        
        Args:
            model_name (str): Name of the model to experiment with
            model_location (str): Location of the model file
            
        Returns:
            Dict containing execution status and results
        """
        try:
            # Add timestamp and clear call indication
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            print("\n" + "="*80)
            print(f"🔬 EXECUTE_GENE_DELETION METHOD CALLED - NEW IMPLEMENTATION")
            print(f"⏰ Timestamp: {timestamp}")
            print(f"🎯 Model: {model_name}")
            print(f"📁 Location: {model_location}")
            print(f"🔄 Status: Starting Gene Deletion analysis...")
            print("="*80)
            
            print(f"🚀 Starting Gene Deletion analysis for model: {model_name}")
            print(f"📁 Model location: {model_location}")
            
            # Verify model file exists
            if not os.path.exists(model_location):
                return {
                    'success': False,
                    'error': f"Model file not found: {model_location}",
                    'model_name': model_name,
                    'model_location': model_location,
                    'task_type': 2,
                    'task_type_name': 'Gene Deletion Analysis',
                    'timestamp': timestamp
                }
            
            # Step 1: Generate config code (similar to FBA)
            print("🔧 Step 1: Generating Gene Deletion config code...")
            config_code_result = self._generate_gene_deletion_config_code(model_name, model_location)
            
            if not config_code_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to generate Gene Deletion config code: {config_code_result['error']}",
                    'model_name': model_name,
                    'model_location': model_location,
                    'task_type': 2,
                    'task_type_name': 'Gene Deletion Analysis',
                    'timestamp': timestamp
                }
            
            # Step 2: Configure template with model parameters
            print("⚙️ Step 2: Configuring Gene Deletion template with model parameters...")
            template_config_result = self._configure_gene_deletion_template(model_name, model_location, config_code_result['config_code'])
            
            if not template_config_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to configure Gene Deletion template: {template_config_result['error']}",
                    'model_name': model_name,
                    'model_location': model_location,
                    'task_type': 2,
                    'task_type_name': 'Gene Deletion Analysis',
                    'timestamp': timestamp
                }
            
            # Step 3: Execute configured template
            print("⚗️ Step 3: Executing configured Gene Deletion template...")
            execution_result = self._execute_configured_gene_deletion_template(template_config_result['configured_template'])
            
            if not execution_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to execute Gene Deletion template: {execution_result['error']}",
                    'model_name': model_name,
                    'model_location': model_location,
                    'task_type': 2,
                    'task_type_name': 'Gene Deletion Analysis',
                    'timestamp': timestamp
                }
            
            # Step 4: Generate comprehensive analysis report
            print("📊 Step 4: Generating comprehensive analysis report...")
            report_result = self._generate_gene_deletion_report(model_name)
            
            if not report_result['success']:
                print(f"⚠️ Warning: Failed to generate report: {report_result['error']}")
                # Continue execution even if report generation fails
                report_content = "Report generation failed, but analysis completed successfully."
            else:
                report_content = report_result['report_content']
                print("✅ Comprehensive analysis report generated successfully")
            
            # Step 5: Enable classify agent
            print("🔄 Step 5: Re-enabling classify agent...")
            self._enable_classify_agent()
            
            # Collect generated files for display
            output_directory = f"results/genedeletion_{model_name.lower()}"
            generated_files = []
            
            # Check for generated files in the output directory
            if os.path.exists(output_directory):
                for file_name in os.listdir(output_directory):
                    file_path = os.path.join(output_directory, file_name)
                    if os.path.isfile(file_path):
                        generated_files.append(file_path)
            
            # Add ExperimentResult.txt if it exists
            experiment_result_path = os.path.join(os.path.dirname(__file__), "BaseText", "ExperimentResult.txt")
            if os.path.exists(experiment_result_path):
                generated_files.append(experiment_result_path)
            
            # Success result
            result = {
                'success': True,
                'message': 'Gene Deletion analysis completed successfully',
                'model_name': model_name,
                'model_location': model_location,
                'task_type': 2,
                'task_type_name': 'Gene Deletion Analysis',
                'timestamp': timestamp,
                'analysis_results': {
                    'config_code_generated': config_code_result['success'],
                    'template_configured': template_config_result['success'],
                    'template_executed': execution_result['success'],
                    'report_generated': report_result['success'],
                    'output_directory': output_directory,
                    'generated_files': generated_files,
                    'comprehensive_report': report_content
                }
            }
            
            # Add completion timestamp
            completion_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            result['completion_timestamp'] = completion_timestamp
            
            print(f"✅ Gene Deletion analysis completed for {model_name}")
            print(f"📄 Results: {result['message']}")
            print(f"📁 Output directory: {result['analysis_results']['output_directory']}")
            print(f"⏰ Completion Time: {completion_timestamp}")
            
            return result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': f'Gene Deletion analysis failed: {str(e)}',
                'model_name': model_name,
                'model_location': model_location,
                'task_type': 2,
                'task_type_name': 'Gene Deletion Analysis',
                'timestamp': timestamp,
                'completion_timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            print("="*80)
            print(f"❌ GENE DELETION ANALYSIS FAILED")
            print(f"⏰ Error Time: {error_result['completion_timestamp']}")
            print(f"❌ Error: {str(e)}")
            print("="*80)
            
            return error_result
    
    def _execute_constraint_based(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """
        Execute Constraint-Based analysis (task type 6) - Detailed Implementation like FBA
        
        Args:
            model_name (str): Name of the model to experiment with
            model_location (str): Location of the model file
            
        Returns:
            Dict containing execution status and results
        """
        try:
            # Add timestamp and clear call indication
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            print("\n" + "="*80)
            print(f"🔬 EXECUTE_CONSTRAINT_BASED METHOD CALLED - NEW IMPLEMENTATION")
            print(f"⏰ Timestamp: {timestamp}")
            print(f"🎯 Model: {model_name}")
            print(f"📁 Location: {model_location}")
            print(f"🔄 Status: Starting Constraint-Based analysis...")
            print("="*80)
            
            print(f"🚀 Starting Constraint-Based analysis for model: {model_name}")
            print(f"📁 Model location: {model_location}")
            
            # Verify model file exists
            if not os.path.exists(model_location):
                return {
                    'success': False,
                    'error': f"Model file not found: {model_location}",
                    'model_name': model_name,
                    'model_location': model_location,
                    'task_type': 6,
                    'task_type_name': 'Constraint-Based Analysis',
                    'timestamp': timestamp
                }
            
            # Step 1: Generate config code using ChecklistToCode + CoreTable + config_template
            print("🔧 Step 1: Generating Constraint-Based config code...")
            config_code_result = self._generate_constraint_based_config_code(model_name, model_location)
            
            if not config_code_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to generate Constraint-Based config code: {config_code_result['error']}",
                    'model_name': model_name,
                    'model_location': model_location,
                    'task_type': 6,
                    'task_type_name': 'Constraint-Based Analysis',
                    'timestamp': timestamp
                }
            
            # Step 2: Configure template with model parameters
            print("⚙️ Step 2: Configuring Constraint-Based template with model parameters...")
            template_config_result = self._configure_constraint_based_template(model_name, model_location, config_code_result['config_code'])
            
            if not template_config_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to configure Constraint-Based template: {template_config_result['error']}",
                    'model_name': model_name,
                    'model_location': model_location,
                    'task_type': 6,
                    'task_type_name': 'Constraint-Based Analysis',
                    'timestamp': timestamp
                }
            
            # Step 3: Execute configured template
            print("⚗️ Step 3: Executing configured Constraint-Based template...")
            execution_result = self._execute_configured_constraint_based_template(template_config_result['configured_template'])
            
            if not execution_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to execute Constraint-Based template: {execution_result['error']}",
                    'model_name': model_name,
                    'model_location': model_location,
                    'task_type': 6,
                    'task_type_name': 'Constraint-Based Analysis',
                    'timestamp': timestamp
                }
            
            # Step 4: Generate comprehensive analysis report
            print("📊 Step 4: Generating comprehensive analysis report...")
            report_result = self._generate_constraint_based_report(model_name)
            
            if not report_result['success']:
                print(f"⚠️ Warning: Failed to generate report: {report_result['error']}")
                # Continue execution even if report generation fails
                report_content = "Report generation failed, but analysis completed successfully."
            else:
                report_content = report_result['report_content']
                print("✅ Comprehensive analysis report generated successfully")
            
            # Step 5: Enable classify agent
            print("🔄 Step 5: Re-enabling classify agent...")
            self._enable_classify_agent()
            
            # Collect generated files for display (use absolute path)
            project_root = os.path.dirname(os.path.dirname(__file__))
            output_directory = os.path.join(project_root, f"results/constraint-based_{model_name.lower()}")
            generated_files = []
            
            # Check for generated files in the output directory
            if os.path.exists(output_directory):
                for file_name in os.listdir(output_directory):
                    file_path = os.path.join(output_directory, file_name)
                    if os.path.isfile(file_path):
                        generated_files.append(file_path)
            
            # Add ExperimentResult.txt if it exists
            experiment_result_path = os.path.join(os.path.dirname(__file__), "BaseText", "ExperimentResult.txt")
            if os.path.exists(experiment_result_path):
                generated_files.append(experiment_result_path)
            
            # Success result
            result = {
                'success': True,
                'message': 'Constraint-Based analysis completed successfully',
                'model_name': model_name,
                'model_location': model_location,
                'task_type': 6,
                'task_type_name': 'Constraint-Based Analysis',
                'timestamp': timestamp,
                'analysis_results': {
                    'config_code_generated': config_code_result['success'],
                    'template_configured': template_config_result['success'],
                    'template_executed': execution_result['success'],
                    'report_generated': report_result['success'],
                    'output_directory': output_directory,
                    'generated_files': generated_files,
                    'comprehensive_report': report_content
                }
            }
            
            # Add completion timestamp
            completion_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            result['completion_timestamp'] = completion_timestamp
            
            print(f"✅ Constraint-Based analysis completed for {model_name}")
            print(f"📄 Results: {result['message']}")
            print(f"📁 Output directory: {result['analysis_results']['output_directory']}")
            print(f"⏰ Completion Time: {completion_timestamp}")
            
            return result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': f'Constraint-Based analysis failed: {str(e)}',
                'model_name': model_name,
                'model_location': model_location,
                'task_type': 6,
                'task_type_name': 'Constraint-Based Analysis',
                'timestamp': timestamp if 'timestamp' in locals() else datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'completion_timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            print("="*80)
            print(f"❌ CONSTRAINT-BASED ANALYSIS FAILED")
            print(f"⏰ Error Time: {error_result['completion_timestamp']}")
            print(f"❌ Error: {str(e)}")
            print("="*80)
            
            return error_result

    def _execute_phenotype_prediction(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """
        Execute Phenotype Prediction analysis (task type 3) - Detailed Implementation like FBA
        
        Args:
            model_name: Name of the model
            model_location: Path to the model file
            
        Returns:
            Dict containing analysis results
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            print("\n" + "="*80)
            print(f"🔬 EXECUTE_PHENOTYPE_PREDICTION METHOD CALLED - NEW IMPLEMENTATION")
            print(f"⏰ Timestamp: {timestamp}")
            print(f"🎯 Model: {model_name}")
            print(f"📁 Location: {model_location}")
            print("="*80)
            
            if not os.path.exists(model_location):
                return {
                    'success': False,
                    'error': f"Model file not found: {model_location}",
                    'model_name': model_name,
                    'task_type': 3,
                    'task_type_name': 'Phenotype Prediction',
                    'timestamp': timestamp
                }
            
            # Step 1: Generate config code
            print("🔧 Step 1: Generating Phenotype Prediction config code...")
            config_code_result = self._generate_phenotype_config_code(model_name, model_location)
            
            if not config_code_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to generate config: {config_code_result['error']}",
                    'model_name': model_name,
                    'task_type': 3,
                    'timestamp': timestamp
                }
            
            # Step 2: Configure template
            print("⚙️ Step 2: Configuring Phenotype Prediction template...")
            template_config_result = self._configure_phenotype_template(model_name, model_location, config_code_result['config_code'])
            
            if not template_config_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to configure template: {template_config_result['error']}",
                    'model_name': model_name,
                    'task_type': 3,
                    'timestamp': timestamp
                }
            
            # Step 3: Execute template
            print("⚗️ Step 3: Executing configured template...")
            execution_result = self._execute_configured_phenotype_template(template_config_result['configured_template'])
            
            if not execution_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to execute template: {execution_result['error']}",
                    'model_name': model_name,
                    'task_type': 3,
                    'timestamp': timestamp
                }
            
            # Step 4: Generate report
            print("📊 Step 4: Generating report...")
            report_result = self._generate_phenotype_report(model_name)
            
            report_content = report_result.get('report_content', "Report generation failed") if report_result['success'] else "Report generation failed"
            
            # Step 5: Re-enable classify agent
            self._enable_classify_agent()
            
            # Collect output files (use absolute path)
            project_root = os.path.dirname(os.path.dirname(__file__))
            output_directory = os.path.join(project_root, f"results/phenotypeprediction_{model_name.lower()}")
            generated_files = []
            if os.path.exists(output_directory):
                generated_files = [os.path.join(output_directory, f) for f in os.listdir(output_directory) if os.path.isfile(os.path.join(output_directory, f))]
            
            exp_result_path = os.path.join(os.path.dirname(__file__), "BaseText", "ExperimentResult.txt")
            if os.path.exists(exp_result_path):
                generated_files.append(exp_result_path)
            
            completion_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            return {
                'success': True,
                'message': 'Phenotype Prediction completed successfully',
                'model_name': model_name,
                'task_type': 3,
                'task_type_name': 'Phenotype Prediction',
                'timestamp': timestamp,
                'completion_timestamp': completion_timestamp,
                'analysis_results': {
                    'config_code_generated': config_code_result['success'],
                    'template_configured': template_config_result['success'],
                    'template_executed': execution_result['success'],
                    'report_generated': report_result['success'],
                    'output_directory': output_directory,  # Now absolute path
                    'generated_files': generated_files,
                    'comprehensive_report': report_content
                }
            }
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': f'Phenotype Prediction failed: {str(e)}',
                'model_name': model_name,
                'task_type': 3,
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
    
    def _generate_phenotype_config_code(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """
        Generate Phenotype Prediction config code using LLM
        Following FBA/Gene Knockout optimization: load task-specific instructions
        """
        try:
            checklist_prompt_path = os.path.join(os.path.dirname(__file__), "Agent Prompts", "System Prompts", "ChecklistToCode.txt")
            with open(checklist_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            # Load task-specific instructions (CRITICAL - following FBA optimization pattern)
            task_instructions_path = os.path.join(os.path.dirname(__file__), "Agent Prompts", "System Prompts", "Task Instructions", "PhenotypePrediction_instructions.txt")
            task_instructions = ""
            if os.path.exists(task_instructions_path):
                with open(task_instructions_path, 'r', encoding='utf-8') as f:
                    task_instructions = f.read().strip()
                print(f"📋 Loaded Phenotype Prediction task instructions: {len(task_instructions)} chars")
            else:
                print(f"⚠️  Task instructions not found at: {task_instructions_path}")
            
            core_table_path = os.path.join(os.path.dirname(__file__), "BaseText", "CoreTable.txt")
            with open(core_table_path, 'r', encoding='utf-8') as f:
                experiment_plan = f.read().strip()
            
            config_template_path = os.path.join(os.path.dirname(__file__), "CodeTemplate", "PhenotypePrediction", "config_template.py")
            with open(config_template_path, 'r', encoding='utf-8') as f:
                code_setting_file = f.read().strip()
            
            # Enhanced prompt with task-specific instructions
            input_prompt = f"""Experimental Plan (CoreTable):
{experiment_plan}

Phenotype Prediction Analysis Code Settings Template:
{code_setting_file}

Task-Specific Parameter Extraction Instructions:
{task_instructions}

CRITICAL REMINDERS:
1. Extract GENE_KNOCKOUT_LIST from Section 3 if gene knockout mentioned
2. Extract NUTRIENT_AVAILABILITY from Section 3 if nutrients blocked (e.g., biotin)
3. Use CARBON_UPTAKE_RATE = 10.0 (NOT 1000.0) even if "unlimited" specified
4. Set ENABLE_EXTENDED_ANALYSIS = False (single-condition prediction)

Please generate the modified config file based on the experimental plan."""
            
            config_code = self._call_llm_with_rag(system_prompt, input_prompt)
            config_code_path = os.path.join(os.path.dirname(__file__), "CodeTemplate", "PhenotypePrediction", "config_code.py")
            
            with open(config_code_path, 'w', encoding='utf-8') as f:
                f.write(config_code)
            
            print(f"📄 Config code saved to: {config_code_path}")
            return {'success': True, 'config_code': config_code, 'config_code_path': config_code_path}
        except Exception as e:
            return {'success': False, 'error': f"Error generating Phenotype config: {str(e)}"}
    
    def _configure_phenotype_template(self, model_name: str, model_location: str, config_code: str) -> Dict[str, Any]:
        """
        Configure Phenotype Prediction template
        Following FBA/Gene Knockout optimization pattern with parameter validation
        """
        try:
            template_path = os.path.join(os.path.dirname(__file__), "CodeTemplate", "PhenotypePrediction", "phenotype_prediction_template.py")
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # CRITICAL FIX 1: Force CARBON_UPTAKE_RATE to 10.0 if set to unrealistic value
            # Following FBA optimization lesson: don't use 1000.0 "unlimited"
            import re
            uptake_rate_match = re.search(r'CARBON_UPTAKE_RATE\s*=\s*([0-9.]+)', config_code)
            if uptake_rate_match:
                current_rate = float(uptake_rate_match.group(1))
                if current_rate > 50.0:  # Unrealistically high
                    print(f"⚠️  Overriding CARBON_UPTAKE_RATE from {current_rate} to 10.0 (biologically realistic)")
                    config_code = re.sub(
                        r'CARBON_UPTAKE_RATE\s*=\s*[0-9.]+',
                        'CARBON_UPTAKE_RATE = 10.0',
                        config_code
                    )
            
            # CRITICAL FIX 2: Force GROWTH_THRESHOLD to 0.01 (standard Biolog threshold)
            # LLM sometimes uses 1e-06 which is too low for phenotype classification
            threshold_match = re.search(r'GROWTH_THRESHOLD\s*=\s*([0-9.e-]+)', config_code)
            if threshold_match:
                current_threshold = float(threshold_match.group(1))
                if current_threshold < 0.001:  # Too low (like 1e-06)
                    print(f"⚠️  Overriding GROWTH_THRESHOLD from {current_threshold} to 0.01 (standard phenotype classification)")
                    config_code = re.sub(
                        r'GROWTH_THRESHOLD\s*=\s*[0-9.e-]+',
                        'GROWTH_THRESHOLD = 0.01',
                        config_code
                    )
            
            config_code = self._update_config_with_model_params(config_code, model_name, model_location, f"results/phenotypeprediction_{model_name.lower()}")
            configured_template = config_code + "\n\n# TEMPLATE CODE\n\n" + template_content
            
            print(f"🔧 Combined Phenotype Prediction config and template")
            return {'success': True, 'configured_template': configured_template, 'config_params': {}}
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': f"Error configuring template: {str(e)}"}
    
    def _execute_configured_phenotype_template(self, configured_template: str) -> Dict[str, Any]:
        """Execute configured Phenotype Prediction template"""
        try:
            from BioLLM.agent.code_executor import CodeExecutor
            executor = CodeExecutor()
            execution_result = executor.run(configured_template)
            
            if "Code execution failed" in execution_result:
                return {'success': False, 'error': "Execution failed", 'execution_output': execution_result}
            return {'success': True, 'execution_output': execution_result}
        except Exception as e:
            return {'success': False, 'error': f"Error executing: {str(e)}"}
    
    def _generate_phenotype_report(self, model_name: str) -> Dict[str, Any]:
        """Generate Phenotype Prediction report"""
        try:
            report_prompt_path = os.path.join(os.path.dirname(__file__), "Agent Prompts", "System Prompts", "ResultToReport.txt")
            with open(report_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            core_table_path = os.path.join(os.path.dirname(__file__), "BaseText", "CoreTable.txt")
            with open(core_table_path, 'r', encoding='utf-8') as f:
                task_list = f.read().strip()
            
            experiment_result_path = os.path.join(os.path.dirname(__file__), "BaseText", "ExperimentResult.txt")
            with open(experiment_result_path, 'r', encoding='utf-8') as f:
                result_content = f.read().strip()
            
            report_example_path = os.path.join(os.path.dirname(__file__), "ResultExample", "PhenotypePrediction.txt")
            with open(report_example_path, 'r', encoding='utf-8') as f:
                report_example = f.read().strip()
            
            input_prompt = f"""Task List:
{task_list}

Result:
{result_content}

Report Example:
{report_example}

Please generate a comprehensive Phenotype Prediction analysis report."""
            
            report_content = self._call_llm_with_rag(system_prompt, input_prompt)
            return {'success': True, 'report_content': report_content}
        except Exception as e:
            return {'success': False, 'error': f"Error generating report: {str(e)}"}

    def _execute_pathway_analysis(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """
        Execute Pathway Analysis (task type 4) - Detailed Implementation like FBA
        
        Args:
            model_name: Name of the model
            model_location: Path to the model file
            
        Returns:
            Dict containing analysis results
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            print("\n" + "="*80)
            print(f"🔬 EXECUTE_PATHWAY_ANALYSIS METHOD CALLED - NEW IMPLEMENTATION")
            print(f"⏰ Timestamp: {timestamp}")
            print(f"🎯 Model: {model_name}")
            print(f"📁 Location: {model_location}")
            print("="*80)
            
            if not os.path.exists(model_location):
                return {
                    'success': False,
                    'error': f"Model file not found: {model_location}",
                    'model_name': model_name,
                    'task_type': 4,
                    'task_type_name': 'Pathway Analysis',
                    'timestamp': timestamp
                }
            
            print("🔧 Step 1: Generating Pathway Analysis config code...")
            config_code_result = self._generate_pathway_config_code(model_name, model_location)
            
            if not config_code_result['success']:
                return {'success': False, 'error': f"Failed to generate config: {config_code_result['error']}", 'model_name': model_name, 'task_type': 4, 'timestamp': timestamp}
            
            print("⚙️ Step 2: Configuring Pathway Analysis template...")
            template_config_result = self._configure_pathway_template(model_name, model_location, config_code_result['config_code'])
            
            if not template_config_result['success']:
                return {'success': False, 'error': f"Failed to configure template: {template_config_result['error']}", 'model_name': model_name, 'task_type': 4, 'timestamp': timestamp}
            
            print("⚗️ Step 3: Executing configured template...")
            execution_result = self._execute_configured_pathway_template(template_config_result['configured_template'])
            
            if not execution_result['success']:
                return {'success': False, 'error': f"Failed to execute template: {execution_result['error']}", 'model_name': model_name, 'task_type': 4, 'timestamp': timestamp}
            
            print("📊 Step 4: Generating report...")
            report_result = self._generate_pathway_report(model_name)
            
            report_content = report_result.get('report_content', "Report generation failed") if report_result['success'] else "Report generation failed"
            
            self._enable_classify_agent()
            
            # Collect output files (use absolute path)
            project_root = os.path.dirname(os.path.dirname(__file__))
            output_directory = os.path.join(project_root, f"results/pathwayanalysis_{model_name.lower()}")
            generated_files = []
            if os.path.exists(output_directory):
                generated_files = [os.path.join(output_directory, f) for f in os.listdir(output_directory) if os.path.isfile(os.path.join(output_directory, f))]
            
            exp_result_path = os.path.join(os.path.dirname(__file__), "BaseText", "ExperimentResult.txt")
            if os.path.exists(exp_result_path):
                generated_files.append(exp_result_path)
            
            completion_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            return {
                'success': True,
                'message': 'Pathway Analysis completed successfully',
                'model_name': model_name,
                'task_type': 4,
                'task_type_name': 'Pathway Analysis',
                'timestamp': timestamp,
                'completion_timestamp': completion_timestamp,
                'analysis_results': {
                    'config_code_generated': config_code_result['success'],
                    'template_configured': template_config_result['success'],
                    'template_executed': execution_result['success'],
                    'report_generated': report_result['success'],
                    'output_directory': output_directory,  # Now absolute path
                    'generated_files': generated_files,
                    'comprehensive_report': report_content
                }
            }
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': f'Pathway Analysis failed: {str(e)}', 'model_name': model_name, 'task_type': 4, 'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    
    def _generate_pathway_config_code(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """Generate Pathway Analysis config code using LLM"""
        try:
            checklist_prompt_path = os.path.join(os.path.dirname(__file__), "Agent Prompts", "System Prompts", "ChecklistToCode.txt")
            with open(checklist_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            core_table_path = os.path.join(os.path.dirname(__file__), "BaseText", "CoreTable.txt")
            with open(core_table_path, 'r', encoding='utf-8') as f:
                experiment_plan = f.read().strip()
            
            config_template_path = os.path.join(os.path.dirname(__file__), "CodeTemplate", "PathwayAnalysis", "config_template.py")
            with open(config_template_path, 'r', encoding='utf-8') as f:
                code_setting_file = f.read().strip()
            
            input_prompt = f"""Experimental Plan:
{experiment_plan}

Pathway Analysis Code Settings Template:
{code_setting_file}

Please generate the modified config file based on the experimental plan."""
            
            config_code = self._call_llm_with_rag(system_prompt, input_prompt)
            config_code_path = os.path.join(os.path.dirname(__file__), "CodeTemplate", "PathwayAnalysis", "config_code.py")
            
            with open(config_code_path, 'w', encoding='utf-8') as f:
                f.write(config_code)
            
            print(f"📄 Config code saved to: {config_code_path}")
            return {'success': True, 'config_code': config_code, 'config_code_path': config_code_path}
        except Exception as e:
            return {'success': False, 'error': f"Error generating Pathway config: {str(e)}"}
    
    def _configure_pathway_template(self, model_name: str, model_location: str, config_code: str) -> Dict[str, Any]:
        """Configure Pathway Analysis template"""
        try:
            template_path = os.path.join(os.path.dirname(__file__), "CodeTemplate", "PathwayAnalysis", "pathway_analysis_template.py")
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            config_code = self._update_config_with_model_params(config_code, model_name, model_location, f"results/pathwayanalysis_{model_name.lower()}")
            configured_template = config_code + "\n\n# TEMPLATE CODE\n\n" + template_content
            
            print(f"🔧 Combined Pathway Analysis config and template")
            return {'success': True, 'configured_template': configured_template, 'config_params': {}}
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': f"Error configuring template: {str(e)}"}
    
    def _execute_configured_pathway_template(self, configured_template: str) -> Dict[str, Any]:
        """Execute configured Pathway Analysis template"""
        try:
            from BioLLM.agent.code_executor import CodeExecutor
            executor = CodeExecutor()
            execution_result = executor.run(configured_template)
            
            if "Code execution failed" in execution_result:
                return {'success': False, 'error': "Execution failed", 'execution_output': execution_result}
            return {'success': True, 'execution_output': execution_result}
        except Exception as e:
            return {'success': False, 'error': f"Error executing: {str(e)}"}
    
    def _generate_pathway_report(self, model_name: str) -> Dict[str, Any]:
        """Generate Pathway Analysis report"""
        try:
            report_prompt_path = os.path.join(os.path.dirname(__file__), "Agent Prompts", "System Prompts", "ResultToReport.txt")
            with open(report_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            core_table_path = os.path.join(os.path.dirname(__file__), "BaseText", "CoreTable.txt")
            with open(core_table_path, 'r', encoding='utf-8') as f:
                task_list = f.read().strip()
            
            experiment_result_path = os.path.join(os.path.dirname(__file__), "BaseText", "ExperimentResult.txt")
            with open(experiment_result_path, 'r', encoding='utf-8') as f:
                result_content = f.read().strip()
            
            report_example_path = os.path.join(os.path.dirname(__file__), "ResultExample", "PathwayAnalysis.txt")
            with open(report_example_path, 'r', encoding='utf-8') as f:
                report_example = f.read().strip()
            
            input_prompt = f"""Task List:
{task_list}

Result:
{result_content}

Report Example:
{report_example}

Please generate a comprehensive Pathway Analysis report."""
            
            report_content = self._call_llm_with_rag(system_prompt, input_prompt)
            return {'success': True, 'report_content': report_content}
        except Exception as e:
            return {'success': False, 'error': f"Error generating report: {str(e)}"}

    def _execute_evolutionary_analysis(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """
        Execute Evolutionary Analysis (task type 5) - Detailed Implementation like FBA
        
        Args:
            model_name: Name of the model
            model_location: Path to the model file
            
        Returns:
            Dict containing analysis results
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            print("\n" + "="*80)
            print(f"🔬 EXECUTE_EVOLUTIONARY_ANALYSIS METHOD CALLED - NEW IMPLEMENTATION")
            print(f"⏰ Timestamp: {timestamp}")
            print(f"🎯 Model: {model_name}")
            print(f"📁 Location: {model_location}")
            print("="*80)
            
            if not os.path.exists(model_location):
                return {
                    'success': False,
                    'error': f"Model file not found: {model_location}",
                    'model_name': model_name,
                    'task_type': 5,
                    'task_type_name': 'Evolutionary Analysis',
                    'timestamp': timestamp
                }
            
            print("🔧 Step 1: Generating Evolutionary Analysis config code...")
            config_code_result = self._generate_evolutionary_config_code(model_name, model_location)
            
            if not config_code_result['success']:
                return {'success': False, 'error': f"Failed to generate config: {config_code_result['error']}", 'model_name': model_name, 'task_type': 5, 'timestamp': timestamp}
            
            print("⚙️ Step 2: Configuring Evolutionary Analysis template...")
            template_config_result = self._configure_evolutionary_template(model_name, model_location, config_code_result['config_code'])
            
            if not template_config_result['success']:
                return {'success': False, 'error': f"Failed to configure template: {template_config_result['error']}", 'model_name': model_name, 'task_type': 5, 'timestamp': timestamp}
            
            print("⚗️ Step 3: Executing configured template...")
            execution_result = self._execute_configured_evolutionary_template(template_config_result['configured_template'])
            
            if not execution_result['success']:
                return {'success': False, 'error': f"Failed to execute template: {execution_result['error']}", 'model_name': model_name, 'task_type': 5, 'timestamp': timestamp}
            
            print("📊 Step 4: Generating report...")
            report_result = self._generate_evolutionary_report(model_name)
            
            report_content = report_result.get('report_content', "Report generation failed") if report_result['success'] else "Report generation failed"
            
            self._enable_classify_agent()
            
            # Collect output files (use absolute path)
            project_root = os.path.dirname(os.path.dirname(__file__))
            output_directory = os.path.join(project_root, f"results/evolutionaryanalysis_{model_name.lower()}")
            generated_files = []
            if os.path.exists(output_directory):
                generated_files = [os.path.join(output_directory, f) for f in os.listdir(output_directory) if os.path.isfile(os.path.join(output_directory, f))]
            
            exp_result_path = os.path.join(os.path.dirname(__file__), "BaseText", "ExperimentResult.txt")
            if os.path.exists(exp_result_path):
                generated_files.append(exp_result_path)
            
            completion_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            return {
                'success': True,
                'message': 'Evolutionary Analysis completed successfully',
                'model_name': model_name,
                'task_type': 5,
                'task_type_name': 'Evolutionary Analysis',
                'timestamp': timestamp,
                'completion_timestamp': completion_timestamp,
                'analysis_results': {
                    'config_code_generated': config_code_result['success'],
                    'template_configured': template_config_result['success'],
                    'template_executed': execution_result['success'],
                    'report_generated': report_result['success'],
                    'output_directory': output_directory,  # Now absolute path
                    'generated_files': generated_files,
                    'comprehensive_report': report_content
                }
            }
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': f'Evolutionary Analysis failed: {str(e)}', 'model_name': model_name, 'task_type': 5, 'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    
    def _generate_evolutionary_config_code(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """Generate Evolutionary Analysis config code using LLM"""
        try:
            checklist_prompt_path = os.path.join(os.path.dirname(__file__), "Agent Prompts", "System Prompts", "ChecklistToCode.txt")
            with open(checklist_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            core_table_path = os.path.join(os.path.dirname(__file__), "BaseText", "CoreTable.txt")
            with open(core_table_path, 'r', encoding='utf-8') as f:
                experiment_plan = f.read().strip()
            
            config_template_path = os.path.join(os.path.dirname(__file__), "CodeTemplate", "EvolutionaryAnalysis", "config_template.py")
            with open(config_template_path, 'r', encoding='utf-8') as f:
                code_setting_file = f.read().strip()
            
            input_prompt = f"""Experimental Plan:
{experiment_plan}

Evolutionary Analysis Code Settings Template:
{code_setting_file}

Please generate the modified config file based on the experimental plan."""
            
            config_code = self._call_llm_with_rag(system_prompt, input_prompt)
            config_code_path = os.path.join(os.path.dirname(__file__), "CodeTemplate", "EvolutionaryAnalysis", "config_code.py")
            
            with open(config_code_path, 'w', encoding='utf-8') as f:
                f.write(config_code)
            
            print(f"📄 Config code saved to: {config_code_path}")
            return {'success': True, 'config_code': config_code, 'config_code_path': config_code_path}
        except Exception as e:
            return {'success': False, 'error': f"Error generating Evolutionary config: {str(e)}"}
    
    def _configure_evolutionary_template(self, model_name: str, model_location: str, config_code: str) -> Dict[str, Any]:
        """Configure Evolutionary Analysis template"""
        try:
            template_path = os.path.join(os.path.dirname(__file__), "CodeTemplate", "EvolutionaryAnalysis", "evolutionary_analysis_template.py")
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            config_code = self._update_config_with_model_params(config_code, model_name, model_location, f"results/evolutionaryanalysis_{model_name.lower()}")
            configured_template = config_code + "\n\n# TEMPLATE CODE\n\n" + template_content
            
            print(f"🔧 Combined Evolutionary Analysis config and template")
            return {'success': True, 'configured_template': configured_template, 'config_params': {}}
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': f"Error configuring template: {str(e)}"}
    
    def _execute_configured_evolutionary_template(self, configured_template: str) -> Dict[str, Any]:
        """Execute configured Evolutionary Analysis template"""
        try:
            from BioLLM.agent.code_executor import CodeExecutor
            executor = CodeExecutor()
            execution_result = executor.run(configured_template)
            
            if "Code execution failed" in execution_result:
                return {'success': False, 'error': "Execution failed", 'execution_output': execution_result}
            return {'success': True, 'execution_output': execution_result}
        except Exception as e:
            return {'success': False, 'error': f"Error executing: {str(e)}"}
    
    def _generate_evolutionary_report(self, model_name: str) -> Dict[str, Any]:
        """Generate Evolutionary Analysis report"""
        try:
            report_prompt_path = os.path.join(os.path.dirname(__file__), "Agent Prompts", "System Prompts", "ResultToReport.txt")
            with open(report_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            core_table_path = os.path.join(os.path.dirname(__file__), "BaseText", "CoreTable.txt")
            with open(core_table_path, 'r', encoding='utf-8') as f:
                task_list = f.read().strip()
            
            experiment_result_path = os.path.join(os.path.dirname(__file__), "BaseText", "ExperimentResult.txt")
            with open(experiment_result_path, 'r', encoding='utf-8') as f:
                result_content = f.read().strip()
            
            report_example_path = os.path.join(os.path.dirname(__file__), "ResultExample", "EvolutionaryAnalysis.txt")
            with open(report_example_path, 'r', encoding='utf-8') as f:
                report_example = f.read().strip()
            
            input_prompt = f"""Task List:
{task_list}

Result:
{result_content}

Report Example:
{report_example}

Please generate a comprehensive Evolutionary Analysis report."""
            
            report_content = self._call_llm_with_rag(system_prompt, input_prompt)
            return {'success': True, 'report_content': report_content}
        except Exception as e:
            return {'success': False, 'error': f"Error generating report: {str(e)}"}

    
    def _generate_gene_deletion_config_code(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """
        Generate Gene Deletion config code using LLM (similar to FBA)
        
        Args:
            model_name (str): Name of the model
            model_location (str): Location of the model file
            
        Returns:
            Dict containing config code generation result
        """
        try:
            # Load ChecklistToCode system prompt
            checklist_prompt_path = os.path.join(
                os.path.dirname(__file__), 
                "Agent Prompts", "System Prompts", "ChecklistToCode.txt"
            )
            
            if not os.path.exists(checklist_prompt_path):
                return {
                    'success': False,
                    'error': f"ChecklistToCode prompt not found at: {checklist_prompt_path}"
                }
            
            with open(checklist_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            # Load CoreTable.txt as experiment plan
            core_table_path = os.path.join(
                os.path.dirname(__file__), 
                "BaseText", "CoreTable.txt"
            )
            
            if not os.path.exists(core_table_path):
                return {
                    'success': False,
                    'error': f"CoreTable.txt not found at: {core_table_path}"
                }
            
            with open(core_table_path, 'r', encoding='utf-8') as f:
                experiment_plan = f.read().strip()
            
            # Load config template
            config_template_path = os.path.join(
                os.path.dirname(__file__), 
                "CodeTemplate", "GeneDeletion", "config_template.py"
            )
            
            if not os.path.exists(config_template_path):
                return {
                    'success': False,
                    'error': f"Config template not found at: {config_template_path}"
                }
            
            with open(config_template_path, 'r', encoding='utf-8') as f:
                code_setting_file = f.read().strip()
            
            # Create input prompt
            input_prompt = f"""Experimental Plan:
{experiment_plan}

Gene Deletion Analysis Code Settings Template:
{code_setting_file}

Please generate the modified config file based on the experimental plan.

IMPORTANT INSTRUCTIONS:
1. Configure user parameters like MAX_GENES_TO_ANALYZE, TEST_GENES, LETHAL_THRESHOLD, etc. based on the experimental plan
2. DO NOT modify system parameters like MODEL_PATH, OUTPUT_DIR, BASETEXT_DIR - these will be automatically configured
3. Generate a complete Python configuration file with all user parameters filled in appropriately"""
            
            # Call LLM with RAG
            config_code = self._call_llm_with_rag(system_prompt, input_prompt)
            
            # Save config code to file
            config_code_path = os.path.join(
                os.path.dirname(__file__), 
                "CodeTemplate", "GeneDeletion", "config_code.py"
            )
            
            with open(config_code_path, 'w', encoding='utf-8') as f:
                f.write(config_code)
            
            print(f"📄 Config code saved to: {config_code_path}")
            
            return {
                'success': True,
                'config_code': config_code,
                'config_code_path': config_code_path,
                'model_name': model_name
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Error generating Gene Deletion config code: {str(e)}"
            }
    
    def _configure_gene_deletion_template(self, model_name: str, model_location: str, config_code: str) -> Dict[str, Any]:
        """
        Configure Gene Deletion template with model parameters (similar to FBA)
        
        Args:
            model_name (str): Name of the model
            model_location (str): Location of the model file
            config_code (str): Generated config code content
            
        Returns:
            Dict containing template configuration result
        """
        try:
            import re
            
            # Load Gene Deletion analysis template
            template_path = os.path.join(
                os.path.dirname(__file__), 
                "CodeTemplate", "GeneDeletion", "gene_deletion_analysis_template.py"
            )
            
            if not os.path.exists(template_path):
                return {
                    'success': False,
                    'error': f"Gene Deletion analysis template not found at: {template_path}"
                }
            
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # Extract parameters from config code
            config_params = self._extract_gene_deletion_config_parameters(config_code)
            
            # Define default values for any missing parameters
            default_values = {
                'GENE_KNOCKOUT_LIST': '[]',  # CRITICAL: Primary parameter - empty list uses gene selection
                'TARGET_GENE_ID': '""',  # FALLBACK: Used if GENE_KNOCKOUT_LIST is empty
                'CARBON_SOURCE_EXCHANGE': '"EX_glc__D_e"',
                'CARBON_UPTAKE_RATE': '10.0',
                'OXYGEN_AVAILABILITY': '"aerobic"',
                'OXYGEN_UPTAKE_RATE': '20.0',
                'MEDIUM_TYPE': '"minimal"',
                'INORGANIC_EXCHANGES': '["EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e", "EX_co2_e", "EX_h_e"]',
                'BLOCK_ALTERNATIVE_CARBON_SOURCES': 'True',
                'MAX_GENES_TO_ANALYZE': '1000',
                'GENE_SELECTION_STRATEGY': '"all_genes"',
                'FOCUS_PATHWAYS': "['glycolysis', 'tca_cycle', 'fermentation', 'amino_acid_metabolism']",
                'EXCLUDE_ESSENTIAL_GENES': 'False',
                'MIN_GROWTH_RATE_THRESHOLD': '0.01',
                'ESSENTIALITY_THRESHOLD': '0.01',
                'CALCULATE_WILDTYPE_BASELINE': 'True',
                'LETHAL_THRESHOLD': '0.01',
                'SEVERE_EFFECT_THRESHOLD': '0.1',
                'MODERATE_EFFECT_THRESHOLD': '0.8',
                'MILD_EFFECT_THRESHOLD': '0.95',
                'TARGET_PRODUCTS': "{'EX_succ_e': {'name': 'Succinate', 'priority': 1, 'target_improvement': 10.0}, 'EX_lac__L_e': {'name': 'L-Lactate', 'priority': 2, 'target_improvement': 15.0}, 'EX_ac_e': {'name': 'Acetate', 'priority': 3, 'target_improvement': 20.0}}",
                'KEY_REACTIONS': "['BIOMASS_Ec_iML1515_core_75p37M', 'EX_glc__D_e', 'EX_o2_e', 'EX_co2_e']",
                'PATHWAY_KEYWORDS': "['pgi', 'pfk', 'fba', 'tpi', 'cs', 'acont', 'icd']",
                'OPTIMIZATION_CONSTRAINTS': "{'min_biomass_rate': 0.01, 'glucose_uptake_rate': 10.0, 'oxygen_uptake_rate': 20.0}",
                'COLOR_SCHEME': "{'growth_curve': 'navy', 'knockout_effects': 'steelblue', 'product_bars': 'lightgreen'}",
                'PLOT_LABELS': "{'main_title': 'Gene Deletion Analysis Results', 'knockout_effects': 'Gene Knockout Effect Distribution'}",
                'REQUIRED_REACTIONS': "['EX_glc__D_e', 'EX_o2_e']",
                'BASELINE_GROWTH_RATE': '0.87',
                'CONTINUE_ON_MISSING_REACTIONS': 'True',
                'SHOW_MISSING_REACTION_WARNINGS': 'True',
                'MAX_TOP_KNOCKOUTS': '10',
                'MAX_PRODUCT_CANDIDATES': '100',
                'SAVE_INTERMEDIATE_RESULTS': 'True',
                'FIGURE_SIZE': '(16, 12)',
                'DPI': '300'
            }
            
            # Ensure all parameters have values (use defaults if not extracted)
            for param_name, default_value in default_values.items():
                if param_name not in config_params:
                    config_params[param_name] = default_value
                    print(f"⚠️ Using default value for {param_name}")
            
            # Add model-specific parameters (without quotes - template already has them or will add)
            # Use absolute path for BASETEXT_DIR to avoid nested directory issues
            basetext_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'BaseText'))
            print(f"📁 Configured BASETEXT_DIR: {basetext_dir}")
            config_params.update({
                'MODEL_PATH': model_location,
                'MODEL_NAME': model_name,
                'MODEL_ID': model_name.lower(),
                'BIOMASS_REACTION_ID': self._get_biomass_reaction_id(model_name),
                'BASETEXT_DIR': basetext_dir,
                'OUTPUT_DIR': f"results/genedeletion_{model_name.lower()}"
            })
            print(f"📁 BASETEXT_DIR in config_params: {config_params.get('BASETEXT_DIR')}")
            
            # Replace template slots with actual values
            configured_template = template_content
            for param_name, param_value in config_params.items():
                slot_pattern = f"{{{{{param_name}}}}}"
                value_str = str(param_value)
                
                # Special handling for path parameters - keep absolute paths intact
                is_path_param = param_name in ['MODEL_PATH', 'BASETEXT_DIR', 'OUTPUT_DIR']
                
                # Handle quoted string parameters - check if template expects quotes
                # If template has "{{PARAM}}" pattern, the parameter value should not include quotes
                template_pattern_with_quotes = f'"{{{{{param_name}}}}}"'
                if template_pattern_with_quotes in template_content:
                    # Template has quotes around placeholder
                    if is_path_param:
                        # For paths, keep the full absolute path (don't strip)
                        value_str = str(param_value)
                    else:
                        # For non-path strings, remove quotes from value
                        value_str = value_str.strip('"').strip("'")
                
                configured_template = configured_template.replace(slot_pattern, value_str)
            
            # Verify BASETEXT_DIR replacement
            if 'BASETEXT_DIR' in config_params:
                # Extract the line with SLOT_BASETEXT_DIR assignment from configured template
                for line in configured_template.split('\n')[:50]:
                    if 'SLOT_BASETEXT_DIR' in line and '=' in line:
                        print(f"🔍 Replaced line: {line.strip()}")
                        break
            
            # Verify no unreplaced slots remain
            remaining_slots = len(re.findall(r'\{\{[A-Z_]+\}\}', configured_template))
            if remaining_slots > 0:
                print(f"⚠️ Warning: {remaining_slots} unreplaced slots found in configured template")
                # Find and log which slots are unreplaced
                unreplaced = re.findall(r'\{\{([A-Z_]+)\}\}', configured_template)
                print(f"⚠️ Unreplaced slots: {set(unreplaced)}")
                # This should cause an error
                return {
                    'success': False,
                    'error': f"Template configuration incomplete: {remaining_slots} unreplaced slots: {set(unreplaced)}"
                }
            
            print(f"🔧 Configured Gene Deletion template with {len(config_params)} parameters")
            print(f"✅ All template slots successfully replaced")
            
            return {
                'success': True,
                'configured_template': configured_template,
                'config_params': config_params,
                'model_name': model_name
            }
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': f"Error configuring Gene Deletion template: {str(e)}"
            }
    
    def _extract_gene_deletion_config_parameters(self, config_code: str) -> Dict[str, str]:
        """Extract parameters from Gene Deletion config code"""
        import re
        
        params = {}
        
        # List of all parameters to extract
        param_names = [
            'GENE_KNOCKOUT_LIST',  # CRITICAL: PRIMARY parameter for gene knockout
            'CARBON_SOURCE_EXCHANGE',  # Medium configuration
            'CARBON_UPTAKE_RATE',
            'OXYGEN_AVAILABILITY',
            'OXYGEN_UPTAKE_RATE',
            'MEDIUM_TYPE',
            'INORGANIC_EXCHANGES',
            'BLOCK_ALTERNATIVE_CARBON_SOURCES',
            'MAX_GENES_TO_ANALYZE',
            'GENE_SELECTION_STRATEGY',
            'FOCUS_PATHWAYS',
            'EXCLUDE_ESSENTIAL_GENES',
            'MIN_GROWTH_RATE_THRESHOLD',
            'ESSENTIALITY_THRESHOLD',
            'CALCULATE_WILDTYPE_BASELINE',
            'LETHAL_THRESHOLD',
            'SEVERE_EFFECT_THRESHOLD',
            'MODERATE_EFFECT_THRESHOLD',
            'MILD_EFFECT_THRESHOLD',
            'TARGET_PRODUCTS',
            'KEY_REACTIONS',
            'PATHWAY_KEYWORDS',
            'OPTIMIZATION_CONSTRAINTS',
            'COLOR_SCHEME',
            'PLOT_LABELS',
            'REQUIRED_REACTIONS',
            'BASELINE_GROWTH_RATE',
            'CONTINUE_ON_MISSING_REACTIONS',
            'SHOW_MISSING_REACTION_WARNINGS',
            'MAX_TOP_KNOCKOUTS',
            'MAX_PRODUCT_CANDIDATES',
            'SAVE_INTERMEDIATE_RESULTS',
            'FIGURE_SIZE',
            'DPI'
        ]
        
        for param_name in param_names:
            # For complex parameters (dicts, lists), need to handle multi-line with balanced braces
            if param_name in ['TARGET_PRODUCTS', 'OPTIMIZATION_CONSTRAINTS', 'COLOR_SCHEME', 'PLOT_LABELS']:
                # Match dict that may span multiple lines - use more comprehensive pattern
                pattern = param_name + r'\s*=\s*(\{.*?\n\})'
                match = re.search(pattern, config_code, re.MULTILINE | re.DOTALL)
                if not match:
                    # Try simpler pattern
                    pattern = param_name + r'\s*=\s*(\{[^}]+\})'
                    match = re.search(pattern, config_code, re.MULTILINE | re.DOTALL)
                if match:
                    value = match.group(1).strip()
                    params[param_name] = value
            elif param_name in ['GENE_KNOCKOUT_LIST', 'FOCUS_PATHWAYS', 'KEY_REACTIONS', 'PATHWAY_KEYWORDS', 'REQUIRED_REACTIONS', 'INORGANIC_EXCHANGES']:
                # Match list that may span multiple lines
                pattern = param_name + r'\s*=\s*(\[.*?\])'
                match = re.search(pattern, config_code, re.MULTILINE | re.DOTALL)
                if match:
                    value = match.group(1).strip()
                    params[param_name] = value
                    # Log extraction of GENE_KNOCKOUT_LIST specifically
                    if param_name == 'GENE_KNOCKOUT_LIST':
                        print(f"✅ Extracted GENE_KNOCKOUT_LIST: {value}")
            else:
                # Simple parameter (single line)
                pattern = param_name + r'\s*=\s*([^#\n]+)'
                match = re.search(pattern, config_code)
                if match:
                    value = match.group(1).strip().rstrip(',;')
                    params[param_name] = value
        
        # Log extracted parameters for debugging
        print(f"📋 Extracted {len(params)} parameters from config code")
        
        return params
    
    def _execute_configured_gene_deletion_template(self, configured_template: str) -> Dict[str, Any]:
        """
        Execute the configured Gene Deletion template (similar to FBA)
        
        Args:
            configured_template (str): Configured Gene Deletion template content
            
        Returns:
            Dict containing execution result
        """
        try:
            # Import code executor
            from BioLLM.agent.code_executor import CodeExecutor
            
            # Create code executor
            executor = CodeExecutor()
            
            print(f"🔧 Executing configured Gene Deletion template...")
            print(f"📝 Template content length: {len(configured_template)} characters")
            
            # Execute the configured template
            execution_result = executor.run(configured_template)
            
            # Check if execution was successful
            if "Code execution failed" in execution_result:
                return {
                    'success': False,
                    'error': f"Gene Deletion template execution failed: {execution_result}",
                    'execution_output': execution_result
                }
            else:
                return {
                    'success': True,
                    'execution_output': execution_result,
                    'template_content_length': len(configured_template)
                }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Error executing configured Gene Deletion template: {str(e)}"
            }
    
    def _generate_gene_deletion_report(self, model_name: str) -> Dict[str, Any]:
        """
        Generate Gene Deletion report using ResultToReport system prompt (similar to FBA)
        
        Args:
            model_name (str): Name of the model
            
        Returns:
            Dict containing report generation result
        """
        try:
            # Load ResultToReport system prompt
            report_prompt_path = os.path.join(
                os.path.dirname(__file__), 
                "Agent Prompts", "System Prompts", "ResultToReport.txt"
            )
            
            if not os.path.exists(report_prompt_path):
                return {
                    'success': False,
                    'error': f"ResultToReport prompt not found at: {report_prompt_path}"
                }
            
            with open(report_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            # Load CoreTable.txt as task list
            core_table_path = os.path.join(
                os.path.dirname(__file__), 
                "BaseText", "CoreTable.txt"
            )
            
            with open(core_table_path, 'r', encoding='utf-8') as f:
                task_list = f.read().strip()
            
            # Load ExperimentResult.txt as result
            experiment_result_path = os.path.join(
                os.path.dirname(__file__), 
                "BaseText", "ExperimentResult.txt"
            )
            
            if not os.path.exists(experiment_result_path):
                return {
                    'success': False,
                    'error': f"ExperimentResult.txt not found at: {experiment_result_path}"
                }
            
            with open(experiment_result_path, 'r', encoding='utf-8') as f:
                result_content = f.read().strip()
            
            # Load GeneDeletion example as report example
            gene_deletion_example_path = os.path.join(
                os.path.dirname(__file__), 
                "ResultExample", "GeneDeletion.txt"
            )
            
            if not os.path.exists(gene_deletion_example_path):
                return {
                    'success': False,
                    'error': f"GeneDeletion example not found at: {gene_deletion_example_path}"
                }
            
            with open(gene_deletion_example_path, 'r', encoding='utf-8') as f:
                report_example = f.read().strip()
            
            # Create input prompt
            input_prompt = f"""Task List:
{task_list}

Result:
{result_content}

Report Example:
{report_example}

Please generate a comprehensive Gene Deletion analysis report based on the task list and results."""
            
            # Call LLM with RAG
            report_content = self._call_llm_with_rag(system_prompt, input_prompt)
            
            return {
                'success': True,
                'report_content': report_content,
                'model_name': model_name
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Error generating Gene Deletion report: {str(e)}"
            }
    
    def _generate_constraint_based_config_code(self, model_name: str, model_location: str) -> Dict[str, Any]:
        """
        Generate Constraint-Based config code using LLM (similar to FBA/Gene Deletion)
        
        Args:
            model_name (str): Name of the model
            model_location (str): Location of the model file
            
        Returns:
            Dict containing config code generation result
        """
        try:
            # Load ChecklistToCode system prompt
            checklist_prompt_path = os.path.join(
                os.path.dirname(__file__), 
                "Agent Prompts", "System Prompts", "ChecklistToCode.txt"
            )
            
            if not os.path.exists(checklist_prompt_path):
                return {
                    'success': False,
                    'error': f"ChecklistToCode prompt not found at: {checklist_prompt_path}"
                }
            
            with open(checklist_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            # Load CoreTable.txt as experiment plan
            core_table_path = os.path.join(
                os.path.dirname(__file__), 
                "BaseText", "CoreTable.txt"
            )
            
            if not os.path.exists(core_table_path):
                return {
                    'success': False,
                    'error': f"CoreTable.txt not found at: {core_table_path}"
                }
            
            with open(core_table_path, 'r', encoding='utf-8') as f:
                experiment_plan = f.read().strip()
            
            # Load config template
            config_template_path = os.path.join(
                os.path.dirname(__file__), 
                "CodeTemplate", "Constraint-Based Analysis", "config_template.py"
            )
            
            if not os.path.exists(config_template_path):
                return {
                    'success': False,
                    'error': f"Config template not found at: {config_template_path}"
                }
            
            with open(config_template_path, 'r', encoding='utf-8') as f:
                code_setting_file = f.read().strip()
            
            # Create input prompt
            input_prompt = f"""Experimental Plan:
{experiment_plan}

Constraint-Based Analysis Code Settings Template:
{code_setting_file}

Please generate the modified config file based on the experimental plan.

IMPORTANT INSTRUCTIONS:
1. Configure user parameters based on the experimental plan
2. DO NOT modify system parameters like MODEL_PATH, OUTPUT_DIR, BASETEXT_DIR - these will be automatically configured
3. Generate a complete Python configuration file with all user parameters filled in appropriately"""
            
            # Call LLM with RAG
            config_code = self._call_llm_with_rag(system_prompt, input_prompt)
            
            # Save config code to file
            config_code_path = os.path.join(
                os.path.dirname(__file__), 
                "CodeTemplate", "Constraint-Based Analysis", "config_code.py"
            )
            
            with open(config_code_path, 'w', encoding='utf-8') as f:
                f.write(config_code)
            
            print(f"📄 Config code saved to: {config_code_path}")
            
            return {
                'success': True,
                'config_code': config_code,
                'config_code_path': config_code_path,
                'model_name': model_name
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Error generating Constraint-Based config code: {str(e)}"
            }
    
    def _configure_constraint_based_template(self, model_name: str, model_location: str, config_code: str) -> Dict[str, Any]:
        """
        Configure Constraint-Based template with model parameters
        Note: Constraint-Based uses different pattern - imports config instead of slots
        
        Args:
            model_name (str): Name of the model
            model_location (str): Location of the model file
            config_code (str): Generated config code content
            
        Returns:
            Dict containing template configuration result
        """
        try:
            import re
            
            # Load Constraint-Based analysis template
            template_path = os.path.join(
                os.path.dirname(__file__), 
                "CodeTemplate", "Constraint-Based Analysis", "constraint_based_analysis_template.py"
            )
            
            if not os.path.exists(template_path):
                return {
                    'success': False,
                    'error': f"Constraint-Based analysis template not found at: {template_path}"
                }
            
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # Constraint-Based template uses direct imports, not placeholders
            # We need to combine config + template directly
            # But first update config with model-specific parameters
            
            # Update config code with runtime parameters
            config_code = self._update_config_with_model_params(
                config_code,
                model_name,
                model_location,
                f"results/constraint-based_{model_name.lower()}"
            )
            
            # Combine config and template
            configured_template = config_code + "\n\n# TEMPLATE CODE\n\n" + template_content
            
            print(f"🔧 Combined Constraint-Based config and template")
            
            return {
                'success': True,
                'configured_template': configured_template,
                'config_params': {},
                'model_name': model_name
            }
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': f"Error configuring Constraint-Based template: {str(e)}"
            }
    
    def _execute_configured_constraint_based_template(self, configured_template: str) -> Dict[str, Any]:
        """
        Execute the configured Constraint-Based template
        
        Args:
            configured_template (str): Configured template content
            
        Returns:
            Dict containing execution result
        """
        try:
            # Import code executor
            from BioLLM.agent.code_executor import CodeExecutor
            
            # Create code executor
            executor = CodeExecutor()
            
            print(f"🔧 Executing configured Constraint-Based template...")
            print(f"📝 Template content length: {len(configured_template)} characters")
            
            # Execute the configured template
            execution_result = executor.run(configured_template)
            
            # Check if execution was successful
            if "Code execution failed" in execution_result:
                return {
                    'success': False,
                    'error': f"Constraint-Based template execution failed: {execution_result}",
                    'execution_output': execution_result
                }
            else:
                return {
                    'success': True,
                    'execution_output': execution_result,
                    'template_content_length': len(configured_template)
                }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Error executing configured Constraint-Based template: {str(e)}"
            }
    
    def _generate_constraint_based_report(self, model_name: str) -> Dict[str, Any]:
        """
        Generate Constraint-Based report using ResultToReport system prompt
        
        Args:
            model_name (str): Name of the model
            
        Returns:
            Dict containing report generation result
        """
        try:
            # Load ResultToReport system prompt
            report_prompt_path = os.path.join(
                os.path.dirname(__file__), 
                "Agent Prompts", "System Prompts", "ResultToReport.txt"
            )
            
            if not os.path.exists(report_prompt_path):
                return {
                    'success': False,
                    'error': f"ResultToReport prompt not found at: {report_prompt_path}"
                }
            
            with open(report_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            # Load CoreTable.txt as task list
            core_table_path = os.path.join(
                os.path.dirname(__file__), 
                "BaseText", "CoreTable.txt"
            )
            
            with open(core_table_path, 'r', encoding='utf-8') as f:
                task_list = f.read().strip()
            
            # Load ExperimentResult.txt as result
            experiment_result_path = os.path.join(
                os.path.dirname(__file__), 
                "BaseText", "ExperimentResult.txt"
            )
            
            if not os.path.exists(experiment_result_path):
                return {
                    'success': False,
                    'error': f"ExperimentResult.txt not found at: {experiment_result_path}"
                }
            
            with open(experiment_result_path, 'r', encoding='utf-8') as f:
                result_content = f.read().strip()
            
            # Load ConstraintBased example as report example
            constraint_based_example_path = os.path.join(
                os.path.dirname(__file__), 
                "ResultExample", "ConstraintBased.txt"
            )
            
            if not os.path.exists(constraint_based_example_path):
                return {
                    'success': False,
                    'error': f"ConstraintBased example not found at: {constraint_based_example_path}"
                }
            
            with open(constraint_based_example_path, 'r', encoding='utf-8') as f:
                report_example = f.read().strip()
            
            # Create input prompt
            input_prompt = f"""Task List:
{task_list}

Result:
{result_content}

Report Example:
{report_example}

Please generate a comprehensive Constraint-Based analysis report based on the task list and results."""
            
            # Call LLM with RAG
            report_content = self._call_llm_with_rag(system_prompt, input_prompt)
            
            return {
                'success': True,
                'report_content': report_content,
                'model_name': model_name
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Error generating Constraint-Based report: {str(e)}"
            }
    
    def _generic_execute_analysis(self, 
                                  task_type_name: str,
                                  task_type_id: int,
                                  model_name: str,
                                  model_location: str,
                                  config_template_subdir: str,
                                  report_example_filename: str) -> Dict[str, Any]:
        """
        Generic method to execute analysis for task types that have standard structure
        This reduces code duplication across task types
        
        Args:
            task_type_name: Human-readable task type name (e.g., "Phenotype Prediction")
            task_type_id: Task type number (3, 4, 5, or 6)
            model_name: Name of the model
            model_location: Path to model file
            config_template_subdir: Subdirectory name in CodeTemplate (e.g., "PhenotypePrediction")
            report_example_filename: Filename in ResultExample (e.g., "PhenotypePrediction.txt")
            
        Returns:
            Dict containing execution results
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            print("\n" + "="*80)
            print(f"🔬 EXECUTE_{task_type_name.upper().replace(' ', '_')} METHOD CALLED")
            print(f"⏰ Timestamp: {timestamp}")
            print(f"🎯 Model: {model_name}")
            print(f"📁 Location: {model_location}")
            print("="*80)
            
            # Verify model file exists
            if not os.path.exists(model_location):
                return {
                    'success': False,
                    'error': f"Model file not found: {model_location}",
                    'model_name': model_name,
                    'task_type': task_type_id,
                    'task_type_name': task_type_name,
                    'timestamp': timestamp
                }
            
            # Check if config_code.py already exists
            config_code_path = os.path.join(
                os.path.dirname(__file__),
                "CodeTemplate",
                config_template_subdir,
                "config_code.py"
            )
            
            # Load template
            template_path = os.path.join(
                os.path.dirname(__file__),
                "CodeTemplate",
                config_template_subdir,
                f"{config_template_subdir.lower()}_template.py"
            )
            
            # Find the actual template file (handle naming variations)
            template_dir = os.path.join(os.path.dirname(__file__), "CodeTemplate", config_template_subdir)
            template_files = [f for f in os.listdir(template_dir) if f.endswith('_template.py')]
            
            if not template_files:
                return {
                    'success': False,
                    'error': f"No template file found in {template_dir}",
                    'model_name': model_name,
                    'task_type': task_type_id,
                    'timestamp': timestamp
                }
            
            template_path = os.path.join(template_dir, template_files[0])
            
            print(f"📄 Using template: {template_path}")
            print(f"📄 Using config: {config_code_path}")
            
            # Load and execute template with config
            with open(config_code_path, 'r', encoding='utf-8') as f:
                config_content = f.read()
            
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # Update config with model-specific parameters
            config_content = self._update_config_with_model_params(
                config_content,
                model_name,
                model_location,
                f"results/{config_template_subdir.lower()}_{model_name.lower()}"
            )
            
            # Combine and execute
            combined_code = config_content + "\n\n" + template_content
            
            # Execute using code executor
            from BioLLM.agent.code_executor import CodeExecutor
            executor = CodeExecutor()
            
            print(f"⚗️ Executing {task_type_name} analysis...")
            execution_result = executor.run(combined_code)
            
            if "Code execution failed" in execution_result:
                return {
                    'success': False,
                    'error': f"{task_type_name} execution failed: {execution_result}",
                    'model_name': model_name,
                    'task_type': task_type_id,
                    'timestamp': timestamp
                }
            
            # Generate report
            print(f"📊 Generating {task_type_name} report...")
            report_result = self._generic_generate_report(model_name, report_example_filename)
            
            if not report_result['success']:
                report_content = f"{task_type_name} completed but report generation failed."
            else:
                report_content = report_result['report_content']
            
            # Re-enable classify agent
            self._enable_classify_agent()
            
            # Collect output files
            output_dir = f"results/{config_template_subdir.lower()}_{model_name.lower()}"
            generated_files = []
            if os.path.exists(output_dir):
                generated_files = [os.path.join(output_dir, f) for f in os.listdir(output_dir)]
            
            # Add ExperimentResult.txt
            exp_result_path = os.path.join(os.path.dirname(__file__), "BaseText", "ExperimentResult.txt")
            if os.path.exists(exp_result_path):
                generated_files.append(exp_result_path)
            
            completion_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            return {
                'success': True,
                'message': f'{task_type_name} completed successfully',
                'model_name': model_name,
                'task_type': task_type_id,
                'task_type_name': task_type_name,
                'timestamp': timestamp,
                'completion_timestamp': completion_timestamp,
                'analysis_results': {
                    'output_directory': output_dir,
                    'generated_files': generated_files,
                    'comprehensive_report': report_content
                }
            }
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': f'{task_type_name} failed: {str(e)}',
                'model_name': model_name,
                'task_type': task_type_id,
                'timestamp': timestamp if 'timestamp' in locals() else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
    
    def _update_config_with_model_params(self, config_content: str, model_name: str, model_location: str, output_dir: str) -> str:
        """
        Update config content with model-specific parameters
        If variables don't exist, add them at the beginning of the file
        
        Args:
            config_content: Original config content
            model_name: Model name
            model_location: Path to model file
            output_dir: Output directory (relative path)
            
        Returns:
            Updated config content
        """
        import re
        
        # Convert output_dir to absolute path
        # If it's a relative path, make it relative to project root (not BioLLM/)
        if not os.path.isabs(output_dir):
            project_root = os.path.dirname(os.path.dirname(__file__))  # Go up from BioLLM/ to project root
            output_dir_abs = os.path.join(project_root, output_dir)
        else:
            output_dir_abs = output_dir
        
        # Calculate EXPERIMENT_RESULT_FILE path (absolute)
        basetext_dir = os.path.join(os.path.dirname(__file__), 'BaseText')
        exp_result_file = os.path.join(basetext_dir, "ExperimentResult.txt")
        
        # Define system variables (use absolute paths)
        system_vars = {
            'MODEL_LOCATION': model_location,
            'MODEL_NAME': model_name,
            'OUTPUT_DIR': output_dir_abs,  # Use absolute path
            'EXPERIMENT_RESULT_FILE': exp_result_file
        }
        
        # Try to update each variable, if not found, add it
        for var_name, var_value in system_vars.items():
            pattern = rf'{var_name}\s*=\s*["\'].*?["\']'
            replacement = f'{var_name} = "{var_value}"'
            
            if re.search(pattern, config_content):
                # Variable exists, update it
                config_content = re.sub(pattern, replacement, config_content)
            else:
                # Variable doesn't exist, add it at the beginning after docstring
                lines = config_content.split('\n')
                insert_pos = 0
                
                # Find the end of docstring (if exists)
                in_docstring = False
                for i, line in enumerate(lines):
                    if line.strip().startswith('"""') or line.strip().startswith("'''"):
                        if not in_docstring:
                            in_docstring = True
                        else:
                            # End of docstring
                            insert_pos = i + 1
                            break
                    elif not in_docstring and line.strip():
                        # First non-empty line if no docstring
                        insert_pos = i
                        break
                
                # Insert the variable
                lines.insert(insert_pos, replacement)
                config_content = '\n'.join(lines)
        
        return config_content
    
    def _generic_generate_report(self, model_name: str, report_example_filename: str) -> Dict[str, Any]:
        """
        Generic report generation method for any task type
        
        Args:
            model_name: Model name
            report_example_filename: Filename of report example (e.g., "PhenotypePrediction.txt")
            
        Returns:
            Dict with success status and report content
        """
        try:
            # Load ResultToReport system prompt
            report_prompt_path = os.path.join(
                os.path.dirname(__file__),
                "Agent Prompts", "System Prompts", "ResultToReport.txt"
            )
            
            if not os.path.exists(report_prompt_path):
                return {'success': False, 'error': f"ResultToReport prompt not found"}
            
            with open(report_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read().strip()
            
            # Load CoreTable.txt
            core_table_path = os.path.join(os.path.dirname(__file__), "BaseText", "CoreTable.txt")
            with open(core_table_path, 'r', encoding='utf-8') as f:
                task_list = f.read().strip()
            
            # Load ExperimentResult.txt
            experiment_result_path = os.path.join(os.path.dirname(__file__), "BaseText", "ExperimentResult.txt")
            if not os.path.exists(experiment_result_path):
                return {'success': False, 'error': "ExperimentResult.txt not found"}
            
            with open(experiment_result_path, 'r', encoding='utf-8') as f:
                result_content = f.read().strip()
            
            # Load report example
            report_example_path = os.path.join(os.path.dirname(__file__), "ResultExample", report_example_filename)
            if not os.path.exists(report_example_path):
                return {'success': False, 'error': f"Report example not found: {report_example_filename}"}
            
            with open(report_example_path, 'r', encoding='utf-8') as f:
                report_example = f.read().strip()
            
            # Create input prompt
            input_prompt = f"""Task List:
{task_list}

Result:
{result_content}

Report Example:
{report_example}

Please generate a comprehensive analysis report based on the task list and results."""
            
            # Call LLM with RAG
            report_content = self._call_llm_with_rag(system_prompt, input_prompt)
            
            return {
                'success': True,
                'report_content': report_content,
                'model_name': model_name
            }
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': f"Error generating report: {str(e)}"
            }


# Global instance
experiment_core = ExperimentCore()

def get_experiment_core() -> ExperimentCore:
    """Get global experiment core instance"""
    return experiment_core

def execute_experiment_core(model_name: str = None, task_type: int = None) -> Dict[str, Any]:
    """
    Convenience function: Execute experiment using core system
    
    Args:
        model_name (str): Name of the model to experiment with
        task_type (int): Task type (1-6)
        
    Returns:
        Dict containing execution status and results
    """
    return experiment_core.execute_experiment(model_name, task_type)


# Test function
if __name__ == "__main__":
    print("=== Experiment Core Test ===")
    
    # Create core instance
    core = get_experiment_core()
    
    print(f"Core status: {core.status}")
    print(f"Supported task types: {core.get_supported_task_types()}")
    print("\n" + "="*60)
    
    # Test FBA execution
    print("\n--- FBA Execution Test ---")
    try:
        result = core.execute_experiment("E_coli_Core", 1)
        print(f"FBA result: {result}")
        
        if result.get('success'):
            print("✅ FBA execution successful")
        else:
            print("❌ FBA execution failed")
            
    except Exception as e:
        print(f"❌ Exception occurred during FBA testing: {e}")
    
    # Test unsupported task type
    print("\n--- Unsupported Task Type Test ---")
    try:
        result = core.execute_experiment("E_coli_Core", 2)
        print(f"Unsupported task result: {result}")
        
        if not result.get('success'):
            print("✅ Correctly identified unsupported task type")
        else:
            print("❌ Should have failed for unsupported task type")
            
    except Exception as e:
        print(f"❌ Exception occurred during unsupported task testing: {e}")
    
    print("\n🎉 Experiment Core test finished!")
