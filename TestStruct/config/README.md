# TestStruct Configuration Files

**Last Updated**: 2025-10-20

---

## 📋 Overview

This directory contains configuration files for the BioLLM evaluation testing framework, including type mappings, model mappings, and evaluation settings.

---

## 📁 Files

### 1. `type_mapping.json`

Maps experiment type names between DataSet and BioLLM system.

**Purpose**:
- Convert DataSet type names to BioLLM task types
- Provide template paths for each experiment type
- Define verification methods for each type

**Key Mappings**:

| DataSet Type | BioLLM Type | Task ID |
|--------------|-------------|---------|
| FBA | FBA | 1 |
| GeneKnockout | GeneDeletion | 2 |
| PhenotypePrediction | PhenotypePrediction | 3 |
| PathwayAnalysis | PathwayAnalysis | 4 |
| ConstraintBasedAnalysis | Constraint-Based | 6 |

**Usage**:
```python
import json

with open('config/type_mapping.json') as f:
    mapping = json.load(f)

# Get BioLLM type
biollm_type = mapping['dataset_to_biollm']['FBA']['biollm_type']

# Get template paths
config_template = mapping['dataset_to_biollm']['FBA']['config_template']
analysis_template = mapping['dataset_to_biollm']['FBA']['analysis_template']
```

---

### 2. `model_mapping.json`

Maps model names between DataSet and actual model files in downloads/.

**Purpose**:
- Handle model name variations (Yeast5 → iMM904)
- Map to actual file names in downloads/
- Provide biomass reaction IDs for each model

**Key Mappings**:

| DataSet Name | File Name | BioLLM Name | Entries |
|--------------|-----------|-------------|---------|
| iAF1260 | iAF1260.mat | iAF1260 | 150 |
| iJO1366 | iJO1366.mat | iJO1366 | 145 |
| Yeast5 | iMM904.mat | iMM904 | 121 |
| e_coli_core | E_coli_Core.mat | E_coli_Core | 57 |
| iND750 | iND750.mat | iND750 | 8 |

**Important Notes**:
- ⚠️ **Yeast5 = iMM904**: Dataset uses "Yeast5" but the actual BiGG model is "iMM904"
- ⚠️ **Case sensitivity**: e_coli_core vs E_coli_Core - handle both

**Usage**:
```python
import json

with open('config/model_mapping.json') as f:
    mapping = json.load(f)

# Get file name for a model
dataset_name = "Yeast5"
file_name = mapping['dataset_to_file'][dataset_name]['file_name']
# Returns: "iMM904.mat"

# Get biomass reaction
biollm_name = mapping['dataset_to_file'][dataset_name]['biollm_name']
biomass = mapping['biomass_reactions'][biollm_name]
# Returns: "BIOMASS_SC5_notrace"
```

---

### 3. `evaluation_config.json` (Planned)

Will contain evaluation run configuration settings.

**Planned Structure**:
```json
{
  "dataset_path": "../DataSet/Summary/Complete_Dataset.json",
  "mode": "lightweight",
  "sample_size": 50,
  "sampling_strategy": "stratified",
  "reliability_filter": ["experimental", "published_computational"],
  "type_filter": null,
  "save_interval": 10,
  "timeout_per_entry": 300,
  "continue_from_checkpoint": true,
  "output_dir": "results/runs"
}
```

---

## 🔧 Model Download Status

### Downloaded Models (7 files in downloads/)

| Model File | Size | DataSet Usage | Status |
|-----------|------|---------------|--------|
| iAF1260.mat | 33.2 MB | 150 entries | ✅ Ready |
| iJO1366.mat | - | 145 entries | ✅ Ready |
| iMM904.mat | 16.4 MB | 121 entries (as Yeast5) | ✅ Ready |
| E_coli_Core.mat | - | 57 entries (as e_coli_core) | ✅ Ready |
| iND750.mat | 11.5 MB | 8 entries | ✅ Ready |
| iJR904.mat | - | 0 entries | ℹ️ Extra |
| Recon3D.mat | - | 0 entries | ℹ️ Extra |

**Coverage**: 100% of DataSet models (481/481 entries covered)

### Model Download History

```
2025-10-20: Downloaded 3 models using download_missing_models.py
  ✅ iAF1260.mat (150 entries)
  ✅ iMM904.mat (121 entries as Yeast5)
  ✅ iND750.mat (8 entries)
```

---

## 📊 DataSet Coverage Analysis

### By Model

| Model | Entries | Coverage | Download Status |
|-------|---------|----------|-----------------|
| iAF1260 | 150 (31.2%) | High | ✅ Downloaded |
| iJO1366 | 145 (30.1%) | High | ✅ Already had |
| Yeast5/iMM904 | 121 (25.2%) | High | ✅ Downloaded |
| e_coli_core | 57 (11.8%) | Medium | ✅ Already had |
| iND750 | 8 (1.7%) | Low | ✅ Downloaded |
| **Total** | **481 (100%)** | **Complete** | **✅ Ready** |

### By Organism

| Organism | Models | Entries | Coverage |
|----------|--------|---------|----------|
| E. coli | iAF1260, iJO1366, e_coli_core | 352 (73.2%) | ✅ Complete |
| S. cerevisiae | Yeast5, iND750 | 129 (26.8%) | ✅ Complete |

---

## 🎯 Usage in Evaluation

### Loading Configuration

```python
import json
from pathlib import Path

# Load type mapping
with open('config/type_mapping.json') as f:
    type_map = json.load(f)

# Load model mapping
with open('config/model_mapping.json') as f:
    model_map = json.load(f)

# Example: Map dataset entry to BioLLM
entry = {...}  # From DataSet
dataset_type = entry['experiment_type']  # "GeneKnockout"
dataset_model = entry['model']['name']  # "Yeast5"

# Get BioLLM type
biollm_type = type_map['dataset_to_biollm'][dataset_type]['biollm_type']
# Returns: "GeneDeletion"

# Get model file
model_file = model_map['dataset_to_file'][dataset_model]['file_name']
# Returns: "iMM904.mat"

# Get full path
model_path = f"downloads/{model_file}"
# Returns: "downloads/iMM904.mat"
```

### Getting Template Paths

```python
# Get all template paths for an experiment type
type_info = type_map['dataset_to_biollm']['FBA']

config_template = type_info['config_template']
analysis_template = type_info['analysis_template']
report_template = type_info['report_template']
```

### Verification Configuration

```python
# Get verification type for a dataset entry
dataset_type = "GeneKnockout"
verification_info = type_map['verification_types'][dataset_type]

data_type = verification_info['data_type']  # "categorical"
possible_values = verification_info['possible_values']  # ["essential", "non-essential"]
```

---

## 🔍 Special Cases

### 1. Model Name Aliases

Some models have multiple names:
- **Yeast5 = iMM904** - Same model, different names in literature
- **e_coli_core = E_coli_Core** - Case variation

**Solution**: Use `model_aliases` in `model_mapping.json`

### 2. Missing Models

If a model is not in downloads/:
- Check `model_mapping.json` for alternatives
- Use `download_missing_models.py` script to download
- Update BiosimulationModels.txt after download

### 3. Type Name Differences

DataSet and BioLLM use different type names:
- **GeneKnockout** (DataSet) → **GeneDeletion** (BioLLM)
- **ConstraintBasedAnalysis** (DataSet) → **Constraint-Based** (BioLLM)

**Solution**: Use `dataset_to_biollm` mapping in `type_mapping.json`

---

## 🛠️ Maintenance

### Adding New Models

1. Download model to `downloads/`
2. Add entry to `BiosimulationModels.txt`
3. Add mapping to `model_mapping.json`
4. Test with evaluation script

### Adding New Experiment Types

1. Add mapping to `type_mapping.json`
2. Specify template paths
3. Define verification method
4. Add extractor in `extractors/`

---

## 📞 Notes

- All configuration files use English only
- JSON files use 2-space indentation
- Comments use `_comment` fields
- Always validate JSON after editing

---

**Status**: ✅ Complete and Ready for Use  
**Models Coverage**: 100% (481/481 entries)

