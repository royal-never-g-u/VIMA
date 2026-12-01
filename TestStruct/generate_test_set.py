#!/usr/bin/env python3
"""
Generate Test Set for BioLLM Evaluation

This script generates a test set by converting dataset entries into natural language
text inputs using the TextGenerator class. The generated test set maintains mapping
to original dataset entries for validation purposes.
"""

import json
import sys
from pathlib import Path

# Add the current directory to Python path to import our modules
sys.path.append(str(Path(__file__).parent))

from core.text_generator import TextGenerator


def generate_test_set():
    """
    Generate test set from selected samples.
    
    Creates a test set with generated text inputs and maintains mapping
    to original dataset entries.
    """
    # Initialize text generator with correct path
    text_generator = TextGenerator(templates_dir="ContributionPrompts")
    
    # Load selected samples
    samples_file = Path("TestSet/selected_samples.json")
    if not samples_file.exists():
        print("Error: selected_samples.json not found. Please run sample selection first.")
        return
    
    with open(samples_file, 'r', encoding='utf-8') as f:
        selected_samples = json.load(f)
    
    # Generate test set
    test_set = {
        "metadata": {
            "name": "BioLLM_Evaluation_TestSet",
            "version": "1.0",
            "description": "Test set for evaluating BioLLM system using generated natural language inputs",
            "generation_date": "2025-01-27",
            "total_entries": 0,
            "by_experiment_type": {}
        },
        "entries": []
    }
    
    entry_counter = 0
    
    # Process each experiment type
    for experiment_type, samples in selected_samples.items():
        print(f"Processing {experiment_type} samples...")
        
        for sample in samples:
            entry_counter += 1
            
            # Generate text input
            try:
                generated_text = text_generator.generate_text(sample)
                
                # Create test entry
                test_entry = {
                    "test_entry_id": f"TEST_{experiment_type}_{entry_counter:03d}",
                    "original_entry_id": sample["entry_id"],
                    "experiment_type": experiment_type,
                    "generated_text_input": generated_text,
                    "original_entry": sample,  # Keep original for reference
                    "expected_results": sample["expected_results"]
                }
                
                test_set["entries"].append(test_entry)
                print(f"  Generated: {test_entry['test_entry_id']}")
                
            except Exception as e:
                print(f"  Error generating text for {sample['entry_id']}: {e}")
                continue
    
    # Update metadata
    test_set["metadata"]["total_entries"] = len(test_set["entries"])
    
    # Count by experiment type
    for entry in test_set["entries"]:
        exp_type = entry["experiment_type"]
        test_set["metadata"]["by_experiment_type"][exp_type] = \
            test_set["metadata"]["by_experiment_type"].get(exp_type, 0) + 1
    
    # Save test set
    output_file = Path("TestSet/generated_test_set.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(test_set, f, indent=2, ensure_ascii=False)
    
    print(f"\nTest set generated successfully!")
    print(f"Total entries: {test_set['metadata']['total_entries']}")
    print(f"By experiment type: {test_set['metadata']['by_experiment_type']}")
    print(f"Saved to: {output_file}")
    
    # Generate sample outputs for verification
    generate_sample_outputs(test_set)


def generate_sample_outputs(test_set):
    """
    Generate sample text outputs for verification.
    
    Args:
        test_set: Generated test set dictionary
    """
    output_dir = Path("TestSet/sample_outputs")
    output_dir.mkdir(exist_ok=True)
    
    # Generate one sample for each experiment type
    for experiment_type in ["FBA", "GeneKnockout", "PhenotypePrediction", 
                           "PathwayAnalysis", "ConstraintBasedAnalysis"]:
        
        # Find first entry of this type
        sample_entry = None
        for entry in test_set["entries"]:
            if entry["experiment_type"] == experiment_type:
                sample_entry = entry
                break
        
        if sample_entry:
            # Save sample output
            sample_file = output_dir / f"{experiment_type}_sample.txt"
            with open(sample_file, 'w', encoding='utf-8') as f:
                f.write(f"Test Entry ID: {sample_entry['test_entry_id']}\n")
                f.write(f"Original Entry ID: {sample_entry['original_entry_id']}\n")
                f.write(f"Experiment Type: {sample_entry['experiment_type']}\n")
                f.write("="*80 + "\n\n")
                f.write("Generated Text Input:\n")
                f.write("-"*40 + "\n")
                f.write(sample_entry['generated_text_input'])
                f.write("\n\n" + "="*80 + "\n")
                f.write("Expected Results:\n")
                f.write("-"*40 + "\n")
                f.write(json.dumps(sample_entry['expected_results'], indent=2))
            
            print(f"Sample output saved: {sample_file}")


if __name__ == "__main__":
    generate_test_set()
