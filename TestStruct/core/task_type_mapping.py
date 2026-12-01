#!/usr/bin/env python3
"""
Task Type Mapping Configuration

Maps Dataset experiment types to BioLLM system task_type integers.
This is the single source of truth for task type mapping.
"""

# Dataset experiment type → BioLLM task_type mapping
DATASET_TO_BIOLLM_TASK_TYPE = {
    "FBA": 1,
    "GeneKnockout": 2,
    "PhenotypePrediction": 3,
    "PathwayAnalysis": 4,
    "ConstraintBasedAnalysis": 6,
}

# BioLLM task_type definitions
BIOLLM_TASK_TYPES = {
    1: "Flux Balance Analysis (FBA)",
    2: "Gene Knockout Analysis",
    3: "Phenotype Prediction",
    4: "Pathway Analysis",
    5: "Evolutionary Analysis",  # Not in dataset
    6: "Constraint-Based Analysis"
}

# Keywords to detect task type from CoreTable Section 1
TASK_TYPE_KEYWORDS = {
    1: ['FBA', 'Flux Balance Analysis', 'flux balance'],
    2: ['Gene Knockout', 'Gene Deletion', 'gene knockout', 'gene deletion', 'knockout analysis'],
    3: ['Phenotype Prediction', 'phenotype prediction', 'phenotype analysis'],
    4: ['Pathway Analysis', 'pathway analysis', 'metabolic pathway'],
    5: ['Evolutionary Analysis', 'evolutionary analysis', 'evolution'],
    6: ['Constraint-Based Analysis', 'Constraint Based Analysis', 'constraint-based', 'constraint based']
}

# Reverse mapping: task_type → Dataset experiment type
BIOLLM_TO_DATASET_TASK_TYPE = {
    1: "FBA",
    2: "GeneKnockout",
    3: "PhenotypePrediction",
    4: "PathwayAnalysis",
    6: "ConstraintBasedAnalysis"
}


def get_biollm_task_type(dataset_type: str) -> int:
    """
    Get BioLLM task_type from dataset experiment type.
    
    Args:
        dataset_type: Dataset experiment type (e.g., "FBA", "GeneKnockout")
        
    Returns:
        BioLLM task_type integer (1-6)
        
    Raises:
        ValueError: If dataset_type is not recognized
    """
    if dataset_type not in DATASET_TO_BIOLLM_TASK_TYPE:
        raise ValueError(f"Unknown dataset type: {dataset_type}. Valid types: {list(DATASET_TO_BIOLLM_TASK_TYPE.keys())}")
    return DATASET_TO_BIOLLM_TASK_TYPE[dataset_type]


def get_dataset_type(biollm_task_type: int) -> str:
    """
    Get dataset experiment type from BioLLM task_type.
    
    Args:
        biollm_task_type: BioLLM task_type integer (1-6)
        
    Returns:
        Dataset experiment type string
        
    Raises:
        ValueError: If task_type is not in dataset
    """
    if biollm_task_type not in BIOLLM_TO_DATASET_TASK_TYPE:
        raise ValueError(f"Task type {biollm_task_type} not in dataset. Valid: {list(BIOLLM_TO_DATASET_TASK_TYPE.keys())}")
    return BIOLLM_TO_DATASET_TASK_TYPE[biollm_task_type]


def get_task_type_name(task_type: int) -> str:
    """
    Get human-readable name for task type.
    
    Args:
        task_type: BioLLM task_type integer
        
    Returns:
        Human-readable task type name
    """
    return BIOLLM_TASK_TYPES.get(task_type, f"Unknown Task Type {task_type}")


def validate_mapping(dataset_type: str, parsed_task_type: int) -> bool:
    """
    Validate that parsed task_type matches expected task_type for dataset type.
    
    Args:
        dataset_type: Dataset experiment type
        parsed_task_type: Task type parsed from CoreTable
        
    Returns:
        True if mapping is correct, False otherwise
    """
    expected = get_biollm_task_type(dataset_type)
    return expected == parsed_task_type


if __name__ == "__main__":
    print("Task Type Mapping Configuration")
    print("=" * 60)
    
    print("\nDataset → BioLLM Mapping:")
    for dataset_type, task_type in DATASET_TO_BIOLLM_TASK_TYPE.items():
        task_name = BIOLLM_TASK_TYPES[task_type]
        print(f"  {dataset_type:25} → {task_type} ({task_name})")
    
    print("\nBioLLM Task Types:")
    for task_type, name in BIOLLM_TASK_TYPES.items():
        has_dataset = "✓" if task_type in BIOLLM_TO_DATASET_TASK_TYPE else "✗"
        print(f"  {task_type}: {name:40} [Dataset: {has_dataset}]")
    
    print("\nKeywords for Detection:")
    for task_type, keywords in TASK_TYPE_KEYWORDS.items():
        print(f"  {task_type} ({BIOLLM_TASK_TYPES[task_type]})")
        print(f"     Keywords: {', '.join(keywords)}")

