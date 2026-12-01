# Experiment 2 — Biological Fidelity Analysis

Code for Figure 4 (composite) of the VIMA paper.

---

## Data sources

### Authoritative data: `Result data/all/agent_flux.csv`

This file is the **single source of truth** for all figures. It is a merged file built from `Result Backup-0615/`:

| Rows | Source |
|------|--------|
| Fischer2004 (Exp1, 38 rows) | `Result Backup-0615/all/agent_flux.csv` |
| Holms1996 (4 conditions, 152 rows) | `Result Backup-0615/all/agent_flux.csv` |
| Sauer2004_WT (38 rows) | `Result Backup-0615/all/agent_flux.csv` |
| Sauer2004 KO conditions (99 rows) | `Result Backup-0615/all/exp/agent_flux.csv` |

**Do not overwrite this file.** If rebuilding is needed, merge from Backup-0615 as follows:

```python
import pandas as pd
backup_all = pd.read_csv("Result Backup-0615/all/agent_flux.csv")
backup_exp = pd.read_csv("Result Backup-0615/all/exp/agent_flux.csv")
sauer_ko   = backup_exp[backup_exp["condition_id"].str.contains("Sauer2004_d")]
af_final   = pd.concat([backup_all, sauer_ko], ignore_index=True)
af_final.to_csv("Result data/all/agent_flux.csv", index=False)
```

### Ground truth: `Result data/ground_truth/`

Normalised ¹³C-MFA measurements from CeCaFDB, preprocessed by `build_ground_truth.py`.

### Reaction mapping: `Example input data/_shared/`

- `reaction_map.csv` — CeCaFDB source_id → COBRA reaction_id (with direction)
- `pathway_def.csv` — COBRA reaction_id → pathway label

---

## Key figures and ICL values (Backup-0615 authoritative)

| Condition | Measured ICL | VIMA ICL | Status |
|-----------|-------------|----------|--------|
| Glucose   | 0           | 0        | ✓ OFF/OFF |
| Glycerol  | 0           | 14.6     | ✗ OFF/ON (pFBA LP artefact) |
| Pyruvate  | 0           | 10.8     | ✗ OFF/ON (pFBA LP artefact) |
| Acetate   | 22.8        | 17.5     | ✓ ON/ON |

Spearman ρ (Holms1996): glucose 0.907, glycerol 0.940, pyruvate 0.796, acetate 0.670

---

## Scripts

### Core utilities
| Script | Purpose |
|--------|---------|
| `common.py` | Data loading, comparison building, metrics — imported by all plot scripts |
| `palette.py` | All colours (single source of truth) |

### Figure scripts
| Script | Output |
|--------|--------|
| `plot_composite_fig4.py` | `figures/composite_fig4_single.{pdf,png}` (main Fig 4; Panel B = configuration controls) |
| `plot_fig4b_cleveland.py` | Panel D — Cleveland dot plot (Fischer2004) |
| `plot_fig4c_ccm.py` | Panel A — CCM topology map (Glucose vs Acetate) |
| `plot_fig4d_heatmap.py` | Panel E — flux heatmap (Holms1996 4 conditions) |
| `plot_fig4e_glyoxylate.py` | Standalone ICL bar chart (not a composite panel; used for exploratory reference) |

### Experiment scripts
| Script | Purpose |
|--------|---------|
| `run_all.py` | Regenerate comparison.csv from agent_flux.csv; run all figures |
| `run_ablation.py` | Ablation experiment (wrong model / wrong bounds); writes `ablation_results.csv` |
| `build_ground_truth.py` | Build normalised ground-truth CSVs from raw CeCaFDB exports |

---

## Reproducing figures

```bash
cd exp2_code/
pip install -r requirements.txt

# Regenerate comparison.csv and all figures
python run_all.py

# Ablation experiment
python run_ablation.py
```

Outputs are written to `Result data/figures/` and copied to `Latex/figures/`.

---

## Experiment flow summary

```
Result Backup-0615/          ← authoritative VIMA agent outputs (read-only)
    all/agent_flux.csv        (Fischer2004, Holms1996, Sauer_WT)
    all/exp/agent_flux.csv    (Sauer KO conditions)
         │
         ▼  merge (see above)
Result data/all/agent_flux.csv   ← single data source for all analysis
         │
         ▼  common.py: build_comparison()
Result data/comparison.csv       ← reaction-level measured vs. sim
         │
         ▼  plot scripts
Result data/figures/             ← all figure outputs
Latex/figures/                   ← copy for LaTeX compilation
```

---

## Notes on pFBA degeneracy

pFBA has multiple optimal solutions for degenerate reactions (PFK, MDH, etc.). Different solver runs may give different flux values while producing the same overall ρ. The Backup-0615 values are used as the canonical reference; do not re-run the VIMA agent for these conditions unless intentionally updating the experiment.
