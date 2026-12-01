# Experiment 2 — Example Input Data（交付给运行 Agent 的同事）

本文件夹是 **VIMA agent 输出的样本模板**。`all/` 里 `agent_*.csv` 的数值都是
**模拟占位值（mock）**，但**列名 / 字段格式 / 结构化字段（condition_id、cobra
反应 ID、碳源、约束、基因敲除）是权威的**。

所有图共用同一批条件，因此**不再按图分文件夹**：同事只需交付 `all/` 下的
**3 份长表**，每张图在出图时按 `condition_id` 自动筛选自己需要的行。

> 你（运行 agent 的同事）需要做的：
> 用真实的 VIMA 运行结果，**按完全相同的 schema** 覆盖 `all/` 下的
> `agent_config.csv` / `agent_flux.csv` / `agent_fva.csv`。
> 之后我们直接运行 `exp2_code/run_all.py` 就能复现全部图，无需改代码。

实验设计的完整说明见上一级目录的 `EXPERIMENT_DESIGN.md`。

---

## 1. 目录结构

```
Example input data/
├── _shared/                 # 我们维护，同事不需要改
│   ├── reaction_map.csv     # 13C 反应ID → cobra 反应ID（含方向/类型）
│   └── pathway_def.csv      # pathway → cobra 反应ID 列表
└── all/                     # ★ 同事交付的全部数据（仅 3 份文件）
    ├── agent_config.csv     # 每个条件一行（9 行）
    ├── agent_flux.csv       # 每个条件 × 每个反应一行（长表）
    └── agent_fva.csv        # 每个条件 × 每个反应一行（FVA 区间，补充图用）
```

## 2. 一共要跑哪些条件（9 个唯一条件）

| condition_id | 数据来源 | 模型建议 | 备注 |
|---|---|---|---|
| `Fischer2004_Exp1` | Fischer2004 | iML1515 | 好氧葡萄糖 |
| `Holms1996_Glucose` | Holms1996 | iML1515 | |
| `Holms1996_Glycerol` | Holms1996 | iML1515 | `extra_bounds: EX_glc__D_e=0` |
| `Holms1996_Pyruvate` | Holms1996 | iML1515 | `EX_glc__D_e=0` |
| `Holms1996_Acetate` | Holms1996 | iML1515 | `EX_glc__D_e=0` |
| `Sauer2004_WT` | Sauer2004 | iML1515 | 葡萄糖 |
| `Sauer2004_dudhA_pntAB` | Sauer2004 | iML1515 | `gene_ko` |
| `Sauer2004_dzwf_edd_eda` | Sauer2004 | iML1515 | `gene_ko` |
| `Sauer2004_dpgi` | Sauer2004 | iML1515 | `gene_ko` |

各图实际只是这 9 个条件的不同子集（出图脚本里写死，无需关心）：

| 图 | 用到的 condition_id |
|---|---|
| Fig 4B 反应级散点 | `Fischer2004_Exp1` |
| Fig 4C 通路雷达 | `Holms1996_Glucose`, `Holms1996_Acetate` |
| Fig 4D 碳源重编程 | Holms 四碳源 |
| Fig 4E 乙醛酸开关 | Holms 四碳源 |
| 补充图 基因型重编程 | Sauer 四基因型 |
| 补充图 FVA 命中率 | `Fischer2004_Exp1`（需 `agent_fva.csv`） |

---

## 3. 文件 schema（务必逐列对齐）

### 3.1 `all/agent_config.csv` — 每个条件一行，记录 agent 的建模配置（反数据泄漏审计用）

| 列 | 含义 | 示例 |
|---|---|---|
| `run_id` | 本次运行唯一 ID | `run__Holms1996_Acetate` |
| `condition_id` | 条件 ID（见上表，**必须一字不差**） | `Holms1996_Acetate` |
| `nl_prompt` | 喂给 agent 的自然语言任务 | `Simulate E. coli ... on acetate ...` |
| `selected_model` | agent 选用的 GEM | `iML1515` |
| `objective` | 目标函数反应 ID | `BIOMASS_Ec_iML1515_core_75p37M` |
| `carbon_source` | 碳源名 | `acetate` |
| `carbon_exchange_rxn` | 碳源交换反应 | `EX_ac_e` |
| `carbon_lb` | 碳源摄取下界（负=摄取） | `-20` |
| `o2_exchange_rxn` / `o2_lb` | 氧交换反应 / 下界 | `EX_o2_e` / `-1000` |
| `atpm_rxn` / `atpm_lb` | 维持 ATP 反应 / 下界 | `ATPM` / `6.86` |
| `extra_bounds` | 额外约束（`;` 分隔，`rxn=val`） | `EX_glc__D_e=0` |
| `gene_ko` | 敲除基因（`;` 分隔，`name(bnum)`） | `pgi(b4025)` |
| `solver` / `solver_status` | 求解器 / 状态 | `glpk` / `optimal` |
| `objective_value` | 目标最优值 | `0.23` |
| `growth_rate` | 生长速率 1/h | `0.23` |

### 3.2 `all/agent_flux.csv` — 每个条件 × 每个反应一行（核心数据）

| 列 | 含义 | 说明 |
|---|---|---|
| `run_id` | 同 config | |
| `condition_id` | 条件 ID | 用它把每行归到对应条件 |
| `cobra_reaction_id` | **模型内**反应 ID（BiGG 命名） | 合并反应用 `A+B`（如 `ACONTa+ACONTb`） |
| `raw_flux` | 求解得到的原始通量 `mmol/gDW/h` | 带方向符号 |
| `carbon_uptake_abs` | 该条件碳源摄取通量绝对值 | 归一化分母 |
| `normalized_flux` | **归一化通量** = `raw_flux / carbon_uptake_abs * 100` | 与 13C 同量纲，比较用此列 |

> **归一化是强制的**：所有 13C 文献通量都已归一到「碳摄取=100」。`normalized_flux`
> 这一列是所有比较/出图的基准列；请务必填写且口径一致。

### 3.3 `all/agent_fva.csv` — loopless FVA 区间（补充图 FVA 命中率用）

| 列 | 含义 |
|---|---|
| `run_id`, `condition_id`, `cobra_reaction_id` | 同上 |
| `fva_min_norm` | FVA 下界（已按 `carbon_uptake_abs` 归一化） |
| `fva_max_norm` | FVA 上界（已归一化） |

> 当前只有 `Fischer2004_Exp1` 会被 FVA 图用到，但建议**对全部 9 个条件都填**，
> 这样以后扩展其他条件的 FVA 分析时不用再补数据。若某条件暂时没有 FVA，可只交
> 部分条件的行，缺失的条件该图会自动跳过。

### 3.4 `_shared/`（我们维护，**同事不需要改**）

- `reaction_map.csv`：把各 13C 数据集的反应 ID（Fischer 用 BiGG、Holms/Sauer 用
  KEGG R 号）映射到模型 cobra 反应 ID，并标注方向（`forward/reverse`）和类型
  （`direct/lumped/unmapped`）。`lumped` 用 `A+B` 表示需要把多个模型反应求和后比较。
- `pathway_def.csv`：通路 → cobra 反应 ID，用于通路活性聚合（雷达 / 趋势 / 柱状）。

---

## 4. 反应 ID 对照速查（agent 输出请用这些 cobra ID）

中心碳代谢常用 cobra（BiGG）ID：

- 糖酵解：`PGI PFK FBA TPI GAPD PGK PGM ENO PYK PDH`
- PPP：`G6PDH2r PGL GND RPE RPI TKT1 TKT2 TALA`
- ED 通路：`EDD EDA`
- TCA：`CS ACONTa ACONTb ICDHyr AKGDH SUCOAS SUCDi FUM MDH`
- 回补/糖异生：`PPC PPCK ME1`
- 乙醛酸支路：`ICL MALS`
- 乙酸活化：`ACS PTAr`

> 若你的模型里 aconitase 是单反应，请直接给 `ACONT`（并告诉我们），否则给
> `ACONTa`/`ACONTb` 两行，代码会自动求和。

---

## 5. 怎么出图（拿到真实数据后）

```bash
cd "Verification Experiment"
.venv/bin/python -m pip install -r exp2_code/requirements.txt   # 首次
.venv/bin/python exp2_code/run_all.py
```

输出在 `exp2_outputs/`：
- `figures/`：`fig4b/4c/4d/4e` 主图 + `figS_*` 补充图
- `ground_truth/`：从本地 13C 数据提取并归一化的真值（脚本自动生成）
- `comparison.csv`：逐反应「实测 vs 模拟」对照
- `metrics_summary.csv`：每条件的 Spearman / Pearson / 符号一致率

当前 `all/` 里的图就是用**模拟数据**跑出来的占位结果；换成真实数据后图会自动更新。

> 模拟样本由 `exp2_code/make_example_inputs.py` 生成（仅用于演示格式）。同事交付
> 真实数据时**不要**再跑这个脚本，直接覆盖 `all/` 下的 CSV 即可。
