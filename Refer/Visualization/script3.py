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
models = ['LLMOnly', 'ReAct', 'ReActCode', 'Biomni', 'BioAgent']

# Data Values
# Group 1: Success Rate
data_success = [67.6, 66.81, 11.14, 70.52, 96.75]
# Group 2: Accuracy
data_accuracy = [41.47, 42.14, 5.68, 36.46, 89.56]

all_data = data_success + data_accuracy

# Colors Configuration
# 4th color is Muted Purple (Biomni), 5th is Sage Green (BioAgent)
colors = [
    '#cc855a',  # LLMOnly (Orange)
    '#dcc2a3',  # ReAct (Beige)
    '#586b76',  # ReActCode (Dark Gray/Blue)
    '#b39eb5',  # Biomni (Muted Purple)
    '#a2c5b3'   # BioAgent (Sage Green)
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
gap_between_groups = 0.5 
indices = np.arange(len(models))

# Calculate X positions
x_group1 = indices * bar_width
x_group2 = indices * bar_width + (len(models) * bar_width) + gap_between_groups
all_x = np.concatenate([x_group1, x_group2])

# Draw Bars
for i, (x, val) in enumerate(zip(all_x, all_data)):
    model_idx = i % 5
    
    # Texture Logic: 
    # First 4 models have hatching ("No self-evolution")
    # 5th model (BioAgent) is solid ("Self-evolution")
    hatch_pattern = '//////' if model_idx < 4 else '' 
    
    ax.bar(x, val, width=bar_width, 
           color=colors[model_idx], 
           edgecolor='black', 
           linewidth=0.7, 
           hatch=hatch_pattern,
           zorder=3)

    # Add numeric labels on top of bars
    ax.text(x, val + 1.5, str(val), 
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
ax.set_xticklabels(models * 2, rotation=45, ha='right', fontsize=10)
ax.tick_params(axis='x', pad=0, length=2)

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

# FIX 1: Move Titles to Y=135 (Data coordinates)
ax.text(group1_center, 125, "Success Rate", 
        ha='center', va='bottom', fontsize=14, color='black')
ax.text(group2_center, 125, "Accuracy", 
        ha='center', va='bottom', fontsize=14, color='black')

# Panel Label "d"

# Custom Legend patches
legend_hatch = mpatches.Patch(facecolor='gray', alpha=0.8, hatch='////', edgecolor='black', label='No self-evolution')
legend_solid = mpatches.Patch(facecolor='white', edgecolor='black', label='Self-evolution')

# FIX 2: Manually place legend using a fixed Y-coordinate in data space
# We use ax.legend() normally, then set its position explicitly.
leg = ax.legend(handles=[legend_hatch, legend_solid], 
          ncol=2, 
          frameon=False, 
          fontsize=11,
          handlelength=1.5, 
          handleheight=0.7,
          loc='lower center')

# Set the exact Y position of the legend box to Y=120 (Data coordinates)
# This places it between the plot (Y=115 max) and titles (Y=135)
leg.set_bbox_to_anchor((0.5, 115), transform=ax.transData)

for patch in leg.get_patches():
    patch.set_height(8) 

# ==========================================
# 5. Final Layout
# ==========================================

plt.tight_layout()

# FIX 3: Keep the increased top margin to accommodate the high text positions
plt.subplots_adjust(top=0.75, bottom=0.18, left=0.12, right=0.95)

# Save figure to the same folder as the script
output_dir = Path(__file__).parent  # Get the directory where this script is located
output_dir.mkdir(parents=True, exist_ok=True)  # Ensure directory exists

# Save the figure as visualization3.png
output_path = output_dir / "visualization3.png"
plt.savefig(output_path, dpi=150, bbox_inches='tight')
print(f"Figure saved to: {output_path}")

plt.show()