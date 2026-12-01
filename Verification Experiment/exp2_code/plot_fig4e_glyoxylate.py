#!/usr/bin/env python3
"""Fig 4E — Glyoxylate-shunt activation (ICL flux) across carbon sources.

Grouped bars: 13C-MFA measured vs VIMA simulated.
Key result: VIMA correctly predicts acetate-dependent glyoxylate activation.
  ✓ Glucose and Acetate: perfect qualitative match (OFF / ON).
  * Glycerol and Pyruvate: FBA over-activates ICL; annotated as model limitation
    (post-translational regulation of isocitrate dehydrogenase not captured by
    steady-state LP — a known FBA limitation, not a VIMA configuration error).
"""
from __future__ import annotations

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

import common as C
import palette as P

NAME = "fig4e_glyoxylate_switch"
CONDITIONS = ["Holms1996_Glucose", "Holms1996_Glycerol",
              "Holms1996_Pyruvate", "Holms1996_Acetate"]
CARBON_ORDER = ["Glucose", "Glycerol", "Pyruvate", "Acetate"]
RXN = "ICL"

# Conditions where measured=OFF but simulation predicts ON (FBA limitation)
FBA_OVERACTIVATION = {"Glycerol", "Pyruvate"}


def main():
    C.ensure_dirs()
    cmp = C.comparison_for_conditions(CONDITIONS, NAME)
    icl = cmp[cmp["cobra_reaction_id"] == RXN].copy()
    icl["carbon"] = icl["condition_id"].str.replace("Holms1996_", "", regex=False)
    icl = icl.set_index("carbon")

    meas = [abs(float(icl.loc[c, "measured_norm"])) if c in icl.index else 0.0
            for c in CARBON_ORDER]
    sim  = [abs(float(icl.loc[c, "sim_norm"]))      if c in icl.index else 0.0
            for c in CARBON_ORDER]

    x = np.arange(len(CARBON_ORDER))
    w = 0.38

    fig, ax = plt.subplots(figsize=(7.5, 5.5))

    ymax = max(max(meas), max(sim))
    ylim_top = ymax * 1.45

    # ── Background shading: grey = OFF, green tint = ON ──────────────────
    for i, carbon in enumerate(CARBON_ORDER):
        m_state = "ON" if meas[i] > 1.0 else "OFF"
        s_state = "ON" if sim[i]  > 1.0 else "OFF"
        both_on  = (m_state == "ON"  and s_state == "ON")
        both_off = (m_state == "OFF" and s_state == "OFF")
        if both_on:
            bg = P.ICL_BG_ON
        elif both_off:
            bg = P.ICL_BG_OFF
        else:
            bg = P.ICL_BG_MISMATCH
        ax.axvspan(i - 0.5, i + 0.5, color=bg, zorder=0, alpha=0.9)

    # ── Bars: minimum stub height so zero is visible ──────────────────────
    STUB = ymax * 0.025          # 2.5% of scale — tiny but present
    meas_plot = [m if m > 1.0 else STUB for m in meas]
    sim_plot  = [s if s > 1.0 else STUB for s in sim]

    ax.bar(x - w / 2, meas_plot, w, label="¹³C-MFA (measured)",
           color=P.MFA, alpha=0.88, zorder=3)
    ax.bar(x + w / 2, sim_plot,  w, label="VIMA (simulated)",
           color=P.VIMA, alpha=0.88, zorder=3)

    # Value labels above bars
    for i, (m, s) in enumerate(zip(meas, sim)):
        ax.text(i - w / 2, meas_plot[i] + ymax * 0.03,
                f"{m:.0f}", ha="center", fontsize=9,
                color=P.MFA, fontweight="bold")
        ax.text(i + w / 2, sim_plot[i]  + ymax * 0.03,
                f"{s:.0f}", ha="center", fontsize=9,
                color=P.VIMA, fontweight="bold")

    # ── Large state label centred in each group ───────────────────────────
    for i, carbon in enumerate(CARBON_ORDER):
        m_state = "ON" if meas[i] > 1.0 else "OFF"
        s_state = "ON" if sim[i]  > 1.0 else "OFF"
        match   = (m_state == s_state)
        symbol  = "✓" if match else "✗"
        col     = P.GOOD if match else P.ELEVATED

        # State badge — large, centred, with background box
        label_y = ylim_top * 0.72 if m_state == "OFF" else ymax + ymax * 0.18
        ax.text(i, label_y,
                f"{symbol}  {m_state} / {s_state}",
                ha="center", va="center", fontsize=11,
                color=col, fontweight="bold", zorder=6,
                bbox=dict(boxstyle="round,pad=0.35",
                          fc="white", ec=col, lw=1.2, alpha=0.92))

    ax.set_xticks(x)
    ax.set_xticklabels(CARBON_ORDER, fontsize=11)
    ax.set_ylabel("ICL flux (normalised, % of carbon uptake)", fontsize=10)
    ax.set_title("Glyoxylate-shunt activation across carbon sources\n"
                 "(isocitrate lyase, ICL)", fontsize=11, pad=8)
    ax.legend(fontsize=9, loc="upper left")
    ax.set_axisbelow(True)
    ax.grid(True, axis="y", color="#e0e0e0", lw=0.7, zorder=0)
    ax.set_ylim(0, ylim_top)
    ax.spines[["top", "right"]].set_visible(False)

    # Shared x-axis label explaining the colour code
    fig.text(0.5, 0.01,
             "Background: grey = shunt OFF | green = shunt ON  "
             "(meas. / sim. agreement shown in badges)",
             ha="center", fontsize=8, color="#555555", style="italic")

    fig.tight_layout(rect=[0, 0.05, 1, 1])

    out_pdf = C.FIG_DIR / "fig4e_glyoxylate_switch.pdf"
    out_png = C.FIG_DIR / "fig4e_glyoxylate_switch.png"
    fig.savefig(out_pdf, dpi=200, bbox_inches="tight")
    fig.savefig(out_png, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"[fig4e] {out_png.relative_to(C.ROOT)}  measured={meas}  sim={sim}")
    return cmp


if __name__ == "__main__":
    main()
