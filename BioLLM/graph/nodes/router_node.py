"""
Router Node for BioLLM Agent System
Routes user input to appropriate analysis nodes based on classification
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


class RouterNode:
    """
    Router Node - Routes user input to appropriate analysis nodes
    
    This node determines which analysis type to perform based on:
    1. User input classification
    2. Available analysis capabilities
    3. Current system state
    """
    
    def __init__(self):
        """
        Initialize Router Node with LLM for routing decisions
        """
        # Initialize unified LLM client
        from BioLLM.llm_client import get_llm_client
        self.llm = get_llm_client(
            api_key=API_KEY,
            base_url=BASE_URL,
            model_name=MODEL_NAME,
            force_new=True  # Create separate instance for this node
        )
        
        print("✅ Router Node initialized")
    
    def __call__(self, state: AgentState) -> AgentState:
        """
        Route user input to appropriate analysis node
        
        Args:
            state: Current agent state
            
        Returns:
            Updated AgentState with routing decision
        """
        try:
            user_input = state.get('user_input', '')
            current_step = state.get('current_step', '')
            
            # Add processing step
            from graph.state import ProcessingStep
            from datetime import datetime
            step = ProcessingStep(
                node_name="RouterNode",
                step_name=f"Routing input: {user_input[:100]}...",
                timestamp=datetime.now().isoformat()
            )
            state = add_processing_step(state, step)
            
            # Determine routing based on input analysis
            routing_decision = self._determine_routing(user_input, current_step)
            
            # Update state with routing decision
            state['routing_decision'] = routing_decision
            state['next_node'] = routing_decision.get('next_node', 'classify')
            
            print(f"🔀 Routed to: {routing_decision.get('next_node', 'classify')}")
            
            return state
            
        except Exception as e:
            error_msg = f"Router error: {str(e)}"
            print(f"❌ {error_msg}")
            return add_error(state, "RouterNode", error_msg)
    
    def _determine_routing(self, user_input: str, current_step: str) -> Dict[str, Any]:
        """
        Determine which node to route to based on input analysis
        
        Args:
            user_input: User's input text
            current_step: Current processing step
            
        Returns:
            Routing decision dictionary
        """
        # Simple routing logic based on keywords and context
        user_lower = user_input.lower()
        
        # Check for specific analysis types
        if any(keyword in user_lower for keyword in ['fba', 'flux balance', 'metabolic flux']):
            return {
                'next_node': 'analyse',
                'analysis_type': 'fba',
                'reason': 'FBA analysis requested'
            }
        elif any(keyword in user_lower for keyword in ['gene deletion', 'knockout', 'gene knockout']):
            return {
                'next_node': 'analyse', 
                'analysis_type': 'gene_deletion',
                'reason': 'Gene deletion analysis requested'
            }
        elif any(keyword in user_lower for keyword in ['constraint', 'constraint-based', 'cobra']):
            return {
                'next_node': 'analyse',
                'analysis_type': 'constraint_based',
                'reason': 'Constraint-based analysis requested'
            }
        elif any(keyword in user_lower for keyword in ['pathway', 'pathway analysis']):
            return {
                'next_node': 'analyse',
                'analysis_type': 'pathway',
                'reason': 'Pathway analysis requested'
            }
        elif any(keyword in user_lower for keyword in ['evolution', 'evolutionary']):
            return {
                'next_node': 'analyse',
                'analysis_type': 'evolutionary',
                'reason': 'Evolutionary analysis requested'
            }
        elif any(keyword in user_lower for keyword in ['phenotype', 'phenotype prediction']):
            return {
                'next_node': 'analyse',
                'analysis_type': 'phenotype',
                'reason': 'Phenotype prediction requested'
            }
        else:
            # Default to classification for general queries
            return {
                'next_node': 'classify',
                'analysis_type': 'general',
                'reason': 'General query - needs classification'
            }
    
    def get_capabilities(self) -> Dict[str, Any]:
        """
        Get router node capabilities
        
        Returns:
            Capabilities dictionary
        """
        return {
            'node_name': 'RouterNode',
            'node_type': 'router',
            'llm_model': MODEL_NAME,
            'capabilities': [
                'Input routing',
                'Analysis type detection',
                'Workflow orchestration'
            ],
            'supported_analysis_types': [
                'fba',
                'gene_deletion',
                'constraint_based',
                'pathway',
                'evolutionary',
                'phenotype'
            ]
        }
    
    def get_node_info(self) -> Dict[str, Any]:
        """
        Get information about this node for debugging and monitoring
        
        Returns:
            Dictionary containing node information
        """
        return {
            'node_name': 'RouterNode',
            'node_type': 'router',
            'llm_model': MODEL_NAME,
            'capabilities': [
                'Input routing',
                'Analysis type detection',
                'Workflow orchestration'
            ],
            'supported_analysis_types': [
                'fba',
                'gene_deletion',
                'constraint_based',
                'pathway',
                'evolutionary',
                'phenotype'
            ]
        }
