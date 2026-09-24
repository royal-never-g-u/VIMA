import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from pathlib import Path

# ==========================================
# 1. Data and Style Configuration
# ==========================================

# Group Titles (keep only the right group)
group_labels = ['Accuracy']
# Model Names (5 models)
models = ['LLM', 'Knowledge', 'CodeBox', 'Biomni', 'AIVC']

# Data Values
# Baseline results (hard-coded from Refer/baseline_performance_5parts_latest.json)
# Right group: Accuracy (%), i.e., Match Rate (%)
data_accuracy = [44.3, 31.6, 60.3, 39.4, 89.6]

all_data = data_accuracy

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

# Create figure (single group: more compact width)
fig, ax = plt.subplots(figsize=(4.2, 7), dpi=150)

# Layout parameters
bar_width = 0.16
indices = np.arange(len(models))

# Calculate X positions
x_group1 = indices * bar_width
all_x = x_group1

# Draw Bars
for i, (x, val) in enumerate(zip(all_x, all_data)):
    model_idx = i

    # Remove bar hatching (shadow/texture) for a cleaner look
    hatch_pattern = ''

    ax.bar(x, val, width=bar_width, 
           color=colors[model_idx], 
           edgecolor='black', 
           linewidth=0.7, 
           hatch=hatch_pattern,
           zorder=3)

    # Add numeric labels on top of bars
    ax.text(x, val + 1.5, f"{val:.1f}", 
            ha='center', va='bottom', 
            rotation=90, fontsize=10, color='black')

# ==========================================
# 3. Axis Settings
# ==========================================

# Y-Axis
ax.set_ylim(0, 115) 
ax.set_yticks([0, 20, 40, 60, 80, 100])
ax.set_yticklabels(['0%', '20%', '40%', '60%', '80%', '100%'], fontsize=10)

# X-Axis
ax.set_xticks(all_x)
ax.set_xticklabels(models, rotation=45, ha='right', fontsize=10)
ax.tick_params(axis='x', pad=0, length=2)

# Spines (Borders)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_linewidth(0.8)
ax.spines['bottom'].set_linewidth(0.8)

# ==========================================
# 4. Titles and Legend (Layout Fix)
# ==========================================

# Group title (single group)
group_center = np.mean(x_group1)
ax.text(group_center, 118, "Accuracy", 
        ha='center', va='bottom', fontsize=14, color='black')

# Panel Label "d"
#
# Legend removed (as requested)

# ==========================================
# 5. Final Layout
# ==========================================

plt.tight_layout()

# FIX 3: Keep the increased top margin to accommodate the high text positions
plt.subplots_adjust(top=0.80, bottom=0.18, left=0.18, right=0.98)

# Save figure to the same folder as the script
output_dir = Path(__file__).parent  # Get the directory where this script is located
output_dir.mkdir(parents=True, exist_ok=True)  # Ensure directory exists

output_path = output_dir / "visualization19.png"
plt.savefig(output_path, dpi=150, bbox_inches='tight')
print(f"Figure saved to: {output_path}")

plt.show()
