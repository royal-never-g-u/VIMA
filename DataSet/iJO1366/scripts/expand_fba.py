#!/usr/bin/env python3
"""
Expand FBA entries from iJO1366 Table 12 - published growth rates
Select 20 additional diverse carbon sources from the 180 available
"""

import pandas as pd
import json
from pathlib import Path

def load_carbon_source_data():
    """Load Table 12 with growth rate data"""
    excel_path = Path(__file__).parent.parent / "Source" / "msb201165-s2.xls"
    df = pd.read_excel(excel_path, sheet_name='Table 12', header=1)
    return df

def extract_additional_fba_entries():
    """Extract 20 additional FBA entries from Table 12"""
    df = load_carbon_source_data()
    
    entries = []
    entry_counter = 6  # Continue from existing FBA_001-005
    
    # Select diverse carbon sources (skip already used ones)
    # Select metabolites with different growth rates to show diversity
    selected_indices = [2, 4, 5, 6, 8, 10, 13, 15, 20, 23, 28, 33, 38, 43, 48, 53, 58, 63, 68, 73]
    
    for idx in selected_indices[:20]:
        if idx >= len(df):
            continue
            
        row = df.iloc[idx]
        exchange_rxn = row['Exchange Rxn']
        metabolite = row['Metabolite Abbreviation']
        growth_rate = row['Growth Rate (hr-1)']
        # Growth Supporting Metabolites is not aligned with this row.
        # The growth rate belongs to Metabolite Abbreviation.
        metabolite_name = str(metabolite) if pd.notna(metabolite) else None
        
        if pd.isna(growth_rate) or pd.isna(metabolite_name):
            continue
        
        can_support_growth = growth_rate > 0.01
        
        entry = {
            "entry_id": f"iJO1366_FBA_{entry_counter:03d}",
            "experiment_type": "FBA",
            "task_description": f"Predict the growth rate of Escherichia coli K-12 MG1655 on minimal medium with {metabolite_name} as sole carbon source under aerobic conditions using flux balance analysis.",
            "experimental_setup": {
                "description": f"E. coli K-12 MG1366 cultured on M9 minimal medium with {metabolite_name} as sole carbon source under aerobic conditions at 37°C. Growth rate predicted by iJO1366 metabolic model using FBA.",
                "organism": "Escherichia coli",
                "strain": "K-12 MG1655",
                "carbon_source": str(metabolite),
                "oxygen_availability": "aerobic",
                "medium_type": "minimal",
                "temperature": 37,
                "uptake_constraints": {
                    exchange_rxn: {
                        "metabolite": str(metabolite_name),
                        "description": f"{metabolite_name} as sole carbon source"
                    }
                },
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
                "constraints": {
                    "carbon_source_exchange": exchange_rxn
                },
                "parameters": {}
            },
            "expected_results": {
                "result_type": "growth_rate",
                "value": {
                    "growth_rate": round(float(growth_rate), 6),
                    "can_support_growth": bool(can_support_growth)
                },
                "units": "1/hr",
                "computational_prediction": round(float(growth_rate), 6),
                "interpretation": f"iJO1366 model predicts growth rate of {growth_rate:.6f} 1/hr on {metabolite_name} as carbon source. Growth is {'supported' if can_support_growth else 'not supported'} (threshold: 0.01 1/hr)."
            },
            "source": {
                "type": "literature",
                "reference": "Orth JD et al. (2011) Molecular Systems Biology 7:535",
                "data_file": "Supplementary Table 12 - Growth supporting carbon sources (row " + str(idx+2) + ")"
            }
        }
        entries.append(entry)
        entry_counter += 1
        
        if entry_counter > 25:  # Stop at 25 total FBA entries
            break
    
    return entries

def save_new_entries(entries):
    """Append new entries to existing FBA entries"""
    fba_path = Path(__file__).parent.parent / "dataset" / "fba_entries.json"
    
    # Load existing
    with open(fba_path, 'r') as f:
        existing = json.load(f)
    
    # Append new entries
    all_entries = existing + entries
    
    # Save combined
    with open(fba_path, 'w', encoding='utf-8') as f:
        json.dump(all_entries, f, indent=2, ensure_ascii=False)
    
    print(f"Added {len(entries)} new FBA entries from Table 12")
    print(f"Total FBA entries now: {len(all_entries)}")

if __name__ == "__main__":
    entries = extract_additional_fba_entries()
    save_new_entries(entries)
    print(f"\nExtracted {len(entries)} additional FBA entries from published data")

