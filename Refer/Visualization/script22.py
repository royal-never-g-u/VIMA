#!/usr/bin/env python3

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]  # Refer/
INPUT_JSON = ROOT / "baseline_performance_5parts_by_task_type_latest.json"


TASK_TYPES = [
    "FBA",
    "GeneKnockout",
    "PhenotypePrediction",
    "PathwayAnalysis",
    "ConstraintBasedAnalysis",
]


METHOD_ORDER = ["LLM", "InputPart", "ExperimentPart", "Biomni", "GPT"]
# Display labels for x-axis (keep data key as "GPT", but show it as "AIVC")
METHOD_LABELS = ["LLM", "InputPart", "ExperimentPart", "Biomni", "AIVC"]


def load_accuracy_by_task_type(path: Path) -> dict[str, dict[str, float]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    by_task = data.get("by_task_type", {})

    out: dict[str, dict[str, float]] = {}
    for task_type in TASK_TYPES:
        task_block = by_task.get(task_type, {})
        rows = task_block.get("summary", [])
        method_to_acc: dict[str, float] = {}
        for row in rows:
            method = row.get("Method")
            acc = row.get("Accuracy_%")
            if isinstance(method, str) and isinstance(acc, (int, float)):
                method_to_acc[method] = float(acc)
        out[task_type] = method_to_acc
    return out


def plot_accuracy_bars(
    task_type: str,
    methods: list[str],
    method_labels: list[str],
    values: list[float],
    output_path: Path,
) -> None:
    # Match the look-and-feel of script21.py (clean pastel bars + black borders).
    colors = [
        "#DEEBF7",  # pale blue
        "#FFF2E1",  # pale peach
        "#F2F2F2",  # pale gray
        "#EDF7ED",  # pale green
        "#F1E6FA",  # pale lavender (new 5th bar)
    ]

    label_font = {"fontname": "DejaVu Sans", "size": 14, "weight": "bold"}
    tick_font_size = 12

    fig, ax = plt.subplots(figsize=(4.5, 5.5), dpi=300)

    x_pos = np.arange(len(methods))
    bars = ax.bar(
        x_pos,
        values,
        color=colors[: len(methods)],
        edgecolor="black",
        linewidth=1.2,
        width=0.6,
        zorder=3,
    )

    ax.set_ylabel("Accuracy (%)", **label_font, labelpad=12)
    max_val = max(values) if values else 0.0
    ax.set_ylim(0, max(110.0, max_val * 1.12 + 2.0))
    ax.set_yticks(np.arange(0, 120, 20))
    ax.tick_params(axis="y", labelsize=tick_font_size)

    ax.set_xticks(x_pos)
    ax.set_xticklabels(method_labels, rotation=45, ha="right", fontsize=tick_font_size)

    # Value labels above each bar (1 decimal place)
    for rect, val in zip(bars, values):
        height = rect.get_height()
        ax.text(
            rect.get_x() + rect.get_width() / 2.0,
            height + 1.5,
            f"{val:.1f}",
            ha="center",
            va="bottom",
            fontsize=12,
            color="black",
        )

    # Spine style (same as script21.py)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_linewidth(1.2)
    ax.spines["bottom"].set_linewidth(1.2)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    if not INPUT_JSON.exists():
        raise FileNotFoundError(f"Input JSON not found: {INPUT_JSON}")

    accuracy_map = load_accuracy_by_task_type(INPUT_JSON)

    out_dir = Path(__file__).parent
    out_dir.mkdir(parents=True, exist_ok=True)

    task_to_outfile = {
        "FBA": out_dir / "visualization8_fba_5parts_v2.png",
        "GeneKnockout": out_dir / "visualization9_gene_knockout_5parts_v2.png",
        "PhenotypePrediction": out_dir / "visualization10_phenotype_prediction_5parts_v2.png",
        "PathwayAnalysis": out_dir / "visualization11_pathway_analysis_5parts_v2.png",
        "ConstraintBasedAnalysis": out_dir / "visualization12_constraint_based_analysis_5parts_v2.png",
    }

    for task_type in TASK_TYPES:
        method_to_acc = accuracy_map.get(task_type, {})
        values = [float(method_to_acc.get(m, 0.0)) for m in METHOD_ORDER]
        plot_accuracy_bars(task_type, METHOD_ORDER, METHOD_LABELS, values, task_to_outfile[task_type])
        print(f"Saved: {task_to_outfile[task_type]}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())


