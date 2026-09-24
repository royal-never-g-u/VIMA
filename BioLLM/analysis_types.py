#!/usr/bin/env python3
"""
Analysis type definitions and task prompt helpers.
"""

ANALYSIS_TYPES = {
    1: "Flux Balance Analysis (FBA)",
    2: "Gene Knockout Analysis",
    3: "Phenotype Prediction",
    4: "Pathway Analysis",
    5: "Evolutionary Analysis",
    6: "Constraint-Based Analysis",
}

TASK_PROMPT = """
Based on the provided network model data, execute an analysis task:

1. **Flux Balance Analysis (FBA)**:
   - Analyze metabolic flux distribution
   - Calculate growth under given conditions
   - Identify key fluxes and bottlenecks

2. **Gene Knockout Analysis**:
   - Evaluate gene essentiality
   - Compare wild-type and knockout phenotypes
   - Analyze compensatory pathways

3. **Phenotype Prediction**:
   - Predict growth under different environmental conditions
   - Analyze nutrient and oxygen constraints
   - Rank feasible phenotypes

4. **Pathway Analysis**:
   - Identify key pathway activity
   - Analyze flux through important pathways
   - Assess pathway functionality

5. **Evolutionary Analysis**:
   - Analyze network robustness and adaptation
   - Compare conditions or strains
   - Interpret evolutionary implications

6. **Constraint-Based Analysis**:
   - Sensitivity analysis under varied constraints
   - Environmental constraint effects
   - Optimize network performance

Based on the model and user requirements, select an analysis type and provide
a comprehensive analysis result with visualization.
"""


def get_analysis_type_description(analysis_id: int) -> str:
    """
    Get analysis type description based on analysis ID.

    Args:
        analysis_id: Analysis type ID (1-6)

    Returns:
        Analysis type description, or None if ID is invalid
    """
    return ANALYSIS_TYPES.get(analysis_id)


def get_all_analysis_types() -> dict:
    """Get a copy of all analysis types."""
    return ANALYSIS_TYPES.copy()


def is_valid_analysis_id(analysis_id: int) -> bool:
    """Return True if analysis ID is valid."""
    return analysis_id in ANALYSIS_TYPES


def get_task_prompt() -> str:
    """Get the task description prompt."""
    return TASK_PROMPT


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
