import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import os
from pathlib import Path

# ==========================================
# 1. Data and Style Configuration
# ==========================================

# Data Labels
group_labels = ['Multi-choice\nquestions', 'Open-ended\nreasoning']
models = ['ChatGPT-4o', 'Llama-3.1-8B', 'Llama-3.1-70B', 'TxAgent-8B']

# Values for Group 1 (Multi-choice) and Group 2 (Open-ended)
data_multi = [76.4, 65.4, 75.1, 93.8]
data_open  = [66.3, 46.5, 52.8, 92.1]
all_data = data_multi + data_open

# Color extraction (Approximate Hex codes picked from the original image)
colors = [
    '#cc855a',  # ChatGPT-4o (Orange)
    '#dcc2a3',  # Llama-3.1-8B (Beige)
    '#586b76',  # Llama-3.1-70B (Dark Gray-Blue)
    '#a2c5b3'   # TxAgent-8B (Sage Green)
]

# Font configuration (Using Arial to match style; change to sans-serif if error occurs)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
plt.rcParams['hatch.linewidth'] = 0.6  # Adjust hatch line width

# ==========================================
# 2. Plotting Logic
# ==========================================

# Create figure, aspect ratio adjusted based on original image (Portrait)
fig, ax = plt.subplots(figsize=(4.5, 6), dpi=150)

# Position parameters
bar_width = 0.2
gap_between_groups = 0.3
indices = np.arange(len(models))

# Calculate X-axis center positions for all bars
# Group 1 positions
x_group1 = indices * bar_width
# Group 2 positions (with offset)
x_group2 = indices * bar_width + (len(models) * bar_width) + gap_between_groups
all_x = np.concatenate([x_group1, x_group2])

# Loop to draw each bar
for i, (x, val) in enumerate(zip(all_x, all_data)):
    # Determine current model index (0-3)
    model_idx = i % 4
    
    # Style logic: First three models have hatch (No tools), fourth has no hatch (Uses tools)
    # Original detail: Hatch is dense right-diagonal lines
    hatch_pattern = '//////' if model_idx < 3 else '' 
    
    # Draw bar
    ax.bar(x, val, width=bar_width, 
           color=colors[model_idx], 
           edgecolor='black', 
           linewidth=0.7, 
           hatch=hatch_pattern,
           zorder=3)

    # Add numbers on top of bars
    # Detail: TxAgent numbers are high, near top, need space
    ax.text(x, val + 1.5, str(val), 
            ha='center', va='bottom', 
            rotation=90, fontsize=11, color='black')

# ==========================================
# 3. Axis and Label Adjustments
# ==========================================

# Y-axis settings
ax.set_ylim(30, 100) # Original image starts at 30% (implied truncation)
ax.set_yticks([30, 40, 50, 60, 70, 80, 90])
ax.set_yticklabels(['30%', '40%', '50%', '60%', '70%', '80%', '90%'], fontsize=10)

# Remove top and right spines
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
# Darken left and bottom spines
ax.spines['left'].set_linewidth(0.8)
ax.spines['bottom'].set_linewidth(0.8)

# X-axis label settings
# Set tick positions
ax.set_xticks(all_x)
# Set label text (Repeated model names for two groups)
ax.set_xticklabels(models * 2, rotation=45, ha='right', fontsize=10)

# Fine-tune X-axis label position to avoid crowding
ax.tick_params(axis='x', pad=0)

# ==========================================
# 4. Add Top Text and Legend
# ==========================================

# Add group titles (Multi-choice questions / Open-ended reasoning)
# Calculate center position for each group
group1_center = np.mean(x_group1)
group2_center = np.mean(x_group2)

# Use text instead of title for precise positioning
ax.text(group1_center, 108, "Multi-choice\nquestions", 
        ha='center', va='bottom', fontsize=14, color='black')
ax.text(group2_center, 108, "Open-ended\nreasoning", 
        ha='center', va='bottom', fontsize=14, color='black')

# Add "d" in top-left corner
# Use fig.text coordinate system (0,0 to 1,1) for positioning, independent of data axes
ax.text(-0.15, 1.08, 'd', transform=ax.transAxes, 
        fontsize=20, fontweight='bold', va='top', ha='left')

# Custom Legend
# Original legend: Left is dark gray box with hatch (No tools), right is white box (Uses tools)
legend_hatch = mpatches.Patch(facecolor='gray', alpha=0.8, hatch='////', edgecolor='black', label='No tools')
legend_solid = mpatches.Patch(facecolor='white', edgecolor='black', label='Uses tools')

# Place legend below the title but above plotting area
leg = ax.legend(handles=[legend_hatch, legend_solid], 
          loc='lower center', 
          bbox_to_anchor=(0.5, 1.02), 
          ncol=2, 
          frameon=False, # Remove legend frame
          fontsize=11,
          handlelength=1.5, 
          handleheight=0.7)

# Adjust legend patch size to be flatter, matching original
for patch in leg.get_patches():
    patch.set_height(8) 

# ==========================================
# 5. Final Layout
# ==========================================

plt.tight_layout()

# Pad used to make room for top text, preventing clipping
plt.subplots_adjust(top=0.82, bottom=0.18, left=0.15, right=0.95)

# Save figure to Refer/Visualization folder
output_dir = Path(__file__).parent  # Get the directory where this script is located
output_dir.mkdir(parents=True, exist_ok=True)  # Ensure directory exists

# Save the figure
output_path = output_dir / "visualization1.png"
plt.savefig(output_path, dpi=150, bbox_inches='tight')
print(f"Figure saved to: {output_path}")

plt.show()