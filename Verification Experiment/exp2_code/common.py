#!/usr/bin/env python3
"""Shared loading / mapping / comparison / metrics for Experiment 2 figures.

Data contract:
  - Result data/all/agent_flux.csv       : VIMA output (authoritative merged from
                                           Result Backup-0615: Fischer2004 + all
                                           Holms1996 conditions from Backup all/,
                                           Sauer2004 KO conditions from Backup all/exp/.
                                           DO NOT overwrite — rebuild from Backup if needed.)
  - Example input data/_shared/reaction_map.csv : 13C source id -> cobra id
  - Example input data/_shared/pathway_def.csv  : pathway -> cobra reaction ids
  - Result data/ground_truth/*_gt_long.csv       : normalised 13C ground truth
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, pearsonr

ROOT     = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "Result data"          # single authoritative data root
ALL_DIR  = DATA_DIR / "all"              # VIMA agent outputs (merged authoritative from Backup-0615: Fischer2004 + Holms1996 from all/, Sauer KO from all/exp/)
SHARED_DIR = ROOT / "Example input data" / "_shared"  # reaction_map, pathway_def
GT_DIR   = DATA_DIR / "ground_truth"     # normalised 13C ground truth
OUT_DIR  = DATA_DIR                      # comparison.csv, metrics_summary.csv
FIG_DIR  = DATA_DIR / "figures"          # figure outputs

DATASET_OF = {"Fischer2004": "Fischer2004", "Holms1996": "Holms1996", "Sauer2004": "Sauer2004"}
GT_FILE = {"Fischer2004": "fischer_gt_long.csv", "Holms1996": "holms_gt_long.csv", "Sauer2004": "sauer_gt_long.csv"}
EPS = 1e-9


def dataset_of(condition_id: str) -> str:
    for prefix, name in DATASET_OF.items():
        if condition_id.startswith(prefix):
            return name
    raise ValueError(f"Unknown dataset for condition_id={condition_id}")


def load_reaction_map() -> pd.DataFrame:
    return pd.read_csv(SHARED_DIR / "reaction_map.csv", dtype=str).fillna("")


def load_pathway_def() -> pd.DataFrame:
    return pd.read_csv(SHARED_DIR / "pathway_def.csv", dtype=str).fillna("")


def pathway_of(pathway_df: pd.DataFrame) -> dict:
    return dict(zip(pathway_df["cobra_reaction_id"], pathway_df["pathway"]))


def load_ground_truth(dataset: str) -> pd.DataFrame:
    df = pd.read_csv(GT_DIR / GT_FILE[dataset])
    return df


def load_agent_flux(folder: Path = None) -> pd.DataFrame:
    return pd.read_csv((folder or ALL_DIR) / "agent_flux.csv")


def load_agent_config(folder: Path = None) -> pd.DataFrame:
    return pd.read_csv((folder or ALL_DIR) / "agent_config.csv")


def load_agent_fva(folder: Path = None) -> pd.DataFrame:
    return pd.read_csv((folder or ALL_DIR) / "agent_fva.csv")


def _agent_lookup(agent_cond: pd.DataFrame) -> dict:
    return dict(zip(agent_cond["cobra_reaction_id"], agent_cond["normalized_flux"]))


def _agent_value(lookup: dict, cobra_id: str):
    """Resolve a (possibly lumped 'A+B') cobra id against the agent flux table.

    Handles three cases:
    1. Direct match: ACONTa -> lookup['ACONTa']
    2. Explicit sum:  ACONTa+ACONTb -> lookup['ACONTa'] + lookup['ACONTb']
    3. Reverse lookup for coupled reactions: if cobra_id='ACONTa' is absent but
       'ACONTa+ACONTb' exists in lookup, return lookup['ACONTa+ACONTb'] / n_parts.
       This avoids double-counting when the model stored a combined flux.
    """
    if cobra_id in lookup:
        return lookup[cobra_id]
    if "+" in cobra_id:
        parts = cobra_id.split("+")
        vals = [lookup[p] for p in parts if p in lookup]
        if len(vals) == len(parts):
            return float(np.sum(vals))
    # Reverse lookup: find any combined entry 'A+B+...' that contains cobra_id
    # and return the per-step average (combined flux / n_parts).
    for key in lookup:
        if "+" in key:
            parts = key.split("+")
            if cobra_id in parts:
                return float(lookup[key]) / len(parts)
    return None


def build_comparison(condition_id: str, agent_flux: pd.DataFrame,
                     rxnmap: pd.DataFrame, pathway_df: pd.DataFrame) -> pd.DataFrame:
    """Join ground truth and agent flux for one condition into comparison rows."""
    dataset = dataset_of(condition_id)
    gt = load_ground_truth(dataset)
    gt = gt[gt["condition_id"] == condition_id]
    mp = rxnmap[rxnmap["dataset"] == dataset].set_index("source_id")
    path_lookup = pathway_of(pathway_df)
    agent_cond = agent_flux[agent_flux["condition_id"] == condition_id]
    lookup = _agent_lookup(agent_cond)

    rows = []
    for _, g in gt.iterrows():
        sid = str(g["source_id"])
        if sid not in mp.index:
            continue
        m = mp.loc[sid]
        if isinstance(m, pd.DataFrame):  # duplicate source ids -> take first
            m = m.iloc[0]
        if m["map_type"] == "unmapped":
            continue
        cobra_id = m["cobra_reaction_id"]
        dir_sign = -1.0 if m["direction"] == "reverse" else 1.0
        measured = float(g["measured_norm"]) * dir_sign
        sim = _agent_value(lookup, cobra_id)
        if sim is None:
            continue
        sim = float(sim)
        pathway = path_lookup.get(cobra_id, "other")
        rows.append({
            "condition_id": condition_id,
            "cobra_reaction_id": cobra_id,
            "pathway": pathway,
            "measured_norm": measured,
            "sim_norm": sim,
            "sign_match": int((measured * sim) >= 0),
            "abs_rel_err": abs(sim - measured) / (abs(measured) + EPS),
        })
    return pd.DataFrame(rows)


def pathway_activity(comparison: pd.DataFrame) -> pd.DataFrame:
    """Sum |flux| per pathway (already % of carbon uptake) for measured and sim."""
    df = comparison[comparison["pathway"] != "other"].copy()
    df["abs_measured"] = df["measured_norm"].abs()
    df["abs_sim"] = df["sim_norm"].abs()
    agg = df.groupby(["condition_id", "pathway"], as_index=False).agg(
        measured=("abs_measured", "sum"), sim=("abs_sim", "sum"))
    return agg


def reaction_metrics(comparison: pd.DataFrame) -> dict:
    m = comparison["measured_norm"].to_numpy(dtype=float)
    s = comparison["sim_norm"].to_numpy(dtype=float)
    out = {"n": int(len(m)), "sign_agreement": float(comparison["sign_match"].mean())}
    if len(m) >= 3 and np.std(m) > 0 and np.std(s) > 0:
        out["spearman"] = float(spearmanr(m, s).correlation)
        out["pearson"] = float(pearsonr(m, s)[0])
    else:
        out["spearman"] = float("nan")
        out["pearson"] = float("nan")
    return out


def comparison_for_conditions(conditions, figure_name: str = "") -> pd.DataFrame:
    """Build the comparison table for the given conditions from the consolidated
    `all/agent_flux.csv`. Each plot passes only the conditions it needs."""
    agent_flux = load_agent_flux()
    rxnmap = load_reaction_map()
    pdf = load_pathway_def()
    frames = [build_comparison(cond, agent_flux, rxnmap, pdf) for cond in conditions]
    frames = [f for f in frames if len(f)]
    if not frames:
        return pd.DataFrame()
    out = pd.concat(frames, ignore_index=True)
    if figure_name:
        out.insert(0, "figure", figure_name)
    return out


def ensure_dirs():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
