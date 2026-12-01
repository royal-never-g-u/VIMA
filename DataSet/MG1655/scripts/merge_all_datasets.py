"""
Merge all dataset entries (all 5 experiment types)
"""
import json
from datetime import date

def load_json(filepath):
    """Load JSON file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def validate_entry(entry):
    """Validate entry has all required fields"""
    required_fields = [
        'entry_id', 'experiment_type', 'task_description',
        'experimental_setup', 'model', 'computational_parameters',
        'expected_results', 'source'
    ]
    for field in required_fields:
        if field not in entry:
            return False, f"Missing field: {field}"
    return True, "OK"

def main():
    """Merge all dataset entries from 5 experiment types"""
    print("Loading all dataset types...")
    print("="*70)
    
    all_data = []
    
    # Load FBA entries
    fba_data = load_json('../dataset/fba_entries.json')
    fba_entries = fba_data if isinstance(fba_data, list) else fba_data.get('entries', [])
    print(f"  ✓ FBA: {len(fba_entries)} entries")
    all_data.extend(fba_entries)
    
    # Load Gene Knockout entries
    gk_data = load_json('../dataset/gene_knockout_entries.json')
    gk_entries = gk_data if isinstance(gk_data, list) else gk_data.get('entries', [])
    print(f"  ✓ Gene Knockout: {len(gk_entries)} entries")
    all_data.extend(gk_entries)
    
    # Load Phenotype Prediction entries
    pp_data = load_json('../dataset/phenotype_entries.json')
    pp_entries = pp_data if isinstance(pp_data, list) else pp_data.get('entries', [])
    print(f"  ✓ Phenotype Prediction: {len(pp_entries)} entries")
    all_data.extend(pp_entries)
    
    # Load Pathway Analysis entries
    pa_data = load_json('../dataset/pathway_entries.json')
    pa_entries = pa_data if isinstance(pa_data, list) else pa_data.get('entries', [])
    print(f"  ✓ Pathway Analysis: {len(pa_entries)} entries")
    all_data.extend(pa_entries)
    
    # Load Constraint-Based Analysis entries
    ca_data = load_json('../dataset/constraint_entries.json')
    ca_entries = ca_data if isinstance(ca_data, list) else ca_data.get('entries', [])
    print(f"  ✓ Constraint-Based Analysis: {len(ca_entries)} entries")
    all_data.extend(ca_entries)
    
    print(f"\n{'='*70}")
    print(f"Total entries loaded: {len(all_data)}")
    
    # Validate all entries
    print(f"\nValidating entries...")
    valid_count = 0
    for entry in all_data:
        is_valid, msg = validate_entry(entry)
        if is_valid:
            valid_count += 1
        else:
            print(f"  ✗ {entry.get('entry_id', 'unknown')}: {msg}")
    
    print(f"  ✓ {valid_count}/{len(all_data)} entries are valid")
    
    # Create complete dataset
    complete_dataset = {
        "dataset_metadata": {
            "name": "MG1655_Complete_Dataset",
            "version": "1.0",
            "description": "Complete validation dataset for metabolic model computational experiments, extracted from Feist et al. 2007 E. coli K-12 MG1655 iAF1260 model. Includes all 5 experiment types: FBA, Gene Knockout, Phenotype Prediction, Pathway Analysis, and Constraint-Based Analysis.",
            "source_type": "literature",
            "creation_date": str(date.today()),
            "source_paper": {
                "title": "A genome-scale metabolic reconstruction for Escherichia coli K-12 MG1655 that accounts for 1260 ORFs and thermodynamic information",
                "authors": "Feist AM, Henry CS, Reed JL, Krummenacker M, Joyce AR, Karp PD, Broadbelt LJ, Hatzimanikatis V, Palsson BØ",
                "journal": "Molecular Systems Biology",
                "year": 2007,
                "volume": 3,
                "pages": 121,
                "doi": "10.1038/msb4100155",
                "pmid": "17593909",
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC1911197/"
            },
            "statistics": {
                "total_entries": len(all_data),
                "by_experiment_type": {
                    "FBA": len(fba_entries),
                    "GeneKnockout": len(gk_entries),
                    "PhenotypePrediction": len(pp_entries),
                    "PathwayAnalysis": len(pa_entries),
                    "ConstraintBasedAnalysis": len(ca_entries)
                }
            }
        },
        "entries": all_data
    }
    
    # Save complete dataset
    output_file = '../MG1655_complete_dataset.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(complete_dataset, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*70}")
    print(f"✓ Complete dataset created successfully!")
    print(f"{'='*70}")
    print(f"Total entries: {len(all_data)}")
    print(f"  - FBA: {len(fba_entries)}")
    print(f"  - Gene Knockout: {len(gk_entries)}")
    print(f"  - Phenotype Prediction: {len(pp_entries)}")
    print(f"  - Pathway Analysis: {len(pa_entries)}")
    print(f"  - Constraint-Based Analysis: {len(ca_entries)}")
    print(f"{'='*70}")
    print(f"✓ Saved to {output_file}")
    print(f"{'='*70}")
    
    return complete_dataset

if __name__ == "__main__":
    main()

