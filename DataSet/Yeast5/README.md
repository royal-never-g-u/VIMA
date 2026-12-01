# Yeast5 Dataset (Yeast 5.0 Model)

**Organism**: *Saccharomyces cerevisiae* BY4741  
**Model**: Yeast 5.0 (923 genes, 1761 reactions, 1168 metabolites)  
**Total Entries**: 122  
**Source Paper**: Heavner et al. (2012) *BMC Systems Biology* 6:55

---

## Overview

High-quality yeast metabolic model validation dataset with the **highest experimental validation rate** (77.9%) among all datasets. Includes comprehensive gene knockout and phenotype data from established databases.

---

## Statistics

| Experiment Type | Count | Reliability |
|----------------|-------|-------------|
| FBA | 5 | 5 pub |
| Gene Knockout | 50 | 50 exp |
| Phenotype Prediction | 40 | 40 exp |
| Pathway Analysis | 15 | 5 exp, 10 comp |
| Constraint-Based | 12 | 3 pub, 9 comp |
| **Total** | **122** | **95 exp, 8 pub, 19 comp** |

**Reliability Legend**:
- exp = experimental (YKO, SGD databases)
- pub = published_computational (from paper)
- comp = self_computed (generated)

---

## Data Sources

### Original Paper Data
- **Heavner et al. (2012)**: Yeast 5 expanded reconstruction
- **DOI**: 10.1186/1752-0509-6-55
- **Supplementary Files**:
  - `Yeast5.xml` - Updated Yeast 5.0 SBML model
  - `Table S3` - YKO comparison (50 knockouts)
  - `Table S4` - SGD auxotroph validation (40 phenotypes)

### Experimental Databases
- **YKO (Yeast Knockout)**: Systematic gene deletion phenotypes
- **SGD (Saccharomyces Genome Database)**: Curated auxotroph data
- **95 entries** (77.9%) directly from experimental measurements

---

## Files

```
Yeast5/
├── README.md                          # This file
├── Yeast5_complete_dataset.json       # All 122 entries combined
├── dataset/
│   ├── fba_entries.json              # 5 FBA entries
│   ├── gene_knockout_entries.json    # 50 gene knockout entries (all exp)
│   ├── phenotype_entries.json        # 40 phenotype entries (all exp)
│   ├── pathway_entries.json          # 15 pathway entries
│   └── constraint_entries.json       # 12 constraint entries
├── Source/
│   ├── Yeast5.xml                    # Yeast 5.0 SBML model
│   ├── metabolicnetwork_heavner_2012_tables.xlsx  # All supplementary tables
│   └── verification_testYeastModel.m  # MATLAB validation script
└── scripts/
    ├── extract_gene_knockout.py      # Extract from Table S3 (YKO)
    ├── extract_phenotype.py          # Extract from Table S4 (SGD)
    └── extract_*.py                   # Other extraction scripts
```

---

## Usage Example

```python
import json

# Load complete dataset
with open('Yeast5_complete_dataset.json') as f:
    data = json.load(f)

entries = data['entries']

# Get experimental entries (95 out of 122)
experimental = [e for e in entries 
                if e['source']['reliability'] == 'experimental']
print(f"Experimental: {len(experimental)}")  # 95

# All gene knockouts are experimental
gene_knockouts = [e for e in entries
                  if e['experiment_type'] == 'GeneKnockout']
print(f"Gene knockouts (all exp): {len(gene_knockouts)}")  # 50

# All phenotypes are experimental
phenotypes = [e for e in entries
              if e['experiment_type'] == 'PhenotypePrediction']
print(f"Phenotypes (all exp): {len(phenotypes)}")  # 40

# Many include prediction accuracy
with_accuracy = [e for e in entries
                 if 'prediction_accuracy' in e.get('expected_results', {})]
print(f"With prediction accuracy: {len(with_accuracy)}")
```

---

## Key Features

✅ **Highest Experimental Rate**: 95/122 (77.9%) from lab data  
✅ **All Knockouts Experimental**: 50/50 from YKO database  
✅ **All Phenotypes Experimental**: 40/40 from SGD database  
✅ **Eukaryotic Model**: Yeast vs E. coli diversity  
✅ **Compartmentalization**: Multiple cellular compartments  
✅ **Gold Standard**: Best for eukaryotic model validation  

---

## Highlights

- **Only eukaryotic dataset** (vs 3 prokaryotic)
- **Highest experimental validation rate** (77.9% vs ~30-40% for others)
- **50 gene knockouts** from systematic YKO project
- **40 auxotroph predictions** from curated SGD database
- Includes peroxisomal, mitochondrial, and other compartments

---

## Comparison with E. coli Datasets

| Feature | Yeast5 | iJO1366 | MG1655 |
|---------|--------|---------|--------|
| Experimental % | **77.9%** | 40.1% | 30.3% |
| Organism | Eukaryote | Prokaryote | Prokaryote |
| Compartments | Multiple | Cytoplasm only | Cytoplasm only |
| Gene KO Source | **YKO** | Keio | Keio |
| Phenotype Source | **SGD** | Paper | Paper |

---

## Citation

If you use this dataset, please cite:

> Heavner BD, Smallbone K, Barker B, Mendes P, Walker LP. (2012) Yeast 5 - an expanded reconstruction of the Saccharomyces cerevisiae metabolic network. *BMC Systems Biology* 6:55.

For experimental data, also cite:

> **YKO**: Giaever G, et al. (2002) Functional profiling of the Saccharomyces cerevisiae genome. *Nature* 418:387-391.

> **SGD**: Cherry JM, et al. (2012) Saccharomyces Genome Database: the genomics resource of budding yeast. *Nucleic Acids Res* 40:D700-705.

---

**Last Updated**: 2025-10-17  
**Version**: 2.0
