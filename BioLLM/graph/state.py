"""
State definition for BioLLM Agent Graph
Defines the data structure that flows through the LangGraph nodes
"""

from typing import Dict, Any, List, Optional, TypedDict
from dataclasses import dataclass, field


class AgentState(TypedDict):
    """
    State object that flows through the LangGraph
    Contains all information needed for agent processing and routing
    """
    
    # Input and processing
    user_input: str                          # Original user input
    enhanced_input: Optional[str]            # RAG-enhanced input
    
    # Simple Agent results
    llm_response: Optional[str]              # LLM response from Simple Agent
    core_table_info: Optional[Dict[str, Any]] # Extracted core table information
    
    # Classification results
    classification_result: Optional[Dict[str, Any]]  # Results from Classify Agent
    should_classify: bool                    # Flag to trigger classification
    
    # Routing decisions
    next_node: Optional[str]                 # Next node to execute
    routing_confidence: Optional[float]      # Confidence in routing decision
    
    # Agent-specific results
    download_result: Optional[Dict[str, Any]]  # Results from Download Agent
    analysis_results: Optional[Dict[str, Any]]  # Results from Analyse Agent
    experiment_results: Optional[Dict[str, Any]]  # Results from Experiment Agent
    rag_search_result: Optional[Dict[str, Any]]  # RAG search results
    
    # Memory and context
    conversation_history: List[Dict[str, str]]  # Previous conversation turns
    memory_context: Optional[str]            # Formatted memory context
    
    # System status
    errors: List[str]                        # Any errors encountered
    warnings: List[str]                      # Any warnings generated
    processing_steps: List[str]              # Log of processing steps
    
    # Final output
    final_response: Optional[str]            # Final response to user
    response_metadata: Optional[Dict[str, Any]]  # Additional response metadata


@dataclass
class ProcessingStep:
    """
    Represents a single processing step in the agent workflow
    Used for debugging and transparency
    """
    step_name: str
    node_name: str
    timestamp: str
    input_data: Dict[str, Any] = field(default_factory=dict)
    output_data: Dict[str, Any] = field(default_factory=dict)
    success: bool = True
    error_message: Optional[str] = None
    execution_time: Optional[float] = None


def create_initial_state(user_input: str, conversation_history: Optional[List[Dict[str, str]]] = None) -> AgentState:
    """
    Create initial state for agent processing
    
    Args:
        user_input: User's input message
        conversation_history: Previous conversation history
        
    Returns:
        Initial AgentState for processing
    """
    return AgentState(
        user_input=user_input,
        enhanced_input=None,
        llm_response=None,
        core_table_info=None,
        classification_result=None,
        should_classify=True,  # Always classify after Simple Agent
        next_node=None,
        routing_confidence=None,
        download_result=None,
        analysis_results=None,
        experiment_results=None,
        rag_search_result=None,
        conversation_history=conversation_history or [],
        memory_context=None,
        errors=[],
        warnings=[],
        processing_steps=[],
        final_response=None,
        response_metadata=None
    )


def add_processing_step(state: AgentState, step: ProcessingStep) -> AgentState:
    """
    Add a processing step to the state
    
    Args:
        state: Current agent state
        step: Processing step to add
        
    Returns:
        Updated state with new processing step
    """
    state["processing_steps"].append(f"{step.node_name}: {step.step_name}")
    return state


def add_error(state: AgentState, error_message: str, node_name: str = "unknown") -> AgentState:
    """
    Add an error to the state
    
    Args:
        state: Current agent state
        error_message: Error message to add
        node_name: Name of node where error occurred
        
    Returns:
        Updated state with new error
    """
    state["errors"].append(f"{node_name}: {error_message}")
    return state


def add_warning(state: AgentState, warning_message: str, node_name: str = "unknown") -> AgentState:
    """
    Add a warning to the state
    
    Args:
        state: Current agent state
        warning_message: Warning message to add
        node_name: Name of node where warning occurred
        
    Returns:
        Updated state with new warning
    """
    state["warnings"].append(f"{node_name}: {warning_message}")
    return state


def is_processing_complete(state: AgentState) -> bool:
    """
    Check if processing is complete and ready for final response
    
    Args:
        state: Current agent state
        
    Returns:
        True if processing is complete, False otherwise
    """
    return state.get("final_response") is not None or state.get("next_node") == "end"


def get_state_summary(state: AgentState) -> Dict[str, Any]:
    """
    Get a summary of current state for debugging
    
    Args:
        state: Current agent state
        
    Returns:
        Dictionary containing state summary
    """
    return {
        "has_user_input": bool(state.get("user_input")),
        "has_llm_response": bool(state.get("llm_response")),
        "has_classification": bool(state.get("classification_result")),
        "next_node": state.get("next_node"),
        "routing_confidence": state.get("routing_confidence"),
        "has_final_response": bool(state.get("final_response")),
        "error_count": len(state.get("errors", [])),
        "warning_count": len(state.get("warnings", [])),
        "processing_steps": len(state.get("processing_steps", []))
    }
