"""
Analyse Node for BioLLM Agent System
Performs various types of biological analysis based on user input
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


class AnalyseNode:
    """
    Analyse Node - Performs biological analysis based on routing decision
    
    This node handles various types of analysis:
    1. FBA (Flux Balance Analysis)
    2. Gene Deletion Analysis
    3. Constraint-based Analysis
    4. Pathway Analysis
    5. Evolutionary Analysis
    6. Phenotype Prediction
    """
    
    def __init__(self):
        """
        Initialize Analyse Node with LLM for analysis
        """
        # Initialize unified LLM client
        from BioLLM.llm_client import get_llm_client
        self.llm = get_llm_client(
            api_key=API_KEY,
            base_url=BASE_URL,
            model_name=MODEL_NAME,
            force_new=True  # Create separate instance for this node
        )
        
        print("✅ Analyse Node initialized")
    
    def __call__(self, state: AgentState) -> AgentState:
        """
        Perform analysis based on routing decision
        
        Args:
            state: Current agent state
            
        Returns:
            Updated AgentState with analysis results
        """
        try:
            user_input = state.get('user_input', '')
            routing_decision = state.get('routing_decision', {})
            analysis_type = routing_decision.get('analysis_type', 'general')
            
            # Add processing step
            from graph.state import ProcessingStep
            from datetime import datetime
            step = ProcessingStep(
                node_name="AnalyseNode",
                step_name=f"Performing {analysis_type} analysis...",
                timestamp=datetime.now().isoformat()
            )
            state = add_processing_step(state, step)
            
            # Perform analysis based on type
            analysis_result = self._perform_analysis(user_input, analysis_type)
            
            # Update state with analysis results
            state['analysis_result'] = analysis_result
            state['analysis_type'] = analysis_type
            state['current_step'] = 'completed'
            
            # If this is from the analyze agent, extract the results properly
            if isinstance(analysis_result, dict) and 'analysis_results' in analysis_result:
                state['analysis_results'] = analysis_result['analysis_results']
                print(f"🔬 Analysis results extracted: {analysis_result['analysis_results'].get('success', False)}")
                
                # Extract the response from analyze agent for display
                if 'response' in analysis_result:
                    state['final_response'] = analysis_result['response']
                    print(f"🔬 Response extracted for display: {len(analysis_result['response'])} characters")
                else:
                    print("⚠️ No response field found in analysis_result")
            
            print(f"🔬 Analysis completed: {analysis_type}")
            
            return state
            
        except Exception as e:
            error_msg = f"Analysis error: {str(e)}"
            print(f"❌ {error_msg}")
            return add_error(state, "AnalyseNode", error_msg)
    
    def _perform_analysis(self, user_input: str, analysis_type: str) -> Dict[str, Any]:
        """
        Perform specific type of analysis using the analyze agent
        
        Args:
            user_input: User's input text
            analysis_type: Type of analysis to perform
            
        Returns:
            Analysis results dictionary
        """
        # For now, use the analyze agent for all analysis types
        # This ensures actual execution instead of just static descriptions
        return self._perform_general_analysis(user_input)
    
    def _perform_fba_analysis(self, user_input: str) -> Dict[str, Any]:
        """Perform Flux Balance Analysis using analyze agent"""
        return self._perform_general_analysis(user_input)
    
    def _perform_gene_deletion_analysis(self, user_input: str) -> Dict[str, Any]:
        """Perform Gene Deletion Analysis"""
        return {
            'analysis_type': 'gene_deletion',
            'description': 'Gene Deletion Analysis',
            'method': 'Systematic knockout of genes to identify essential genes',
            'key_concepts': [
                'Gene-protein-reaction (GPR) rules',
                'Essential genes',
                'Synthetic lethality',
                'Growth coupling'
            ],
            'applications': [
                'Drug target identification',
                'Metabolic engineering',
                'Synthetic biology'
            ],
            'tools': ['COBRApy', 'Gene deletion algorithms', 'FBA-based methods']
        }
    
    def _perform_constraint_based_analysis(self, user_input: str) -> Dict[str, Any]:
        """Perform Constraint-based Analysis"""
        return {
            'analysis_type': 'constraint_based',
            'description': 'Constraint-based Analysis',
            'method': 'Mathematical modeling with biological constraints',
            'key_concepts': [
                'Stoichiometric constraints',
                'Thermodynamic constraints',
                'Regulatory constraints',
                'Flux variability analysis'
            ],
            'applications': [
                'Metabolic network analysis',
                'Flux prediction',
                'Network robustness'
            ],
            'tools': ['COBRA Toolbox', 'COBRApy', 'Metabolic modeling platforms']
        }
    
    def _perform_pathway_analysis(self, user_input: str) -> Dict[str, Any]:
        """Perform Pathway Analysis"""
        return {
            'analysis_type': 'pathway',
            'description': 'Pathway Analysis',
            'method': 'Analysis of metabolic pathways and their contributions',
            'key_concepts': [
                'Pathway identification',
                'Flux distribution',
                'Pathway redundancy',
                'Essential pathways'
            ],
            'applications': [
                'Metabolic engineering',
                'Drug discovery',
                'Systems biology'
            ],
            'tools': ['Pathway analysis tools', 'Metabolic databases', 'Visualization tools']
        }
    
    def _perform_evolutionary_analysis(self, user_input: str) -> Dict[str, Any]:
        """Perform Evolutionary Analysis"""
        return {
            'analysis_type': 'evolutionary',
            'description': 'Evolutionary Analysis',
            'method': 'Analysis of evolutionary patterns in metabolic networks',
            'key_concepts': [
                'Phylogenetic analysis',
                'Gene duplication',
                'Horizontal gene transfer',
                'Evolutionary conservation'
            ],
            'applications': [
                'Comparative genomics',
                'Evolutionary biology',
                'Functional annotation'
            ],
            'tools': ['Phylogenetic tools', 'Comparative genomics platforms', 'Evolutionary databases']
        }
    
    def _perform_phenotype_analysis(self, user_input: str) -> Dict[str, Any]:
        """Perform Phenotype Prediction Analysis"""
        return {
            'analysis_type': 'phenotype',
            'description': 'Phenotype Prediction',
            'method': 'Prediction of cellular phenotypes from genotype',
            'key_concepts': [
                'Genotype-phenotype mapping',
                'Environmental conditions',
                'Phenotypic space',
                'Prediction accuracy'
            ],
            'applications': [
                'Strain design',
                'Biotechnology',
                'Systems biology'
            ],
            'tools': ['Phenotype prediction tools', 'Machine learning methods', 'Constraint-based models']
        }
    
    def _perform_general_analysis(self, user_input: str) -> Dict[str, Any]:
        """Perform General Analysis using the actual analyze agent"""
        try:
            print("🔬 Calling analyze agent for general analysis...")
            
            # Import and call the actual analyze agent
            from agent.analyse_agent import get_analyse_agent
            
            # Get the analyze agent instance
            analyse_agent = get_analyse_agent()
            
            # Call the analyze agent with the user input
            result = analyse_agent.run(user_input)
            
            print(f"🔬 Analyze agent result keys: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
            
            # Return the result from the analyze agent
            return result
            
        except Exception as e:
            print(f"❌ Error calling analyze agent: {e}")
            import traceback
            traceback.print_exc()
            
            # Fallback to static response if analyze agent fails
            return {
                'analysis_type': 'general',
                'description': 'General Biological Analysis',
                'method': 'Comprehensive analysis of biological systems',
                'error': f'Analyze agent failed: {str(e)}',
                'key_concepts': [
                    'Systems biology',
                    'Metabolic modeling',
                    'Network analysis',
                    'Data integration'
                ],
                'applications': [
                    'Research',
                    'Education',
                    'Biotechnology'
                ],
                'tools': ['Various bioinformatics tools', 'Modeling platforms', 'Analysis frameworks']
            }
    
    def get_capabilities(self) -> Dict[str, Any]:
        """
        Get analyse node capabilities
        
        Returns:
            Capabilities dictionary
        """
        return {
            'node_name': 'AnalyseNode',
            'node_type': 'analysis',
            'llm_model': MODEL_NAME,
            'capabilities': [
                'FBA analysis',
                'Gene deletion analysis',
                'Constraint-based analysis',
                'Pathway analysis',
                'Evolutionary analysis',
                'Phenotype prediction'
            ],
            'supported_analysis_types': [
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
            'node_name': 'AnalyseNode',
            'node_type': 'analysis',
            'llm_model': MODEL_NAME,
            'capabilities': [
                'FBA analysis',
                'Gene deletion analysis',
                'Constraint-based analysis',
                'Pathway analysis',
                'Evolutionary analysis',
                'Phenotype prediction'
            ],
            'supported_analysis_types': [
                'fba',
                'gene_deletion',
                'constraint_based',
                'pathway',
                'evolutionary',
                'phenotype',
                'general'
            ]
        }
