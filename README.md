# BioLLM - Biological Large Language Model System

**Version:** 2.0  
**Last Updated:** 2025-10-23

---

## Project Overview

BioLLM is a comprehensive system for metabolic modeling analysis using Large Language Models. It supports multiple types of biological analyses through an intelligent agent system.

### Supported Analysis Types

1. **FBA (Flux Balance Analysis)** - Metabolic flux distribution and growth prediction
2. **Gene Knockout Analysis** - Gene essentiality and knockout effects
3. **Phenotype Prediction** - Growth phenotype under different conditions
4. **Pathway Analysis** - Metabolic pathway activity analysis
5. **Constraint-Based Analysis** - Parameter sensitivity analysis

### Key Features

- ✅ Natural language input for biological experiments
- ✅ Automated parameter extraction using LLM
- ✅ Dynamic medium configuration (carbon source, oxygen, nutrients)
- ✅ Comprehensive validation mechanisms
- ✅ Automated report generation
- ✅ Multiple LLM backend support (OpenAI, DeepSeek, vLLM)

---

## Quick Start

### Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### Running Analysis

```bash
# Start the web interface
python3 start_webapp.py

# Or use the command line
python3 agent.py
```

See `QUICK_START_GUIDE.md` for detailed instructions.

---

## Project Structure

```
BioLLM/
├── BioLLM/                    # Core system modules
│   ├── agent/                 # Agent system
│   ├── CodeTemplate/          # Analysis templates (optimized)
│   │   ├── FBA/              # FBA analysis
│   │   ├── GeneDeletion/     # Gene knockout
│   │   ├── PhenotypePrediction/
│   │   ├── PathwayAnalysis/
│   │   └── Constraint-Based Analysis/
│   └── Agent Prompts/         # LLM prompts and instructions
│       └── System Prompts/
│           └── Task Instructions/  # Parameter extraction guides
├── DataSet/                   # Experimental datasets
├── TestStruct/               # Testing and evaluation system
│   ├── docs/                 # Documentation and test reports
│   └── TestSet/              # Test cases
└── downloads/                # Downloaded models

See PROJECT_STRUCTURE.md for complete structure.
```

---

## Recent Optimization (2025-10-23)

All task type templates have been optimized following FBA's successful methodology:

### Improvements

- ✅ **Dynamic medium configuration** - No more hardcoded glucose/aerobic
- ✅ **Complete parameter coverage** - All dataset variables configurable
- ✅ **Validation mechanisms** - Config validation for all task types
- ✅ **Helper functions** - Standardized medium setup across all types
- ✅ **LLM instructions** - Complete parameter extraction guides

### Performance (FBA Results)

- ✅ **67x accuracy improvement** (>1000% → 14.84% MAPE)
- ✅ **100% file generation success**
- ✅ **100% biological plausibility**
- ✅ **5 perfect matches** (< 0.01% MAPE)

See `FINAL_SUMMARY.md` and `FINAL_VERIFICATION_REPORT.md` for details.

---

## Documentation

### Essential Guides

- **Quick Start:** `QUICK_START_GUIDE.md`
- **Project Structure:** `PROJECT_STRUCTURE.md`
- **Configuration:** `CONFIG_FILE_CONTROL_GUIDE.md`
- **Model Setup:** `MODEL_CONFIGURATION_GUIDE.md`

### Integration Guides

- **DeepSeek:** `DEEPSEEK_INTEGRATION_GUIDE.md`
- **vLLM:** `VLLM_INTEGRATION_GUIDE.md`

### Optimization References

- **FBA Optimization:** `TestStruct/docs/FBA_Template_Optimization_Guide.md`
- **Test Results:** `TestStruct/docs/FBA_13_Tests_Evaluation_Report.md`

---

## Configuration

### API Keys

Configure in `BioLLM/config.py`:
```python
OPENAI_API_KEY = "your-key-here"
DEEPSEEK_API_KEY = "your-key-here"  # Optional
```

### LLM Backend Selection

See `CONFIG_FILE_CONTROL_GUIDE.md` for switching between LLM providers.

---

## Testing

### Run Test Suite

```bash
cd TestStruct

# Test FBA (12 test cases)
python3 run_batch_evaluation.py --types FBA -y

# Test other types (3 cases each)
python3 run_batch_evaluation.py --types GeneKnockout -y
python3 run_batch_evaluation.py --types PhenotypePrediction -y
python3 run_batch_evaluation.py --types PathwayAnalysis -y
```

---

## Contributors

Developed as part of computational biology research.

---

## License

Research use only.

---

For detailed information, see the documentation files in the project root.
# Quick Start Guide - BioLLM Experiment Agent System

Last Updated: 2025-10-08
Status: Production Ready ✅

## What's New (2025-10-08)

### ✅ All 6 Task Types Validated and Working
- FBA, GeneDeletion, Constraint-Based, EvolutionaryAnalysis, PhenotypePrediction, PathwayAnalysis
- Complete workflow: LLM → Config → Template → Report → Gradio UI

### ✅ English-Only Output
- All Chinese text converted to English
- GeneDeletion now uses: Lethal, Severe, Moderate, Mild, No Effect

### ✅ Fixed Architecture
- Clear separation: Config (analysis params) vs Runtime (execution env)
- All MODEL_PATH variables provided by experiment agent at runtime

### ✅ Gradio UI Integration
- Correct output fields (analysis_results, report_content)
- Automatic results cleanup on startup
- No file accumulation

## Quick Start

### 1. Start Web Interface
```bash
cd /Users/wjgy/PycharmProjects/BioLLM
streamlit run agent.py
```

**Auto-cleanup on startup:**
- Cleans all results directories
- Ensures fresh environment
- Prevents file accumulation

### 2. Run Experiment Workflow Programmatically
```python
from BioLLM.experiment_workflow import run_experiment_workflow

result = run_experiment_workflow(
    task_type='FBA',
    model_name='E_coli_Core',
    model_location='downloads/E_coli_Core.mat',
    config_template_path='BioLLM/CodeTemplate/FBA/config_template.py',
    analysis_template_path='BioLLM/CodeTemplate/FBA/fba_analysis_template.py',
    report_template_path='BioLLM/ResultExample/FBA.txt',
    output_base_dir='results',
    basetext_dir='BioLLM/BaseText'
)

# Access results
if result['success']:
    print(result['report_content'])  # Full report text
    print(result['analysis_results']['output_directory'])  # Files location
```

### 3. Manual Cleanup
```python
from BioLLM.experiment_workflow import clean_all_results
clean_all_results()  # Cleans all results directories
```

## Available Task Types

### 1. FBA (Flux Balance Analysis)
Focus on metabolic flux optimization and growth rate predictions.

```python
task_type='FBA'
config_template_path='BioLLM/CodeTemplate/FBA/config_template.py'
analysis_template_path='BioLLM/CodeTemplate/FBA/fba_analysis_template.py'
report_template_path='BioLLM/ResultExample/FBA.txt'
```

### 2. GeneDeletion
Analyze gene essentiality and knockout effects.

```python
task_type='GeneDeletion'
config_template_path='BioLLM/CodeTemplate/GeneDeletion/config_template.py'
analysis_template_path='BioLLM/CodeTemplate/GeneDeletion/gene_deletion_analysis_template.py'
report_template_path='BioLLM/ResultExample/GeneDeletion.txt'
```

### 3. Constraint-Based Analysis
Study environmental constraints and metabolic adaptability.

```python
task_type='Constraint-Based'
config_template_path='BioLLM/CodeTemplate/Constraint-Based Analysis/config_template.py'
analysis_template_path='BioLLM/CodeTemplate/Constraint-Based Analysis/constraint_based_analysis_template.py'
report_template_path='BioLLM/ResultExample/ConstraintBased.txt'
```

### 4. EvolutionaryAnalysis
Comparative metabolism across species.

```python
task_type='EvolutionaryAnalysis'
config_template_path='BioLLM/CodeTemplate/EvolutionaryAnalysis/config_template.py'
analysis_template_path='BioLLM/CodeTemplate/EvolutionaryAnalysis/evolutionary_analysis_template.py'
report_template_path='BioLLM/ResultExample/EvolutionaryAnalysis.txt'
```

### 5. PhenotypePrediction
Predict growth phenotypes under various conditions.

```python
task_type='PhenotypePrediction'
config_template_path='BioLLM/CodeTemplate/PhenotypePrediction/config_template.py'
analysis_template_path='BioLLM/CodeTemplate/PhenotypePrediction/phenotype_prediction_template.py'
report_template_path='BioLLM/ResultExample/PhenotypePrediction.txt'
```

### 6. PathwayAnalysis
Analyze metabolic pathway organization and essentiality.

```python
task_type='PathwayAnalysis'
config_template_path='BioLLM/CodeTemplate/PathwayAnalysis/config_template.py'
analysis_template_path='BioLLM/CodeTemplate/PathwayAnalysis/pathway_analysis_template.py'
report_template_path='BioLLM/ResultExample/PathwayAnalysis.txt'
```

## Testing

### Comprehensive Test (All Features)
```bash
python3 final_comprehensive_test.py
```

Tests:
- Cleanup functionality
- Chinese to English conversion
- Runtime variables architecture
- Gradio compatibility

Expected: 4/4 tests pass (100%)

### All Task Types Test
```bash
python3 test_all_task_types_runtime_fix.py
```

Expected: 6/6 task types pass (100%)

### Gradio Compatibility Test
```bash
python3 test_gradio_compatibility.py
```

Expected: All fields validated ✅

## Result Structure

### For Gradio UI Integration
```python
{
    "task_type": "FBA",
    "model_name": "E_coli_Core",
    "status": "completed",
    "success": True,
    "parts_completed": ["config_generation", "analysis_execution", "report_generation"],
    
    # For file display
    "analysis_results": {
        "generated_files": ["path1.png", "path2.png"],
        "output_directory": "results/fba_E_coli_Core",
        "experiment_result_path": "BioLLM/BaseText/ExperimentResult.txt",
        "final_report_path": "fba_E_coli_Core_analysis_report.txt"
    },
    
    # For report display
    "report_content": "# Full report text...",
    
    # Legacy fields
    "output_files": {
        "config_code": "...",
        "experiment_result": "...",
        "final_report": "..."
    },
    "errors": []
}
```

## Architecture

### Config File Responsibilities
**What:** Analysis parameters ONLY  
**Examples:**
- GLUCOSE_UPTAKE_RATES
- OXYGEN_AVAILABILITY_RATES
- FIGURE_SIZE, DPI
- TARGET_PRODUCTS
- Threshold values

**What NOT to include:**
- ❌ Model file paths
- ❌ Output directories
- ❌ BaseText directories

### Runtime Variable Responsibilities
**What:** Execution environment  
**Provided by:** experiment_workflow.py at runtime  
**Examples:**
- MODEL_PATH / MODEL_LOCATION / MODEL_URL
- MODEL_NAME, MODEL_ID
- BASETEXT_DIR / SLOT_BASETEXT_DIR
- OUTPUT_DIR
- BIOMASS_REACTION_ID
- EXPERIMENT_RESULT_FILE

## Cleanup Behavior

### On Streamlit Startup
- `agent.py` calls `clean_all_results()`
- All results directories removed
- Fresh environment guaranteed

### Before Each Workflow
- `run_experiment_workflow()` calls `_clean_results_directory()`
- Specific output directory cleaned
- No file mixing from previous runs

### Directories Auto-Cleaned
- BioLLM/results
- results
- All test_* directories

## Supported Models

Current biomass reaction mappings:
```python
'E_coli_Core': 'BIOMASS_Ecoli_core_w_GAM'
'iML1515': 'BIOMASS_Ec_iML1515_core_75p37M'
'iJO1366': 'BIOMASS_Ec_iJO1366_core_53p95M'
'iMM904': 'BIOMASS_SC5_notrace'
```

Available models in `downloads/`:
- E_coli_Core.mat
- iJO1366.mat
- iJR904.mat
- iMM904.mat
- Recon3D.mat

## Troubleshooting

### Issue: Slots not replaced ({{VARIABLE_NAME}})
**Solution:** Runtime variables architecture handles this automatically now

### Issue: Chinese text in output
**Solution:** GeneDeletion templates updated to English-only

### Issue: Old files showing up
**Solution:** Automatic cleanup on startup and before each run

### Issue: Report not displaying in Gradio
**Solution:** Result structure now includes report_content field

## Documentation

### Validation Reports
- `VALIDATION_SUMMARY.md` - Initial validation (Chinese)
- `ALL_TASK_TYPES_VALIDATION_REPORT.md` - Detailed validation (English)
- `TASK_TYPE_COMPARISON_TABLE.md` - Performance comparison

### Fix Reports
- `CHINESE_TO_ENGLISH_CONVERSION_REPORT.md` - Internationalization
- `FBA_EXECUTION_FIX_REPORT.md` - FBA fix details
- `ALL_TASK_TYPES_RUNTIME_FIX_REPORT.md` - Architecture fix
- `GRADIO_INTEGRATION_FIX_REPORT.md` - UI integration

### Summary
- `TODAY_IMPROVEMENTS_SUMMARY.md` - Complete summary of all work

### Test Scripts
- `test_all_task_types.py` - Initial validation
- `verify_chinese_removal.py` - Chinese text checker
- `test_all_task_types_runtime_fix.py` - Runtime variables test
- `test_gradio_compatibility.py` - Gradio fields test
- `final_comprehensive_test.py` - Complete test suite

## Best Practices

### When Adding New Task Types
1. Create template in `BioLLM/CodeTemplate/{TaskType}/`
2. Use `{{VARIABLE}}` slots for runtime variables
3. Use `{{VARIABLE}}` slots for config parameters
4. Runtime variables will be auto-provided
5. Test with `test_all_task_types_runtime_fix.py`

### When Modifying Templates
1. Keep MODEL_PATH, MODEL_NAME as slots - don't hardcode
2. Put analysis parameters in config_template.py
3. Don't put file paths in config files
4. Test immediately after changes

### When Integrating with UI
1. Use result['report_content'] for report display
2. Use result['analysis_results']['generated_files'] for file lists
3. Use result['analysis_results']['output_directory'] for file locations
4. Check result['success'] for status

## Production Deployment

### Prerequisites
✅ Python 3.x
✅ COBRApy installed
✅ Streamlit installed
✅ Model files in downloads/
✅ All templates in CodeTemplate/

### Launch Command
```bash
streamlit run agent.py
```

### Expected Behavior
1. Streamlit starts
2. Results directories auto-cleaned
3. Agent ready for user input
4. Experiments execute cleanly
5. Reports display correctly

## System Status

✅ **Production Ready**

- All 6 task types: 100% functional
- English-only output: ✅
- Gradio compatible: ✅
- Auto-cleanup: ✅
- Comprehensive testing: ✅
- Full documentation: ✅

**Ready for deployment and user testing!**
