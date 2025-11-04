"""
Common types and constants for BioLLM
Minimal version for testing - only essential definitions
"""

from typing import Dict, List, Any, Optional
from enum import Enum

# Classification results
CLASSIFY_RESULTS = {
    0: "Unknown",
    1: "FBA",
    2: "GeneKnockout", 
    3: "Other"
}

# Judge prompt types
JUDGE_PROMPT_TYPES = {
    1: "analyse",
    2: "download",
    3: "other"
}

# Pathway keywords
PATHWAY_KEYWORDS = {
    "glycolysis": ["glucose", "pyruvate"],
    "tca": ["citrate", "succinate"],
    "default": []
}

def get_classify_result_name(classify_id: int) -> str:
    """Get classification result name"""
    return CLASSIFY_RESULTS.get(classify_id, "Unknown")

def get_judge_prompt_file_path(judge_type: str) -> str:
    """Get judge prompt file path"""
    base_path = "BioLLM/Agent Prompts/System Prompts"
    if judge_type in JUDGE_PROMPT_TYPES:
        return f"{base_path}/{judge_type}.txt"
    return ""

def is_valid_judge_id(judge_id: int) -> bool:
    """Check if judge ID is valid"""
    return 0 <= judge_id < len(JUDGE_PROMPT_TYPES)

def get_pathway_keywords(pathway_name: str = None) -> Any:
    """Get pathway keywords"""
    if pathway_name:
        return PATHWAY_KEYWORDS.get(pathway_name, [])
    return PATHWAY_KEYWORDS

def get_default_parameters() -> Dict[str, Any]:
    """Get default analysis parameters"""
    return {
        "temperature": 37.0,
        "ph": 7.0,
        "medium": "minimal"
    }

# Export commonly used items
__all__ = [
    'CLASSIFY_RESULTS',
    'JUDGE_PROMPT_TYPES', 
    'PATHWAY_KEYWORDS',
    'get_classify_result_name',
    'get_judge_prompt_file_path',
    'is_valid_judge_id',
    'get_pathway_keywords',
    'get_default_parameters'
]
