#!/usr/bin/env python3
"""
Expand FBA entries from MG1655 msb4100155-s4.xls
Extract carbon source growth predictions from published table
"""

import pandas as pd
import json
from pathlib import Path

def extract_additional_fba_entries():
    """Extract 15 additional FBA entries from carbon source data"""
    excel_path = Path(__file__).parent.parent / "Source" / "msb4100155-s4.xls"
    df = pd.read_excel(excel_path, sheet_name='C_iAF1260', header=0)
    
    entries = []
    entry_counter = 3  # Continue from existing FBA_001-002
    
    # Select diverse carbon sources (avoid duplicates with phenotype entries)
    # Select ~15 with different growth rates
    selected_indices = [5, 15, 25, 35, 45, 55, 65, 75, 85, 95, 105, 115, 125, 135, 145]
    
    for idx in selected_indices[:15]:
        if idx >= len(df):
            continue
        
        row = df.iloc[idx]
        abbrev = row['Abbrev']
        predicted_growth = row['predicted growth']
        
        if pd.isna(predicted_growth) or pd.isna(abbrev):
            continue
        
        # Get carbon source name (use abbreviation)
        carbon_source = str(abbrev)
        
        entry = {
            "entry_id": f"MG1655_FBA_{entry_counter:03d}",
            "experiment_type": "FBA",
            "task_description": f"Predict the growth rate of Escherichia coli K-12 MG1655 on minimal medium with {carbon_source} as carbon source under aerobic conditions using flux balance analysis with iAF1260 model.",
            "experimental_setup": {
                "description": f"E. coli K-12 MG1655 cultured on M9 minimal medium with {carbon_source} as sole carbon source under aerobic conditions at 37°C. Growth rate predicted by iAF1260 model.",
                "organism": "Escherichia coli",
                "strain": "K-12 MG1655",
                "carbon_source": carbon_source,
                "oxygen_availability": "aerobic",
                "medium_type": "minimal",
                "temperature": 37,
                "uptake_constraints": {},
                "gene_knockouts": []
            },
            "model": {
                "name": "iAF1260",
                "organism": "Escherichia coli K-12 MG1655",
                "genes_count": 1260,
                "reactions_count": 2381,
                "metabolites_count": 1039
            },
            "computational_parameters": {
                "objective": "maximize biomass objective function",
                "objective_function": "Ec_biomass_iAF1260_core_59p81M",
                "optimization_method": "FBA",
                "constraints": {},
                "parameters": {}
            },
            "expected_results": {
                "result_type": "growth_rate",
                "value": {
                    "growth_rate": round(float(predicted_growth), 6)
                },
                "units": "1/hr",
                "computational_prediction": round(float(predicted_growth), 6),
                "interpretation": f"iAF1260 model predicts growth rate of {predicted_growth:.6f} 1/hr on {carbon_source} as carbon source under aerobic minimal medium conditions."
            },
            "source": {
                "type": "literature",
                "reference": "Feist AM et al. (2007) Mol Syst Biol 3:121",
                "data_file": f"msb4100155-s4.xls (C_iAF1260 sheet, row {idx+2})"
            }
        }
        entries.append(entry)
        entry_counter += 1
    
    return entries

def save_new_entries(entries):
    """Append new entries to existing FBA entries"""
    fba_path = Path(__file__).parent.parent / "dataset" / "fba_entries.json"
    
    # Load existing (it's wrapped in metadata dict)
    with open(fba_path, 'r') as f:
        data = json.load(f)
    
    # Check if it's a dict with 'entries' key or a list
    if isinstance(data, dict) and 'entries' in data:
        existing = data['entries']
    elif isinstance(data, list):
        existing = data
    else:
        existing = []
    
    # Append new entries
    all_entries = existing + entries
    
    # Save as list (matching other dataset files)
    with open(fba_path, 'w', encoding='utf-8') as f:
        json.dump(all_entries, f, indent=2, ensure_ascii=False)
    
    print(f"Added {len(entries)} new FBA entries")
    print(f"Total MG1655 FBA entries now: {len(all_entries)}")

if __name__ == "__main__":
    entries = extract_additional_fba_entries()
    save_new_entries(entries)

