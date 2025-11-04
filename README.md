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

# BioLLM 项目结构文档

## 📁 项目概览

BioLLM 是一个计算生物学智能代理系统，包含两个主要部分：
- **BioLLM**: 原始的生物计算系统
- **BioLLM_New**: 基于 Gradio 和 LangGraph 的新版本系统

## 🏗️ 目录结构

```
/Users/wjgy/PycharmProjects/BioLLM/
├── BioLLM/                          # 原始系统
│   ├── agent/                       # 代理模块
│   ├── config.py                    # 主配置文件
│   ├── Agent Prompts/               # 系统提示
│   ├── CodeTemplate/                # 代码模板
│   ├── knowledge_base/              # 知识库
│   └── ...
│
├── BioLLM_New/                      # 新版系统
│   ├── app.py                       # 主应用入口
│   ├── biollm_config/               # 统一配置管理 ✨
│   │   ├── __init__.py
│   │   └── settings.py              # 配置管理系统
│   ├── graph/                       # LangGraph 工作流
│   │   ├── agent_graph.py
│   │   ├── nodes/                   # 代理节点
│   │   └── state.py
│   ├── tools/                       # 工具模块
│   │   ├── classify_agent.py
│   │   ├── download_tool.py
│   │   ├── memory.py
│   │   └── rag_tool.py
│   ├── ui/                          # 用户界面
│   │   └── chat_interface.py
│   ├── legacy/                      # 遗留文件副本
│   └── README.md
│
├── downloads/                       # 下载文件
├── knowledge_base/                  # 全局知识库
└── PROJECT_STRUCTURE.md            # 本文档 ✨
```

## 🔧 重要改进

### 1. **配置管理重构** ✨

#### 问题
- 原有 `config.py` 与 `BioLLM_New/config/config.py` 命名冲突
- 导入路径混乱，模块名冲突

#### 解决方案
- 重命名: `config/` → `biollm_config/`
- 创建统一配置管理系统 `settings.py`
- 配置加载优先级：
  1. 环境变量 (最高优先级)
  2. BioLLM/config.py (中等优先级)
  3. 默认值 (最低优先级)

#### 使用方法
```python
# 导入配置
from biollm_config import API_KEY, MODEL_NAME, config

# 使用配置对象
print(f"Model: {config.model_name}")
print(f"API Key: {config.api_key}")

# 更新配置
config.update_config(model_name="gpt-4")
```

### 2. **模块命名规范** ✨

#### 命名约定
- **配置模块**: `biollm_config` (避免与标准库 `config` 冲突)
- **工具模块**: `tools` (保持简洁)
- **图模块**: `graph` (LangGraph 相关)
- **界面模块**: `ui` (用户界面)

#### 导入路径
```python
# ✅ 正确的导入方式
from biollm_config import API_KEY, MODEL_NAME
from tools import RAGTool, ClassifyAgent
from graph import create_agent_graph

# ❌ 避免的导入方式
from config import *  # 容易冲突
import config         # 模糊不清
```

### 3. **路径管理** ✨

#### 路径属性
```python
from biollm_config import config

# 项目路径
config.project_root      # /Users/wjgy/PycharmProjects/BioLLM
config.legacy_path       # /Users/wjgy/PycharmProjects/BioLLM/BioLLM
config.prompts_path      # .../BioLLM/Agent Prompts/System Prompts
config.knowledge_base_path  # .../BioLLM/knowledge_base
```

## 🚀 使用指南

### 启动应用

```bash
# 进入新系统目录
cd /Users/wjgy/PycharmProjects/BioLLM/BioLLM_New

# 启动应用
python3 app.py
```

### 配置管理

```bash
# 环境变量配置 (最高优先级)
export API_KEY="your-api-key"
export MODEL_NAME="gpt-4"
export BASE_URL="https://api.openai.com/v1"

# 或修改 BioLLM/config.py (中等优先级)
```

### 开发新功能

```python
# 1. 导入配置
from biollm_config import config, API_KEY

# 2. 创建新的代理
from langchain.chat_models import init_chat_model

class MyAgent:
    def __init__(self):
        self.llm = init_chat_model(
            config.model_name,
            model_provider="openai",
            api_key=config.api_key,
            base_url=config.base_url
        )

# 3. 添加到图工作流
from graph.nodes import SimpleAgentNode
```

## 🔍 故障排除

### 常见问题

1. **导入错误**: `ModuleNotFoundError: No module named 'config'`
   - **解决**: 使用 `from biollm_config import ...`

2. **配置冲突**: API key 不正确
   - **检查**: 配置加载优先级
   - **解决**: 设置环境变量或更新 BioLLM/config.py

3. **路径错误**: 找不到提示文件
   - **检查**: `config.prompts_path` 是否正确
   - **解决**: 确保 BioLLM 目录结构完整

### 调试配置

```python
from biollm_config import config

# 查看所有配置
print(config.get_config_dict())

# 检查路径
print(f"Project root: {config.project_root}")
print(f"Prompts path: {config.prompts_path}")
```

## 📋 最佳实践

### 1. **配置管理**
- ✅ 使用统一的配置系统
- ✅ 通过环境变量覆盖配置
- ✅ 避免硬编码配置值

### 2. **模块导入**
- ✅ 使用明确的模块名
- ✅ 避免通配符导入 (`from x import *`)
- ✅ 使用相对导入在包内部

### 3. **路径处理**
- ✅ 使用配置系统提供的路径
- ✅ 使用 `pathlib.Path` 处理路径
- ✅ 避免硬编码路径

### 4. **代码组织**
- ✅ 按功能组织模块
- ✅ 保持模块职责单一
- ✅ 使用描述性的模块名

## 🔄 迁移指南

### 从旧配置迁移

如果您有使用旧配置系统的代码：

```python
# 旧方式 ❌
from config import API_KEY, MODEL_NAME

# 新方式 ✅
from biollm_config import API_KEY, MODEL_NAME
```

### 批量更新

```bash
# 查找需要更新的文件
grep -r "from config import" --include="*.py" .

# 批量替换 (谨慎使用)
find . -name "*.py" -exec sed -i 's/from config import/from biollm_config import/g' {} \;
```

## 📚 相关文档

- [BioLLM_New README](BioLLM_New/README.md)
- [配置管理 API](BioLLM_New/biollm_config/settings.py)
- [代理系统架构](BioLLM_New/graph/README.md)

## 🤝 贡献指南

在添加新功能时，请遵循：

1. **使用统一配置系统**
2. **遵循命名约定**
3. **添加适当的文档**
4. **更新此结构文档**

---

*最后更新: 2024年*
