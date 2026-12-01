#!/usr/bin/env python3
"""
Extract FBA entries from Yeast 5 paper
Data from paper text: aerobic and anaerobic growth rates
"""

import json
from pathlib import Path

def extract_fba_entries():
    """Extract FBA entries based on paper data"""
    
    entries = []
    
    # Entry 1: Glucose-limited aerobic growth
    # From paper text: "glucose-limited, aerobic growth rate 0.09 0.17"
    entry1 = {
        "entry_id": "Yeast5_FBA_001",
        "experiment_type": "FBA",
        "task_description": "Predict the growth rate of Saccharomyces cerevisiae under glucose-limited aerobic chemostat conditions using flux balance analysis with the Yeast 5 metabolic model.",
        "experimental_setup": {
            "description": "S. cerevisiae cultured in glucose-limited aerobic chemostat at dilution rate 0.17 1/h at 30°C. Experimental conditions simulate steady-state continuous culture with glucose as limiting nutrient.",
            "organism": "Saccharomyces cerevisiae",
            "strain": "CEN.PK",
            "carbon_source": "glucose",
            "oxygen_availability": "aerobic",
            "medium_type": "minimal",
            "temperature": 30,
            "uptake_constraints": {
                "glucose_limitation": {
                    "condition": "glucose-limited chemostat",
                    "dilution_rate": 0.17,
                    "units": "1/hr"
                }
            },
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
            "constraints": {
                "growth_rate_range": "0.09 to 0.17 1/hr"
            },
            "parameters": {}
        },
        "expected_results": {
            "result_type": "growth_rate",
            "value": {
                "growth_rate_min": 0.09,
                "growth_rate_max": 0.17
            },
            "units": "1/hr",
            "interpretation": "Yeast 5 model predicts growth rate range of 0.09-0.17 1/hr under glucose-limited aerobic conditions, consistent with experimental chemostat data."
        },
        "source": {
            "type": "literature",
            "reference": "Heavner BD et al. (2012) BMC Systems Biology 6:55",
            "data_file": "Paper text - Table of flux predictions"
        }
    }
    entries.append(entry1)
    
    # Entry 2: Glucose-limited anaerobic growth
    # From paper: "glucose-limited, anaerobic growth rate 0.02 0"
    entry2 = {
        "entry_id": "Yeast5_FBA_002",
        "experiment_type": "FBA",
        "task_description": "Predict the growth rate of Saccharomyces cerevisiae under glucose-limited anaerobic conditions using flux balance analysis.",
        "experimental_setup": {
            "description": "S. cerevisiae cultured in glucose-limited anaerobic chemostat at 30°C. Anaerobic growth requires supplementation with sterols and unsaturated fatty acids. Growth rate predicted by Yeast 5 model ranges from 0.0-0.02 1/hr.",
            "organism": "Saccharomyces cerevisiae",
            "strain": "CEN.PK",
            "carbon_source": "glucose",
            "oxygen_availability": "anaerobic",
            "medium_type": "minimal",
            "temperature": 30,
            "uptake_constraints": {
                "oxygen": {
                    "rate": 0,
                    "units": "mmol/gDW/hr",
                    "description": "no oxygen available"
                },
                "ergosterol_required": True,
                "fatty_acid_supplementation": True
            },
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
            "objective_function": "BIOMASS_SC5_notrace_anaerobic",
            "optimization_method": "FBA",
            "constraints": {
                "oxygen_uptake": 0,
                "growth_rate_range": "0.0 to 0.02 1/hr"
            },
            "parameters": {
                "anaerobic_biomass": "modified biomass requiring ergosterol and unsaturated fatty acid supplementation"
            }
        },
        "expected_results": {
            "result_type": "growth_rate",
            "value": {
                "growth_rate_min": 0.0,
                "growth_rate_max": 0.02
            },
            "units": "1/hr",
            "interpretation": "Yeast 5 model predicts anaerobic growth rate of 0.0-0.02 1/hr, reflecting limited growth under anaerobic conditions due to sterol and fatty acid requirements."
        },
        "source": {
            "type": "literature",
            "reference": "Heavner BD et al. (2012) BMC Systems Biology 6:55",
            "data_file": "Paper text - Table of flux predictions for anaerobic growth"
        }
    }
    entries.append(entry2)

    # Glycolysis and TCA flux rows are not growth-rate FBA items and are not emitted.
    return entries

def save_entries(entries):
    """Save entries to JSON file"""
    output_path = Path(__file__).parent.parent / "dataset" / "fba_entries.json"
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    
    print(f"Saved {len(entries)} FBA entries")

if __name__ == "__main__":
    entries = extract_fba_entries()
    save_entries(entries)

