"""
Classify Node for BioLLM Agent System
Executes after Simple Agent to determine routing to specialized agents
Analyzes user input type and decides on next processing steps
"""

import os
import sys
from typing import Dict, Any, Optional

# Add project root to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)

from agent.classify_agent import ClassifyAgent
from graph.state import AgentState, add_processing_step, add_error, add_warning


class ClassifyNode:
    """
    Classify Node - Determines user input type and routing decisions
    
    This node executes AFTER the Simple Agent has processed the input and:
    1. Analyzes the original user input for type classification
    2. Determines biological relevance
    3. Checks for download requests and other specialized types
    4. Makes routing decisions for subsequent processing
    5. Updates state with classification results and next node
    """
    
    def __init__(self):
        """
        Initialize Classify Node with ClassifyAgent
        """
        # Initialize the classification agent
        self.classify_agent = ClassifyAgent()
        
        print("✅ Classify Node initialized")
        print(f"🎯 Confidence threshold: {self.classify_agent.get_confidence_threshold()}")
    
    def _perform_comprehensive_classification(self, user_input: str) -> Dict[str, Any]:
        """
        Perform classification using ClassifyAgent and determine routing
        
        Args:
            user_input: User's input text
            
        Returns:
            Dictionary containing classification results and routing decisions
        """
        try:
            # Use ClassifyAgent to get classification (0, 1, 2, 3)
            # Only call once to avoid inconsistencies
            detailed_result = self.classify_agent.get_classification_with_details(user_input)
            classification = detailed_result.get('classification', 0)
            
            # Map classification to routing decisions - trust ClassifyAgent's decision
            if classification == 0:
                # No match - general conversation
                recommended_node = "end"
                judge_type = "No match"
                is_bio_relevant = False
            elif classification == 1:
                # Analyse request
                recommended_node = "analyse"
                judge_type = "Analyse"
                is_bio_relevant = True
            elif classification == 2:
                # Download request  
                recommended_node = "download"
                judge_type = "Download"
                is_bio_relevant = True
            elif classification == 3:
                # Experiment request
                recommended_node = "experiment"
                judge_type = "Experiment"
                is_bio_relevant = True
            else:
                # Invalid classification - fallback
                recommended_node = "end"
                judge_type = "Unknown"
                is_bio_relevant = False
            
            return {
                'classification': classification,
                'judge_type': judge_type,
                'is_bio_relevant': is_bio_relevant,
                'recommended_node': recommended_node,
                'detailed_result': detailed_result
            }
            
        except Exception as e:
            print(f"❌ Error in comprehensive classification: {e}")
            # Return safe defaults
            return {
                'classification': 0,
                'judge_type': 'Error',
                'is_bio_relevant': False,
                'recommended_node': 'end',
                'detailed_result': {'classification': 0, 'is_match': False}
            }
    
    def _determine_next_node(self, classification_result: Dict[str, Any]) -> str:
        """
        Determine the next node based on classification results
        
        Args:
            classification_result: Results from comprehensive classification
            
        Returns:
            Name of next node to execute
        """
        # The classification result already contains the recommended node
        return classification_result.get('recommended_node', 'end')
    
    def _format_classification_summary(self, classification_result: Dict[str, Any]) -> str:
        """
        Format classification results into a readable summary
        
        Args:
            classification_result: Classification results
            
        Returns:
            Formatted summary string
        """
        classification = classification_result.get('classification', 0)
        judge_type = classification_result.get('judge_type', 'Unknown')
        recommended_node = classification_result.get('recommended_node', 'unknown')
        
        summary_parts = []
        
        # Classification result
        summary_parts.append(f"Classification: {classification} ({judge_type})")
        
        # Routing decision
        summary_parts.append(f"Routing: {recommended_node}")
        
        return " | ".join(summary_parts)
    
    def _should_execute_classification(self, state: AgentState) -> bool:
        """
        Determine if classification should be executed
        
        Args:
            state: Current agent state
            
        Returns:
            True if classification should proceed, False otherwise
        """
        # Check if classification is requested
        if not state.get("should_classify", False):
            return False
        
        # Check if we have valid user input
        if not state.get("user_input"):
            return False
        
        # Check if Simple Agent has processed (should have LLM response)
        if not state.get("llm_response"):
            return False
        
        return True
    
    def __call__(self, state: AgentState) -> AgentState:
        """
        Execute Classify Node processing
        
        This method runs after Simple Agent and:
        1. Checks if classification should proceed
        2. Analyzes user input for type classification
        3. Makes routing decisions
        4. Updates state with classification results
        
        Args:
            state: Current agent state with Simple Agent results
            
        Returns:
            Updated agent state with classification and routing decisions
        """
        try:
            # Step 1: Check if classification should proceed
            if not self._should_execute_classification(state):
                print("ℹ️ Skipping classification - conditions not met")
                state["next_node"] = "end"
                return state
            
            user_input = state["user_input"]
            print(f"🎯 Classify Node analyzing: '{user_input[:100]}...'")
            
            # Step 2: Perform comprehensive input classification
            print("🔍 Running comprehensive input classification...")
            classification_result = self._perform_comprehensive_classification(user_input)
            
            # Step 3: Determine next node based on classification
            next_node = self._determine_next_node(classification_result)
            
            print(f"📊 Classification complete: {self._format_classification_summary(classification_result)}")
            print(f"🚀 Next node: {next_node}")
            
            # Step 4: Update state with classification results
            state["classification_result"] = classification_result
            state["next_node"] = next_node
            
            # Step 5: Add processing information
            classification = classification_result.get('classification', 0)
            judge_type = classification_result.get('judge_type', 'Unknown')
            state["processing_steps"].append(f"ClassifyNode: Classified as {classification} ({judge_type}) → {next_node}")
            
            print("✅ Classify Node processing complete")
            
            return state
            
        except Exception as e:
            error_msg = f"Error in Classify Node: {str(e)}"
            print(f"❌ {error_msg}")
            return add_error(state, error_msg, "ClassifyNode")
    
    def get_classification_stats(self) -> Dict[str, Any]:
        """
        Get statistics about classification performance
        
        Returns:
            Dictionary containing classification statistics
        """
        return {
            'node_name': 'ClassifyNode',
            'confidence_threshold': self.classify_agent.get_confidence_threshold(),
            'supported_classifications': [
                'biological_relevance',
                'download_requests',
                'general_conversation'
            ],
            'supported_routing': [
                'download',
                'knowledge_search', 
                'end'
            ],
            'future_routing_options': [
                'analyze',
                'experiment',
                'literature',
                'visualization'
            ]
        }
    
    def update_confidence_threshold(self, new_threshold: float) -> bool:
        """
        Update the confidence threshold for classification
        
        Args:
            new_threshold: New confidence threshold (0.0-1.0)
            
        Returns:
            True if update successful, False otherwise
        """
        try:
            self.classify_agent.set_confidence_threshold(new_threshold)
            print(f"✅ Classification confidence threshold updated to {new_threshold}")
            return True
        except Exception as e:
            print(f"❌ Failed to update confidence threshold: {e}")
            return False
    
    def get_node_info(self) -> Dict[str, Any]:
        """
        Get information about this node for debugging and monitoring
        
        Returns:
            Dictionary containing node information
        """
        return {
            'node_name': 'ClassifyNode',
            'node_type': 'classification_router',
            'execution_order': 'after_simple_agent',
            'confidence_threshold': self.classify_agent.get_confidence_threshold(),
            'capabilities': [
                'Biological relevance detection',
                'Download request identification',
                'Input type classification',
                'Routing decision making'
            ],
            'routing_options': {
                'download': 'High-confidence download requests',
                'knowledge_search': 'Biological research queries (future)',
                'end': 'General conversation or low-confidence classifications'
            }
        }
