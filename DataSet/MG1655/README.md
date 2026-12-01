# MG1655 Dataset (iAF1260 Model)

**Organism**: *Escherichia coli* K-12 MG1655  
**Model**: iAF1260 (1260 genes, 2381 reactions, 1039 metabolites)  
**Total Entries**: 109  
**Source Paper**: Feist et al. (2007) *Molecular Systems Biology* 3:121

---

## Overview

Comprehensive validation dataset for the iAF1260 genome-scale metabolic model, containing experimental and computational data for 5 types of metabolic analyses.

---

## Statistics

| Experiment Type | Count | Reliability |
|----------------|-------|-------------|
| FBA | 17 | 2 pub, 15 pub |
| Gene Knockout | 33 | 33 exp |
| Phenotype Prediction | 31 | 31 pub |
| Pathway Analysis | 15 | 5 pub, 10 comp |
| Constraint-Based | 13 | 4 pub, 9 comp |
| **Total** | **109** | **33 exp, 57 pub, 19 comp** |

**Reliability Legend**:
- exp = experimental (lab measurements)
- pub = published_computational (from paper)
- comp = self_computed (generated)

---

## Data Sources

### Original Paper Data
- **Feist et al. (2007)**: Genome-scale metabolic reconstruction
- **DOI**: 10.1038/msb4100155
- **Supplementary Files**: 
  - `msb4100155-s3.xml` - iAF1260 SBML model
  - `msb4100155-s4.xls` - Carbon source predictions
  - `msb4100155-s5.xls` - Flux distributions

### Experimental Validation
- **Keio Collection**: Gene knockout phenotypes (Baba et al. 2006)
- 33 gene knockouts with experimental vs computational comparison

---

## Files

```
MG1655/
├── README.md                          # This file
├── MG1655_complete_dataset.json       # All 109 entries combined
├── dataset/
│   ├── fba_entries.json              # 17 FBA entries
│   ├── gene_knockout_entries.json    # 33 gene knockout entries
│   ├── phenotype_entries.json        # 31 phenotype entries
│   ├── pathway_entries.json          # 15 pathway entries
│   └── constraint_entries.json       # 13 constraint entries
├── Source/
│   ├── msb4100155-s3.xml             # iAF1260 SBML model
│   ├── msb4100155-s4.xls             # Carbon source data
│   ├── msb4100155-s5.xls             # Flux distributions
│   └── [other supplementary files]
└── scripts/
    ├── extract_*.py                   # Data extraction scripts
    └── merge_all_datasets.py          # Dataset merging script
```

---

## Usage Example

```python
import json

# Load complete dataset
with open('MG1655_complete_dataset.json') as f:
    data = json.load(f)

# Access entries
entries = data['entries']
metadata = data['dataset_metadata']

# Filter by reliability
experimental = [e for e in entries 
                if e['source']['reliability'] == 'experimental']
print(f"Experimental entries: {len(experimental)}")  # 33

# Filter by type
gene_knockouts = [e for e in entries
                  if e['experiment_type'] == 'GeneKnockout']
print(f"Gene knockout entries: {len(gene_knockouts)}")  # 33
```

---

## Key Features

✅ **High Experimental Content**: 33/109 (30.3%) with lab validation  
✅ **Published Model**: Well-established iAF1260 reconstruction  
✅ **Keio Collection Data**: Gold-standard gene knockout phenotypes  
✅ **Diverse Experiments**: All 5 experiment types covered  
✅ **SBML Available**: Complete model in standardized format  

---

## Citation

If you use this dataset, please cite:

> Feist AM, Henry CS, Reed JL, Krummenacker M, Joyce AR, Karp PD, Broadbelt LJ, Hatzimanikatis V, Palsson BØ. (2007) A genome-scale metabolic reconstruction for Escherichia coli K-12 MG1655 that accounts for 1260 ORFs and thermodynamic information. *Molecular Systems Biology* 3:121.

---

**Last Updated**: 2025-10-17  
**Version**: 2.0
