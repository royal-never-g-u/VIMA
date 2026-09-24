#!/usr/bin/env python3

import json
import re
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np


def _sanitize_filename(s: str) -> str:
    s = s.strip()
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"[^A-Za-z0-9._-]+", "_", s)
    s = re.sub(r"_+", "_", s)
    return s.strip("_") or "unknown"


def _extract_match_rate(summary_rows: list[dict], method_name: str) -> float:
    for row in summary_rows:
        if row.get("Method") == method_name:
            v = row.get("Match_Rate_%")
            if isinstance(v, (int, float)):
                return float(v)
    return 0.0


def plot_success_bars(
    label_center_text: str,
    method_labels: list[str],
    values: list[float],
    colors: list[str],
    output_path: Path,
) -> None:
    # Match script24 style (clean background, legend at right, centered label below bars).
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Arial", "Helvetica", "DejaVu Sans"]
    plt.rcParams["text.color"] = "black"
    plt.rcParams["axes.labelcolor"] = "black"
    plt.rcParams["xtick.color"] = "black"
    plt.rcParams["ytick.color"] = "black"

    # Portrait layout, but not overly tall; render horizontal bars.
    fig, ax = plt.subplots(figsize=(6.5, 6.2), dpi=150)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    # Vertical positions of bars (single compact group centered at 0).
    # Keep the inter-bar gap unchanged; only make bars thinner.
    bar_thickness_scale = 0.3
    bar_height = 0.13 * bar_thickness_scale
    gap = 0.032 * 0.3
    step = bar_height + gap
    group_center = 0.0
    indices = np.arange(-2, 3)
    y_positions = group_center + indices * step

    bars = ax.barh(
        y_positions,
        values,
        color=colors,
        height=bar_height,
        edgecolor="white",
        linewidth=0.5,
        zorder=3,
    )

    # Match_Rate_% is the accuracy (match rate) metric.
    # Increase font sizes for better readability
    ax.set_xlabel("Accuracy (%)", fontsize=22, labelpad=12)
    ax.set_xlim(0, 105)
    xticks = np.arange(0, 101, 20)
    ax.set_xticks(xticks)
    ax.set_xticklabels([str(x) for x in xticks], fontsize=18)
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position("top")

    ax.set_yticks([])
    center_y = group_center
    # Place the center label below the bar group.
    label_y = float(np.min(y_positions) - step * 1.35)
    ax.text(52.5, label_y, label_center_text, fontsize=28, ha="center", va="top")

    ax.spines["top"].set_visible(True)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_linewidth(1.0)
    ax.spines["bottom"].set_visible(False)
    ax.spines["top"].set_linewidth(1.0)

    ax.tick_params(axis="x", which="major", direction="out", length=5, width=1, top=True, bottom=False)
    ax.tick_params(axis="y", which="both", length=0)

    for bar, value in zip(bars, values):
        y = bar.get_y() + bar.get_height() / 2
        ax.text(
            value + 2,
            y,
            f"{value:.1f}",
            ha="left",
            va="center",
            fontsize=20,
        )

    legend_patches = [mpatches.Patch(color=colors[i], label=method_labels[i]) for i in range(len(method_labels))]
    # Legend: increase font sizes
    leg = ax.legend(
        handles=legend_patches,
        title="Baselines",
        loc="center left",
        bbox_to_anchor=(1.03, 0.55),
        frameon=False,
        fontsize=20,
        title_fontsize=22,
        labelspacing=0.8,
        handletextpad=1.0,
    )

    # Align legend title to the left
    leg._legend_title_box._text.set_ha("left")

    legend_handles = getattr(leg, "legendHandles", None)
    if legend_handles is None:
        legend_handles = getattr(leg, "legend_handles", [])

    for handle in legend_handles:
        handle.set_width(20)
        handle.set_height(20)
        handle.set_edgecolor(None)

    # Adjust layout margins for wider, shorter figure
    plt.subplots_adjust(left=0.12, right=0.76, top=0.92, bottom=0.11)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # Reference scriptfigure1.py: dpi=150, but keep higher quality
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    root = Path(__file__).resolve().parents[1]  # Refer/
    input_json = root / "baseline_performance_5parts_by_task_type_and_model_latest.json"
    if not input_json.exists():
        raise FileNotFoundError(f"Missing input JSON: {input_json}")

    data = json.loads(input_json.read_text(encoding="utf-8"))
    fba = (data.get("by_task_type") or {}).get("FBA") or {}
    fba_models = (data.get("by_task_type_and_model") or {}).get("FBA") or {}

    # Plot order: 5-part baselines, with GPT displayed as AIVC.
    method_keys = ["LLM", "InputPart", "ExperimentPart", "Biomni", "GPT"]
    method_labels = ["LLM", "InputPart", "ExperimentPart", "Biomni", "AIVC"]

    # Use a palette similar to script24 but NOT identical to script22/script23; keep AIVC more saturated.
    colors = [
        "#DEDCEB",  # pale purple
        "#EFE4E4",  # pale pinkish-beige
        "#F4F0E1",  # pale warm beige
        "#E2E8E5",  # pale greenish-gray
        "#6C7094",  # medium muted grayish-purple (AIVC)
    ]

    out_dir = Path(__file__).parent

    # 1) Overall FBA (not separated by specific metabolic model)
    summary_rows = fba.get("summary", [])
    overall_values = [_extract_match_rate(summary_rows, k) for k in method_keys]
    out_overall = out_dir / "visualization25_fba_success_overall.png"
    plot_success_bars("FBA (overall)", method_labels, overall_values, colors, out_overall)
    print(f"Saved: {out_overall}")

    # 2) Per metabolic model inside FBA
    # fba_models: {model_name: {summary: [...], detailed_stats: {...}}}
    # Sort by descending Total_Entries (from first method row), then name.
    model_items = []
    for model_name, block in fba_models.items():
        rows = (block or {}).get("summary", [])
        total = 0
        if isinstance(rows, list) and rows:
            v = rows[0].get("Total_Entries")
            if isinstance(v, int):
                total = v
        model_items.append((model_name, block, total))
    model_items.sort(key=lambda x: (-x[2], str(x[0]).lower()))

    for model_name, block, _total in model_items:
        rows = (block or {}).get("summary", [])
        values = [_extract_match_rate(rows, k) for k in method_keys]
        safe = _sanitize_filename(str(model_name))
        out_path = out_dir / f"visualization25_fba_success_model_{safe}.png"
        plot_success_bars(f"FBA — {model_name}", method_labels, values, colors, out_path)
        print(f"Saved: {out_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())


