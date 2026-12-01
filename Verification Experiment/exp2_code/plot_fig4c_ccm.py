#!/usr/bin/env python3
"""Fig 4C — Central carbon metabolism topology map with flux overlay.

Two panels: Glucose (left) vs Acetate (right).
Each panel shows a hand-laid-out E. coli CCM network:
  - Nodes  = key metabolites (boxes)
  - Arrows = reactions; width ∝ normalized flux
  - Blue   = 13C-MFA measured
  - Orange = VIMA simulated
  - Zero-flux arrows are drawn as dashed thin lines

The layout covers:
  Glycolysis branch : Glc → G6P → F6P → G3P → PEP → Pyr → AcCoA
  PPP branch        : G6P → 6PGL → 6PG → Ru5P  (only Fischer/Glucose)
  TCA cycle         : AcCoA+OAA → Cit → IsoC → AKG → SucCoA → Suc → Fum → Mal → OAA
  Glyoxylate shunt  : IsoC → Suc + Glyox; Glyox+AcCoA → Mal  (ICL + MALS)
  Anaplerotic       : PEP → OAA (PPC) / OAA → PEP (PPCK)
  Acetate entry     : Ac → AcCoA (ACS)
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.patheffects as pe
from matplotlib.patches import FancyArrowPatch
import numpy as np
import pandas as pd

import common as C
import palette as P

NAME = "fig4c_ccm"
CONDITIONS = ["Holms1996_Glucose", "Holms1996_Acetate"]

# ── node positions (x, y) — expanded coordinate space ──────────────────────
# xlim: -0.8 to 13.0 (was 11.0); ylim: -0.5 to 14.0 (was 12.5)
# Glycolysis spine vertical spacing increased to ~1.7 units (was ~1.4).
# TCA ring expanded: ring radius ~2–3 units (was ~1.4), AKG/Glyox separated.
NODES: dict[str, tuple[float, float]] = {
    # Glycolysis (left spine)
    "Glc":   (1.5, 13.0),
    "G6P":   (1.5, 11.2),
    "F6P":   (1.5,  9.5),
    "G3P":   (1.5,  7.8),
    "PEP":   (1.5,  6.1),
    "Pyr":   (1.5,  4.4),
    "AcCoA": (1.5,  2.8),
    # PPP (right of G6P)
    "6PGL":  (3.7, 11.2),
    "6PG":   (3.7,  9.5),
    "Ru5P":  (3.7,  8.0),
    # Acetate entry (far left)
    "Ac":    (0.0,  2.8),
    # TCA (expanded ring, center ≈ (9.1, 4.3))
    "OAA":   (7.0,  6.0),
    "Cit":   (7.0,  4.2),
    "IsoC":  (7.0,  2.2),
    "AKG":   (8.5,  0.5),
    "SucCoA":(11.2,  1.8),
    "Suc":   (11.2,  5.0),
    "Fum":   (9.5,  7.0),
    "Mal":   (7.5,  8.0),
    # Glyoxylate node — right of IsoC, separated from AKG
    "Glyox": (10.2,  0.8),
}

# ── reaction edges: (from_node, to_node, reaction_id, direction_sign) ───────
# direction_sign: +1 if reaction forward means flux from→to, -1 if reversed
EDGES: list[tuple[str, str, str, float]] = [
    # Glycolysis
    ("Glc",  "G6P",  "GLCptspp", +1),   # PTS glucose uptake
    ("G6P",  "F6P",  "PGI",      +1),
    ("F6P",  "G3P",  "PFK",      +1),   # FBA lumped into PFK for display
    ("G3P",  "PEP",  "GAPD",     +1),   # GAPD representative of lower glycolysis
    ("PEP",  "Pyr",  "PYK",      +1),
    ("Pyr",  "AcCoA","PDH",      +1),
    # PPP
    ("G6P",  "6PGL", "G6PDH2r",  +1),
    ("6PGL", "6PG",  "PGL",      +1),
    ("6PG",  "Ru5P", "GND",      +1),
    # Acetate entry
    ("Ac",   "AcCoA","ACS",      +1),
    # Anaplerotic (bidirectional — we'll pick direction from sign of flux)
    ("PEP",  "OAA",  "PPC",      +1),
    ("OAA",  "PEP",  "PPCK",     +1),
    # TCA
    ("AcCoA","Cit",  "CS",       +1),   # CS: AcCoA+OAA→Cit (draw AcCoA→Cit)
    ("Cit",  "IsoC", "ACONTa+ACONTb", +1),
    ("IsoC", "AKG",  "ICDHyr",   +1),
    ("AKG",  "SucCoA","AKGDH",   +1),
    ("SucCoA","Suc", "SUCOAS",   -1),   # SUCOAS stored as Suc→SucCoA in model
    ("Suc",  "Fum",  "SUCDi",    +1),
    ("Fum",  "Mal",  "FUM",      -1),   # FUM stored as Mal→Fum; reverse→Fum→Mal
    ("Mal",  "OAA",  "MDH",      +1),
    # Glyoxylate shunt
    ("IsoC", "Glyox","ICL",      +1),   # ICL: IsoC → Suc + Glyox (draw to Glyox)
    ("IsoC", "Suc",  "ICL",      +1),   # also produces Suc
    ("Glyox","Mal",  "MALS",     +1),
]

# Reactions mapped from model to display edges (same edge can map multiple model rxns)
DISPLAY_RXN_TO_EDGE = {e[2]: (e[0], e[1]) for e in EDGES}


def _flux_lookup(agent_cond: pd.DataFrame) -> dict[str, float]:
    return dict(zip(agent_cond["cobra_reaction_id"],
                    agent_cond["normalized_flux"].astype(float)))


def _gt_lookup(gt: pd.DataFrame, rxnmap: pd.DataFrame,
               condition_id: str, dataset: str) -> dict[str, float]:
    """Return {cobra_reaction_id: measured_norm} with direction applied."""
    gt_cond = gt[gt["condition_id"] == condition_id]
    mp = rxnmap[rxnmap["dataset"] == dataset].set_index("source_id")
    out: dict[str, float] = {}
    for _, g in gt_cond.iterrows():
        sid = str(g["source_id"])
        if sid not in mp.index:
            continue
        m = mp.loc[sid]
        if isinstance(m, pd.DataFrame):
            m = m.iloc[0]
        if m["map_type"] == "unmapped":
            continue
        cobra_id = m["cobra_reaction_id"]
        sign = -1.0 if m["direction"] == "reverse" else 1.0
        out[cobra_id] = float(g["measured_norm"]) * sign
    return out


def _arrow_width(flux: float, max_flux: float, min_w: float = 0.5,
                 max_w: float = 8.0) -> float:
    if max_flux < C.EPS:
        return min_w
    return min_w + (max_w - min_w) * min(abs(flux) / max_flux, 1.0)


def _draw_panel(ax: plt.Axes, title: str,
                gt_flux: dict[str, float],
                ag_flux: dict[str, float],
                show_ppp: bool = True,
                fs: float = 9,
                aspect: str = "equal") -> None:
    """Draw one CCM panel on the given axes.

    Parameters
    ----------
    fs     : base font size in points (use ~6 for composite figures).
    aspect : 'equal' for standalone (no distortion), 'auto' for composite
             figures where the axes box is fixed and letterboxing must be
             avoided.
    """
    ax.set_xlim(-0.8, 13.0)
    ax.set_ylim(-0.5, 14.0)
    ax.set_aspect(aspect)
    ax.axis("off")
    ax.set_title(title, fontsize=fs * 1.4, fontweight="bold", pad=8)

    # Determine scale: normalise arrow width to max observed flux
    all_fluxes = list(gt_flux.values()) + list(ag_flux.values())
    max_flux = max((abs(v) for v in all_fluxes), default=1.0)

    COL_GT = P.MFA    # blue — measured
    COL_AG = P.VIMA   # burnt-sienna — simulated
    ALPHA   = 0.78

    def _draw_arrow(ax, src_node, tgt_node, flux: float, color: str,
                    offset: float = 0.0, flip: bool = False) -> None:
        """Draw a proportional arrow between two nodes, offset laterally."""
        x0, y0 = NODES[src_node]
        x1, y1 = NODES[tgt_node]
        dx, dy = x1 - x0, y1 - y0
        length = np.hypot(dx, dy) + 1e-9
        # perpendicular direction for lateral offset
        px, py = -dy / length, dx / length
        x0o = x0 + px * offset
        y0o = y0 + py * offset
        x1o = x1 + px * offset
        y1o = y1 + py * offset

        abs_flux = abs(flux)
        lw = _arrow_width(abs_flux, max_flux)
        if abs_flux < 0.5:
            # near-zero: draw dashed thin line, no arrowhead
            ax.annotate("", xy=(x1o, y1o), xytext=(x0o, y0o),
                        arrowprops=dict(arrowstyle="-", color=color,
                                        lw=0.8, linestyle="dashed", alpha=0.45))
            return
        # Decide direction: if flux < 0 for this edge definition, swap src/tgt
        if flux < 0:
            x0o, y0o, x1o, y1o = x1o, y1o, x0o, y0o

        ax.annotate("", xy=(x1o, y1o), xytext=(x0o, y0o),
                    arrowprops=dict(
                        arrowstyle=f"->,head_width={max(0.15, lw*0.09)},head_length={max(0.1, lw*0.06)}",
                        color=color, lw=lw, alpha=ALPHA,
                        connectionstyle="arc3,rad=0.0"))

    # Draw ICL only once (avoid duplicate for IsoC→Glyox and IsoC→Suc)
    drawn_rxns: set[str] = set()

    for (src, tgt, rxn, dsign) in EDGES:
        if rxn == "ICL" and rxn in drawn_rxns:
            continue

        # Skip PPP if not shown
        if not show_ppp and rxn in ("G6PDH2r", "PGL", "GND"):
            continue

        gt_val = gt_flux.get(rxn, None)
        ag_val = ag_flux.get(rxn, 0.0)

        if rxn == "ICL":
            gt_val = gt_flux.get("ICL", 0.0)
            ag_val = ag_flux.get("ICL", 0.0)
            drawn_rxns.add("ICL")
            # draw IsoC → Glyox for both sources
            _draw_arrow(ax, "IsoC", "Glyox", (gt_val if gt_val else 0.0) * dsign,
                        COL_GT, offset=-0.12)
            _draw_arrow(ax, "IsoC", "Glyox", ag_val * dsign,
                        COL_AG, offset=+0.12)
            continue

        if gt_val is not None:
            _draw_arrow(ax, src, tgt, gt_val * dsign, COL_GT, offset=-0.12)
        _draw_arrow(ax, src, tgt, ag_val * dsign, COL_AG, offset=+0.12)

    # Draw nodes
    for name, (x, y) in NODES.items():
        if not show_ppp and name in ("6PGL", "6PG", "Ru5P"):
            continue
        bbox_props = dict(boxstyle="round,pad=0.3", fc="#ffffff",
                          ec="#444444", lw=1.2, alpha=0.95)
        ax.text(x, y, name, ha="center", va="center", fontsize=fs,
                fontweight="bold", bbox=bbox_props, zorder=5)

    # Pathway region labels — placed in open space, away from all nodes
    # x/y chosen to avoid node boxes; ha/va anchor ensures no collision
    label_cfg = [
        # Glycolysis: left-aligned from x=-0.5 (left margin), between G3P(7.8) and PEP(6.1)
        ("Glycolysis", -0.5, 6.9, "left", "center", P.PATHWAY_LABEL["Glycolysis"]),
        # PPP: left-aligned right of 6PG(9.5)/Ru5P(8.0) column
        ("PPP",        5.0, 8.7, "left",  "center", P.PATHWAY_LABEL["PPP"]),
        # TCA: open centre of the ring (open space between Cit and Suc)
        ("TCA cycle",  9.3, 3.6, "center","center", P.PATHWAY_LABEL["TCA"]),
        # Glyoxylate shunt: centred below the bottom row (AKG/Glyox), well inside xlim
        ("Glyoxylate\nshunt", 9.5, -0.2, "center", "top",    P.PATHWAY_LABEL["Glyoxylate"]),
    ]
    for lbl, lx, ly, ha, va, lc in label_cfg:
        if not show_ppp and "PPP" in lbl:
            continue
        ax.text(lx, ly, lbl, ha=ha, va=va, fontsize=fs * 0.90,
                color=lc, alpha=0.92, style="italic", fontweight="bold",
                bbox=dict(fc="white", ec=lc, lw=0.6, alpha=0.55,
                          boxstyle="round,pad=0.15"))


def main():
    C.ensure_dirs()
    cmp = C.comparison_for_conditions(CONDITIONS, NAME)

    agent_flux = C.load_agent_flux()
    rxnmap = C.load_reaction_map()
    holms_gt = C.load_ground_truth("Holms1996")

    fig, axes = plt.subplots(1, 2, figsize=(15, 11))

    for ax, cond_id, title in zip(
            axes,
            ["Holms1996_Glucose", "Holms1996_Acetate"],
            ["Glucose", "Acetate"]):

        ag_cond = agent_flux[agent_flux["condition_id"] == cond_id]
        ag_flux = dict(zip(ag_cond["cobra_reaction_id"],
                           ag_cond["normalized_flux"].astype(float)))

        gt_flux = _gt_lookup(holms_gt, rxnmap, cond_id, "Holms1996")

        show_ppp = (cond_id == "Holms1996_Glucose")
        _draw_panel(ax, title, gt_flux, ag_flux, show_ppp=show_ppp)

    # Shared legend
    legend_handles = [
        mpatches.Patch(color=P.MFA,  alpha=0.85, label="¹³C-MFA (measured)"),
        mpatches.Patch(color=P.VIMA, alpha=0.85, label="VIMA (simulated)"),
        plt.Line2D([0], [0], color="#888888", lw=1.5, ls="--",
                   label="≈ zero flux"),
    ]
    fig.legend(handles=legend_handles, loc="lower center",
               ncol=3, fontsize=11, framealpha=0.92,
               bbox_to_anchor=(0.5, 0.01), edgecolor="#cccccc")

    fig.suptitle(
        "Central carbon metabolism flux overlay\n"
        "(arrow width ∝ normalized flux; blue = 13C-MFA, orange = VIMA)",
        fontsize=12, y=0.99)

    fig.tight_layout(rect=[0, 0.05, 1, 0.98])

    out_pdf = C.FIG_DIR / "fig4c_ccm.pdf"
    out_png = C.FIG_DIR / "fig4c_ccm.png"
    fig.savefig(out_pdf, dpi=200, bbox_inches="tight")
    fig.savefig(out_png, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"[fig4c] {out_png.relative_to(C.ROOT)}")
    return cmp


if __name__ == "__main__":
    main()
