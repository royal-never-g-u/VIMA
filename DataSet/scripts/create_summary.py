#!/usr/bin/env python3
"""
Create Summary Combined Dataset
Collect data from all 4 datasets and organize by task type
"""

import json
from pathlib import Path
from datetime import date

print("="*80)
print("Creating Summary Combined Dataset")
print("="*80)

# Dataset list
datasets = ['MG1655', 'Cobra', 'iJO1366', 'Yeast5']

# Collect all data
all_entries = []
by_type = {
    'FBA': [],
    'GeneKnockout': [],
    'PhenotypePrediction': [],
    'PathwayAnalysis': [],
    'ConstraintBasedAnalysis': []
}

by_dataset = {}
by_reliability = {}

print("\nCollecting data from each dataset...")
for ds_name in datasets:
    print(f"\n{ds_name}:")
    
    # Load complete dataset
    complete_path = Path(ds_name) / f"{ds_name}_complete_dataset.json"
    with open(complete_path) as f:
        data = json.load(f)
    
    entries = data['entries']
    print(f"  Entry count: {len(entries)}")
    
    # Statistics
    ds_counts = {}
    for entry in entries:
        exp_type = entry['experiment_type']
        
        # Add source information
        if 'source_dataset' not in entry:
            entry['source_dataset'] = ds_name
        
        # Categorize
        by_type[exp_type].append(entry)
        all_entries.append(entry)
        
        # Count statistics
        ds_counts[exp_type] = ds_counts.get(exp_type, 0) + 1
        by_dataset[ds_name] = by_dataset.get(ds_name, 0) + 1
        
        # Reliability statistics
        rel = entry.get('source', {}).get('reliability', 'unknown')
        by_reliability[rel] = by_reliability.get(rel, 0) + 1
    
    for exp_type, count in sorted(ds_counts.items()):
        print(f"    {exp_type}: {count}")

print("\n" + "="*80)
print("Summary Statistics")
print("="*80)

print(f"\nTotal entries: {len(all_entries)}")
print("\nBy type:")
for exp_type, entries in sorted(by_type.items()):
    print(f"  {exp_type}: {len(entries)}")

print("\nBy dataset:")
for ds, count in sorted(by_dataset.items()):
    print(f"  {ds}: {count}")

print("\nBy reliability:")
for rel, count in sorted(by_reliability.items()):
    pct = count / len(all_entries) * 100
    print(f"  {rel}: {count} ({pct:.1f}%)")

# Create Summary folder structure
summary_dir = Path('Summary')
summary_dir.mkdir(exist_ok=True)

print("\n" + "="*80)
print("Saving datasets organized by type")
print("="*80)

# Save datasets by type
for exp_type, entries in by_type.items():
    filename = f"{exp_type}_all.json"
    filepath = summary_dir / filename
    
    dataset = {
        "dataset_metadata": {
            "name": f"All_{exp_type}_Combined",
            "version": "2.1",
            "description": f"Combined {exp_type} entries from all datasets (MG1655, Cobra, iJO1366, Yeast5)",
            "creation_date": str(date.today()),
            "source_datasets": datasets,
            "statistics": {
                "total_entries": len(entries),
                "by_source_dataset": {}
            }
        },
        "entries": entries
    }
    
    # Count each source
    for entry in entries:
        source_ds = entry.get('source_dataset', 'unknown')
        dataset['dataset_metadata']['statistics']['by_source_dataset'][source_ds] = \
            dataset['dataset_metadata']['statistics']['by_source_dataset'].get(source_ds, 0) + 1
    
    # Save
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    print(f"✅ {filename}: {len(entries)} entries")
    for ds in datasets:
        count = dataset['dataset_metadata']['statistics']['by_source_dataset'].get(ds, 0)
        if count > 0:
            print(f"     {ds}: {count}")

# Save complete dataset
print("\n" + "="*80)
print("Saving complete dataset")
print("="*80)

complete_dataset = {
    "dataset_metadata": {
        "name": "Metabolic_Model_Validation_Complete",
        "version": "2.1",
        "description": "Complete validation dataset combining all entries from MG1655, Cobra, iJO1366, and Yeast5 datasets",
        "creation_date": str(date.today()),
        "source_datasets": datasets,
        "statistics": {
            "total_entries": len(all_entries),
            "by_experiment_type": {k: len(v) for k, v in by_type.items()},
            "by_source_dataset": by_dataset,
            "by_reliability": by_reliability
        },
        "experiment_types": {
            "FBA": "Flux Balance Analysis - predict growth rates",
            "GeneKnockout": "Gene knockout analysis - predict gene essentiality",
            "PhenotypePrediction": "Phenotype prediction - predict growth capabilities",
            "PathwayAnalysis": "Pathway analysis - analyze metabolic pathway activity",
            "ConstraintBasedAnalysis": "Constraint-based analysis - analyze constraint effects"
        }
    },
    "entries": all_entries
}

complete_path = summary_dir / "Complete_Dataset.json"
with open(complete_path, 'w', encoding='utf-8') as f:
    json.dump(complete_dataset, f, indent=2, ensure_ascii=False)

print(f"✅ Complete_Dataset.json: {len(all_entries)} entries")

# Create README
print("\n" + "="*80)
print("Creating Summary README")
print("="*80)

readme_content = f"""# Summary - Combined Datasets

**Version**: 2.1  
**Date**: {date.today()}  
**Total Entries**: {len(all_entries)}

---

## Overview

This folder contains combined datasets from all sources (MG1655, Cobra, iJO1366, Yeast5), organized by experiment type for easy access.

---

## Files

### By Experiment Type

| File | Type | Entries | Description |
|------|------|---------|-------------|
| `FBA_all.json` | FBA | {len(by_type['FBA'])} | All Flux Balance Analysis entries |
| `GeneKnockout_all.json` | Gene KO | {len(by_type['GeneKnockout'])} | All gene knockout entries |
| `PhenotypePrediction_all.json` | Phenotype | {len(by_type['PhenotypePrediction'])} | All phenotype prediction entries |
| `PathwayAnalysis_all.json` | Pathway | {len(by_type['PathwayAnalysis'])} | All pathway analysis entries |
| `ConstraintBasedAnalysis_all.json` | Constraint | {len(by_type['ConstraintBasedAnalysis'])} | All constraint-based entries |

### Complete Dataset

| File | Entries | Description |
|------|---------|-------------|
| `Complete_Dataset.json` | {len(all_entries)} | All entries combined |

---

## Statistics

### By Experiment Type

| Type | Count | Percentage |
|------|-------|------------|
| FBA | {len(by_type['FBA'])} | {len(by_type['FBA'])/len(all_entries)*100:.1f}% |
| Gene Knockout | {len(by_type['GeneKnockout'])} | {len(by_type['GeneKnockout'])/len(all_entries)*100:.1f}% |
| Phenotype Prediction | {len(by_type['PhenotypePrediction'])} | {len(by_type['PhenotypePrediction'])/len(all_entries)*100:.1f}% |
| Pathway Analysis | {len(by_type['PathwayAnalysis'])} | {len(by_type['PathwayAnalysis'])/len(all_entries)*100:.1f}% |
| Constraint-Based | {len(by_type['ConstraintBasedAnalysis'])} | {len(by_type['ConstraintBasedAnalysis'])/len(all_entries)*100:.1f}% |

### By Source Dataset

| Dataset | Count | Percentage |
|---------|-------|------------|
| MG1655 | {by_dataset['MG1655']} | {by_dataset['MG1655']/len(all_entries)*100:.1f}% |
| Cobra | {by_dataset['Cobra']} | {by_dataset['Cobra']/len(all_entries)*100:.1f}% |
| iJO1366 | {by_dataset['iJO1366']} | {by_dataset['iJO1366']/len(all_entries)*100:.1f}% |
| Yeast5 | {by_dataset['Yeast5']} | {by_dataset['Yeast5']/len(all_entries)*100:.1f}% |

### By Reliability

| Level | Count | Percentage |
|-------|-------|------------|
| Experimental | {by_reliability.get('experimental', 0)} | {by_reliability.get('experimental', 0)/len(all_entries)*100:.1f}% |
| Published Computational | {by_reliability.get('published_computational', 0)} | {by_reliability.get('published_computational', 0)/len(all_entries)*100:.1f}% |
| Self-Computed | {by_reliability.get('self_computed', 0)} | {by_reliability.get('self_computed', 0)/len(all_entries)*100:.1f}% |

---

## Usage

### Load All Data

```python
import json

# Load complete dataset
with open('Summary/Complete_Dataset.json') as f:
    data = json.load(f)

all_entries = data['entries']
metadata = data['dataset_metadata']
```

### Load by Type

```python
# Load only FBA entries
with open('Summary/FBA_all.json') as f:
    fba_data = json.load(f)

fba_entries = fba_data['entries']
```

### Filter by Source

```python
# Get entries from specific dataset
mg1655_entries = [e for e in all_entries 
                  if e.get('source_dataset') == 'MG1655']

# Get entries from E. coli datasets
ecoli_entries = [e for e in all_entries
                 if e.get('source_dataset') in ['MG1655', 'Cobra', 'iJO1366']]

# Get entries from yeast
yeast_entries = [e for e in all_entries
                 if e.get('source_dataset') == 'Yeast5']
```

### Filter by Reliability

```python
# Get only experimental data
experimental = [e for e in all_entries
                if e['source']['reliability'] == 'experimental']

# Get reliable data (experimental + published)
reliable = [e for e in all_entries
            if e['source']['reliability'] in ['experimental', 'published_computational']]
```

---

## Source Datasets

- **MG1655**: E. coli K-12 MG1655 (iAF1260 model)
- **Cobra**: E. coli core (e_coli_core model) 
- **iJO1366**: E. coli K-12 MG1655 (iJO1366 model)
- **Yeast5**: S. cerevisiae (Yeast5 model)

See individual dataset folders for detailed documentation.

---

**Created**: {date.today()}  
**Version**: 2.1
"""

readme_path = summary_dir / "README.md"
with open(readme_path, 'w', encoding='utf-8') as f:
    f.write(readme_content)

print("✅ README.md created")

print("\n" + "="*80)
print("Summary Creation Complete!")
print("="*80)
print(f"\nFiles location: Summary/")
print(f"  - Complete_Dataset.json ({len(all_entries)} entries)")
print(f"  - FBA_all.json ({len(by_type['FBA'])} entries)")
print(f"  - GeneKnockout_all.json ({len(by_type['GeneKnockout'])} entries)")
print(f"  - PhenotypePrediction_all.json ({len(by_type['PhenotypePrediction'])} entries)")
print(f"  - PathwayAnalysis_all.json ({len(by_type['PathwayAnalysis'])} entries)")
print(f"  - ConstraintBasedAnalysis_all.json ({len(by_type['ConstraintBasedAnalysis'])} entries)")
print(f"  - README.md")
print("="*80)

