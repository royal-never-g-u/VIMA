#!/usr/bin/env python3
"""
Update iJO1366 gene knockout entries with experimental vs computational comparison data
From Table 1 - Supplementary Data
"""

import pandas as pd
import json
from pathlib import Path

def load_comparison_data():
    """Load experimental vs computational comparison from Table 1"""
    excel_path = Path(__file__).parent.parent / "Source" / "msb201165-s2.xls"
    df = pd.read_excel(excel_path, sheet_name='Table 1', header=0)
    
    comparison_dict = {}
    
    for idx in range(1, len(df)):
        row = df.iloc[idx]
        gene_id = row.iloc[0]  # Gene ID
        
        if pd.isna(gene_id) or gene_id == 'Gene ID':
            continue
        
        # Glucose M9 aerobic condition
        exp_result = row.iloc[56]  # Experimental Result column
        fba_prediction = row.iloc[61]  # FBA Growth Prediction column  
        comparison = row.iloc[65]  # Comparison result (TP/TN/FP/FN)
        
        if pd.notna(exp_result):
            comparison_dict[str(gene_id)] = {
                'experimental': 'essential' if exp_result == 'E' else 'non-essential' if exp_result == 'N' else None,
                'computational': 'essential' if fba_prediction == 'E' else 'non-essential' if fba_prediction == 'N' else None,
                'accuracy': str(comparison) if pd.notna(comparison) else None
            }
    
    return comparison_dict

def update_gene_knockout_entries():
    """Update gene knockout entries with comparison data"""
    
    # Load existing entries
    entries_path = Path(__file__).parent.parent / "dataset" / "gene_knockout_entries.json"
    with open(entries_path, 'r') as f:
        entries = json.load(f)
    
    # Load comparison data
    comparison_data = load_comparison_data()
    
    updated_count = 0
    
    for entry in entries:
        gene_knockouts = entry['experimental_setup'].get('gene_knockouts', [])
        if gene_knockouts:
            gene_id = gene_knockouts[0]
            
            if gene_id in comparison_data:
                comp_data = comparison_data[gene_id]
                
                # Add comparison fields to expected_results
                if comp_data['experimental']:
                    entry['expected_results']['experimental_evidence'] = comp_data['experimental']
                
                if comp_data['computational']:
                    entry['expected_results']['computational_prediction'] = comp_data['computational']
                
                if comp_data['accuracy']:
                    # Decode accuracy codes
                    accuracy_map = {
                        'TP': 'True Positive (correct prediction of non-essential)',
                        'TN': 'True Negative (correct prediction of essential)',
                        'FP': 'False Positive (predicted essential, actually non-essential)',
                        'FN': 'False Negative (predicted non-essential, actually essential)',
                        'NA': 'Not Applicable (experimental error)',
                        'NP': 'No Prediction (regulator gene)',
                        'I': 'Inconsistent experimental results',
                        'ER': 'Essential Regulator',
                        'NR': 'Non-essential Regulator'
                    }
                    
                    entry['expected_results']['prediction_accuracy'] = accuracy_map.get(
                        comp_data['accuracy'], 
                        comp_data['accuracy']
                    )
                
                # Update interpretation to include comparison
                if comp_data['experimental'] and comp_data['computational']:
                    exp_val = comp_data['experimental']
                    pred_val = comp_data['computational']
                    match = "matching" if exp_val == pred_val else "not matching"
                    
                    entry['expected_results']['interpretation'] = (
                        f"Experimental result: {exp_val}. "
                        f"FBA prediction: {pred_val}. "
                        f"Prediction {match} experimental observation. "
                        f"{entry['expected_results'].get('interpretation', '')}"
                    )
                
                updated_count += 1
    
    # Save updated entries
    with open(entries_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    
    print(f"Updated {updated_count} out of {len(entries)} gene knockout entries")
    return entries

if __name__ == "__main__":
    print("="*80)
    print("Updating iJO1366 gene knockout entries with comparison data")
    print("="*80)
    entries = update_gene_knockout_entries()
    print("\nUpdate complete!")

