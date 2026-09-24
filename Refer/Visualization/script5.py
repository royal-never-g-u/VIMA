import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# =========================================
# 1. Data Preparation
# =========================================
# Labels for the two main groups
group_labels = ['Success Rate', 'Accuracy']
# Names of the four models
models = ['Qwen', 'Deepseek', 'Gemini', 'GPT']

# Values for each model in the two groups
data = {
    'Qwen':     [32.95, 27.61],
    'Deepseek': [41.30, 34.80],
    'Gemini':   [55.68, 46.40],
    'GPT':      [96.75, 89.56]
}

# Hex color codes
# Added a Muted Blue for Gemini to match the pastel academic style
colors = {
    'Qwen':     '#ee6f7b',   # Pink/Red
    'Deepseek': '#d6a2c8',   # Purple/Lavender
    'Gemini':   '#8da0cb',   # Muted Blue (New Color)
    'GPT':      '#a2c5b3'    # Sage Green
}

# =========================================
# 2. Global Style Settings
# =========================================
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
plt.rcParams['text.color'] = 'black'
plt.rcParams['axes.labelcolor'] = 'black'
plt.rcParams['xtick.color'] = 'black'
plt.rcParams['ytick.color'] = 'black'

# =========================================
# 3. Plotting Logic
# =========================================
# Increased width to 5.5 to accommodate 4 bars per group without squishing
fig, ax = plt.subplots(figsize=(5.5, 6), dpi=150)

# Define bar width
bar_width = 0.20
group_indices = np.arange(len(group_labels))  # [0, 1]

# Calculate offsets for 4 models to be centered around 0
# Positions: -1.5w, -0.5w, 0.5w, 1.5w
offsets = [-1.5 * bar_width, -0.5 * bar_width, 0.5 * bar_width, 1.5 * bar_width]

# Loop to plot bars for each model
for i, model in enumerate(models):
    # Calculate X positions
    x_positions = group_indices + offsets[i]
    # Get data and color
    model_data = data[model]
    model_color = colors[model]
    
    # Plot bars
    bars = ax.bar(x_positions, model_data, width=bar_width,
                  color=model_color, edgecolor='black', linewidth=0.7,
                  label=model, zorder=3)
    
    # Add value labels on top of each bar
    for bar, value in zip(bars, model_data):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height + 1.5,
                f'{value:.1f}',  # Keep 1 decimal place
                ha='center', va='bottom', rotation=90, fontsize=11)

# =========================================
# 4. Axis and Label Adjustments
# =========================================
# Y-axis settings
ax.set_ylabel('Accuracy (%)', fontsize=12)

# Adjusted Y-limits: Min data is ~27, so we start at 20 to avoid cutting bars
ax.set_ylim(20, 110) 

# Set Y-axis ticks
yticks = np.arange(20, 111, 10) # [20, 30, ..., 110]
ax.set_yticks(yticks)
ax.set_yticklabels([f'{y}%' for y in yticks], fontsize=10)

# X-axis settings
ax.set_xticks(group_indices)
ax.set_xticklabels([]) # Hide default labels

# Manually add model name labels below the X-axis
for g_idx in group_indices:
    for m_idx, model in enumerate(models):
        x_pos = g_idx + offsets[m_idx]
        # Adjusted Y position to 18 (since axis starts at 20)
        ax.text(x_pos, 18, model, 
                ha='right', va='top', rotation=45, fontsize=11)

# Spines configuration
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_linewidth(0.8)
ax.spines['bottom'].set_linewidth(0.8)

ax.tick_params(axis='x', length=0)

# =========================================
# 5. Add Top Text Titles
# =========================================
# Panel Label 'e'

# Group Titles
ax.text(group_indices[0], 115, group_labels[0], # Adjusted Y to 115 due to new scale
        ha='center', va='bottom', fontsize=14)
ax.text(group_indices[1], 115, group_labels[1],
        ha='center', va='bottom', fontsize=14)

# =========================================
# 6. Final Layout Adjustments
# =========================================
plt.tight_layout()
plt.subplots_adjust(top=0.85, bottom=0.2, left=0.15, right=0.95)

# Save and Show
output_dir = Path(__file__).parent
output_path = output_dir / "visualization5.png"
plt.savefig(output_path, dpi=150, bbox_inches='tight')
print(f"Figure saved to: {output_path}")
plt.show()