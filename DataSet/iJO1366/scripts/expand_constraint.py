#!/usr/bin/env python3
"""
Expand Constraint-Based entries from iJO1366 Table 1
Extract condition comparisons from experimental screen data
"""

import pandas as pd
import json
from pathlib import Path

def extract_additional_constraint_entries():
    """Extract constraint-based entries from Table 1 experimental conditions"""
    
    entries = []
    entry_counter = 4  # Continue from existing CA_001-003
    
    # Define condition comparisons based on Table 1 experimental design
    # From paper: tested on glucose/lactate/succinate with aerobic/anaerobic
    
    comparisons = [
        {
            "id": f"{entry_counter:03d}",
            "cond1": "glucose aerobic",
            "cond2": "lactate aerobic",
            "param": "carbon_source",
            "description": "comparing glucose versus lactate as carbon source under aerobic conditions",
            "interpretation": "Different carbon sources require different metabolic pathways. Lactate requires gluconeogenesis and TCA cycle, while glucose uses glycolysis directly."
        },
        {
            "id": f"{entry_counter+1:03d}",
            "cond1": "glucose aerobic",
            "cond2": "succinate aerobic",
            "param": "carbon_source",
            "description": "comparing glucose versus succinate as carbon source under aerobic conditions",
            "interpretation": "Succinate as sole carbon source requires TCA cycle and gluconeogenesis for growth, while glucose metabolism proceeds through glycolysis."
        },
        {
            "id": f"{entry_counter+2:03d}",
            "cond1": "lactate aerobic",
            "cond2": "succinate aerobic",
            "param": "carbon_source",
            "description": "comparing lactate versus succinate as non-fermentable carbon sources under aerobic conditions",
            "interpretation": "Both require respiratory metabolism. Different entry points into central metabolism affect growth rates and flux distributions."
        },
        {
            "id": f"{entry_counter+3:03d}",
            "cond1": "glucose aerobic",
            "cond2": "glucose anaerobic",
            "param": "oxygen_availability",
            "description": "comparing aerobic versus anaerobic growth on glucose minimal medium",
            "interpretation": "Anaerobic growth switches from respiration to fermentation, significantly reducing ATP yield and growth rate."
        },
        {
            "id": f"{entry_counter+4:03d}",
            "cond1": "lactate aerobic",
            "cond2": "glucose anaerobic",
            "param": "carbon_source_and_oxygen",
            "description": "comparing respiratory growth on lactate (aerobic) versus fermentative growth on glucose (anaerobic)",
            "interpretation": "Lactate requires oxygen for utilization via TCA cycle, while glucose can be fermented anaerobically producing ethanol."
        },
    ]
    
    for comp in comparisons:
        entry = {
            "entry_id": f"iJO1366_CA_{comp['id']}",
            "experiment_type": "ConstraintBasedAnalysis",
            "task_description": f"Analyze the metabolic response of Escherichia coli K-12 MG1655 when {comp['description']} using constraint-based analysis.",
            "experimental_setup": {
                "description": f"E. coli K-12 MG1655 cultured under different conditions as tested in experimental phenotype screen. Condition 1: {comp['cond1']}. Condition 2: {comp['cond2']}. Metabolic constraints and flux distributions are compared between conditions.",
                "organism": "Escherichia coli",
                "strain": "K-12 MG1655",
                "carbon_source": "varies",
                "oxygen_availability": "varies",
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
                    "constraint_parameter": comp['param'],
                    "condition_1": comp['cond1'],
                    "condition_2": comp['cond2']
                }
            },
            "expected_results": {
                "result_type": "constraint_effect",
                "value": {
                    "conditions_tested": [comp['cond1'], comp['cond2']],
                    "parameter_varied": comp['param']
                },
                "interpretation": f"Comparison of {comp['cond1']} versus {comp['cond2']} conditions. {comp['interpretation']} Both conditions were tested in the experimental phenotype screen reported in Supplementary Table 1."
            },
            "source": {
                "type": "literature",
                "reference": "Orth JD et al. (2011) Molecular Systems Biology 7:535",
                "data_file": "Supplementary Table 1 - Multiple experimental conditions tested in phenotype screen"
            }
        }
        entries.append(entry)
    
    return entries

def save_new_entries(entries):
    """Append new entries to existing constraint entries"""
    ca_path = Path(__file__).parent.parent / "dataset" / "constraint_entries.json"
    
    # Load existing
    with open(ca_path, 'r') as f:
        existing = json.load(f)
    
    # Append new entries
    all_entries = existing + entries
    
    # Save combined
    with open(ca_path, 'w', encoding='utf-8') as f:
        json.dump(all_entries, f, indent=2, ensure_ascii=False)
    
    print(f"Added {len(entries)} new Constraint-Based entries")
    print(f"Total Constraint-Based entries now: {len(all_entries)}")

if __name__ == "__main__":
    entries = extract_additional_constraint_entries()
    save_new_entries(entries)

