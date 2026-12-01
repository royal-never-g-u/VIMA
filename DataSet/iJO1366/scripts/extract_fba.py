#!/usr/bin/env python3
"""
Extract FBA entries from Orth et al. 2011
Data from Table 12 - select key carbon sources with growth rates
"""

import pandas as pd
import json
from pathlib import Path

def extract_fba_entries():
    """Extract FBA entries with measured growth rates"""
    excel_path = Path(__file__).parent.parent / "Source" / "msb201165-s2.xls"
    df = pd.read_excel(excel_path, sheet_name='Table 12', header=1)
    
    entries = []
    
    # Select representative carbon sources with growth data
    selected_sources = [
        (0, '14glucan[e]', '1,4-alpha-D-glucan', 'glucose polymer'),
        (4, '23camp[e]', "2',3'-cyclic AMP", 'nucleotide derivative'),
        (2, '14glucan[e]', '1,4-alpha-D-glucan', 'polysaccharide'),
    ]
    
    for i, idx in enumerate([0, 1, 2, 3, 4]):
        if idx >= len(df):
            continue
            
        row = df.iloc[idx]
        exchange_rxn = row['Exchange Rxn']
        metabolite = row['Metabolite Abbreviation']
        growth_rate = row['Growth Rate (hr-1)']
        # Growth Supporting Metabolites is not aligned with this row.
        # The growth rate belongs to Metabolite Abbreviation.
        metabolite_name = str(metabolite) if pd.notna(metabolite) else None
        
        if pd.isna(growth_rate):
            continue
            
        entry = {
            "entry_id": f"iJO1366_FBA_{i+1:03d}",
            "experiment_type": "FBA",
            "task_description": f"Predict the growth rate and metabolic flux distribution of E. coli K-12 MG1655 under aerobic conditions with {metabolite_name} as carbon source using flux balance analysis.",
            "experimental_setup": {
                "description": f"E. coli K-12 MG1655 cultured on M9 minimal medium with {metabolite_name} as sole carbon source under aerobic conditions at 37°C.",
                "organism": "Escherichia coli",
                "strain": "K-12 MG1655",
                "carbon_source": str(metabolite),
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
                "parameters": {}
            },
            "expected_results": {
                "result_type": "growth_rate",
                "value": {
                    "growth_rate": round(float(growth_rate), 6)
                },
                "units": "1/hr",
                "interpretation": f"Predicted growth rate on {metabolite_name} is {growth_rate:.6f} 1/hr under aerobic minimal medium conditions."
            },
            "source": {
                "type": "literature",
                "reference": "Orth JD et al. (2011) Molecular Systems Biology 7:535",
                "data_file": "Supplementary Table 12 - Growth rates on different carbon sources"
            }
        }
        
        entries.append(entry)
    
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

