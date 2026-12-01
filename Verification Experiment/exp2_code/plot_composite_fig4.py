#!/usr/bin/env python3
"""
Composite Fig 4 — Nature-style multi-panel validation figure (2 pages).

Page 1  (7.09 × 9.25 in = 180 × 235 mm)
  [A] CCM topology map — Glucose vs Acetate  (full width, h~4.8 in)
  [B] Glyoxylate-shunt switch               (left ~46%)
  [C] Per-pathway MARE metrics              (right ~52%)

Page 2  (7.09 × 9.25 in)
  [D] Cleveland dot plot + MARE             (full width, h~5.2 in)
  [E] Flux heatmap — Holms 4 conditions     (full width, h~3.8 in)

Font convention (matches Nature minimum 5 pt in print):
  FS      = 6 pt  — tick labels, small annotations
  FS + 1  = 7 pt  — axis labels, bar values
  FS + 2  = 8 pt  — subplot titles
  FS + 3  = 9 pt  — panel letters (a b c …)
"""
from __future__ import annotations

import sys
import importlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import matplotlib.lines as mlines

# ── locate repo root and import common ──────────────────────────────────────
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import common as C
import palette as P

# All paths already default to Result data/ via common.py — no overrides needed.
C.ensure_dirs()

# Import CCM helper (we only need its draw helper + data loaders)
ccm_mod = importlib.import_module("plot_fig4c_ccm")

# ── Constants ────────────────────────────────────────────────────────────────
FS = 6          # base font size
FIG_W = 7.09    # Nature 2-column width (in)

COND_HOLMS = ["Holms1996_Glucose", "Holms1996_Glycerol",
              "Holms1996_Pyruvate", "Holms1996_Acetate"]
CARBON_LABELS = ["Glucose", "Glycerol", "Pyruvate", "Acetate"]

PATHWAY_MAP: dict[str, str] = {
    "GLCptspp": "Glycolysis", "PGI": "Glycolysis", "PFK": "Glycolysis",
    "FBA": "Glycolysis",      "TPI": "Glycolysis", "GAPD": "Glycolysis",
    "PGK": "Glycolysis",      "PGM": "Glycolysis", "ENO": "Glycolysis",
    "PYK": "Glycolysis",      "PDH": "Glycolysis",
    "G6PDH2r": "PPP",  "PGL": "PPP",   "GND": "PPP",  "RPE": "PPP",
    "RPI": "PPP",      "TKT1": "PPP",  "TKT2": "PPP", "TALA": "PPP",
    "EDD": "PPP",      "EDA": "PPP",
    "CS": "TCA",      "ACONTa": "TCA",  "ICDHyr": "TCA", "AKGDH": "TCA",
    "SUCOAS": "TCA",  "SUCDi": "TCA",   "FUM": "TCA",    "MDH": "TCA",
    "ICL": "Glyoxylate",  "MALS": "Glyoxylate",
    "PPC": "Anaplerotic", "PPCK": "Anaplerotic", "ME1": "Anaplerotic",
    "ACS": "Acetate act.", "PTAr": "Acetate act.",
}
PATHWAY_COLORS = P.PATHWAY_LABEL
RXN_LABEL = {
    "ACONTa": "ACONT", "GLCptspp": "GLCpts",
    "G6PDH2r": "G6PDH", "ICDHyr": "ICDH", "SUCDi": "SUCD",
}


# ── Helpers ──────────────────────────────────────────────────────────────────
def _label(rxn: str) -> str:
    return RXN_LABEL.get(rxn, rxn)


def _panel_letter(ax: plt.Axes, letter: str, fs: float = FS) -> None:
    """Add bold panel letter to upper-left corner."""
    ax.text(-0.08, 1.04, letter, transform=ax.transAxes,
            fontsize=fs + 3, fontweight="bold", va="top", ha="left",
            color="#000000")


# ── Panel A: CCM topology ────────────────────────────────────────────────────
def draw_ccm(fig: plt.Figure, gs_slot: gridspec.SubplotSpec) -> None:
    """Draw CCM topology (Glucose | Acetate) into gs_slot."""
    inner = gridspec.GridSpecFromSubplotSpec(
        1, 2, subplot_spec=gs_slot, wspace=0.06)
    ax_glc = fig.add_subplot(inner[0])
    ax_ace = fig.add_subplot(inner[1])

    agent_flux = C.load_agent_flux()
    rxnmap     = C.load_reaction_map()
    holms_gt   = C.load_ground_truth("Holms1996")

    for ax, cond_id, title, show_ppp in [
            (ax_glc, "Holms1996_Glucose",  "Glucose",  True),
            (ax_ace, "Holms1996_Acetate",   "Acetate",  False)]:
        ag_cond = agent_flux[agent_flux["condition_id"] == cond_id]
        ag_flux = dict(zip(ag_cond["cobra_reaction_id"],
                           ag_cond["normalized_flux"].astype(float)))
        gt_flux = ccm_mod._gt_lookup(holms_gt, rxnmap, cond_id, "Holms1996")
        ccm_mod._draw_panel(ax, title, gt_flux, ag_flux,
                            show_ppp=show_ppp, fs=FS, aspect="auto")

    # Legend inside right panel — upper right is empty in Acetate panel (no PPP nodes)
    handles = [
        mpatches.Patch(color=P.MFA,  alpha=0.85, label="¹³C-MFA"),
        mpatches.Patch(color=P.VIMA, alpha=0.85, label="VIMA"),
        mlines.Line2D([0], [0], color="#888", lw=1.2, ls="--",
                      label="≈ zero flux"),
    ]
    ax_ace.legend(handles=handles, fontsize=FS - 0.5,
                  loc="upper right", framealpha=0.88, edgecolor="#ccc",
                  borderpad=0.4, labelspacing=0.3)

    _panel_letter(ax_glc, "a")


# ── Panel B: Configuration controls ──────────────────────────────────────────
def draw_ablation(ax: plt.Axes) -> None:
    """Panel B: Ablation — mis-configuration destroys biological fidelity.

    Two ablation experiments shown as grouped bars:
      A. Wrong model (e_coli_core vs iML1515) on Fischer 2004 glucose
      B. Wrong exchange bounds (glucose not blocked) on Holms 1996 acetate
    """
    # Hard-coded from ablation_results.csv (authoritative Backup-0615 run)
    rho_A_vima  = 0.893   # VIMA iML1515, Fischer2004
    rho_A_wrong = 0.843   # e_coli_core, Fischer2004
    rho_B_vima  = 0.670   # VIMA correct bounds, Holms Acetate
    rho_B_wrong = -0.063  # wrong bounds, Holms Acetate

    x = np.array([0.0, 1.0])
    w = 0.30
    gap = 0.06
    vima_col  = P.MFA    # blue = correct
    wrong_col = P.VIMA   # orange-red = mis-configured

    ax.bar(x - w/2 - gap/2, [rho_A_vima, rho_B_vima],
           width=w, color=vima_col, label="VIMA (correct)",
           alpha=0.85, edgecolor="white", lw=0.5, zorder=3)
    ax.bar(x + w/2 + gap/2, [rho_A_wrong, rho_B_wrong],
           width=w, color=wrong_col, label="Mis-configured",
           alpha=0.85, edgecolor="white", lw=0.5, zorder=3)

    # ρ value labels on bars
    for xi, v in zip(x - w/2 - gap/2, [rho_A_vima, rho_B_vima]):
        ax.text(xi, v + 0.025, f"{v:.3f}", ha="center", va="bottom",
                fontsize=FS - 1, color=vima_col, fontweight="bold")
    for xi, v in zip(x + w/2 + gap/2, [rho_A_wrong, rho_B_wrong]):
        ypos = v + 0.025 if v >= 0 else v - 0.055
        va   = "bottom" if v >= 0 else "top"
        ax.text(xi, ypos, f"{v:.3f}", ha="center", va=va,
                fontsize=FS - 1, color=wrong_col, fontweight="bold")

    # Δρ annotation — placed inside the gap between bar pairs, at a safe height
    # Model selection: small drop, place at mid-bar height
    ax.text(x[0], 0.45, f"Δρ={rho_A_wrong - rho_A_vima:+.2f}",
            ha="center", va="center", fontsize=FS - 1.5,
            color="#555555", style="italic")
    # Exchange bounds: huge drop, place halfway down the blue bar
    ax.text(x[1], 0.33, f"Δρ={rho_B_wrong - rho_B_vima:+.2f}",
            ha="center", va="center", fontsize=FS - 1.5,
            color="#555555", style="italic")

    # Annotation: wrong model fails on glycerol — placed right of group, not over bars
    ax.text(x[0] + 0.42, 0.60,
            "e_coli_core:\nglycerol → NaN",
            ha="left", va="center", fontsize=FS - 1.5, color=wrong_col,
            style="italic")

    # Annotation: wrong bounds suppresses ICL
    ax.annotate("ICL: 17.5 → 0\n(meas. = 22.8)",
                xy=(x[1] + w/2 + gap/2, rho_B_wrong),
                xytext=(x[1] + w/2 + gap/2 + 0.22, rho_B_wrong - 0.10),
                fontsize=FS - 1.5, color=wrong_col,
                arrowprops=dict(arrowstyle="-", color=wrong_col,
                                lw=0.7, connectionstyle="arc3,rad=0"),
                ha="left", va="top")

    ax.axhline(0, color="#999999", lw=0.7, zorder=2)
    ax.set_xticks(x)
    ax.set_xticklabels(["Model selection\n(Fischer 2004, glucose)",
                         "Exchange bounds\n(Holms 1996, acetate)"],
                        fontsize=FS)
    ax.set_ylabel("Spearman ρ", fontsize=FS + 1)
    ax.set_title("Configuration controls", fontsize=FS + 2, pad=5)
    ax.set_xlim(-0.65, 1.85)
    ax.set_ylim(-0.30, 1.12)
    ax.legend(fontsize=FS - 0.5, loc="upper right",
              borderpad=0.3, labelspacing=0.2,
              handlelength=1.0, handletextpad=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    _panel_letter(ax, "b")


# ── Panel C: Per-pathway MARE ─────────────────────────────────────────────────
def draw_pathway_metrics(ax_a: plt.Axes, ax_b: plt.Axes) -> None:
    cmp_all = pd.read_csv(C.OUT_DIR / "comparison.csv")
    cmp_all["pathway"] = cmp_all["cobra_reaction_id"].map(PATHWAY_MAP).fillna("Other")

    # Panel C-left: Fischer glucose per-pathway
    fisch = cmp_all[cmp_all["condition_id"] == "Fischer2004_Exp1"].copy()
    fisch_pw = (fisch.groupby("pathway")
                .apply(lambda g: pd.Series({
                    "n": len(g),
                    "mare": g["abs_rel_err"].clip(upper=2.0).mean(),
                    "sign": g["sign_match"].mean(),
                }), include_groups=False)
                .reset_index())
    pw_order_a = ["Glycolysis", "PPP", "TCA", "Anaplerotic"]
    fisch_pw = (fisch_pw[fisch_pw["pathway"].isin(pw_order_a)]
                .set_index("pathway").reindex(pw_order_a).reset_index())
    fisch_pw = fisch_pw.dropna(subset=["mare"])
    x_a = np.arange(len(fisch_pw))
    colors_a = [PATHWAY_COLORS.get(p, "#aaa") for p in fisch_pw["pathway"]]
    ax_a.bar(x_a, fisch_pw["mare"], color=colors_a, width=0.55, alpha=0.85,
             edgecolor="white", linewidth=0.5)
    for xi, (_, row) in zip(x_a, fisch_pw.iterrows()):
        ax_a.text(xi, row["mare"] + 0.04,
                  f"{row['sign']:.0%}\n(n={int(row['n'])})",
                  ha="center", va="bottom", fontsize=FS - 1.5,
                  multialignment="center", color="#333")
    ax_a.set_xticks(x_a)
    ax_a.set_xticklabels(fisch_pw["pathway"], fontsize=FS - 0.5, rotation=20, ha="right")
    ax_a.set_ylabel("MARE", fontsize=FS + 1)
    ax_a.set_title("Fischer 2004\n(glucose)", fontsize=FS + 1, fontweight="bold", pad=3)
    ax_a.axhline(0.3, color=P.ELEVATED, lw=0.8, ls="--", alpha=0.7)
    ax_a.set_ylim(0, fisch_pw["mare"].max() + 0.55)
    ax_a.spines[["top", "right"]].set_visible(False)
    _panel_letter(ax_a, "c")

    # Panel C-right: Holms 4-condition per-pathway
    pw_order_b = ["Glycolysis", "TCA", "Anaplerotic"]
    COND_COLORS = [P.GLUCOSE, P.GLYCEROL, P.PYRUVATE, P.ACETATE]
    COND_LABELS_ = dict(zip(COND_HOLMS, CARBON_LABELS))
    holms = cmp_all[cmp_all["condition_id"].isin(COND_HOLMS) &
                    cmp_all["pathway"].isin(pw_order_b)].copy()
    holms_pw = (holms.groupby(["condition_id", "pathway"])
                .apply(lambda g: pd.Series({
                    "n": len(g),
                    "mare": g["abs_rel_err"].clip(upper=2.0).mean(),
                }), include_groups=False)
                .reset_index())
    n_conds = 4; n_pws = len(pw_order_b)
    gw = 0.72; bw = gw / n_conds
    x_b = np.arange(n_pws)
    for ci, cond in enumerate(COND_HOLMS):
        sub = holms_pw[holms_pw["condition_id"] == cond].set_index("pathway")
        vals = [sub.loc[p, "mare"] if p in sub.index else np.nan for p in pw_order_b]
        off = (ci - n_conds / 2 + 0.5) * bw
        ax_b.bar(x_b + off, vals, width=bw * 0.88, color=COND_COLORS[ci],
                 alpha=0.85, label=COND_LABELS_[cond], edgecolor="white", lw=0.4)
    ax_b.set_xticks(x_b)
    ax_b.set_xticklabels(pw_order_b, fontsize=FS - 0.5, rotation=20, ha="right")
    ax_b.set_ylabel("MARE", fontsize=FS + 1)
    ax_b.set_title("Holms 1996\n(four C sources)", fontsize=FS + 1,
                   fontweight="bold", pad=3)
    ax_b.axhline(0.3, color=P.ELEVATED, lw=0.8, ls="--", alpha=0.7)
    ax_b.legend(fontsize=FS - 1.5, ncol=2, loc="upper left",
                borderpad=0.3, labelspacing=0.2, handlelength=1.0,
                handletextpad=0.4, columnspacing=0.5)
    ax_b.set_ylim(0, max(holms_pw["mare"].max(), 0.5) + 0.55)
    ax_b.spines[["top", "right"]].set_visible(False)


# ── Panel D: Cleveland dot plot ───────────────────────────────────────────────
def draw_cleveland(fig: plt.Figure, gs_slot: gridspec.SubplotSpec) -> None:
    cmp = pd.read_csv(C.OUT_DIR / "comparison.csv")
    cond = cmp[cmp["condition_id"] == "Fischer2004_Exp1"].copy()
    cond["_pw"] = cond["cobra_reaction_id"].map(PATHWAY_MAP).fillna("Other")
    pw_rank = {p: i for i, p in enumerate(["Glycolysis", "PPP", "TCA", "Anaplerotic"])}
    cond["_pwr"] = cond["_pw"].map(lambda p: pw_rank.get(p, 9))
    cond["_abs"] = cond["measured_norm"].abs()
    cond = cond.sort_values(["_pwr", "_abs"], ascending=[True, False]).reset_index(drop=True)
    n = len(cond)

    # Per-pathway MARE
    pw_mare: dict[str, float] = {}
    pw_sign: dict[str, float] = {}
    for pw in ["Glycolysis", "PPP", "TCA", "Anaplerotic"]:
        sub = cond[cond["_pw"] == pw]
        if len(sub): pw_mare[pw] = sub["abs_rel_err"].clip(upper=2.0).mean()
        if len(sub): pw_sign[pw] = sub["sign_match"].mean()

    # 3-column layout: labels | dots | MARE
    inner = gridspec.GridSpecFromSubplotSpec(
        1, 3, subplot_spec=gs_slot,
        width_ratios=[0.80, 4, 1.0], wspace=0.06)
    ax_lbl  = fig.add_subplot(inner[0])
    ax_dot  = fig.add_subplot(inner[1])
    ax_mare = fig.add_subplot(inner[2])

    ax_lbl.set_xlim(0, 1); ax_lbl.set_ylim(n - 0.5, -0.5); ax_lbl.axis("off")

    LC_GOOD  = P.LINE_GOOD; LC_MAGOFF = P.LINE_MAGOFF; LC_SIGN = P.LINE_SIGN
    pw_spans: list[tuple[str, int, int]] = []
    cur_pw, pw_st = None, 0

    for i, row in cond.iterrows():
        y = i; m = row["measured_norm"]; s = row["sim_norm"]
        pw = row["_pw"] if row["_pw"] in PATHWAY_COLORS else "Anaplerotic"
        color = PATHWAY_COLORS.get(pw, "#999")
        rel_err = abs(s - m) / (abs(m) + C.EPS)
        sign_ok = bool(row["sign_match"])
        lc, lw = ((LC_GOOD, 0.8) if rel_err <= 0.30
                  else (LC_MAGOFF, 1.4) if sign_ok else (LC_SIGN, 1.8))
        ax_dot.plot([m, s], [y, y], color=lc, lw=lw, zorder=2)
        ax_dot.scatter(m, y, s=18, color=color, zorder=4, linewidths=0)
        ax_dot.scatter(s, y, s=18, facecolors="white",
                       edgecolors=color, linewidths=1.2, zorder=4)
        if pw != cur_pw:
            if cur_pw is not None: pw_spans.append((cur_pw, pw_st, i - 1))
            cur_pw, pw_st = pw, i
    pw_spans.append((cur_pw, pw_st, n - 1))

    for pw, start, end in pw_spans:
        color = PATHWAY_COLORS.get(pw, "#999")
        ax_dot.axhspan(start - 0.45, end + 0.45, color=color, alpha=0.06, zorder=0)
        if start > 0: ax_dot.axhline(start - 0.5, color="#ccc", lw=0.5)

    for pw, start, end in pw_spans:
        color = PATHWAY_COLORS.get(pw, "#999")
        mid = (start + end) / 2
        ax_lbl.text(0.28, mid, {"Glycolysis": "Glyc.", "PPP": "PPP",
                                 "TCA": "TCA", "Anaplerotic": "Anapl."}.get(pw, pw),
                    ha="right", va="center", fontsize=FS - 0.5,
                    color=color, fontweight="bold")
        from matplotlib.patches import Rectangle
        rect = Rectangle((0.30, start - 0.45), 0.08, end - start + 0.9,
                          color=color, alpha=0.9, zorder=4, clip_on=True,
                          transform=ax_lbl.transData)
        ax_lbl.add_patch(rect)
        if start > 0: ax_lbl.axhline(start - 0.5, color="#ccc", lw=0.4)

    for i, row in cond.iterrows():
        ax_lbl.text(0.41, i, _label(row["cobra_reaction_id"]),
                    ha="left", va="center", fontsize=FS - 0.5, color="#222")

    ax_dot.set_yticks([]); ax_dot.set_ylim(n - 0.5, -0.5)
    ax_lbl.set_ylim(n - 0.5, -0.5)
    ax_dot.axvline(0, color="#888", lw=0.7, ls="--")
    ax_dot.set_xlabel("Normalised flux (% carbon uptake)", fontsize=FS + 1)
    ax_dot.set_title("Fischer 2004 — ¹³C-MFA vs VIMA pFBA", fontsize=FS + 1, pad=4)
    ax_dot.grid(axis="x", color="#eee", lw=0.5)
    ax_dot.spines[["top", "right"]].set_visible(False)
    ax_dot.tick_params(labelsize=FS - 0.5)

    metrics = C.reaction_metrics(cond)
    ax_dot.text(0.02, 0.99,
                f"ρ = {metrics['spearman']:.3f}  sign = {metrics['sign_agreement']:.0%}  n = {metrics['n']}",
                transform=ax_dot.transAxes, fontsize=FS - 0.5, color="#222",
                va="top", ha="left",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#ccc", alpha=0.9))

    legend_elems = [
        mlines.Line2D([], [], marker="o", color="#555", ls="none",
                      markersize=4, label="Measured"),
        mlines.Line2D([], [], marker="o", color="white", ls="none",
                      markersize=4, markeredgecolor="#555", markeredgewidth=1.2,
                      label="VIMA"),
        mlines.Line2D([], [], color=LC_GOOD, lw=1, label="|err| ≤ 30%"),
        mlines.Line2D([], [], color=LC_MAGOFF, lw=1.4, label="Dir. ✓, mag. off"),
        mlines.Line2D([], [], color=LC_SIGN,   lw=1.8, label="Dir. error"),
    ]
    ax_dot.legend(handles=legend_elems, fontsize=FS - 1.5, loc="lower left",
                  framealpha=0.88, edgecolor="#ccc", borderpad=0.3,
                  labelspacing=0.2, handlelength=1.2)

    # MARE panel
    pw_list = [p for p in ["Glycolysis", "PPP", "TCA", "Anaplerotic"] if p in pw_mare]
    m_vals = [pw_mare[p] for p in pw_list]
    s_vals = [pw_sign[p] for p in pw_list]
    b_colors = [PATHWAY_COLORS[p] for p in pw_list]
    y_b = np.arange(len(pw_list))
    ax_mare.barh(y_b, m_vals, color=b_colors, height=0.5, alpha=0.75,
                 edgecolor="white", linewidth=0.4)
    ax_mare.axvline(0.3, color="#888", lw=0.8, ls="--", alpha=0.6)
    # xmax sized to give annotation room: at least 3× max bar, min 1.0
    xmax = max(max(m_vals) * 3.5, 1.0)
    for i, (v, s) in enumerate(zip(m_vals, s_vals)):
        # Single combined annotation — value + sign badge, right-aligned at 98% xmax
        sym = "✓" if s >= 1.0 else "✗"
        label_txt = f"{v:.2f}  {sym} {s:.0%}"
        bc  = (P.GOOD    if s >= 1.0 else P.ELEVATED)
        bbg = (P.ICL_BG_ON if s >= 1.0 else P.ICL_BG_MISMATCH)
        ax_mare.text(xmax * 0.98, i, label_txt, va="center", ha="right",
                     fontsize=FS - 1.0, color=bc, fontweight="bold",
                     bbox=dict(boxstyle="round,pad=0.18", fc=bbg,
                               ec=bc, lw=0.5, alpha=0.9))
    ax_mare.set_yticks([])
    ax_mare.invert_yaxis()
    ax_mare.set_xlabel("MARE", fontsize=FS + 1)
    # title removed — "MARE" xlabel already labels this axis
    ax_mare.set_xlim(0, xmax)
    ax_mare.spines[["top", "left", "right"]].set_visible(False)

    _panel_letter(ax_lbl, "d")


# ── Panel E: Flux heatmap ─────────────────────────────────────────────────────
def draw_heatmap(fig: plt.Figure, gs_slot: gridspec.SubplotSpec) -> None:
    from plot_fig4d_heatmap import (REACTION_ORDER, REACTION_PATHWAY,
                                    PATHWAY_ORDER, PATHWAY_DISPLAY,
                                    PATHWAY_COLORS as HM_PW_COLORS,
                                    _build_matrix, _label as hm_label,
                                    CONDITIONS as HM_CONDS)
    cmp = pd.read_csv(C.OUT_DIR / "comparison.csv")
    agent_flux = C.load_agent_flux()
    rxnmap     = C.load_reaction_map()
    gt         = C.load_ground_truth("Holms1996")

    available = [r for r in REACTION_ORDER if r in set(agent_flux["cobra_reaction_id"])]
    meas_mat, sim_mat = _build_matrix(agent_flux, rxnmap, gt, available)
    combined = np.concatenate([meas_mat[~np.isnan(meas_mat)],
                                sim_mat[~np.isnan(sim_mat)]])
    vmax = np.percentile(np.abs(combined), 97) if len(combined) else 100.0
    n_rxn = len(available)

    inner = gridspec.GridSpecFromSubplotSpec(
        1, 4, subplot_spec=gs_slot,
        width_ratios=[0.55, 1, 1, 0.07], wspace=0.18)
    ax_pw = fig.add_subplot(inner[0])
    ax_m  = fig.add_subplot(inner[1])
    ax_s  = fig.add_subplot(inner[2])
    ax_cb = fig.add_subplot(inner[3])

    ax_pw.set_xlim(0, 1); ax_pw.set_ylim(-0.5, n_rxn - 0.5)
    ax_pw.invert_yaxis(); ax_pw.axis("off")

    P.register_cmap()
    cmap = P.FLUX_CMAP

    def _draw_hm(ax, mat, title_str):
        im = ax.imshow(mat, aspect="auto", cmap=cmap,
                       vmin=-vmax, vmax=vmax, interpolation="nearest")
        ax.set_xticks(range(4))
        ax.set_xticklabels(CARBON_LABELS, rotation=30, ha="right", fontsize=FS)
        ax.set_yticks([])
        ax.set_title(title_str, fontsize=FS + 1.5, fontweight="bold", pad=5)
        for i in range(n_rxn):
            for j in range(4):
                v = mat[i, j]
                if not np.isnan(v):
                    tc = "white" if abs(v) > vmax * 0.55 else "#222"
                    ax.text(j, i, f"{v:.0f}", ha="center", va="center",
                            fontsize=FS - 1.5, color=tc, fontweight="bold")
        return im

    im = _draw_hm(ax_m, meas_mat, "¹³C-MFA")
    _draw_hm(ax_s, sim_mat, "VIMA")

    # Colorbar
    cb = fig.colorbar(im, cax=ax_cb)
    cb.ax.tick_params(labelsize=FS - 1)
    cb.set_label("Norm. flux", fontsize=FS)

    # Pathway labels (rotated 90°) + colour bars + reaction names
    # Layout (ax_pw x: 0→1):
    #   0.00–0.18 : pathway label, vertical text (rotation=90)
    #   0.22–0.36 : colored sidebar bar
    #   0.40–1.00 : reaction name, left-aligned
    #
    # Label strategy: rotated text height ≈ n_chars × fontsize × 1.2 pt.
    # Each reaction row ≈ (panel_height_pt / n_rxn). For short spans
    # (Glyoxylate=2, Acetate=2) the label would overflow — so we scale
    # fontsize down: fs = min(FS-0.5, span_rows * 2.0), and abbreviate.
    PW_LABEL = {
        "glycolysis":  "Glycolysis",
        "tca":         "TCA",
        "glyoxylate":  "Glyox.",
        "anaplerotic": "Anapl.",
        "acetate":     "Ac.act.",
    }
    pw_spans: dict[str, list[int]] = {}
    for i, rxn in enumerate(available):
        pw = REACTION_PATHWAY.get(rxn, "other")
        pw_spans.setdefault(pw, []).append(i)
    XBAR = 0.22; XBAR_W = 0.14
    for pw, idxs in pw_spans.items():
        start = min(idxs); end = max(idxs)
        span_rows = end - start + 1
        color = HM_PW_COLORS.get(pw, "#aaa")
        mid = (start + end) / 2
        # Colored sidebar
        ax_pw.barh(mid, XBAR_W, left=XBAR, height=end - start + 0.85,
                   color=color, alpha=0.85, edgecolor="none")
        # Vertical pathway label — font scaled to fit span height
        lbl = PW_LABEL.get(pw, pw)
        fs_lbl = min(FS - 0.5, span_rows * 2.2)
        ax_pw.text(0.10, mid, lbl,
                   ha="center", va="center", fontsize=fs_lbl,
                   color=color, fontweight="bold", rotation=90)
        if start > 0:
            ax_pw.axhline(start - 0.5, color="#ccc", lw=0.5)

    for i, rxn in enumerate(available):
        ax_pw.text(XBAR + XBAR_W + 0.04, i, hm_label(rxn),
                   ha="left", va="center", fontsize=FS - 1)
    ax_pw.set_ylim(-0.5, n_rxn - 0.5); ax_pw.invert_yaxis()

    _panel_letter(ax_pw, "e")


# ── Page assembly ─────────────────────────────────────────────────────────────
def make_single_page(
    fig_h: float = 9.2,
    height_ratios: list[float] | tuple[float, ...] = (2.8, 2.1, 4.4),
) -> plt.Figure:
    """Single-page composite: a(CCM) / b+c / d+e stacked."""
    # Default (tall): figsize h=9.2, height_ratios=[2.8, 2.1, 4.4]
    # Compact:       figsize h=7.8, height_ratios=[2.5, 2.0, 3.7]
    fig = plt.figure(figsize=(FIG_W, fig_h))
    gs = gridspec.GridSpec(
        3, 2, figure=fig,
        height_ratios=list(height_ratios),
        width_ratios=[1, 1],
        hspace=0.22, wspace=0.35,
        left=0.07, right=0.97, top=0.97, bottom=0.03,
    )

    # Row 0: Panel A spans both columns
    gs_A = gridspec.GridSpecFromSubplotSpec(1, 1, subplot_spec=gs[0, :])
    draw_ccm(fig, gs_A[0])

    # Row 1: B (left) + C (right, inner 2)
    ax_B = fig.add_subplot(gs[1, 0])
    draw_ablation(ax_B)

    gs_C = gridspec.GridSpecFromSubplotSpec(
        1, 2, subplot_spec=gs[1, 1], wspace=0.38)
    ax_Ca = fig.add_subplot(gs_C[0])
    ax_Cb = fig.add_subplot(gs_C[1])
    draw_pathway_metrics(ax_Ca, ax_Cb)

    # Row 2: D gets 62%, E gets 38% — Cleveland needs more horizontal room
    gs_row2 = gridspec.GridSpecFromSubplotSpec(
        1, 2, subplot_spec=gs[2, :],
        width_ratios=[1, 1], wspace=0.28)
    draw_cleveland(fig, gs_row2[0])
    draw_heatmap(fig, gs_row2[1])

    return fig


def main() -> None:
    C.ensure_dirs()
    out_dir = C.FIG_DIR

    # Compact aspect ratio only — leave composite_fig4_single.* untouched.
    stem = "composite_fig4_single_compact"
    print(f"[composite] building compact page → {stem} …")
    fig_s = make_single_page(fig_h=7.8, height_ratios=(2.5, 2.0, 3.7))
    for fmt in ("pdf", "png"):
        p = out_dir / f"{stem}.{fmt}"
        fig_s.savefig(p, dpi=300, bbox_inches="tight")
        print(f"  saved → {p}")
    plt.close(fig_s)

    # Copy compact only (distinct name; does not overwrite original Latex figs)
    import shutil
    latex_fig = C.ROOT / "Latex" / "figures"
    if latex_fig.is_dir():
        for fmt in ("pdf", "png"):
            src = out_dir / f"{stem}.{fmt}"
            if src.exists():
                shutil.copy2(src, latex_fig / f"{stem}.{fmt}")
    print("[composite] done.")


if __name__ == "__main__":
    main()
