#!/usr/bin/env python3
"""
Extract Phenotype Prediction entries from Orth et al. 2011 experimental data
Data source: Table 12 - Growth supporting carbon, nitrogen, phosphorus, sulfur sources
"""

import pandas as pd
import json
from pathlib import Path

def load_nutrient_data():
    """Load Table 12 from supplementary Excel file"""
    excel_path = Path(__file__).parent.parent / "Source" / "msb201165-s2.xls"
    df = pd.read_excel(excel_path, sheet_name='Table 12', header=1)
    return df

def extract_phenotype_entries():
    """Extract phenotype prediction entries from nutrient utilization data"""
    df = load_nutrient_data()
    
    entries = []
    entry_counter = 1
    
    # Extract carbon sources from first column set
    for idx in range(min(30, len(df))):
        row = df.iloc[idx]
        
        exchange_rxn = row['Exchange Rxn']
        metabolite = row['Metabolite Abbreviation']
        growth_rate = row['Growth Rate (hr-1)']
        # Growth Supporting Metabolites is not aligned with this row.
        # The growth rate belongs to Metabolite Abbreviation.
        metabolite_name = str(metabolite) if pd.notna(metabolite) else None
        
        if pd.isna(exchange_rxn) or pd.isna(growth_rate):
            continue
        
        can_grow = growth_rate > 0.01
        phenotype = "growth" if can_grow else "no growth"
        
        entry = {
            "entry_id": f"iJO1366_PP_{entry_counter:03d}",
            "experiment_type": "PhenotypePrediction",
            "task_description": f"Predict whether Escherichia coli K-12 MG1655 can grow on minimal medium with {metabolite_name} as sole carbon source under aerobic conditions.",
            "experimental_setup": {
                "description": f"E. coli K-12 MG1655 cultured on M9 minimal medium with {metabolite_name} as sole carbon source under aerobic conditions at 37°C. Growth prediction based on flux balance analysis with iJO1366 model.",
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
                "constraints": {
                    "carbon_source": str(metabolite)
                },
                "parameters": {}
            },
            "expected_results": {
                "result_type": "growth_phenotype",
                "value": {
                    "can_grow": bool(can_grow),
                    "phenotype": phenotype,
                    "predicted_growth_rate": round(float(growth_rate), 6)
                },
                "units": "1/hr for growth rate",
                "interpretation": f"Model predicts {phenotype} on {metabolite_name} as carbon source with growth rate of {growth_rate:.6f} 1/hr."
            },
            "source": {
                "type": "literature",
                "reference": "Orth JD et al. (2011) Molecular Systems Biology 7:535",
                "data_file": "Supplementary Table 12 - Growth supporting carbon sources"
            }
        }
        
        entries.append(entry)
        entry_counter += 1
    
    return entries

def save_entries(entries):
    """Save entries to JSON file"""
    output_path = Path(__file__).parent.parent / "dataset" / "phenotype_entries.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(entries)} phenotype entries")

if __name__ == "__main__":
    entries = extract_phenotype_entries()
    save_entries(entries)

