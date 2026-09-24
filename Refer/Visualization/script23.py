#!/usr/bin/env python3

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]  # Refer/
INPUT_JSON = ROOT / "llm_performance_by_task_type.json"


TASK_TYPES = [
    "FBA",
    "GeneKnockout",
    "PhenotypePrediction",
    "PathwayAnalysis",
    "ConstraintBasedAnalysis",
]


# LLM order for display (data keys are case-sensitive)
LLM_ORDER = ["Gpt", "Gemini", "DeepSeek", "Qwen"]
LLM_LABELS = ["GPT", "Gemini", "DeepSeek", "Qwen"]


def load_accuracy_by_task_type(path: Path) -> dict[str, dict[str, float]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    by_task = data.get("by_task_type", {})

    out: dict[str, dict[str, float]] = {}
    for task_type in TASK_TYPES:
        task_block = by_task.get(task_type, {})
        rows = task_block.get("summary", [])
        llm_to_acc: dict[str, float] = {}
        for row in rows:
            llm = row.get("LLM")
            acc = row.get("Accuracy_%")
            if isinstance(llm, str) and isinstance(acc, (int, float)):
                llm_to_acc[llm] = float(acc)
        out[task_type] = llm_to_acc
    return out


def plot_accuracy_bars(task_type: str, llm_labels: list[str], values: list[float], output_path: Path) -> None:
    # Match script21.py style but use a DIFFERENT pastel palette from script22.py
    # (script22 used: #DEEBF7, #FFF2E1, #F2F2F2, #EDF7ED, #F1E6FA)
    colors = [
        "#E6F4EA",  # mint (new)
        "#E8EAF6",  # periwinkle (new)
        "#FCE8E6",  # blush (new)
        "#FFF7E0",  # light butter (new)
    ]

    label_font = {"fontname": "DejaVu Sans", "size": 14, "weight": "bold"}
    tick_font_size = 12

    fig, ax = plt.subplots(figsize=(4.5, 5.5), dpi=300)

    x_pos = np.arange(len(llm_labels))
    bars = ax.bar(
        x_pos,
        values,
        color=colors[: len(llm_labels)],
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
    ax.set_xticklabels(llm_labels, rotation=45, ha="right", fontsize=tick_font_size)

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
        "FBA": out_dir / "visualization8_fba_llm_v3.png",
        "GeneKnockout": out_dir / "visualization9_gene_knockout_llm_v3.png",
        "PhenotypePrediction": out_dir / "visualization10_phenotype_prediction_llm_v3.png",
        "PathwayAnalysis": out_dir / "visualization11_pathway_analysis_llm_v3.png",
        "ConstraintBasedAnalysis": out_dir / "visualization12_constraint_based_analysis_llm_v3.png",
    }

    for task_type in TASK_TYPES:
        llm_to_acc = accuracy_map.get(task_type, {})
        values = [float(llm_to_acc.get(k, 0.0)) for k in LLM_ORDER]
        plot_accuracy_bars(task_type, LLM_LABELS, values, task_to_outfile[task_type])
        print(f"Saved: {task_to_outfile[task_type]}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())


