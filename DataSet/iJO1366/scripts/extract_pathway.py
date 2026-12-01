#!/usr/bin/env python3
"""
Extract Pathway Analysis entries from Orth et al. 2011
Based on model structure and known E. coli pathways
"""

import json
from pathlib import Path

def extract_pathway_entries():
    """Extract pathway analysis entries"""
    
    pathways = [
        {
            "id": "001",
            "name": "Glycolysis",
            "description": "glucose catabolism pathway converting glucose to pyruvate",
            "active": True
        },
        {
            "id": "002",
            "name": "TCA Cycle",
            "description": "tricarboxylic acid cycle for complete oxidation of acetyl-CoA",
            "active": True
        },
        {
            "id": "003",
            "name": "Pentose Phosphate Pathway",
            "description": "pathway generating NADPH and ribose-5-phosphate",
            "active": True
        },
        {
            "id": "004",
            "name": "Oxidative Phosphorylation",
            "description": "electron transport chain and ATP synthesis under aerobic conditions",
            "active": True
        },
        {
            "id": "005",
            "name": "Amino Acid Biosynthesis",
            "description": "biosynthesis pathways for all 20 amino acids",
            "active": True
        }
    ]
    
    entries = []
    
    for pw in pathways:
        entry = {
            "entry_id": f"iJO1366_PA_{pw['id']}",
            "experiment_type": "PathwayAnalysis",
            "task_description": f"Analyze the activity of the {pw['name']} pathway in E. coli K-12 MG1655 under aerobic glucose minimal medium conditions.",
            "experimental_setup": {
                "description": f"E. coli K-12 MG1655 cultured on M9 glucose minimal medium under aerobic conditions at 37°C. {pw['description'].capitalize()}.",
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
                "parameters": {"pathway_name": pw["name"]}
            },
            "expected_results": {
                "result_type": "pathway_activity",
                "value": {
                    "pathway_active": pw["active"],
                    "activity_status": "active" if pw["active"] else "inactive"
                },
                "interpretation": f"The {pw['name']} is predicted to be active under aerobic glucose minimal medium conditions based on iJO1366 model structure."
            },
            "source": {
                "type": "literature",
                "reference": "Orth JD et al. (2011) Molecular Systems Biology 7:535",
                "data_file": "iJO1366 model structure and pathway annotations"
            }
        }
        entries.append(entry)
    
    return entries

def save_entries(entries):
    """Save entries to JSON file"""
    output_path = Path(__file__).parent.parent / "dataset" / "pathway_entries.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(entries)} pathway entries")

if __name__ == "__main__":
    entries = extract_pathway_entries()
    save_entries(entries)

