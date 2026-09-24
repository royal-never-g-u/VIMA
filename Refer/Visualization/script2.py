import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# =========================================
# 1. Data Preparation
# =========================================
# Labels for the two main groups
group_labels = ['Multi-choice\nquestions', 'Open-ended\nreasoning']
# Names of the three models
models = ['ToolACE-8B', 'WattTool-8B', 'TxAgent-8B']

# Values for each model in the two groups (Accuracy %)
# Data derived from the labels in the image
data = {
    'ToolACE-8B': [31.3, 32.7],
    'WattTool-8B': [34.7, 37.1],
    'TxAgent-8B': [93.8, 92.1]
}

# Exact Hex color codes extracted from the image
colors = {
    'ToolACE-8B': '#ee6f7b',   # Pink/Red
    'WattTool-8B': '#d6a2c8',  # Purple/Lavender
    'TxAgent-8B': '#a2c5b3'    # Sage Green
}

# =========================================
# 2. Global Style Settings
# =========================================
# Set global font to sans-serif (Arial preferred to match style)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
# Set text and axis colors to black
plt.rcParams['text.color'] = 'black'
plt.rcParams['axes.labelcolor'] = 'black'
plt.rcParams['xtick.color'] = 'black'
plt.rcParams['ytick.color'] = 'black'

# =========================================
# 3. Plotting Logic
# =========================================
# Create figure with a portrait aspect ratio (figsize=(4, 6))
fig, ax = plt.subplots(figsize=(4, 6), dpi=150)

# Define bar width and positions
bar_width = 0.25
group_indices = np.arange(len(group_labels))  # Center positions for groups [0, 1]
# Calculate offsets for each model to arrange them side-by-side
offsets = [-bar_width, 0, bar_width]

# Loop to plot bars for each model
for i, model in enumerate(models):
    # Calculate X positions for the current model's bars
    x_positions = group_indices + offsets[i]
    # Get data and color
    model_data = data[model]
    model_color = colors[model]
    
    # Plot bars
    # zorder=3 ensures bars are drawn above grid lines (if any)
    bars = ax.bar(x_positions, model_data, width=bar_width,
                  color=model_color, edgecolor='black', linewidth=0.7,
                  label=model, zorder=3)
    
    # Add value labels on top of each bar
    for bar, value in zip(bars, model_data):
        height = bar.get_height()
        # Text position slightly above the bar top (+1.5)
        # Rotated 90 degrees, horizontally centered, vertically aligned to bottom
        ax.text(bar.get_x() + bar.get_width() / 2, height + 1.5,
                f'{value:.1f}',  # Format to 1 decimal place
                ha='center', va='bottom', rotation=90, fontsize=11)

# =========================================
# 4. Axis and Label Adjustments
# =========================================
# Y-axis settings
ax.set_ylabel('Accuracy (%)', fontsize=12)
ax.set_ylim(30, 100) # Range from 30 to 100
# Set Y-axis ticks and labels
yticks = np.arange(30, 100, 10)  # [30, 40, ..., 90]
ax.set_yticks(yticks)
ax.set_yticklabels([f'{y}%' for y in yticks], fontsize=10)

# X-axis settings
# Set ticks at the center of each group
ax.set_xticks(group_indices)
# Hide default X-axis labels (we will add rotated custom labels manually)
ax.set_xticklabels([])

# Manually add model name labels below the X-axis
# This allows precise control over position and rotation
for g_idx in group_indices:
    for m_idx, model in enumerate(models):
        # Calculate X position for the label
        x_pos = g_idx + offsets[m_idx]
        # Add text below the axis
        ax.text(x_pos, 28, model,  # y=28 is slightly below the axis limit of 30
                ha='right', va='top', rotation=45, fontsize=11)

# Hide top and right spines (borders)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
# Set linewidth for left and bottom spines
ax.spines['left'].set_linewidth(0.8)
ax.spines['bottom'].set_linewidth(0.8)

# Adjust tick params to hide X-axis tick lines (keep labels only)
ax.tick_params(axis='x', length=0)

# =========================================
# 5. Add Top Text Titles
# =========================================
# Add bold 'e' in top-left corner
# transform=ax.transAxes uses relative coordinates (0-1)
ax.text(-0.15, 1.08, 'e', transform=ax.transAxes,
        fontsize=20, fontweight='bold', va='top', ha='left')

# Add group titles centered above each group
ax.text(group_indices[0], 108, group_labels[0],
        ha='center', va='bottom', fontsize=14)
ax.text(group_indices[1], 108, group_labels[1],
        ha='center', va='bottom', fontsize=14)

# =========================================
# 6. Final Layout Adjustments
# =========================================
# Automatically adjust subplot params
plt.tight_layout()
# Manually adjust margins to ensure space for top titles and bottom labels
# (top, bottom, left, right are fractions of figure width/height)
plt.subplots_adjust(top=0.85, bottom=0.2, left=0.2, right=0.95)

# Save figure to the same folder as the script
output_dir = Path(__file__).parent  # Get the directory where this script is located
output_dir.mkdir(parents=True, exist_ok=True)  # Ensure directory exists

# Save the figure as visualization2.png
output_path = output_dir / "visualization2.png"
plt.savefig(output_path, dpi=150, bbox_inches='tight')
print(f"Figure saved to: {output_path}")

# Show the plot
plt.show()