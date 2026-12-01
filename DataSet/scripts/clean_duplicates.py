#!/usr/bin/env python3
"""
Clean duplicate data (keep Constraint-Based duplicates)
"""

import json
from pathlib import Path

# Entry IDs to remove
TO_REMOVE = {
    'MG1655': [
        'MG1655_PA_Citric_Acid_Cycle',
        'MG1655_PA_Pentose_Phosphate', 
        'MG1655_PA_Oxidative_Phosphorylation'
    ],
    'Cobra': [
        'COBRA_GK_rxn_FBP',
        'COBRA_GK_rxn_FUM',
        'COBRA_GK_rxn_GAPD',
        'COBRA_PA_002_TCA_Cycle',
        'COBRA_PA_003_Pentose_Phosphate',
        'COBRA_PA_004_Oxidative_Phosphorylation'
    ],
    'iJO1366': [
        'iJO1366_PA_006'
    ],
    'Yeast5': [
        'Yeast5_PA_006'
    ]
}

for ds_name, ids_to_remove in TO_REMOVE.items():
    print(f"\nProcessing {ds_name}...")
    
    # Load complete dataset
    complete_path = Path(ds_name) / f"{ds_name}_complete_dataset.json"
    with open(complete_path) as f:
        data = json.load(f)
    
    original_count = len(data['entries'])
    
    # Filter out entries to remove
    data['entries'] = [e for e in data['entries'] if e['entry_id'] not in ids_to_remove]
    
    removed_count = original_count - len(data['entries'])
    print(f"  Removed {removed_count} duplicate entries")
    
    # Update statistics
    type_counts = {}
    for e in data['entries']:
        exp_type = e['experiment_type']
        type_counts[exp_type] = type_counts.get(exp_type, 0) + 1
    
    data['dataset_metadata']['statistics']['total_entries'] = len(data['entries'])
    data['dataset_metadata']['statistics']['by_experiment_type'] = type_counts
    
    # Save
    with open(complete_path, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"  New total: {len(data['entries'])}")
    
    # Also update individual type files
    by_type = {}
    for e in data['entries']:
        exp_type = e['experiment_type']
        by_type.setdefault(exp_type, []).append(e)
    
    # Save pathway and gene_knockout files
    for exp_type, type_entries in by_type.items():
        if exp_type == 'PathwayAnalysis':
            path = Path(ds_name) / 'dataset' / 'pathway_entries.json'
            with open(path, 'w') as f:
                json.dump(type_entries, f, indent=2, ensure_ascii=False)
            print(f"  Updated pathway_entries.json: {len(type_entries)} entries")
        elif exp_type == 'GeneKnockout':
            path = Path(ds_name) / 'dataset' / 'gene_knockout_entries.json'
            with open(path, 'w') as f:
                json.dump(type_entries, f, indent=2, ensure_ascii=False)
            print(f"  Updated gene_knockout_entries.json: {len(type_entries)} entries")

print("\n" + "="*80)
print("Cleaning Complete!")
print("="*80)

