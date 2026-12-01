#!/usr/bin/env python3
"""
Merge all Yeast 5 dataset entries into complete dataset
"""

import json
from pathlib import Path
from datetime import date

def load_entries(filename):
    """Load entries from JSON file"""
    path = Path(__file__).parent.parent / "dataset" / filename
    if path.exists():
        with open(path, 'r') as f:
            return json.load(f)
    return []

def create_complete_dataset():
    """Merge all entries into complete dataset"""
    
    fba_entries = load_entries("fba_entries.json")
    gene_knockout_entries = load_entries("gene_knockout_entries.json")
    phenotype_entries = load_entries("phenotype_entries.json")
    pathway_entries = load_entries("pathway_entries.json")
    constraint_entries = load_entries("constraint_entries.json")
    
    all_entries = []
    all_entries.extend(fba_entries)
    all_entries.extend(gene_knockout_entries)
    all_entries.extend(phenotype_entries)
    all_entries.extend(pathway_entries)
    all_entries.extend(constraint_entries)
    
    dataset = {
        "dataset_metadata": {
            "name": "Yeast5_Complete_Dataset",
            "version": "1.0",
            "description": "Complete validation dataset for Saccharomyces cerevisiae metabolic model computational experiments, extracted from Heavner et al. 2012 Yeast 5 model with experimental validation data from Yeast Deletion Project (YKO) and Saccharomyces Genome Database (SGD). Includes all 5 experiment types: FBA, Gene Knockout, Phenotype Prediction, Pathway Analysis, and Constraint-Based Analysis.",
            "source_type": "literature",
            "creation_date": str(date.today()),
            "source_paper": {
                "title": "Yeast 5 - an expanded reconstruction of the Saccharomyces cerevisiae metabolic network",
                "authors": "Heavner BD, Smallbone K, Barker B, Mendes P, Walker LP",
                "journal": "BMC Systems Biology",
                "year": 2012,
                "volume": 6,
                "pages": "55",
                "doi": "10.1186/1752-0509-6-55",
                "pmid": "22672760",
                "url": "https://bmcsystbiol.biomedcentral.com/articles/10.1186/1752-0509-6-55"
            },
            "model_info": {
                "name": "Yeast5",
                "organism": "Saccharomyces cerevisiae",
                "genes_count": 923,
                "reactions_count": 1761,
                "metabolites_count": 1168
            },
            "statistics": {
                "total_entries": len(all_entries),
                "by_experiment_type": {
                    "FBA": len(fba_entries),
                    "GeneKnockout": len(gene_knockout_entries),
                    "PhenotypePrediction": len(phenotype_entries),
                    "PathwayAnalysis": len(pathway_entries),
                    "ConstraintBasedAnalysis": len(constraint_entries)
                }
            }
        },
        "entries": all_entries
    }
    
    return dataset

def save_complete_dataset(dataset):
    """Save complete dataset to JSON file"""
    output_path = Path(__file__).parent.parent / "Yeast5_complete_dataset.json"
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    print(f"Saved complete dataset to {output_path}")
    return output_path

def print_statistics(dataset):
    """Print dataset statistics"""
    metadata = dataset['dataset_metadata']
    stats = metadata['statistics']
    
    print("\n" + "="*80)
    print("YEAST 5 DATASET STATISTICS")
    print("="*80)
    print(f"Dataset: {metadata['name']}")
    print(f"Model: {metadata['model_info']['name']}")
    print(f"Organism: {metadata['model_info']['organism']}")
    print(f"Total Entries: {stats['total_entries']}")
    print(f"\nBy Experiment Type:")
    for exp_type, count in stats['by_experiment_type'].items():
        print(f"  {exp_type}: {count}")
    print("="*80)

if __name__ == "__main__":
    dataset = create_complete_dataset()
    print_statistics(dataset)
    save_complete_dataset(dataset)

