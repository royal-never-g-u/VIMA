#!/usr/bin/env python3
"""Experiment 2 end-to-end driver.

Pipeline:
  1. build ground truth from local 13C datasets (build_ground_truth)
  2. for each figure, build the comparison table by filtering the consolidated
     agent outputs to that figure's conditions, then render the figure
  3. write a pooled comparison table and a per-figure metric summary

Usage:
  # mock/example data (default)
  python run_all.py

  # real VIMA outputs
  python run_all.py --data "../Result data/all" --out "../Result data"
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

import common as C
import build_ground_truth
import plot_fig4b_cleveland
import plot_fig4c_ccm
import plot_fig4d_heatmap
import plot_fig4e_glyoxylate

PLOTS = [
    plot_fig4b_cleveland,
    plot_fig4c_ccm,
    plot_fig4d_heatmap,
    plot_fig4e_glyoxylate,
]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Experiment 2 figure pipeline")
    p.add_argument(
        "--data",
        default=None,
        help="Path to agent data folder containing agent_flux.csv / agent_config.csv "
             "(default: Result data/all)",
    )
    p.add_argument(
        "--out",
        default=None,
        help="Output root folder for comparison.csv and figures/ (default: Result data/)",
    )
    return p.parse_args()


def main():
    args = parse_args()

    # Override common paths if caller passes --data / --out
    if args.data is not None:
        C.ALL_DIR = Path(args.data).resolve()
    if args.out is not None:
        C.OUT_DIR = Path(args.out).resolve()
        C.FIG_DIR = C.OUT_DIR / "figures"
        C.GT_DIR  = C.OUT_DIR / "ground_truth"

    print(f"Data source : {C.ALL_DIR}")
    print(f"Output root : {C.OUT_DIR}")

    print("\n== 1. building ground truth ==")
    build_ground_truth.main()

    print("\n== 2. rendering figures ==")
    C.ensure_dirs()
    all_cmp = []
    summary = []
    for mod in PLOTS:
        cmp = mod.main()
        if cmp is not None and len(cmp):
            all_cmp.append(cmp)
            for cond, sub in cmp.groupby("condition_id"):
                m = C.reaction_metrics(sub)
                summary.append({"figure": mod.NAME, "condition_id": cond,
                                "n": m["n"], "spearman": m["spearman"],
                                "pearson": m["pearson"], "sign_agreement": m["sign_agreement"]})

    print("\n== 3. writing summary tables ==")
    if all_cmp:
        pooled = pd.concat(all_cmp, ignore_index=True)
        pooled.to_csv(C.OUT_DIR / "comparison.csv", index=False)
        print(f"  comparison.csv ({len(pooled)} rows)")
    if summary:
        s = pd.DataFrame(summary)
        s.to_csv(C.OUT_DIR / "metrics_summary.csv", index=False)
        print(f"  metrics_summary.csv ({len(s)} rows)")
        print("\n" + s.to_string(index=False))


if __name__ == "__main__":
    main()
