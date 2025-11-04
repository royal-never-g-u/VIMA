#!/usr/bin/env python3
"""
Analysisclassdefandtaskhint
"""

# defAnalysisclassDictionary
ANALYSIS_TYPES = {
1: "Flux Balance Analysis (FBA)",
2: "Gene Knockout Analysis",
3: "Phenotype Prediction",
4: "Pathway Analysis",
5: "Evolutionary Analysis",
6: "Constraint-Based Analysis"
}

# taskhintdescriptionword
TASK_PROMPT = """
pleaseBased onprovidenetworkModelData，execAnalysistask：

1. **Flux Balance Analysis (FBA)**:
 - Analysisnetwork
 - calculatecondition
 - Keyand

 2. **Gene Knockout Analysis**:
 -
 - andnot
 - Analysis

 3. **Phenotype Prediction**:
 - notenvironmentcondition
 - Analysisconstraint
 -

 4. **Pathway Analysis**:
 - Key
 - Analysisandimportant
 - functionality

 5. **Evolutionary Analysis**:
 - Analysisnetwork
 - comparenot
 - and

 6. **Constraint-Based Analysis**:
 - conditionnetworkAnalysis
 - environmentconstraintand
 - optimizationnetworkperformance

    Based on Model and user requirements, select Analysis type and provide comprehensive Analysis Result with visualization.
    """

# Get Analysis type description Function
def get_analysis_type_description(analysis_id: int) -> str:
    """
    Get Analysis type description based on Analysis ID
    
    Args:
        analysis_id (int): Analysis type ID (1-6)
    
    Returns:
        str: Analysis type description, return None if ID not valid
    """
    return ANALYSIS_TYPES.get(analysis_id)

# Get all Analysis types Function
def get_all_analysis_types() -> dict:
    """
    Get all Analysis types
    
    Returns:
        dict: All Analysis types dictionary
    """
    return ANALYSIS_TYPES.copy()

# Validate Analysis ID Function
def is_valid_analysis_id(analysis_id: int) -> bool:
    """
    Validate if Analysis ID is valid
    
    Args:
        analysis_id (int): Analysis ID to validate
    
    Returns:
        bool: True if ID is valid, False otherwise
    """
    return analysis_id in ANALYSIS_TYPES

# Get task prompt Function
def get_task_prompt() -> str:
    """
    Get task description prompt
    
    Returns:
        str: Task description prompt
    """
    return TASK_PROMPT

# Example usage
if __name__ == "__main__":
    print("=== Analysis Types Dictionary ===")
    for key, value in ANALYSIS_TYPES.items():
        print(f"{key}: {value}")
    
    print("\n=== Task Prompt ===")
    print(TASK_PROMPT)
    
    print("\n=== Function Test ===")
    print(f"Analysis type 1 description: {get_analysis_type_description(1)}")
    print(f"Analysis type 7 is valid: {is_valid_analysis_id(7)}")
    print(f"Analysis type 3 is valid: {is_valid_analysis_id(3)}")
