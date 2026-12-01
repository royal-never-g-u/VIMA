"""
Merge all Cobra dataset entries into a single complete JSON file
Following the structure of MG1655 dataset
"""
import json
from datetime import date

def load_json(filepath):
    """Load JSON file"""
    with open(filepath, 'r') as f:
        return json.load(f)

def main():
    print("="*70)
    print("Merging all Cobra datasets...")
    print("="*70)
    
    # Load all datasets (5 category files, same structure as MG1655)
    fba_data = load_json('../dataset/fba_entries.json')
    gk_data = load_json('../dataset/gene_knockout_entries.json')
    pp_data = load_json('../dataset/phenotype_entries.json')
    pa_data = load_json('../dataset/pathway_entries.json')
    ca_data = load_json('../dataset/constraint_entries.json')
    
    # Collect all entries
    all_entries = []
    all_entries.extend(fba_data['entries'])
    all_entries.extend(gk_data['entries'])
    all_entries.extend(pp_data['entries'])
    all_entries.extend(pa_data['entries'])
    all_entries.extend(ca_data['entries'])
    
    # Count by type (across all entries)
    type_counts = {}
    for entry in all_entries:
        exp_type = entry['experiment_type']
        type_counts[exp_type] = type_counts.get(exp_type, 0) + 1
    
    # Create complete dataset
    complete_dataset = {
        "dataset_metadata": {
            "name": "Cobra_Metabolic_Analysis",
            "version": "1.0",
            "description": "Comprehensive metabolic model computational experiment dataset from COBRA Toolbox and COBRApy sources. Contains verified entries from test suites and tutorial-guided analyses covering five types of metabolic experiments.",
            "source_type": "tool",
            "model": "e_coli_core (textbook model)",
            "total_entries": len(all_entries),
            "entry_counts_by_type": type_counts,
            "creation_date": str(date.today()),
            "references": [
                "COBRApy test suite",
                "COBRA Toolbox tutorials",
                "BiGG Models database"
            ]
        },
        "entries": all_entries
    }
    
    # Save complete dataset
    output_file = '../Cobra_complete_dataset.json'
    with open(output_file, 'w') as f:
        json.dump(complete_dataset, f, indent=2, ensure_ascii=False)
    
    # Print summary
    print(f"\n{'='*70}")
    print("Dataset Summary:")
    print(f"{'='*70}")
    print(f"Total entries: {len(all_entries)}")
    print(f"\nBreakdown by experiment type:")
    for exp_type, count in type_counts.items():
        print(f"  - {exp_type:25s}: {count:3d} entries")
    print(f"\n✓ Complete dataset saved to: {output_file}")
    print(f"{'='*70}")
    
    return complete_dataset

if __name__ == "__main__":
    main()

