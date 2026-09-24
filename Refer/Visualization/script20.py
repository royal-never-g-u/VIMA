import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from pathlib import Path

# ==========================================
# 1. Data and Style Configuration
# ==========================================

# Group Titles
group_labels = ['Success Rate', 'Accuracy']
# Model Names (5 models)
models = ['LLM', 'InputPart', 'ExperimentPart', 'Biomni', 'AIVC']

# Data Values
# Baseline results (hard-coded from Refer/baseline_performance_5parts_latest.json)
# Left group: Success Rate (%)
# Mapping:
# - LLM       -> Method "LLM"
# - Knowledge -> Method "InputPart"
# - CodeBox   -> Method "ExperimentPart"
# - Biomni    -> Method "Biomni"
# - AIVC      -> Method "GPT"
data_success = [72.4, 42.9, 66.4, 72.9, 96.8]
# Right group: Accuracy (%), i.e., Match Rate (%)
data_accuracy = [44.3, 31.6, 60.3, 39.4, 89.6]

all_data = data_success + data_accuracy

# Colors Configuration
# 4th color is Muted Purple (Biomni), 5th is Sage Green (AIVC)
colors = [
    '#cc855a',  # LLMOnly (Orange)
    '#dcc2a3',  # ReAct (Beige)
    '#586b76',  # ReActCode (Dark Gray/Blue)
    '#b39eb5',  # Biomni (Muted Purple)
    '#a2c5b3'   # AIVC (Sage Green)
]

# Global Font Settings
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
plt.rcParams['hatch.linewidth'] = 0.6 

# ==========================================
# 2. Plotting Logic
# ==========================================

# Create figure with increased height for top spacing
fig, ax = plt.subplots(figsize=(6, 7), dpi=150)

# Layout parameters
bar_width = 0.16
# Reduce spacing between the two groups
gap_between_groups = 0.2
indices = np.arange(len(models))

# Calculate X positions
x_group1 = indices * bar_width
x_group2 = indices * bar_width + (len(models) * bar_width) + gap_between_groups
all_x = np.concatenate([x_group1, x_group2])

# Draw Bars (horizontal)
for i, (y, val) in enumerate(zip(all_x, all_data)):
    model_idx = i % 5

    # Remove bar hatching (shadow/texture) for a cleaner look
    hatch_pattern = ''

    ax.barh(y, val, height=bar_width,
            color=colors[model_idx],
            edgecolor='black',
            linewidth=0.7,
            hatch=hatch_pattern,
            zorder=3)

    # Add numeric labels at the end of bars
    ax.text(val + 1.5, y, f"{val:.1f}",
            ha='left', va='center',
            rotation=0, fontsize=10, color='black')

# ==========================================
# 3. Axis Settings
# ==========================================

# X-Axis (values)
ax.set_xlim(0, 115)
ax.set_xticks([0, 20, 40, 60, 80, 100])
ax.set_xticklabels(['0%', '20%', '40%', '60%', '80%', '100%'], fontsize=10)

# Y-Axis (models)
ax.set_yticks(all_x)
ax.set_yticklabels(models * 2, fontsize=10)
ax.tick_params(axis='y', pad=2, length=2)

# Spines (Borders)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_linewidth(0.8)
ax.spines['bottom'].set_linewidth(0.8)

# ==========================================
# 4. Titles and Legend (Layout Fix)
# ==========================================

# Calculate center of each group
group1_center = np.mean(x_group1)
group2_center = np.mean(x_group2)

# Group titles for horizontal layout (place near the right side)
ax.text(112, group1_center, "Success Rate",
        ha='right', va='center', fontsize=14, color='black')
ax.text(112, group2_center, "Accuracy",
        ha='right', va='center', fontsize=14, color='black')

# Panel Label "d"
#
# Legend removed (as requested)

# ==========================================
# 5. Final Layout
# ==========================================

plt.tight_layout()

# FIX 3: Keep the increased top margin to accommodate the high text positions
plt.subplots_adjust(top=0.92, bottom=0.12, left=0.25, right=0.98)

# Save figure to the same folder as the script
output_dir = Path(__file__).parent  # Get the directory where this script is located
output_dir.mkdir(parents=True, exist_ok=True)  # Ensure directory exists

# Save the figure as visualization3.png
output_path = output_dir / "visualization20.png"
plt.savefig(output_path, dpi=150, bbox_inches='tight')
print(f"Figure saved to: {output_path}")

plt.show()
