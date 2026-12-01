#!/usr/bin/env python3
"""
Extract Constraint-Based Analysis entries from Yeast 5
Based on aerobic vs anaerobic comparison from paper
"""

import json
from pathlib import Path

def extract_constraint_entries():
    """Extract constraint-based analysis entries"""
    
    entries = [
        {
            "entry_id": "Yeast5_CA_001",
            "experiment_type": "ConstraintBasedAnalysis",
            "task_description": "Analyze the effect of oxygen availability on Saccharomyces cerevisiae growth rate comparing aerobic versus anaerobic conditions on glucose-limited minimal medium.",
            "experimental_setup": {
                "description": "S. cerevisiae cultured on glucose-limited minimal medium. Comparison of aerobic growth (0.09-0.17 1/hr) versus anaerobic growth (0.0-0.02 1/hr) as predicted by Yeast 5 model. Anaerobic growth requires sterol and unsaturated fatty acid supplementation.",
                "organism": "Saccharomyces cerevisiae",
                "strain": "CEN.PK",
                "carbon_source": "glucose",
                "oxygen_availability": "aerobic vs anaerobic",
                "medium_type": "minimal",
                "temperature": 30,
                "uptake_constraints": {},
                "gene_knockouts": []
            },
            "model": {
                "name": "Yeast5",
                "organism": "Saccharomyces cerevisiae",
                "genes_count": 923,
                "reactions_count": 1761,
                "metabolites_count": 1168
            },
            "computational_parameters": {
                "objective": "maximize biomass production",
                "objective_function": "BIOMASS_SC5_notrace",
                "optimization_method": "FBA",
                "constraints": {},
                "parameters": {
                    "constraint_parameter": "oxygen_availability",
                    "baseline_value": "aerobic",
                    "test_value": "anaerobic"
                }
            },
            "expected_results": {
                "result_type": "constraint_effect",
                "value": {
                    "baseline_growth_range": "0.09-0.17 1/hr",
                    "test_growth_range": "0.0-0.02 1/hr",
                    "expected_direction": "decrease"
                },
                "units": "1/hr",
                "interpretation": "Yeast 5 model predicts significant decrease in growth rate when transitioning from aerobic to anaerobic conditions, from 0.09-0.17 1/hr to 0.0-0.02 1/hr, consistent with yeast physiology requiring sterol supplementation for anaerobic growth."
            },
            "source": {
                "type": "literature",
                "reference": "Heavner BD et al. (2012) BMC Systems Biology 6:55",
                "data_file": "Paper Table - Comparison of aerobic and anaerobic flux predictions"
            }
        },
        {
            "entry_id": "Yeast5_CA_002",
            "experiment_type": "ConstraintBasedAnalysis",
            "task_description": "Analyze the effect of oxygen availability on glycolytic flux in Saccharomyces cerevisiae comparing aerobic versus anaerobic conditions.",
            "experimental_setup": {
                "description": "S. cerevisiae under glucose-limited conditions. Glycolytic flux increases from 0.89-1.33 (aerobic) to 1.85 (anaerobic) as oxygen becomes unavailable, demonstrating the Crabtree effect.",
                "organism": "Saccharomyces cerevisiae",
                "strain": "CEN.PK",
                "carbon_source": "glucose",
                "oxygen_availability": "aerobic vs anaerobic",
                "medium_type": "minimal",
                "temperature": 30,
                "uptake_constraints": {},
                "gene_knockouts": []
            },
            "model": {
                "name": "Yeast5",
                "organism": "Saccharomyces cerevisiae",
                "genes_count": 923,
                "reactions_count": 1761,
                "metabolites_count": 1168
            },
            "computational_parameters": {
                "objective": "maximize biomass production",
                "objective_function": "BIOMASS_SC5_notrace",
                "optimization_method": "FBA",
                "constraints": {},
                "parameters": {
                    "constraint_parameter": "oxygen_availability",
                    "pathway_analyzed": "glycolysis"
                }
            },
            "expected_results": {
                "result_type": "flux_change",
                "value": {
                    "aerobic_flux_range": "0.89-1.33",
                    "anaerobic_flux": 1.85,
                    "expected_direction": "increase"
                },
                "units": "relative flux",
                "interpretation": "Yeast 5 model predicts increased glycolytic flux under anaerobic conditions (1.85) compared to aerobic (0.89-1.33), consistent with fermentative metabolism and the Crabtree effect in yeast."
            },
            "source": {
                "type": "literature",
                "reference": "Heavner BD et al. (2012) BMC Systems Biology 6:55",
                "data_file": "Paper Table - Flux through glycolysis under different oxygen conditions"
            }
        }
    ]
    
    return entries

def save_entries(entries):
    """Save entries to JSON file"""
    output_path = Path(__file__).parent.parent / "dataset" / "constraint_entries.json"
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    
    print(f"Saved {len(entries)} constraint-based analysis entries")

if __name__ == "__main__":
    entries = extract_constraint_entries()
    save_entries(entries)

