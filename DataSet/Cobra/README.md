# Cobra Dataset (e_coli_core Model)

**Organism**: *Escherichia coli*  
**Model**: e_coli_core (137 genes, 95 reactions, 72 metabolites)  
**Total Entries**: 80  
**Source**: COBRA Toolbox tutorials + COBRApy test suites

---

## Overview

Educational and testing dataset derived from COBRA Toolbox tutorials and COBRApy unit tests, using the textbook E. coli core model.

⚠️ **Note**: This dataset primarily contains computational examples (63/80 entries are self-computed from tutorials). Use for educational purposes and method demonstration.

---

## Statistics

| Experiment Type | Count | Reliability |
|----------------|-------|-------------|
| FBA | 9 | 9 comp |
| Gene Knockout | 21 | 4 pub, 17 comp |
| Phenotype Prediction | 17 | 13 pub, 4 comp |
| Pathway Analysis | 15 | 5 comp, 10 comp |
| Constraint-Based | 18 | 9 comp, 9 comp |
| **Total** | **80** | **17 pub, 63 comp** |

**Reliability Legend**:
- pub = published_computational (BiGG Models)
- comp = self_computed (tutorials/tests)

---

## Data Sources

### COBRA Toolbox
- Tutorial examples from analysis modules
- FBA, FVA, gene knockout demonstrations
- Sources in `Source/COBRA_Toolbox/COBRA.tutorials/`

### COBRApy
- Unit test cases
- BiGG Models e_coli_core entries (17 entries)
- Sources in `Source/COBRApy/`

### Model
- **e_coli_core**: Textbook model for E. coli core metabolism
- Commonly used for teaching and algorithm testing

---

## Files

```
Cobra/
├── README.md                          # This file
├── Cobra_complete_dataset.json        # All 80 entries combined
├── dataset/
│   ├── fba_entries.json              # 9 FBA entries
│   ├── gene_knockout_entries.json    # 21 gene knockout entries
│   ├── phenotype_entries.json        # 17 phenotype entries
│   ├── pathway_entries.json          # 15 pathway entries
│   └── constraint_entries.json       # 18 constraint entries
├── Source/
│   ├── COBRA_Toolbox/                # Tutorial source code
│   └── COBRApy/                      # Test suite source code
└── scripts/
    └── extract_*.py                   # Data extraction scripts
```

---

## Usage Recommendations

### ✅ Good For:
- **Educational**: Learning about metabolic modeling
- **Method Development**: Testing new algorithms
- **Tutorials**: Demonstrating COBRA workflows
- **Benchmarking**: Computational performance tests

### ⚠️ Not Recommended For:
- **Validation**: Very limited experimental data (0 entries)
- **Accuracy Assessment**: Mostly self-computed results
- **Publication**: Should use datasets with experimental validation

---

## Usage Example

```python
import json

# Load dataset
with open('Cobra_complete_dataset.json') as f:
    data = json.load(f)

entries = data['entries']

# Note: Only 17 entries from BiGG (reliable)
bigg_entries = [e for e in entries 
                if e['source']['reliability'] == 'published_computational']
print(f"BiGG entries: {len(bigg_entries)}")  # 17

# 63 entries are tutorial-based
tutorial_entries = [e for e in entries
                    if e['source']['reliability'] == 'self_computed']
print(f"Tutorial entries: {len(tutorial_entries)}")  # 63
```

---

## Key Features

✅ **Educational Value**: Rich tutorial examples  
✅ **Small Model**: Fast computation, easy to understand  
✅ **COBRA Standard**: Widely used in teaching  
⚠️ **Limited Experimental**: No lab validation data  
⚠️ **Mostly Computed**: 78.8% self-generated entries  

---

## References

- **COBRA Toolbox**: Heirendt L, et al. (2019) Creation and analysis of biochemical constraint-based models using the COBRA Toolbox v.3.0. *Nat Protoc* 14:639-702
- **COBRApy**: Ebrahim A, et al. (2013) COBRApy: COnstraints-Based Reconstruction and Analysis for Python. *BMC Syst Biol* 7:74
- **BiGG Models**: King ZA, et al. (2016) BiGG Models: A platform for integrating, standardizing and sharing genome-scale models. *Nucleic Acids Res* 44:D515-522

---

**Last Updated**: 2025-10-17  
**Version**: 2.0
