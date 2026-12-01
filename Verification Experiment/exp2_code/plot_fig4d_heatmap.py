#!/usr/bin/env python3
"""Fig 4D — Flux heatmap: reaction × carbon source, dual panel.

Left panel  = 13C-MFA measured (Holms1996)
Right panel = VIMA simulated

Rows = ~20 central carbon metabolism reactions, grouped by pathway.
Cols = 4 carbon sources (Glucose / Glycerol / Pyruvate / Acetate).
Colormap: diverging (RdBu_r), symmetric around zero, scaled to max |flux|.

Only reactions present in reaction_map for Holms1996 are shown.
PPP reactions are omitted (Holms did not measure them) with a note.
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import numpy as np
import pandas as pd

import common as C
import palette as P

NAME = "fig4d_heatmap"
CONDITIONS = ["Holms1996_Glucose", "Holms1996_Glycerol",
              "Holms1996_Pyruvate", "Holms1996_Acetate"]
CARBON_LABELS = ["Glucose", "Glycerol", "Pyruvate", "Acetate"]

# Pathway grouping for row annotation (order determines display order)
PATHWAY_ORDER = ["glycolysis", "tca", "glyoxylate", "anaplerotic", "acetate"]
PATHWAY_DISPLAY = {
    "glycolysis":  "Glycolysis",
    "tca":         "TCA cycle",
    "glyoxylate":  "Glyoxylate\nshunt",
    "anaplerotic": "Anaplerotic /\nGluconeogenic",
    "acetate":     "Acetate\nactivation",
}
PATHWAY_COLORS = {
    "glycolysis":  P.PATHWAY_LABEL["glycolysis"],
    "tca":         P.PATHWAY_LABEL["tca"],
    "glyoxylate":  P.PATHWAY_LABEL["glyoxylate"],
    "anaplerotic": P.PATHWAY_LABEL["anaplerotic"],
    "acetate":     P.PATHWAY_LABEL["acetate"],
}

# Explicit reaction display order within each pathway (cobra_reaction_id)
REACTION_ORDER = [
    # Glycolysis
    "GLCptspp", "PGI", "PFK", "FBA", "TPI", "GAPD", "PGK", "PYK", "PDH",
    # TCA
    "CS", "ACONTa", "ICDHyr", "AKGDH", "SUCOAS", "SUCDi", "FUM", "MDH",
    # Glyoxylate
    "ICL", "MALS",
    # Anaplerotic
    "PPC", "PPCK", "ME1",
    # Acetate activation
    "ACS", "PTAr",
]
REACTION_PATHWAY = {
    "GLCptspp": "glycolysis", "PGI": "glycolysis", "PFK": "glycolysis",
    "FBA": "glycolysis", "TPI": "glycolysis", "GAPD": "glycolysis",
    "PGK": "glycolysis", "PYK": "glycolysis", "PDH": "glycolysis",
    "CS": "tca", "ACONTa": "tca", "ICDHyr": "tca",
    "AKGDH": "tca", "SUCOAS": "tca", "SUCDi": "tca", "FUM": "tca", "MDH": "tca",
    "ICL": "glyoxylate", "MALS": "glyoxylate",
    "PPC": "anaplerotic", "PPCK": "anaplerotic", "ME1": "anaplerotic",
    "ACS": "acetate", "PTAr": "acetate",
}
RXN_LABEL = {
    "ACONTa": "ACONT",
    "GLCptspp": "GLCpts",
    "G6PDH2r": "G6PDH",
    "ICDHyr": "ICDH",
    "SUCDi": "SUCD",
}


def _label(rxn: str) -> str:
    return RXN_LABEL.get(rxn, rxn)


def _build_matrix(agent_flux: pd.DataFrame, rxnmap: pd.DataFrame,
                  gt: pd.DataFrame, reactions: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """Return (measured_matrix, simulated_matrix) shape (n_rxn, n_cond)."""
    n_rxn = len(reactions)
    n_cond = len(CONDITIONS)
    meas = np.full((n_rxn, n_cond), np.nan)
    sim  = np.full((n_rxn, n_cond), np.nan)

    mp = rxnmap[rxnmap["dataset"] == "Holms1996"].set_index("source_id")

    # Build gt lookup: {condition_id: {cobra_id: measured_norm}}
    gt_map: dict[str, dict[str, float]] = {}
    for cond_id in CONDITIONS:
        gt_cond = gt[gt["condition_id"] == cond_id]
        lu: dict[str, float] = {}
        for _, row in gt_cond.iterrows():
            sid = str(row["source_id"])
            if sid not in mp.index:
                continue
            m = mp.loc[sid]
            if isinstance(m, pd.DataFrame):
                m = m.iloc[0]
            if m["map_type"] == "unmapped":
                continue
            cobra_id = m["cobra_reaction_id"]
            sign = -1.0 if m["direction"] == "reverse" else 1.0
            lu[cobra_id] = float(row["measured_norm"]) * sign
        gt_map[cond_id] = lu

    # Agent lookup
    def _agent_val(cond_id: str, rxn: str) -> float:
        sub = agent_flux[agent_flux["condition_id"] == cond_id]
        lu = dict(zip(sub["cobra_reaction_id"], sub["normalized_flux"].astype(float)))
        if rxn in lu:
            return lu[rxn]
        if "+" in rxn:
            parts = rxn.split("+")
            vals = [lu[p] for p in parts if p in lu]
            if len(vals) == len(parts):
                return float(np.sum(vals))
        # Reverse lookup: find combined entry (e.g. ACONTa in ACONTa+ACONTb)
        for key in lu:
            if "+" in key:
                parts = key.split("+")
                if rxn in parts:
                    return float(lu[key]) / len(parts)
        return np.nan

    for j, cond_id in enumerate(CONDITIONS):
        for i, rxn in enumerate(reactions):
            sim[i, j] = _agent_val(cond_id, rxn)
            meas[i, j] = gt_map[cond_id].get(rxn, np.nan)

    return meas, sim


def main():
    C.ensure_dirs()
    cmp = C.comparison_for_conditions(CONDITIONS, NAME)

    agent_flux = C.load_agent_flux()
    rxnmap = C.load_reaction_map()
    gt = C.load_ground_truth("Holms1996")

    # Filter to reactions we can actually display
    available_rxns = [r for r in REACTION_ORDER
                      if r in set(agent_flux["cobra_reaction_id"])
                      or "+" in r]
    meas_mat, sim_mat = _build_matrix(agent_flux, rxnmap, gt, available_rxns)

    # Determine color scale: symmetric around zero, exclude pure NaN rows
    combined = np.concatenate([meas_mat[~np.isnan(meas_mat)],
                                sim_mat[~np.isnan(sim_mat)]])
    vmax = np.percentile(np.abs(combined), 97) if len(combined) else 100.0

    # ── figure layout ─────────────────────────────────────────────────────
    n_rxn = len(available_rxns)
    # 4-panel layout: [pathway_labels | measured | simulated | colorbar]
    # Pathway label column gives clean separation from heatmap y-ticks
    fig = plt.figure(figsize=(15, max(9, n_rxn * 0.44 + 2.5)))
    gs = gridspec.GridSpec(1, 4, width_ratios=[0.55, 1, 1, 0.07],
                           wspace=0.05, figure=fig)
    ax_pw = fig.add_subplot(gs[0])   # pathway labels (text only)
    ax_m  = fig.add_subplot(gs[1])   # measured heatmap
    ax_s  = fig.add_subplot(gs[2])   # simulated heatmap
    ax_cb = fig.add_subplot(gs[3])   # colorbar

    ax_pw.set_xlim(0, 1)
    ax_pw.set_ylim(-0.5, n_rxn - 0.5)
    ax_pw.invert_yaxis()
    ax_pw.axis("off")

    P.register_cmap()
    cmap = P.FLUX_CMAP

    def _draw_heatmap(ax, mat, title):
        im = ax.imshow(mat, aspect="auto", cmap=cmap,
                       vmin=-vmax, vmax=vmax,
                       interpolation="nearest")
        ax.set_xticks(range(len(CONDITIONS)))
        ax.set_xticklabels(CARBON_LABELS, rotation=35, ha="right", fontsize=10)
        ax.set_yticks([])                 # no ytick labels — handled in ax_pw
        ax.set_title(title, fontsize=12, fontweight="bold", pad=8)
        for i in range(n_rxn):
            for j in range(len(CONDITIONS)):
                v = mat[i, j]
                if not np.isnan(v):
                    tc = "white" if abs(v) > vmax * 0.55 else "#222222"
                    ax.text(j, i, f"{v:.0f}", ha="center", va="center",
                            fontsize=8, color=tc, fontweight="bold")
        return im

    im = _draw_heatmap(ax_m, meas_mat, "¹³C-MFA (measured)")
    _draw_heatmap(ax_s, sim_mat, "VIMA (simulated)")

    # Build pathway spans
    from matplotlib.patches import Rectangle
    current_pw = None
    pw_start = 0
    pw_spans = []
    for i, rxn in enumerate(available_rxns):
        pw = REACTION_PATHWAY.get(rxn, "other")
        if pw != current_pw:
            if current_pw is not None:
                pw_spans.append((current_pw, pw_start, i - 1))
            current_pw = pw
            pw_start = i
    pw_spans.append((current_pw, pw_start, n_rxn - 1))

    # ax_pw layout (x: 0–1, y: row indices inverted):
    #   x=0.00–0.35  pathway group label (colored text)
    #   x=0.38–0.46  colored sidebar bar
    #   x=0.50–1.00  reaction name (right-aligned at x=0.98)
    for pw, start, end in pw_spans:
        color = PATHWAY_COLORS.get(pw, "#999999")
        label = PATHWAY_DISPLAY.get(pw, pw)
        mid   = (start + end) / 2

        # White separator lines across both heatmaps
        if start > 0:
            for _ax in [ax_m, ax_s]:
                _ax.axhline(start - 0.5, color="white", lw=1.5, zorder=3)
            # separator in ax_pw too
            ax_pw.axhline(start - 0.5, color="#cccccc", lw=0.6, zorder=1)

        # Coloured sidebar
        rect = Rectangle((0.38, start - 0.45), 0.08, end - start + 0.9,
                          color=color, alpha=0.9, zorder=4, clip_on=True,
                          transform=ax_pw.transData)
        ax_pw.add_patch(rect)

        # Pathway group label (left of sidebar)
        ax_pw.text(0.34, mid, label,
                   fontsize=8.5, color=color, fontweight="bold",
                   ha="right", va="center",
                   multialignment="center")

    # Reaction names on the RIGHT half of ax_pw
    for i, rxn in enumerate(available_rxns):
        pw = REACTION_PATHWAY.get(rxn, "other")
        color = PATHWAY_COLORS.get(pw, "#444444")
        ax_pw.text(0.52, i, _label(rxn),
                   fontsize=8.5, color="#222222",
                   ha="left", va="center")

    # Colorbar
    sm = plt.cm.ScalarMappable(cmap=cmap,
                                norm=plt.Normalize(vmin=-vmax, vmax=vmax))
    sm.set_array([])
    cb = plt.colorbar(sm, cax=ax_cb)
    cb.set_label("Normalised flux\n(% of carbon uptake)", fontsize=9)
    cb.ax.tick_params(labelsize=8.5)

    fig.text(0.5, 0.005,
             "Note: PPP reactions not measured in Holms 1996 and therefore excluded.",
             ha="center", fontsize=9, color="#555555", style="italic")

    fig.suptitle(
        "Carbon-source-dependent metabolic flux landscape (Holms1996)",
        fontsize=12, y=1.01)

    fig.tight_layout(rect=[0.0, 0.03, 1.0, 1.0])

    out_pdf = C.FIG_DIR / "fig4d_heatmap.pdf"
    out_png = C.FIG_DIR / "fig4d_heatmap.png"
    fig.savefig(out_pdf, dpi=200, bbox_inches="tight")
    fig.savefig(out_png, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"[fig4d] {out_png.relative_to(C.ROOT)}")
    return cmp


if __name__ == "__main__":
    main()
