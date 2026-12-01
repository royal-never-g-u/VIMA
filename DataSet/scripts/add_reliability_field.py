#!/usr/bin/env python3
"""
Add reliability field to all existing entries based on their source
"""

import json
from pathlib import Path

def determine_reliability(entry):
    """Determine reliability based on entry characteristics"""
    
    source = entry.get('source', {})
    exp_type = entry.get('experiment_type', '')
    
    # Check if has experimental validation
    exp_results = entry.get('expected_results', {})
    has_exp_evidence = exp_results.get('experimental_evidence') is not None
    
    source_type = source.get('type', '')
    reference = source.get('reference', '').lower()
    data_file = source.get('data_file', '').lower()
    
    # Already has reliability
    if 'reliability' in source:
        return source['reliability']
    
    # Experimental data indicators
    if has_exp_evidence:
        return 'experimental'
    
    if any(x in reference for x in ['keio', 'yko', 'sgd', 'baba', 'experimental']):
        return 'experimental'
    
    if any(x in data_file for x in ['keio', 'yko', 'sgd', 'phenotype', 'auxotroph']):
        return 'experimental'
    
    # Self-computed indicators
    if 'computed' in source_type or 'tutorial' in source_type:
        return 'self_computed'
    
    if any(x in reference for x in ['tutorial', 'cobra toolbox', 'cobrapy', 'test suite']):
        return 'self_computed'
    
    if 'computed' in reference or 'generated' in reference:
        return 'self_computed'
    
    # Published computational (default for literature sources)
    if 'literature' in source_type or 'paper' in source_type:
        return 'published_computational'
    
    if any(x in reference for x in ['feist', 'orth', 'heavner', 'herrgård']):
        return 'published_computational'
    
    if '.xls' in data_file or '.xml' in data_file or 'supplementary' in data_file:
        return 'published_computational'
    
    # Default to published_computational for paper-based datasets
    return 'published_computational'

def add_reliability_to_datasets():
    """Add reliability field to all entries in all datasets"""
    
    datasets = ['MG1655', 'Cobra', 'iJO1366', 'Yeast5']
    
    for ds in datasets:
        print(f"\nProcessing {ds}...")
        
        # Process each type file
        dataset_dir = Path(ds) / "dataset"
        
        for type_file in ['fba_entries.json', 'gene_knockout_entries.json',
                         'phenotype_entries.json', 'pathway_entries.json', 
                         'constraint_entries.json']:
            
            file_path = dataset_dir / type_file
            if not file_path.exists():
                continue
            
            with open(file_path) as f:
                data = json.load(f)
            
            entries = data if isinstance(data, list) else data.get('entries', [])
            
            # Add reliability
            updated = 0
            for entry in entries:
                if 'reliability' not in entry.get('source', {}):
                    rel = determine_reliability(entry)
                    entry['source']['reliability'] = rel
                    updated += 1
            
            # Save
            with open(file_path, 'w') as f:
                json.dump(entries, f, indent=2, ensure_ascii=False)
            
            if updated > 0:
                print(f"  {type_file}: added reliability to {updated} entries")
        
        # Regenerate complete dataset
        print(f"  Regenerating complete dataset...")

if __name__ == "__main__":
    print("="*80)
    print("ADDING RELIABILITY FIELD TO ALL ENTRIES")
    print("="*80)
    
    add_reliability_to_datasets()
    
    print("\n" + "="*80)
    print("Done! Now regenerating complete datasets...")
    print("="*80)

