"""
Experiment Node for BioLLM Agent System
Handles experimental design and execution for biological analysis
"""

import os
import sys
from typing import Dict, Any, Optional
from langchain.chat_models import init_chat_model

# Add project root to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
biollm_root = os.path.dirname(os.path.dirname(current_dir))  # BioLLM directory
sys.path.insert(0, biollm_root)

from config import API_KEY, BASE_URL, MODEL_NAME
from graph.state import AgentState, add_processing_step, add_error


class ExperimentNode:
    """
    Experiment Node - Handles experimental design and execution
    
    This node manages:
    1. Experimental design
    2. Parameter optimization
    3. Result analysis
    4. Experimental validation
    """
    
    def __init__(self):
        """
        Initialize Experiment Node with LLM for experimental design
        """
        # Initialize unified LLM client
        from BioLLM.llm_client import get_llm_client
        self.llm = get_llm_client(
            api_key=API_KEY,
            base_url=BASE_URL,
            model_name=MODEL_NAME,
            force_new=True  # Create separate instance for this node
        )
        
        print("✅ Experiment Node initialized")
    
    def __call__(self, state: AgentState) -> AgentState:
        """
        Design and execute experiments based on analysis results
        
        Args:
            state: Current agent state
            
        Returns:
            Updated AgentState with experimental results
        """
        try:
            user_input = state.get('user_input', '')
            analysis_result = state.get('analysis_result', {})
            
            # Add processing step
            from graph.state import ProcessingStep
            from datetime import datetime
            step = ProcessingStep(
                node_name="ExperimentNode",
                step_name=f"Executing experiment for: {user_input[:50]}...",
                timestamp=datetime.now().isoformat()
            )
            state = add_processing_step(state, step)
            
            # Call the actual experiment agent to execute experiments
            print("🧪 Calling experiment agent for actual execution...")
            experiment_result = self._execute_experiment(user_input, analysis_result)
            
            # Update state with experiment results
            state['experiment_results'] = experiment_result
            state['current_step'] = 'experiment_completed'
            
            # Extract report from experiment_result (check multiple possible locations)
            report_extracted = False
            
            if experiment_result.get('success', False):
                # Try to extract report from nested analysis_results structure
                if 'analysis_results' in experiment_result:
                    analysis_results = experiment_result['analysis_results']
                    
                    # Try comprehensive_report (for FBA - Task Type 1)
                    if 'comprehensive_report' in analysis_results:
                        report_content = analysis_results['comprehensive_report']
                        state['response'] = report_content
                        state['final_response'] = report_content
                        print(f"🧪 Comprehensive report extracted: {len(report_content)} characters")
                        report_extracted = True
                    
                    # Try final_report (for other task types 2-6)
                    elif 'final_report' in analysis_results and analysis_results['final_report']:
                        report_content = analysis_results['final_report']
                        state['response'] = report_content
                        state['final_response'] = report_content
                        print(f"🧪 Final report extracted: {len(report_content)} characters")
                        report_extracted = True
                
                # Try direct report_content field (fallback)
                elif 'report_content' in experiment_result:
                    report_content = experiment_result['report_content']
                    state['response'] = report_content
                    state['final_response'] = report_content
                    print(f"🧪 Report content extracted: {len(report_content)} characters")
                    report_extracted = True
            
            if not report_extracted:
                print("⚠️ No report found in experiment_result")
                print(f"🔍 DEBUG: experiment_result keys: {list(experiment_result.keys())}")
                if 'analysis_results' in experiment_result:
                    print(f"🔍 DEBUG: analysis_results keys: {list(experiment_result['analysis_results'].keys())}")
            
            print(f"🧪 Experiment executed: {experiment_result.get('success', False)}")
            
            return state
            
        except Exception as e:
            error_msg = f"Experiment error: {str(e)}"
            print(f"❌ {error_msg}")
            return add_error(state, "ExperimentNode", error_msg)
    
    def _execute_experiment(self, user_input: str, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute experiment by calling ExperimentCore directly
        
        Args:
            user_input: User's input text
            analysis_result: Results from previous analysis
            
        Returns:
            Experiment execution results
        """
        try:
            print("🧪 Importing and calling ExperimentCore...")
            
            # Import and call ExperimentCore directly
            from experiment_core import get_experiment_core
            
            # Get the experiment core instance
            experiment_core = get_experiment_core()
            
            # Parse CoreTable to get model name and task type
            model_name, task_type = self._parse_core_table_for_experiment()
            
            if not model_name or not task_type:
                return {
                    'success': False,
                    'error': f'Failed to parse CoreTable: model_name={model_name}, task_type={task_type}',
                    'experiment_type': 'unknown'
                }
            
            print(f"🧪 Executing experiment: model={model_name}, task_type={task_type}")
            
            # Call ExperimentCore to execute the experiment
            result = experiment_core.execute_experiment(
                model_name=model_name,
                task_type=task_type,
                model_location=None  # Let ExperimentCore determine model location
            )
            
            print(f"🧪 ExperimentCore result success: {result.get('success', False)}")
            
            # Return the result from ExperimentCore
            return result
            
        except Exception as e:
            print(f"❌ Error calling ExperimentCore: {e}")
            import traceback
            traceback.print_exc()
            
            # Fallback to static experiment design if ExperimentCore fails
            return {
                'experiment_type': 'general',
                'description': 'General Biological Experiment',
                'success': False,
                'error': f'ExperimentCore failed: {str(e)}',
                'parameters': {
                    'analysis_scope': 'comprehensive',
                    'method': 'multi_approach',
                    'validation': 'required'
                },
                'steps': [
                    'Define experimental objectives',
                    'Select appropriate methods',
                    'Design experimental protocol',
                    'Execute experiments',
                    'Analyze and interpret results'
                ],
                'expected_outputs': [
                    'Experimental results',
                    'Statistical analysis',
                    'Interpretation and conclusions'
                ]
            }
    
    def _parse_core_table_for_experiment(self) -> tuple:
        """
        Parse CoreTable.txt to extract model name and task type for experiment
        
        Returns:
            tuple: (model_name, task_type) or (None, None) if parsing fails
        """
        try:
            # Import model picker to parse CoreTable
            from agent.model_picker import get_model_picker
            model_picker = get_model_picker()
            
            # Get model name from Section 2
            model_name = model_picker.parse_core_table()
            
            if not model_name:
                print("❌ No model name found in CoreTable Section 2")
                return None, None
            
            # Parse task type from Section 1
            task_type = self._parse_task_type_from_core_table()
            
            if not task_type:
                print("❌ No task type found in CoreTable Section 1")
                return model_name, None
            
            print(f"✅ Parsed CoreTable: model={model_name}, task_type={task_type}")
            return model_name, task_type
            
        except Exception as e:
            print(f"❌ Error parsing CoreTable: {e}")
            return None, None
    
    def _parse_task_type_from_core_table(self) -> Optional[int]:
        """
        Parse CoreTable.txt to extract task type from Section 1
        
        Returns:
            Optional[int]: Task type number or None if not found
        """
        try:
            # Get CoreTable path
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(current_dir))
            core_table_path = os.path.join(project_root, "BaseText", "CoreTable.txt")
            
            if not os.path.exists(core_table_path):
                print(f"❌ CoreTable.txt not found at: {core_table_path}")
                return None
            
            with open(core_table_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Find Section 1
            lines = content.split('\n')
            section1_start = None
            
            for i, line in enumerate(lines):
                if 'Section 1:' in line or 'Section 1 ' in line:
                    section1_start = i
                    break
            
            if section1_start is None:
                print("❌ Section 1 not found in CoreTable")
                return None
            
            # Parse task type from Section 1
            task_type_mapping = {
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
            
            # First, look for task type marked as (primary) - highest priority
            primary_task_type = None
            for i in range(section1_start, min(section1_start + 30, len(lines))):
                line = lines[i].strip()
                if '(primary)' in line.lower():
                    # Found primary task - check which type it is
                    # Normalize special hyphens (U+2011) to regular hyphens (U+002D) for matching
                    normalized_line = line.replace('‑', '-').replace('–', '-').replace('—', '-')
                    for task_name, task_id in task_type_mapping.items():
                        if task_name.lower() in normalized_line.lower():
                            primary_task_type = task_id
                            print(f"✅ Found PRIMARY task type: {task_name} -> {task_id}")
                            return primary_task_type
            
            # If no primary found, look for any task type in Section 1
            for i in range(section1_start, min(section1_start + 30, len(lines))):
                line = lines[i].strip()
                # Skip comment lines
                if line.startswith('#'):
                    continue
                # Skip empty lines
                if not line:
                    continue
                    
                for task_name, task_id in task_type_mapping.items():
                    if task_name.lower() in line.lower():
                        print(f"✅ Found task type: {task_name} -> {task_id}")
                        return task_id
            
            print("❌ No valid task type found in Section 1")
            return None
            
        except Exception as e:
            print(f"❌ Error parsing task type: {e}")
            return None
    
    def _design_experiment(self, user_input: str, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Design experiment based on analysis results
        
        Args:
            user_input: User's input text
            analysis_result: Results from previous analysis
            
        Returns:
            Experiment design dictionary
        """
        analysis_type = analysis_result.get('analysis_type', 'general')
        
        if analysis_type == 'fba':
            return self._design_fba_experiment(user_input)
        elif analysis_type == 'gene_deletion':
            return self._design_gene_deletion_experiment(user_input)
        elif analysis_type == 'constraint_based':
            return self._design_constraint_based_experiment(user_input)
        elif analysis_type == 'pathway':
            return self._design_pathway_experiment(user_input)
        elif analysis_type == 'evolutionary':
            return self._design_evolutionary_experiment(user_input)
        elif analysis_type == 'phenotype':
            return self._design_phenotype_experiment(user_input)
        else:
            return self._design_general_experiment(user_input)
    
    def _design_fba_experiment(self, user_input: str) -> Dict[str, Any]:
        """Design FBA experiment"""
        return {
            'experiment_type': 'fba',
            'description': 'Flux Balance Analysis Experiment',
            'parameters': {
                'objective_function': 'biomass_production',
                'constraints': ['mass_balance', 'flux_bounds'],
                'optimization_method': 'linear_programming'
            },
            'steps': [
                'Load metabolic model',
                'Set objective function',
                'Apply constraints',
                'Solve optimization problem',
                'Analyze flux distribution'
            ],
            'expected_outputs': [
                'Optimal flux distribution',
                'Objective value',
                'Flux variability analysis'
            ]
        }
    
    def _design_gene_deletion_experiment(self, user_input: str) -> Dict[str, Any]:
        """Design gene deletion experiment"""
        return {
            'experiment_type': 'gene_deletion',
            'description': 'Gene Deletion Analysis Experiment',
            'parameters': {
                'deletion_strategy': 'systematic',
                'growth_conditions': 'minimal_medium',
                'analysis_method': 'fba_based'
            },
            'steps': [
                'Identify target genes',
                'Create deletion mutants',
                'Test growth phenotypes',
                'Analyze essential genes',
                'Validate results'
            ],
            'expected_outputs': [
                'Essential gene list',
                'Growth phenotypes',
                'Metabolic impact analysis'
            ]
        }
    
    def _design_constraint_based_experiment(self, user_input: str) -> Dict[str, Any]:
        """Design constraint-based experiment"""
        return {
            'experiment_type': 'constraint_based',
            'description': 'Constraint-based Analysis Experiment',
            'parameters': {
                'constraint_types': ['stoichiometric', 'thermodynamic'],
                'analysis_method': 'flux_balance',
                'optimization_objective': 'biomass'
            },
            'steps': [
                'Define constraints',
                'Set up optimization problem',
                'Solve for optimal solution',
                'Analyze flux variability',
                'Validate predictions'
            ],
            'expected_outputs': [
                'Optimal flux solution',
                'Flux variability ranges',
                'Constraint impact analysis'
            ]
        }
    
    def _design_pathway_experiment(self, user_input: str) -> Dict[str, Any]:
        """Design pathway analysis experiment"""
        return {
            'experiment_type': 'pathway',
            'description': 'Pathway Analysis Experiment',
            'parameters': {
                'pathway_identification': 'flux_based',
                'analysis_scope': 'full_network',
                'visualization': 'enabled'
            },
            'steps': [
                'Identify metabolic pathways',
                'Calculate pathway fluxes',
                'Analyze pathway contributions',
                'Identify essential pathways',
                'Generate pathway maps'
            ],
            'expected_outputs': [
                'Pathway flux distribution',
                'Essential pathway list',
                'Pathway visualization'
            ]
        }
    
    def _design_evolutionary_experiment(self, user_input: str) -> Dict[str, Any]:
        """Design evolutionary analysis experiment"""
        return {
            'experiment_type': 'evolutionary',
            'description': 'Evolutionary Analysis Experiment',
            'parameters': {
                'comparison_species': 'multiple',
                'analysis_method': 'phylogenetic',
                'focus_genes': 'metabolic'
            },
            'steps': [
                'Select comparison species',
                'Perform phylogenetic analysis',
                'Identify conserved genes',
                'Analyze evolutionary patterns',
                'Validate findings'
            ],
            'expected_outputs': [
                'Phylogenetic tree',
                'Conserved gene list',
                'Evolutionary analysis report'
            ]
        }
    
    def _design_phenotype_experiment(self, user_input: str) -> Dict[str, Any]:
        """Design phenotype prediction experiment"""
        return {
            'experiment_type': 'phenotype',
            'description': 'Phenotype Prediction Experiment',
            'parameters': {
                'prediction_method': 'constraint_based',
                'environmental_conditions': 'variable',
                'validation_approach': 'experimental'
            },
            'steps': [
                'Define environmental conditions',
                'Set up prediction model',
                'Generate phenotype predictions',
                'Validate with experimental data',
                'Analyze prediction accuracy'
            ],
            'expected_outputs': [
                'Phenotype predictions',
                'Prediction confidence scores',
                'Validation results'
            ]
        }
    
    def _design_general_experiment(self, user_input: str) -> Dict[str, Any]:
        """Design general experiment"""
        return {
            'experiment_type': 'general',
            'description': 'General Biological Experiment',
            'parameters': {
                'analysis_scope': 'comprehensive',
                'method': 'multi_approach',
                'validation': 'required'
            },
            'steps': [
                'Define experimental objectives',
                'Select appropriate methods',
                'Design experimental protocol',
                'Execute experiments',
                'Analyze and interpret results'
            ],
            'expected_outputs': [
                'Experimental results',
                'Statistical analysis',
                'Interpretation and conclusions'
            ]
        }
    
    def get_capabilities(self) -> Dict[str, Any]:
        """
        Get experiment node capabilities
        
        Returns:
            Capabilities dictionary
        """
        return {
            'node_name': 'ExperimentNode',
            'node_type': 'experiment',
            'llm_model': MODEL_NAME,
            'capabilities': [
                'Experimental design',
                'Parameter optimization',
                'Result analysis',
                'Experimental validation'
            ],
            'supported_experiment_types': [
                'fba',
                'gene_deletion',
                'constraint_based',
                'pathway',
                'evolutionary',
                'phenotype',
                'general'
            ]
        }
    
    def get_node_info(self) -> Dict[str, Any]:
        """
        Get information about this node for debugging and monitoring
        
        Returns:
            Dictionary containing node information
        """
        return {
            'node_name': 'ExperimentNode',
            'node_type': 'experiment',
            'llm_model': MODEL_NAME,
            'capabilities': [
                'Experimental design',
                'Parameter optimization',
                'Result analysis',
                'Experimental validation'
            ],
            'supported_experiment_types': [
                'fba',
                'gene_deletion',
                'constraint_based',
                'pathway',
                'evolutionary',
                'phenotype',
                'general'
            ]
        }
