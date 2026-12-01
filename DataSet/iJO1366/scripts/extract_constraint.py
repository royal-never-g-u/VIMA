#!/usr/bin/env python3
"""
Extract Constraint-Based Analysis entries
Based on experimental conditions from Table 1 (different media conditions)
"""

import json
from pathlib import Path

def extract_constraint_entries():
    """Extract constraint-based analysis entries"""
    
    entries = [
        {
            "id": "001",
            "description": "Analyze effects of oxygen availability on E. coli growth comparing aerobic vs anaerobic conditions on glucose minimal medium",
            "condition": "oxygen limitation",
            "baseline": "aerobic",
            "test": "anaerobic",
            "parameter": "oxygen_availability"
        },
        {
            "id": "002",
            "description": "Analyze effects of carbon source comparing glucose vs lactate on aerobic minimal medium",
            "condition": "carbon source variation",
            "baseline": "glucose",
            "test": "lactate",
            "parameter": "carbon_source"
        },
        {
            "id": "003",
            "description": "Analyze effects of carbon source comparing glucose vs succinate on aerobic minimal medium",
            "condition": "carbon source variation",
            "baseline": "glucose",
            "test": "succinate",
            "parameter": "carbon_source"
        }
    ]
    
    result_entries = []
    
    for c in entries:
        entry = {
            "entry_id": f"iJO1366_CA_{c['id']}",
            "experiment_type": "ConstraintBasedAnalysis",
            "task_description": c["description"] + ".",
            "experimental_setup": {
                "description": f"E. coli K-12 MG1655 cultured under different conditions to analyze metabolic response. Comparing {c['baseline']} (baseline) vs {c['test']} (test condition) for {c['condition']}.",
                "organism": "Escherichia coli",
                "strain": "K-12 MG1655",
                "carbon_source": "glucose",
                "oxygen_availability": "aerobic",
                "medium_type": "minimal",
                "temperature": 37,
                "uptake_constraints": {},
                "gene_knockouts": []
            },
            "model": {
                "name": "iJO1366",
                "organism": "Escherichia coli K-12 MG1655",
                "genes_count": 1366,
                "reactions_count": 2583,
                "metabolites_count": 1805
            },
            "computational_parameters": {
                "objective": "maximize biomass production",
                "objective_function": "BIOMASS_Ec_iJO1366_core_53p95M",
                "optimization_method": "FBA",
                "constraints": {},
                "parameters": {
                    "constraint_parameter": c["parameter"],
                    "baseline_value": c["baseline"],
                    "test_value": c["test"]
                }
            },
            "expected_results": {
                "result_type": "constraint_effect",
                "value": {
                    "expected_direction": "decrease" if c["id"] in ["001", "003"] else "varies"
                },
                "interpretation": f"Changing {c['parameter']} from {c['baseline']} to {c['test']} affects growth rate and metabolic flux distribution."
            },
            "source": {
                "type": "literature",
                "reference": "Orth JD et al. (2011) Molecular Systems Biology 7:535",
                "data_file": "Supplementary Table 1 - Experimental conditions tested"
            }
        }
        result_entries.append(entry)
    
    return result_entries

def save_entries(entries):
    """Save entries to JSON file"""
    output_path = Path(__file__).parent.parent / "dataset" / "constraint_entries.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(entries)} constraint entries")

if __name__ == "__main__":
    entries = extract_constraint_entries()
    save_entries(entries)

