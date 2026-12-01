#!/usr/bin/env python3
"""
Update MG1655 gene knockout entries with experimental vs computational comparison data
From msb4100155-s3.xls - ORF_essentiality sheet
"""

import xlrd
import json
from pathlib import Path

def load_comparison_data():
    """Load experimental and computational data from Excel"""
    excel_path = Path(__file__).parent.parent / "Source" / "msb4100155-s3.xls"
    wb = xlrd.open_workbook(excel_path)
    ws = wb.sheet_by_name('ORF_essentiality')
    
    # Extract computational predictions
    comp_essential = set()
    comp_nonessential = set()
    
    for row_idx in range(6, ws.nrows):
        # Col 0: non-essential genes
        val0 = ws.cell_value(row_idx, 0)
        if val0 and str(val0).startswith('b'):
            comp_nonessential.add(str(val0))
        
        # Col 1: essential genes
        val1 = ws.cell_value(row_idx, 1)
        if val1 and str(val1).startswith('b'):
            comp_essential.add(str(val1))
    
    # Extract experimental essential genes (from Baba 2006)
    exp_essential = set()
    
    # Col 9: Always essential
    # Col 11: Shared essential (glucose + glycerol)
    # Col 13: Glucose essential only
    # Col 15: Glycerol essential only
    for col_idx in [9, 11, 13, 15]:
        for row_idx in range(6, ws.nrows):
            val = ws.cell_value(row_idx, col_idx)
            if val and str(val).startswith('b'):
                exp_essential.add(str(val))
    
    # Build comparison dict
    comparison_dict = {}
    
    # For genes in our dataset, determine experimental and computational results
    all_genes = comp_essential | comp_nonessential | exp_essential
    
    for gene in all_genes:
        comp_result = 'essential' if gene in comp_essential else 'non-essential' if gene in comp_nonessential else None
        exp_result = 'essential' if gene in exp_essential else 'non-essential'
        
        if comp_result:
            # Determine accuracy
            if comp_result == exp_result:
                if comp_result == 'essential':
                    accuracy = 'True Negative (correctly predicted essential)'
                else:
                    accuracy = 'True Positive (correctly predicted non-essential)'
            else:
                if comp_result == 'essential':
                    accuracy = 'False Positive (predicted essential, actually non-essential)'
                else:
                    accuracy = 'False Negative (predicted non-essential, actually essential)'
            
            comparison_dict[gene] = {
                'experimental': exp_result,
                'computational': comp_result,
                'accuracy': accuracy
            }
    
    return comparison_dict

def update_gene_knockout_entries():
    """Update gene knockout entries with comparison data"""
    
    # Load existing entries
    entries_path = Path(__file__).parent.parent / "dataset" / "gene_knockout_entries.json"
    with open(entries_path, 'r') as f:
        data = json.load(f)
    
    entries = data.get('entries', data) if isinstance(data, dict) else data
    
    # Load comparison data
    comparison_data = load_comparison_data()
    
    updated_count = 0
    
    for entry in entries:
        gene_knockouts = entry['experimental_setup'].get('gene_knockouts', [])
        if gene_knockouts:
            gene_id = gene_knockouts[0]
            
            if gene_id in comparison_data:
                comp_data = comparison_data[gene_id]
                
                # Add comparison fields
                entry['expected_results']['experimental_evidence'] = comp_data['experimental']
                entry['expected_results']['computational_prediction'] = comp_data['computational']
                entry['expected_results']['prediction_accuracy'] = comp_data['accuracy']
                
                # Update interpretation
                exp_val = comp_data['experimental']
                pred_val = comp_data['computational']
                match = "matching" if exp_val == pred_val else "NOT matching"
                
                entry['expected_results']['interpretation'] = (
                    f"Experimental evidence (Baba et al. 2006): {exp_val}. "
                    f"iAF1260 FBA prediction: {pred_val}. "
                    f"Prediction result {match}. "
                    f"{entry['expected_results'].get('interpretation', '')}"
                )
                
                updated_count += 1
    
    # Save updated entries
    with open(entries_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    
    print(f"Updated {updated_count} out of {len(entries)} gene knockout entries")
    
    # Show statistics
    accuracy_stats = {}
    for entry in entries:
        acc = entry['expected_results'].get('prediction_accuracy', 'Unknown')
        accuracy_stats[acc] = accuracy_stats.get(acc, 0) + 1
    
    print(f"\nPrediction Accuracy Statistics:")
    for acc_type, count in sorted(accuracy_stats.items()):
        print(f"  {acc_type}: {count}")
    
    return entries

if __name__ == "__main__":
    print("="*80)
    print("Updating MG1655 gene knockout entries with comparison data")
    print("="*80)
    entries = update_gene_knockout_entries()
    print("\nUpdate complete!")

