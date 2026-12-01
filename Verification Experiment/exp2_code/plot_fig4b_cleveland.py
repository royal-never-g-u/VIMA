#!/usr/bin/env python3
"""Fig 4B — Cleveland dot plot: Fischer2004 reaction-level flux comparison.

Each row = one reaction, grouped and colour-coded by pathway.
Filled circle  (●) = 13C-MFA measured
Open circle    (○) = VIMA simulated
Connecting line: red if |rel_err| > 30 %, grey otherwise.

Right inset: per-pathway MARE (mean absolute relative error) bar chart.
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

import common as C
import palette as P

NAME = "fig4b_cleveland"
CONDITIONS = ["Fischer2004_Exp1"]

# ── Comprehensive pathway assignment ──────────────────────────────────────────
_CPATHWAY: dict[str, str] = {
    "GLCptspp": "Glycolysis", "PGI": "Glycolysis", "PFK": "Glycolysis",
    "FBA": "Glycolysis",      "TPI": "Glycolysis", "GAPD": "Glycolysis",
    "PGK": "Glycolysis",      "PGM": "Glycolysis", "ENO": "Glycolysis",
    "PYK": "Glycolysis",      "PDH": "Glycolysis",
    "G6PDH2r": "PPP",  "PGL": "PPP",  "GND": "PPP",  "RPE": "PPP",
    "RPI": "PPP",      "TKT1": "PPP", "TKT2": "PPP", "TALA": "PPP",
    "EDD": "PPP",      "EDA": "PPP",
    "CS": "TCA",     "ACONTa": "TCA", "ICDHyr": "TCA", "AKGDH": "TCA",
    "SUCOAS": "TCA", "SUCDi": "TCA",  "FUM": "TCA",    "MDH": "TCA",
    "PPC": "Anaplerotic", "PPCK": "Anaplerotic", "ME1": "Anaplerotic",
}

# Display grouping uses the comprehensive pathway
PATHWAY_ORDER  = ["Glycolysis", "PPP", "TCA", "Anaplerotic"]
PATHWAY_LABELS = {"Glycolysis": "Glycolysis", "PPP": "Pentose-P",
                  "TCA": "TCA cycle", "Anaplerotic": "Anaplerotic"}
PATHWAY_COLORS = {
    "Glycolysis":  P.PATHWAY_LABEL["Glycolysis"],
    "PPP":         P.PATHWAY_LABEL["PPP"],
    "TCA":         P.PATHWAY_LABEL["TCA"],
    "Anaplerotic": P.PATHWAY_LABEL["Anaplerotic"],
}

RXN_LABEL = {
    "ACONTa": "ACONT", "GLCptspp": "GLCpts",
    "G6PDH2r": "G6PDH", "ICDHyr": "ICDH", "SUCDi": "SUCD",
}

def _label(rxn: str) -> str:
    return RXN_LABEL.get(rxn, rxn)


def main():
    C.ensure_dirs()
    cmp = C.comparison_for_conditions(CONDITIONS, NAME)
    if cmp.empty:
        print("[fig4b] no data — skipping")
        return cmp

    cond = cmp[cmp["condition_id"] == "Fischer2004_Exp1"].copy()
    cond["_cpw"] = cond["cobra_reaction_id"].map(_CPATHWAY).fillna("Other")

    # Sort by pathway order, then by abs measured flux (descending)
    pw_rank = {p: i for i, p in enumerate(PATHWAY_ORDER)}
    cond["_pw_rank"] = cond["_cpw"].map(lambda p: pw_rank.get(p, len(PATHWAY_ORDER)))
    cond["_abs_m"]   = cond["measured_norm"].abs()
    cond = cond.sort_values(["_pw_rank", "_abs_m"], ascending=[True, False]).reset_index(drop=True)

    # Per-pathway MARE + sign agreement
    pw_mare = {}
    pw_sign = {}
    for pw in PATHWAY_ORDER:
        sub = cond[cond["_cpw"] == pw]
        if len(sub) == 0:
            continue
        pw_mare[pw] = sub["abs_rel_err"].clip(upper=2.0).mean()
        pw_sign[pw] = sub["sign_match"].mean()

    # ── Figure layout: [label col | Cleveland | MARE] ─────────────────────
    n = len(cond)
    fig_h = max(7, n * 0.4)
    fig = plt.figure(figsize=(14, fig_h))
    gs = fig.add_gridspec(1, 3, width_ratios=[0.7, 4, 1], wspace=0.08)
    ax_lbl  = fig.add_subplot(gs[0])   # pathway labels + reaction names
    ax      = fig.add_subplot(gs[1])   # Cleveland dot plot
    ax_mare = fig.add_subplot(gs[2])   # MARE bar chart

    # ax_lbl: invisible axes used as a drawing surface
    ax_lbl.set_xlim(0, 1)
    ax_lbl.axis("off")

    # ── Cleveland main plot ────────────────────────────────────────────────
    y_positions = list(range(n))
    pw_spans: list[tuple[str, int, int]] = []
    current_pw, pw_start = None, 0

    # Line colour encoding — 3 categories:
    #   "#bbbbbb" grey   : |rel_err| ≤ 30%  (good fit)
    #   "#f4a500" amber  : sign correct, |rel_err| > 30%  (right direction, magnitude off)
    #   "#b2182b" dark-red: sign WRONG  (directional error)
    LC_GOOD   = P.LINE_GOOD
    LC_MAGOFF = P.LINE_MAGOFF
    LC_SIGN   = P.LINE_SIGN

    for i, row in cond.iterrows():
        y  = y_positions[i]
        m  = row["measured_norm"]
        s  = row["sim_norm"]
        pw = row["_cpw"] if row["_cpw"] in PATHWAY_COLORS else "Anaplerotic"
        color = PATHWAY_COLORS.get(pw, "#999999")
        rel_err = abs(s - m) / (abs(m) + C.EPS)
        sign_ok = bool(row["sign_match"])
        if rel_err <= 0.30:
            lc, lw = LC_GOOD, 1.0
        elif sign_ok:
            lc, lw = LC_MAGOFF, 1.8   # direction correct but magnitude off
        else:
            lc, lw = LC_SIGN, 2.2     # direction wrong
        ax.plot([m, s], [y, y], color=lc, lw=lw, zorder=2)
        ax.scatter(m, y, s=60, color=color, zorder=4, linewidths=0)
        ax.scatter(s, y, s=60, facecolors="white", edgecolors=color,
                   linewidths=1.8, zorder=4)
        if pw != current_pw:
            if current_pw is not None:
                pw_spans.append((current_pw, pw_start, i - 1))
            current_pw, pw_start = pw, i
    pw_spans.append((current_pw, pw_start, n - 1))

    # Coloured background bands in Cleveland panel
    for pw, start, end in pw_spans:
        color = PATHWAY_COLORS.get(pw, "#999999")
        ax.axhspan(start - 0.45, end + 0.45, xmin=0, xmax=1,
                   color=color, alpha=0.06, zorder=0)
        if start > 0:
            ax.axhline(start - 0.5, color="#cccccc", lw=0.7, zorder=1)

    # ── Label panel: pathway labels (left) + color sidebar + reaction names ─
    # Layout within ax_lbl (x: 0→1):
    #   0.00–0.30  pathway group label text
    #   0.33–0.42  colored sidebar bar
    #   0.46–1.00  reaction name text
    for pw, start, end in pw_spans:
        color = PATHWAY_COLORS.get(pw, "#999999")
        mid = (start + end) / 2
        # Pathway group label
        ax_lbl.text(0.30, mid, PATHWAY_LABELS.get(pw, pw),
                    ha="right", va="center", fontsize=8.5,
                    color=color, fontweight="bold",
                    multialignment="center")
        # Colored sidebar rectangle
        rect = mpatches.Rectangle(
            (0.33, start - 0.45), 0.09, end - start + 0.9,
            color=color, alpha=0.9, zorder=4, clip_on=True,
            transform=ax_lbl.transData,
        )
        ax_lbl.add_patch(rect)
        # Separator line in label panel
        if start > 0:
            ax_lbl.axhline(start - 0.5, color="#cccccc", lw=0.5, zorder=1)

    # Reaction names — right half of label panel
    for i, row in cond.iterrows():
        ax_lbl.text(0.46, i, _label(row["cobra_reaction_id"]),
                    ha="left", va="center", fontsize=8.5, color="#222222")

    ax.set_yticks([])                  # no yticks — label panel handles it
    ax.autoscale_view()
    # Pin both panels to identical y range so labels stay aligned with dots
    ax.set_ylim(n - 0.5, -0.5)        # inverted: row 0 at top, row n-1 at bottom
    ax_lbl.set_ylim(n - 0.5, -0.5)    # must match exactly
    ax.axvline(0, color="#888888", lw=0.8, ls="--", zorder=1)
    ax.set_xlabel("Normalised flux (% of carbon-uptake flux)", fontsize=10)
    ax.set_title("Fischer 2004 — reaction-level flux comparison\n"
                 "E. coli aerobic glucose: ¹³C-MFA vs VIMA pFBA",
                 fontsize=10.5, pad=10)
    ax.grid(axis="x", color="#eeeeee", lw=0.6, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)

    # Metrics annotation
    metrics = C.reaction_metrics(cond)
    ax.text(0.02, 0.01,
            f"ρ = {metrics['spearman']:.3f}   sign = {metrics['sign_agreement']:.0%}   n = {metrics['n']}",
            transform=ax.transAxes, fontsize=9, color="#222222",
            va="bottom", ha="left",
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#cccccc", alpha=0.9))

    # Legend — 3-category line encoding
    met_dot   = mlines.Line2D([], [], marker="o", color="#555555", ls="none",
                               markersize=7, label="¹³C-MFA (measured)")
    sim_dot   = mlines.Line2D([], [], marker="o", color="white", ls="none",
                               markersize=7, markeredgecolor="#555555",
                               markeredgewidth=1.8, label="VIMA (simulated)")
    good_line = mlines.Line2D([], [], color=LC_GOOD,   lw=1.2,
                               label="|rel. error| ≤ 30%")
    mag_line  = mlines.Line2D([], [], color=LC_MAGOFF, lw=1.8,
                               label="Direction ✓, magnitude off (> 30%)")
    dir_line  = mlines.Line2D([], [], color=LC_SIGN,   lw=2.2,
                               label="Direction error")
    ax.legend(handles=[met_dot, sim_dot, good_line, mag_line, dir_line],
              fontsize=8.5, loc="upper left", framealpha=0.92,
              edgecolor="#cccccc", borderpad=0.6)

    # ── Right panel: MARE bar chart ────────────────────────────────────────
    pw_list = [p for p in PATHWAY_ORDER if p in pw_mare]
    mare_vals = [pw_mare[p] for p in pw_list]
    sign_vals = [pw_sign[p] for p in pw_list]
    bar_colors = [PATHWAY_COLORS[p] for p in pw_list]
    y_b = np.arange(len(pw_list))

    # Bar fill: lighter when sign=100% to contrast with the green badge
    ax_mare.barh(y_b, mare_vals, color=bar_colors, height=0.55,
                 alpha=0.75, edgecolor="white", linewidth=0.5)
    ax_mare.axvline(0.3, color="#888888", lw=1.0, ls="--", alpha=0.6)

    xmax = max(mare_vals) * 1.65
    for i, (v, s, pw) in enumerate(zip(mare_vals, sign_vals, pw_list)):
        # MARE value
        ax_mare.text(v + 0.03, i, f"{v:.2f}",
                     va="center", ha="left", fontsize=9,
                     color="#222222", fontweight="bold")
        # Sign agreement badge — green ✓ if 100%, red ✗ if < 100%
        if s >= 1.0:
            badge_txt   = "✓ dir. 100%"
            badge_color = P.GOOD
            badge_bg    = P.ICL_BG_ON
        else:
            badge_txt   = f"✗ dir. {s:.0%}"
            badge_color = P.ELEVATED
            badge_bg    = P.ICL_BG_MISMATCH
        ax_mare.text(xmax * 0.98, i, badge_txt,
                     va="center", ha="right", fontsize=7.5,
                     color=badge_color, fontweight="bold",
                     bbox=dict(boxstyle="round,pad=0.2", fc=badge_bg,
                               ec=badge_color, lw=0.6, alpha=0.9))

    # No y-tick labels on MARE panel — pathway names already in left column
    ax_mare.set_yticks([])
    ax_mare.invert_yaxis()
    ax_mare.set_xlabel("MARE  (↓ better)", fontsize=9)
    ax_mare.set_title("Per-pathway\naccuracy", fontsize=9.5, fontweight="bold", pad=8)
    ax_mare.set_xlim(0, xmax)
    ax_mare.spines[["top", "left", "right"]].set_visible(False)
    # Footnote inside panel explaining amber
    ax_mare.text(0.02, 0.01,
                 "amber = direction ✓,\nmagnitude off\n(pFBA known limitation)",
                 transform=ax_mare.transAxes, fontsize=6.5, color="#666666",
                 va="bottom", style="italic")

    plt.tight_layout()
    for fmt in ("pdf", "png"):
        out = C.FIG_DIR / f"fig4b_cleveland.{fmt}"
        fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"[fig4b] saved  n={metrics['n']} ρ={metrics['spearman']:.3f}")
    return cmp


if __name__ == "__main__":
    C.ALL_DIR = C.ROOT / "Result data" / "all"
    C.FIG_DIR = C.ROOT / "Result data" / "figures"
    C.OUT_DIR = C.ROOT / "Result data"
    C.ensure_dirs()
    main()
