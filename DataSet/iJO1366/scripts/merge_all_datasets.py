#!/usr/bin/env python3
"""
Merge all dataset entries into complete iJO1366 dataset
"""

import json
from pathlib import Path
from datetime import date

def load_entries(filename):
    """Load entries from JSON file"""
    path = Path(__file__).parent.parent / "dataset" / filename
    if path.exists():
        with open(path, 'r', encoding='utf-8') as f:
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
            "name": "iJO1366_Complete_Dataset",
            "version": "1.0",
            "description": "Complete validation dataset for E. coli metabolic model computational experiments, extracted from Orth et al. 2011 iJO1366 model with experimental validation data. Includes all 5 experiment types: FBA, Gene Knockout, Phenotype Prediction, Pathway Analysis, and Constraint-Based Analysis.",
            "source_type": "literature",
            "creation_date": str(date.today()),
            "source_paper": {
                "title": "A comprehensive genome-scale reconstruction of Escherichia coli metabolism—2011",
                "authors": "Orth JD, Conrad TM, Na J, Lerman JA, Nam H, Feist AM, Palsson BØ",
                "journal": "Molecular Systems Biology",
                "year": 2011,
                "volume": 7,
                "pages": "535",
                "doi": "10.1038/msb.2011.65",
                "pmid": "21988831",
                "url": "https://www.embopress.org/doi/full/10.1038/msb.2011.65"
            },
            "model_info": {
                "name": "iJO1366",
                "organism": "Escherichia coli K-12 MG1655",
                "genes_count": 1366,
                "reactions_count": 2583,
                "metabolites_count": 1805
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
    output_path = Path(__file__).parent.parent / "iJO1366_complete_dataset.json"
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    print(f"Saved complete dataset to {output_path}")
    return output_path

def print_statistics(dataset):
    """Print dataset statistics"""
    metadata = dataset['dataset_metadata']
    stats = metadata['statistics']
    
    print("\n" + "="*80)
    print("DATASET STATISTICS")
    print("="*80)
    print(f"Dataset: {metadata['name']}")
    print(f"Model: {metadata['model_info']['name']}")
    print(f"Total Entries: {stats['total_entries']}")
    print(f"\nBy Experiment Type:")
    for exp_type, count in stats['by_experiment_type'].items():
        print(f"  {exp_type}: {count}")
    print("="*80)

if __name__ == "__main__":
    dataset = create_complete_dataset()
    print_statistics(dataset)
    save_complete_dataset(dataset)

