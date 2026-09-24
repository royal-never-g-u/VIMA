#!/usr/bin/env python3

"""
Generate per-task-type baseline accuracy (match rate) visualizations,
split by metabolic model (and also an overall bar chart per task type).

This script complements `script25.py`:
- `script25.py` focuses on FBA (overall + per model).
- This script generates the remaining task types (non-FBA) in the same style.

Input data:
  Refer/baseline_performance_5parts_by_task_type_and_model_latest.json

Output images (written to Refer/Visualization/):
  - visualization26_<task>_success_overall.png
  - visualization26_<task>_success_model_<model>.png

Note:
  Accuracy is shown on the horizontal axis at the top (Match_Rate_%), matching `script25.py` layout.
  Unlike `script25.py`, visualization26 figures omit the Baselines legend (bars + value labels only).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib.pyplot as plt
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
    values: list[float],
    colors: list[str],
    output_path: Path,
) -> None:
    # Same layout as script25.py: portrait figure, horizontal bars, Accuracy axis on top, large fonts.
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Arial", "Helvetica", "DejaVu Sans"]
    plt.rcParams["text.color"] = "black"
    plt.rcParams["axes.labelcolor"] = "black"
    plt.rcParams["xtick.color"] = "black"
    plt.rcParams["ytick.color"] = "black"

    fig, ax = plt.subplots(figsize=(6.5, 6.2), dpi=150)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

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

    ax.set_xlabel("Accuracy (%)", fontsize=22, labelpad=12)
    ax.set_xlim(0, 105)
    xticks = np.arange(0, 101, 20)
    ax.set_xticks(xticks)
    ax.set_xticklabels([str(x) for x in xticks], fontsize=18)
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position("top")

    ax.set_yticks([])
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

    plt.subplots_adjust(left=0.12, right=0.95, top=0.92, bottom=0.11)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]  # BioLLM/
    input_json = repo_root / "Refer" / "baseline_performance_5parts_by_task_type_and_model_latest.json"
    if not input_json.exists():
        raise FileNotFoundError(f"Missing input JSON: {input_json}")

    data = json.loads(input_json.read_text(encoding="utf-8"))
    by_task_type = (data.get("by_task_type") or {})
    by_task_type_and_model = (data.get("by_task_type_and_model") or {})

    # Remaining task types (non-FBA) expected in this JSON.
    task_types = [
        "GeneKnockout",
        "PhenotypePrediction",
        "PathwayAnalysis",
        "ConstraintBasedAnalysis",
    ]

    # Plot order: 5-part baselines, with GPT displayed as AIVC (same as script25).
    method_keys = ["LLM", "InputPart", "ExperimentPart", "Biomni", "GPT"]

    colors = [
        "#DEDCEB",  # pale purple
        "#EFE4E4",  # pale pinkish-beige
        "#F4F0E1",  # pale warm beige
        "#E2E8E5",  # pale greenish-gray
        "#6C7094",  # medium muted grayish-purple (AIVC)
    ]

    out_dir = Path(__file__).parent
    generated: list[Path] = []

    # 1) Overall (per task type)
    for task_type in task_types:
        task_block = by_task_type.get(task_type) or {}
        summary_rows = task_block.get("summary", [])
        values = [_extract_match_rate(summary_rows, k) for k in method_keys]

        out_overall = out_dir / f"visualization26_{_sanitize_filename(task_type).lower()}_success_overall.png"
        plot_success_bars(f"{task_type} (overall)", values, colors, out_overall)
        generated.append(out_overall)
        print(f"Saved: {out_overall}")

    # 2) Per metabolic model (inside each task type)
    for task_type in task_types:
        models_block = by_task_type_and_model.get(task_type) or {}
        if not isinstance(models_block, dict):
            continue

        # Sort by descending Total_Entries (from first method row), then name (same as script25).
        model_items: list[tuple[str, dict, int]] = []
        for model_name, block in models_block.items():
            rows = (block or {}).get("summary", [])
            total = 0
            if isinstance(rows, list) and rows:
                v = rows[0].get("Total_Entries")
                if isinstance(v, int):
                    total = v
            model_items.append((str(model_name), block, total))
        model_items.sort(key=lambda x: (-x[2], x[0].lower()))

        for model_name, block, _total in model_items:
            rows = (block or {}).get("summary", [])
            values = [_extract_match_rate(rows, k) for k in method_keys]
            safe_model = _sanitize_filename(model_name).lower()
            safe_task = _sanitize_filename(task_type).lower()
            out_path = out_dir / f"visualization26_{safe_task}_success_model_{safe_model}.png"
            plot_success_bars(f"{task_type} — {model_name}", values, colors, out_path)
            generated.append(out_path)
            print(f"Saved: {out_path}")

    print(f"Total images generated: {len(generated)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


