#!/usr/bin/env python3
"""
Extract Gene Knockout entries from Orth et al. 2011 experimental data
Data source: Table 1 - Experimental growth phenotype screen
"""

import pandas as pd
import json
from pathlib import Path

def load_experimental_data():
    """Load Table 1 from supplementary Excel file"""
    excel_path = Path(__file__).parent.parent / "Source" / "msb201165-s2.xls"
    
    # Read Table 1 - skip the header rows
    df = pd.read_excel(excel_path, sheet_name='Table 1', header=0)
    
    return df

def extract_gene_knockout_entries():
    """Extract gene knockout entries from experimental data"""
    df = load_experimental_data()
    
    entries = []
    entry_counter = 1
    
    # Parse the dataframe - the actual data starts from row 1
    # Columns of interest based on the structure we saw
    for idx in range(1, min(len(df), 51)):  # Extract first 50 entries
        row = df.iloc[idx]
        
        # Get gene information
        gene_id = row.iloc[0]  # Gene ID (b-number)
        gene_name = row.iloc[1]  # Gene name
        
        if pd.isna(gene_id) or gene_id == 'Gene ID':
            continue
            
        # Get experimental results for glucose M9 aerobic
        # Column headers: "Experimental Result: E = Essential, N = Nonessential"
        glucose_aerobic_result = row.iloc[56]  # Glucose M9 aerobic experimental result
        
        if pd.isna(glucose_aerobic_result):
            continue
        
        # Determine essentiality
        if glucose_aerobic_result == 'E':
            essentiality = "essential"
            interpretation = f"Gene {gene_id} ({gene_name}) is essential for growth on glucose minimal medium under aerobic conditions based on experimental knockout screen."
        elif glucose_aerobic_result == 'N':
            essentiality = "non-essential"
            interpretation = f"Gene {gene_id} ({gene_name}) is non-essential for growth on glucose minimal medium under aerobic conditions based on experimental knockout screen."
        else:
            continue
        
        # Create entry
        entry = {
            "entry_id": f"iJO1366_GK_{entry_counter:03d}",
            "experiment_type": "GeneKnockout",
            "task_description": f"Determine the essentiality of gene {gene_id} ({gene_name}) for Escherichia coli K-12 MG1655 growth on glucose minimal medium under aerobic conditions using experimental gene knockout from the Keio collection.",
            "experimental_setup": {
                "description": f"E. coli K-12 MG1655 strain with gene {gene_id} ({gene_name}) knocked out from the Keio collection, cultured on M9 glucose minimal medium under aerobic conditions at 37°C. Growth measured by OD600 at 24h and 48h.",
                "organism": "Escherichia coli",
                "strain": "K-12 MG1655",
                "carbon_source": "glucose",
                "oxygen_availability": "aerobic",
                "medium_type": "minimal",
                "temperature": 37,
                "uptake_constraints": {},
                "gene_knockouts": [str(gene_id)]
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
                    "gene_knockout": str(gene_id)
                },
                "parameters": {}
            },
            "expected_results": {
                "result_type": "essentiality",
                "value": essentiality,
                "interpretation": interpretation
            },
            "source": {
                "type": "literature",
                "reference": "Orth JD et al. (2011) Molecular Systems Biology 7:535",
                "data_file": "Supplementary Table 1 - Experimental growth phenotype screen"
            }
        }
        
        entries.append(entry)
        entry_counter += 1
    
    return entries

def save_entries(entries):
    """Save entries to JSON file"""
    output_path = Path(__file__).parent.parent / "dataset" / "gene_knockout_entries.json"
    output_path.parent.mkdir(exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    
    print(f"Saved {len(entries)} gene knockout entries")

if __name__ == "__main__":
    entries = extract_gene_knockout_entries()
    save_entries(entries)
    print(f"Extracted {len(entries)} entries from experimental data")

