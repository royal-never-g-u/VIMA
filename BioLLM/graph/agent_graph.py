"""
Main Agent Graph for BioLLM Agent System
Implements the LangGraph workflow with proper node sequencing and routing
"""

import os
import sys
from typing import Dict, Any, Optional
from langgraph.graph import StateGraph, END

# Add project root to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

from graph.state import AgentState, create_initial_state
from graph.nodes import SimpleAgentNode, ClassifyNode, DownloadNode, RouterNode, AnalyseNode
from graph.nodes.experiment_node import ExperimentNode
from agent.memory import SimpleMemory


class BioLLMAgentGraph:
    """
    BioLLM Agent Graph - Main orchestrator for agent workflow
    
    This class manages the complete agent workflow:
    1. User input -> Simple Agent (RAG + Table Filling Prompt)
    2. Simple Agent -> Classify Node (determine input type)
    3. Classify Node -> Router/Specialized Nodes (based on classification)
    4. Final response compilation and delivery
    """
    
    def __init__(self):
        """
        Initialize the BioLLM Agent Graph with all nodes and routing logic
        """
        print("🏗️ Initializing BioLLM Agent Graph...")
        
        # Initialize memory system for conversation history
        self.memory = SimpleMemory()
        
        # Initialize all nodes
        self.simple_agent_node = SimpleAgentNode()
        self.classify_node = ClassifyNode()
        self.download_node = DownloadNode()
        self.analyse_node = AnalyseNode()
        self.experiment_node = ExperimentNode()
        self.router_node = RouterNode()
        
        # Build the graph
        self.graph = self._build_graph()
        
        print("✅ BioLLM Agent Graph initialized successfully")
        print(f"📊 Graph nodes: {len(self.graph.nodes)} nodes configured")
    
    def _build_graph(self):
        """
        Build the LangGraph with proper node connections and routing
        
        Returns:
            Compiled LangGraph ready for execution
        """
        print("🔧 Building agent graph structure...")
        
        # Create the state graph
        workflow = StateGraph(AgentState)
        
        # Add all nodes to the graph
        workflow.add_node("simple_agent", self.simple_agent_node)
        workflow.add_node("classify", self.classify_node)
        workflow.add_node("download", self.download_node)
        workflow.add_node("analyse", self.analyse_node)
        workflow.add_node("experiment", self.experiment_node)
        workflow.add_node("router", self.router_node)
        
        # Define the workflow edges
        # 1. Always start with Simple Agent (default entry point)
        workflow.set_entry_point("simple_agent")
        
        # 2. Simple Agent always goes to Classify Node
        workflow.add_edge("simple_agent", "classify")
        
        # 3. Classify Node routes based on classification results
        workflow.add_conditional_edges(
            "classify",
            self._classify_router,  # Router function
            {
                "download": "download",      # High-confidence download requests
                "analyse": "analyse",        # High-confidence analyse requests
                "experiment": "experiment",  # High-confidence experiment requests
                "end": END,                  # General conversation or low confidence
                "router": "router"           # Complex routing (future use)
            }
        )
        
        # 4. Download Node always ends after completion
        workflow.add_edge("download", END)
        
        # 5. Analyse Node always ends after completion
        workflow.add_edge("analyse", END)
        
        # 6. Experiment Node always ends after completion
        workflow.add_edge("experiment", END)
        
        # 6. Router Node can route to various specialized nodes (future expansion)
        workflow.add_conditional_edges(
            "router",
            self._router_decision,
            {
                "download": "download",
                "analyse": "analyse",
                "end": END
            }
        )
        
        # Compile the graph
        compiled_graph = workflow.compile()
        
        print("✅ Agent graph structure built successfully")
        return compiled_graph
    
    def _classify_router(self, state: AgentState) -> str:
        """
        Router function for Classify Node output
        Determines next step based on classification results
        
        Args:
            state: Current agent state with classification results
            
        Returns:
            Next node name or "end"
        """
        try:
            # Get classification results
            classification_result = state.get("classification_result", {})
            
            # Get the classification and recommended routing
            classification = classification_result.get("classification", 0)
            recommended_node = classification_result.get("recommended_node", "end")
            judge_type = classification_result.get("judge_type", "Unknown")
            
            print(f"ROUTING: Classification: {classification} ({judge_type})")
            print(f"ROUTING: Recommended node: {recommended_node}")
            
            # Route based on classification
            if classification == 1:  # Analyse
                print("ROUTING: Classify Router: Routing to analyse node")
                return "analyse"
            elif classification == 2:  # Download
                print("ROUTING: Classify Router: Routing to download node")
                return "download"
            elif classification == 3:  # Experiment
                print("ROUTING: Classify Router: Routing to experiment node")
                return "experiment"
            else:  # No match (0) or invalid
                print("ROUTING: Classify Router: No match or general conversation - ending with Simple Agent response")
                return "end"
            
        except Exception as e:
            print(f"ERROR: Error in classify router: {e}")
            return "end"
    
    def _router_decision(self, state: AgentState) -> str:
        """
        Router function for Router Node output
        Handles complex routing decisions (future expansion)
        
        Args:
            state: Current agent state with routing decisions
            
        Returns:
            Next node name or "end"
        """
        try:
            # Get next node from state (set by Router Node)
            next_node = state.get("next_node", "end")
            
            # Map internal routing to actual graph nodes
            node_mapping = {
                "download": "download",
                "end": "end",
                "knowledge_search": "end"  # Future: dedicated knowledge search node
            }
            
            result = node_mapping.get(next_node, "end")
            print(f"🎯 Router Decision: {next_node} -> {result}")
            return result
            
        except Exception as e:
            print(f"❌ Error in router decision: {e}")
            return "end"
    
    def _prepare_final_response(self, state: AgentState) -> str:
        """
        Prepare the final response for the user
        Combines all processing results into a coherent response
        
        Args:
            state: Final agent state after processing
            
        Returns:
            Final formatted response string
        """
        # Check if we have a final response from specialized nodes
        final_response = state.get("final_response")
        if final_response and final_response.strip():
            print("Using final_response from specialized nodes")
            return final_response
        
        # Check for specialized node responses (analyse, experiment, download)
        specialized_response = state.get("response", "")
        
        # Debug: Print response information
        print(f"🔍 DEBUG: specialized_response length: {len(specialized_response)}")
        print(f"🔍 DEBUG: specialized_response preview: {specialized_response[:100] if specialized_response else 'EMPTY'}...")
        print(f"🔍 DEBUG: specialized_response.strip() length: {len(specialized_response.strip()) if specialized_response else 0}")
        
        # Also check if we have analysis_results or experiment_results, indicating specialized processing
        analysis_results = state.get("analysis_results")
        experiment_results = state.get("experiment_results")
        has_analysis_results = bool(analysis_results and analysis_results.get("success"))
        has_experiment_results = bool(experiment_results and experiment_results.get("success"))
        
        if (specialized_response and specialized_response.strip()) or has_analysis_results or has_experiment_results:
            if specialized_response and specialized_response.strip():
                print("Using specialized node response (analyse/experiment/download)")
                return specialized_response
            elif has_analysis_results and not (specialized_response and specialized_response.strip()):
                print("Using analysis results as response (no specialized response available)")
                # Check if this is an analyse node result without LLM report
                file_count = len(analysis_results.get("generated_files", []))
                model_name = analysis_results.get("model_name", "Unknown")
                
                # If we have analysis results but no LLM report, this indicates an error
                return f"""# ❌ Analysis Report Generation Error

**Model**: {model_name}
**Files Generated**: {file_count}
**Status**: ⚠️ Analysis completed but LLM report generation failed

## Error Details

The metabolic model analysis was executed successfully and generated {file_count} visualization files, but the LLM failed to generate the detailed analysis report. This could be due to:

- **LLM API Error**: OpenAI API request failed or timed out
- **Prompt Processing Error**: The analysis data could not be processed by the LLM
- **Response Parsing Error**: The LLM response could not be parsed correctly
- **System Resource Issue**: Insufficient resources for LLM processing

## Generated Files

{file_count} analysis files were successfully created:
- Visualization charts (PNG format)
- Analysis data files
- Model-specific results

## Next Steps

1. **Check System Logs**: Review the terminal output for detailed error information
2. **Retry Analysis**: Try running the analysis again
3. **Contact Support**: If the issue persists, contact system administrators

*Analysis performed by the specialized Analyse Agent - Report generation failed.*"""
            elif has_experiment_results:
                print("Using experiment results as response (no specialized response available)")
                # Generate response from experiment results if no explicit response
                # Extract generated_files from nested analysis_results structure
                analysis_results_data = experiment_results.get("analysis_results", {})
                file_count = len(analysis_results_data.get("generated_files", []))
                model_name = experiment_results.get("model_name", "Unknown")
                
                # If we have experiment results but no report, this indicates an error
                return f"""# ❌ Experiment Report Generation Error

**Model**: {model_name}
**Files Generated**: {file_count}
**Status**: ⚠️ Experiment completed but LLM report generation failed

## Error Details

The experiment was executed successfully and generated {file_count} result files, but the LLM failed to generate the detailed experiment report. This could be due to:

- **LLM API Error**: OpenAI API request failed or timed out
- **Prompt Processing Error**: The experiment data could not be processed by the LLM
- **Response Parsing Error**: The LLM response could not be parsed correctly
- **System Resource Issue**: Insufficient resources for LLM processing

## Generated Files

{file_count} result files were successfully created:
- Visualization charts (PNG format)
- Experiment data files
- Model-specific results

## Next Steps

1. **Check System Logs**: Review the terminal output for detailed error information
2. **Retry Experiment**: Try running the experiment again
3. **Contact Support**: If the issue persists, contact system administrators

*Experiment performed by the specialized Experiment Agent - Report generation failed.*"""
        
        # Otherwise, use Simple Agent response
        llm_response = state.get("llm_response", "")
        if llm_response:
            print("Using Simple Agent response")
            return llm_response
        
        # Fallback response
        return "I apologize, but I encountered an issue processing your request. Please try again."
    
    def invoke(self, user_input: str, conversation_history: Optional[list] = None) -> Dict[str, Any]:
        """
        Execute the complete agent workflow for user input
        
        Args:
            user_input: User's input message
            conversation_history: Previous conversation history
            
        Returns:
            Dictionary containing response and processing information
        """
        try:
            print(f"🚀 Starting agent workflow for: '{user_input[:100]}...'")
            
            # Create initial state
            if conversation_history is None:
                conversation_history = self.memory.get_recent_history(3)
            
            initial_state = create_initial_state(user_input, conversation_history)
            
            # Execute the graph
            print("⚙️ Executing agent graph...")
            final_state = self.graph.invoke(initial_state)
            
            # Debug: Check final state contents
            print(f"DEBUG: Final state keys: {list(final_state.keys())}")
            print(f"DEBUG: response in final_state: {'response' in final_state}")
            if 'response' in final_state:
                response_value = final_state.get('response', '')
                print(f"DEBUG: response length: {len(response_value)}")
                print(f"DEBUG: response preview: {response_value[:100] if response_value else 'EMPTY'}...")
            else:
                print("DEBUG: response key not found in final_state")
            
            print(f"DEBUG: analysis_results in final_state: {'analysis_results' in final_state}")
            if 'analysis_results' in final_state:
                analysis_results = final_state.get('analysis_results')
                print(f"DEBUG: analysis_results content: {analysis_results}")
                if analysis_results is not None:
                    print(f"DEBUG: analysis_results success: {analysis_results.get('success', False)}")
                    print(f"DEBUG: analysis_results generated_files: {len(analysis_results.get('generated_files', []))}")
                else:
                    print("DEBUG: analysis_results is None")
            
            # Prepare final response
            final_response = self._prepare_final_response(final_state)
            
            # Update memory with the conversation
            self.memory.add(user_input, final_response)
            
            # Prepare result dictionary - use the prepared final_response
            result_final_response = final_response
            
            result = {
                "response": final_response,
                "final_response": result_final_response,  # Include final_response for specialized nodes
                "success": True,
                "processing_steps": final_state.get("processing_steps", []),
                "classification_result": final_state.get("classification_result"),
                "download_result": final_state.get("download_result"),
                "analysis_results": final_state.get("analysis_results", {}),
                "experiment_results": final_state.get("experiment_results", {}),
                "errors": final_state.get("errors", []),
                "warnings": final_state.get("warnings", []),
                "metadata": final_state.get("response_metadata", {})
            }
            
            print("✅ Agent workflow completed successfully")
            print(f"📝 Processing steps: {len(result['processing_steps'])}")
            print(f"⚠️ Warnings: {len(result['warnings'])}")
            print(f"❌ Errors: {len(result['errors'])}")
            
            return result
            
        except Exception as e:
            error_msg = f"Error in agent workflow: {str(e)}"
            print(f"❌ {error_msg}")
            
            # Return error response
            return {
                "response": f"I apologize, but I encountered an error processing your request: {str(e)}",
                "success": False,
                "error": error_msg,
                "processing_steps": [],
                "errors": [error_msg],
                "warnings": [],
                "metadata": {"error_occurred": True}
            }
    
    def get_conversation_history(self) -> list:
        """
        Get current conversation history
        
        Returns:
            List of conversation records
        """
        return self.memory.get_history()
    
    def clear_conversation_history(self) -> None:
        """
        Clear conversation history
        """
        self.memory.clear_history()
        print("🧹 Conversation history cleared")
    
    def get_graph_info(self) -> Dict[str, Any]:
        """
        Get information about the graph structure and nodes
        
        Returns:
            Dictionary containing graph information
        """
        return {
            "graph_type": "BioLLM Agent Graph",
            "total_nodes": len(self.graph.nodes) if hasattr(self.graph, 'nodes') else 4,
            "entry_point": "simple_agent",
            "node_capabilities": {
                "simple_agent": self.simple_agent_node.get_node_info(),
                "classify": self.classify_node.get_node_info(),
                "download": self.download_node.get_node_info(),
                "router": self.router_node.get_node_info()
            },
            "workflow_description": [
                "1. User input -> Simple Agent (RAG + Table Filling Prompt)",
                "2. Simple Agent -> Classify Node (input type classification)",
                "3. Classify Node -> Conditional routing to specialized nodes",
                "4. Specialized processing (Download, etc.) or direct response",
                "5. Final response compilation and delivery"
            ],
            "memory_system": {
                "type": "SimpleMemory",
                "conversation_count": self.memory.get_conversation_count(),
                "has_history": self.memory.has_history()
            }
        }


def create_agent_graph() -> BioLLMAgentGraph:
    """
    Factory function to create a new BioLLM Agent Graph instance
    
    Returns:
        Configured BioLLMAgentGraph ready for use
    """
    return BioLLMAgentGraph()
