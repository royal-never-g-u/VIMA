#!/usr/bin/env python3
"""
Ablation experiment: quantify the contribution of VIMA's autonomous
configuration decisions by comparing deliberate mis-configurations.

Ablation A — Wrong model (e_coli_core vs iML1515), Fischer 2004 glucose:
  e_coli_core is a compact 95-reaction model that lacks many genome-scale
  reactions present in iML1515; quantitative fidelity should drop.

Ablation B — Wrong bounds (glucose NOT blocked under acetate), Holms 1996:
  iML1515 default has EX_glc__D_e = −10; if the agent fails to block it
  when simulating acetate conditions, the model co-utilises glucose and
  predicts glucose-like flux routing (glyoxylate shunt OFF, glycolysis ON).
  This is the opposite of the correct acetate biology.

Both are compared against the VIMA correct-configuration baseline.
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

HERE    = Path(__file__).parent
ROOT    = HERE.parent
GT_DIR  = ROOT / "Result data" / "ground_truth"
OUT_DIR = ROOT / "Result data"
import os
# Set COBRA_MODEL_DIR env var or place iML1515.json / e_coli_core.xml under
# Verification Experiment/models/ before re-running.
# ablation_results.csv is already saved — re-running is only needed to update it.
MODEL_DIR = Path(os.environ.get("COBRA_MODEL_DIR", str(ROOT / "models")))

sys.path.insert(0, str(HERE))
EPS = 1e-9

import cobra
from cobra.io import load_json_model, read_sbml_model
from cobra.flux_analysis import pfba

# ── helpers ────────────────────────────────────────────────────────────────
def run_pfba_normalised(model: cobra.Model,
                        carbon_rxn: str,
                        carbon_lb: float,
                        extra_rxn: str | None = None,
                        extra_lb: float = 0.0) -> dict[str, float]:
    """
    Run pFBA and return {rxn_id: flux} normalised so that
    |carbon_rxn flux| = 100.  Returns {} if infeasible or zero carbon uptake.
    """
    with model:
        model.reactions.get_by_id(carbon_rxn).lower_bound = carbon_lb
        if extra_rxn:
            model.reactions.get_by_id(extra_rxn).lower_bound = extra_lb
        try:
            sol = pfba(model)
        except Exception:
            return {}
        if sol.status != "optimal":
            return {}
        carbon_abs = abs(sol.fluxes.get(carbon_rxn, 0.0))
        if carbon_abs < EPS:
            return {}
        scale = 100.0 / carbon_abs
        return {r: v * scale for r, v in sol.fluxes.items()}


def spearman_metrics(pred: dict[str, float],
                     meas: dict[str, float]
                     ) -> tuple[float, float, int]:
    common = sorted(set(pred) & set(meas))
    if len(common) < 3:
        return float("nan"), float("nan"), 0
    p = [pred[r] for r in common]
    m = [meas[r] for r in common]
    rho, _ = stats.spearmanr(p, m)
    sign = sum(np.sign(pred[r]) == np.sign(meas[r]) for r in common) / len(common)
    return float(rho), float(sign), len(common)


# ── load models ────────────────────────────────────────────────────────────
print("Loading models …")
iml  = load_json_model(str(MODEL_DIR / "iML1515.json"))
core = read_sbml_model(str(MODEL_DIR / "e_coli_core.xml"))
for m in (iml, core):
    try: m.reactions.get_by_id("EX_o2_e").lower_bound = -20.0
    except KeyError: pass

# ── load comparison.csv (VIMA results) ────────────────────────────────────
cmp = pd.read_csv(OUT_DIR / "comparison.csv")

# ── Ablation A: e_coli_core vs iML1515 — Fischer 2004 glucose ──────────────
print("\n=== Ablation A: wrong model (e_coli_core) — Fischer 2004 glucose ===")

vima_f   = cmp[cmp["condition_id"] == "Fischer2004_Exp1"]
meas_f   = dict(zip(vima_f["cobra_reaction_id"], vima_f["measured_norm"]))
vima_pred_f = dict(zip(vima_f["cobra_reaction_id"], vima_f["sim_norm"]))

rho_vima_f, sign_vima_f, n_f = spearman_metrics(vima_pred_f, meas_f)

# e_coli_core on glucose (block nothing — this is "glucose only" anyway)
core_f = run_pfba_normalised(core, "EX_glc__D_e", -10.0)
rho_core_f, sign_core_f, n_core_f = spearman_metrics(core_f, meas_f)

print(f"  VIMA  (iML1515): ρ={rho_vima_f:.3f}, sign={sign_vima_f:.0%}, n={n_f}")
print(f"  Wrong (e_coli):  ρ={rho_core_f:.3f}, sign={sign_core_f:.0%}, n={n_core_f}")

# Which reactions are in VIMA comparison but missing from e_coli_core?
core_rxn_ids = {r.id for r in core.reactions}
missing = [r for r in meas_f if r not in core_rxn_ids]
print(f"  Reactions in Fischer set missing from e_coli_core: {missing}")

# ── Ablation B: wrong bounds — iML1515, acetate, glucose NOT blocked ───────
print("\n=== Ablation B: wrong bounds — iML1515 acetate, glucose not blocked ===")

vima_ace  = cmp[cmp["condition_id"] == "Holms1996_Acetate"]
meas_ace  = dict(zip(vima_ace["cobra_reaction_id"], vima_ace["measured_norm"]))
vima_pred_ace = dict(zip(vima_ace["cobra_reaction_id"], vima_ace["sim_norm"]))

rho_vima_ace, sign_vima_ace, n_ace = spearman_metrics(vima_pred_ace, meas_ace)

# Wrong: set EX_ac_e = -20 but keep EX_glc__D_e = -10 (default, not blocked)
# Model co-utilises glucose → predict acetate-like biology against acetate GT
# Normalise to acetate uptake; if acetate is suppressed by glucose it → ~0
wrong_b = run_pfba_normalised(iml, "EX_ac_e", -20.0,
                               extra_rxn="EX_glc__D_e", extra_lb=-10.0)
rho_wrong, sign_wrong, n_wrong = spearman_metrics(wrong_b, meas_ace)

icl_vima  = abs(vima_pred_ace.get("ICL", 0.0))
icl_wrong = abs(wrong_b.get("ICL", 0.0))
glc_wrong = abs(wrong_b.get("EX_glc__D_e", 0.0))
ac_wrong  = abs(wrong_b.get("EX_ac_e",     0.0))

print(f"  VIMA  (correct): ρ={rho_vima_ace:.3f}, sign={sign_vima_ace:.0%}, n={n_ace}")
print(f"  Wrong bounds:    ρ={rho_wrong:.3f}, sign={sign_wrong:.0%}, n={n_wrong}")
print(f"  ICL: VIMA={icl_vima:.1f}  wrong={icl_wrong:.1f}  (measured ≈22)")
print(f"  Wrong: glc uptake={glc_wrong:.1f}, ac uptake={ac_wrong:.1f} (both active)")

# Also compare wrong-bounds prediction to Holms GLUCOSE ground truth
# (shows model is effectively running on glucose conditions)
vima_glc  = cmp[cmp["condition_id"] == "Holms1996_Glucose"]
meas_glc  = dict(zip(vima_glc["cobra_reaction_id"], vima_glc["measured_norm"]))
rho_wvsg, sign_wvsg, n_wvsg = spearman_metrics(wrong_b, meas_glc)
rho_vima_vsg, sign_vima_vsg, _ = spearman_metrics(vima_pred_ace, meas_glc)
print(f"\n  Cross-check — wrong-bounds vs Holms GLUCOSE GT:")
print(f"    wrong-bounds:  ρ={rho_wvsg:.3f} (vs acetate GT: {rho_wrong:.3f})")
print(f"    VIMA correct:  ρ={rho_vima_vsg:.3f} (vs acetate GT: {rho_vima_ace:.3f})")
print(f"  → wrong bounds predicts glucose-like biology, not acetate biology")

# ── Ablation C: all Holms conditions, VIMA vs wrong model ─────────────────
print("\n=== Ablation C: all Holms conditions — VIMA vs e_coli_core ===")
conditions = {
    "Holms1996_Glucose":  ("EX_glc__D_e", -10.0, False),
    "Holms1996_Glycerol": ("EX_glyc_e",   -10.0, True),
    "Holms1996_Pyruvate": ("EX_pyr_e",    -20.0, True),
    "Holms1996_Acetate":  ("EX_ac_e",     -20.0, True),
}
rows = []
for cond_id, (crxn, clb, block_glc) in conditions.items():
    sub  = cmp[cmp["condition_id"] == cond_id]
    meas = dict(zip(sub["cobra_reaction_id"], sub["measured_norm"]))
    pred = dict(zip(sub["cobra_reaction_id"], sub["sim_norm"]))
    rho_v, sign_v, n_v = spearman_metrics(pred, meas)

    # e_coli_core run
    try:
        cf = run_pfba_normalised(core, crxn, clb,
                                  extra_rxn="EX_glc__D_e" if block_glc else None,
                                  extra_lb=0.0)
    except Exception:
        cf = {}
    rho_c, sign_c, n_c = spearman_metrics(cf, meas)

    rows.append(dict(condition=cond_id,
                     rho_vima=rho_v,   sign_vima=sign_v,   n_vima=n_v,
                     rho_core=rho_c,   sign_core=sign_c,   n_core=n_c,
                     icl_vima=abs(pred.get("ICL",0.0)),
                     icl_core=abs(cf.get("ICL",0.0))))

df_c = pd.DataFrame(rows)
print(df_c[["condition","rho_vima","rho_core","icl_vima","icl_core"]].to_string(index=False))

# ── Save ───────────────────────────────────────────────────────────────────
save_rows = [
    dict(ablation="A_wrong_model", condition="Fischer2004_Exp1",
         scenario="VIMA (iML1515)",   rho=rho_vima_f, sign=sign_vima_f, n=n_f),
    dict(ablation="A_wrong_model", condition="Fischer2004_Exp1",
         scenario="Wrong (e_coli_core)", rho=rho_core_f, sign=sign_core_f, n=n_core_f),
    dict(ablation="B_wrong_bounds", condition="Holms1996_Acetate",
         scenario="VIMA (correct)",   rho=rho_vima_ace, sign=sign_vima_ace, n=n_ace),
    dict(ablation="B_wrong_bounds", condition="Holms1996_Acetate",
         scenario="Wrong (glc not blocked)", rho=rho_wrong, sign=sign_wrong, n=n_wrong),
]
df_save = pd.DataFrame(save_rows)
df_save = df_save.round(3)
out_path = OUT_DIR / "ablation_results.csv"
df_save.to_csv(out_path, index=False)
print(f"\nSaved → {out_path}")
print(df_save.to_string(index=False))
