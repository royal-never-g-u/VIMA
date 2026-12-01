# iJO1366 Dataset (iJO1366 Model)

**Organism**: *Escherichia coli* K-12 MG1655  
**Model**: iJO1366 (1366 genes, 2583 reactions, 1805 metabolites)  
**Total Entries**: 137  
**Source Paper**: Orth et al. (2011) *Molecular Systems Biology* 7:535

---

## Overview

Most comprehensive E. coli dataset with extensive experimental validation. Updated iAF1260 model with 106 additional genes and improved annotations.

---

## Statistics

| Experiment Type | Count | Reliability |
|----------------|-------|-------------|
| FBA | 25 | 25 pub |
| Gene Knockout | 50 | 50 exp |
| Phenotype Prediction | 30 | 5 exp, 25 pub |
| Pathway Analysis | 15 | 5 pub, 10 comp |
| Constraint-Based | 17 | 8 pub, 9 comp |
| **Total** | **137** | **55 exp, 63 pub, 19 comp** |

**Reliability Legend**:
- exp = experimental (Keio Collection)
- pub = published_computational (from paper)
- comp = self_computed (generated)

---

## Data Sources

### Original Paper Data
- **Orth et al. (2011)**: Comprehensive E. coli metabolism reconstruction
- **DOI**: 10.1038/msb.2011.65
- **Supplementary Files**:
  - `msb201165-s2.xls` - Supplementary tables including:
    - Table 1: Growth phenotypes across conditions
    - Table 12: 180+ carbon source growth rates
  - `msb201165-s3.xml` - iJO1366 SBML model

### Experimental Validation
- **Keio Collection**: 50 gene knockouts with experimental comparison
- **Growth Screens**: Experimental phenotypes from paper
- All 50 gene knockouts include prediction accuracy (TP/TN/FP/FN)

---

## Files

```
iJO1366/
├── README.md                          # This file
├── iJO1366_complete_dataset.json      # All 137 entries combined
├── dataset/
│   ├── fba_entries.json              # 25 FBA entries
│   ├── gene_knockout_entries.json    # 50 gene knockout entries (all exp validated)
│   ├── phenotype_entries.json        # 30 phenotype entries
│   ├── pathway_entries.json          # 15 pathway entries
│   └── constraint_entries.json       # 17 constraint entries
├── Source/
│   ├── msb201165-s2.xls              # Supplementary data tables
│   ├── msb201165-s3.xml              # iJO1366 SBML model
│   └── [other files]
└── scripts/
    ├── extract_*.py                   # Data extraction scripts
    ├── expand_fba.py                  # FBA expansion from Table 12
    └── update_with_comparison.py      # Add exp vs comp comparison
```

---

## Usage Example

```python
import json

# Load complete dataset
with open('iJO1366_complete_dataset.json') as f:
    data = json.load(f)

entries = data['entries']

# Get entries with experimental validation
experimental = [e for e in entries 
                if e['source']['reliability'] == 'experimental']
print(f"Experimental: {len(experimental)}")  # 55

# Get gene knockouts with prediction accuracy
gene_ko_with_accuracy = [
    e for e in entries 
    if e['experiment_type'] == 'GeneKnockout' 
    and 'prediction_accuracy' in e.get('expected_results', {})
]
print(f"Gene KOs with accuracy: {len(gene_ko_with_accuracy)}")  # 50

# Count correct predictions
correct = [e for e in gene_ko_with_accuracy
           if 'True' in e['expected_results']['prediction_accuracy']]
print(f"Correct predictions: {len(correct)}")
```

---

## Key Features

✅ **Highest Experimental Content**: 55/137 (40.1%) with lab validation  
✅ **All Gene KOs Validated**: 50/50 include exp vs comp comparison  
✅ **Most Comprehensive Model**: Largest E. coli reconstruction  
✅ **Extensive FBA Data**: 25 carbon source growth rates  
✅ **Prediction Accuracy**: TP/TN/FP/FN labels available  

---

## Highlights

- **50 gene knockouts** with experimental validation
- **20 new FBA entries** from Table 12 (carbon source screen)
- **5 new constraint entries** from Table 1 (condition comparisons)
- All experimental entries from Keio Collection
- Best dataset for accuracy benchmarking

---

## Citation

If you use this dataset, please cite:

> Orth JD, Conrad TM, Na J, Lerman JA, Nam H, Feist AM, Palsson BØ. (2011) A comprehensive genome-scale reconstruction of Escherichia coli metabolism—2011. *Molecular Systems Biology* 7:535.

For experimental data, also cite:

> Baba T, et al. (2006) Construction of Escherichia coli K-12 in-frame, single-gene knockout mutants: the Keio collection. *Mol Syst Biol* 2:2006.0008.

---

**Last Updated**: 2025-10-17  
**Version**: 2.0
