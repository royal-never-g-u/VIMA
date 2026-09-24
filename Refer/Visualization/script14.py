import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# =========================================
# 1. Data Preparation
# =========================================
# Names of the five models (Long labels)
models = ['FBA', 'GeneKnockout', 'PhenotypePrediction', 'PathwayAnalysis', 'ConstraintBasedAnalysis']

# Updated Values for each model
data = {
    'FBA':                     [58.0],
    'GeneKnockout':            [63.6],
    'PhenotypePrediction':     [15.5],
    'PathwayAnalysis':         [7.6],
    'ConstraintBasedAnalysis': [0.0]
}

# Colors mapped to the new model names (preserving the previous color sequence)
colors = {
    'FBA':                     '#92cbb3',  # Muted Teal
    'GeneKnockout':            '#ecafa0',  # Muted Peach/Orange
    'PhenotypePrediction':     '#aebcd8',  # Muted Periwinkle
    'PathwayAnalysis':         '#e3a9c7',  # Muted Pink
    'ConstraintBasedAnalysis': '#b5d48c'   # Muted Light Green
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
fig, ax = plt.subplots(figsize=(4, 6), dpi=150)

# Define geometry
bar_width = 0.20  # Width of the actual bar
gap = 0.04        # Gap between bars
step = bar_width + gap # Total distance between bar centers

# Center position
group_center = 0 

# Calculate offsets for 5 bars centered around 0
indices = np.arange(-2, 3)
offsets = indices * step
all_x_positions = group_center + offsets  # Store all X positions for ticks

# Loop to plot bars
for i, model in enumerate(models):
    x_pos = all_x_positions[i]
    
    value = data[model][0]
    model_color = colors[model]
    
    # Plot bar
    bars = ax.bar(x_pos, value, width=bar_width,
                  color=model_color, edgecolor=None,
                  linewidth=0,
                  label=model, zorder=3)
    
    # Add value labels on top
    # Use max(value, 0) logic just to be safe, though value is 0.0 here
    height = bars[0].get_height()
    ax.text(x_pos, height + 1.5,
            f'{value:.1f}',
            ha='center', va='bottom', rotation=90, fontsize=11)

# =========================================
# 4. Axis and Label Adjustments
# =========================================
# Y-axis settings
ax.set_ylabel('Accuracy (%)', fontsize=12)
ax.set_ylim(0, 100) 
yticks = np.arange(0, 101, 20)
ax.set_yticks(yticks)
ax.set_yticklabels([f'{y}' for y in yticks], fontsize=10)

# X-axis settings
# Set ticks exactly at the bar positions
ax.set_xticks(all_x_positions)
# Hide the default text labels (we use manual text below)
ax.set_xticklabels([]) 
# Enable the tick lines (length=4 gives the "short line" effect)
ax.tick_params(axis='x', length=4, width=0.8, direction='out')

# Manually add model name labels below the X-axis
for i, model in enumerate(models):
    x_pos = all_x_positions[i]
    # Place text below axis
    ax.text(x_pos, -3, model,
            ha='right', va='top', rotation=45, fontsize=11)

# Spines configuration
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_linewidth(0.8)
ax.spines['bottom'].set_linewidth(0.8)

# =========================================
# 5. Final Layout Adjustments
# =========================================
plt.tight_layout()

# CRITICAL ADJUSTMENT: Maintained increased bottom margin (0.45)
# to ensure long labels like 'ConstraintBasedAnalysis' are fully visible.
plt.subplots_adjust(top=0.95, bottom=0.45, left=0.20, right=0.95)

# Save and Show
output_dir = Path(__file__).parent
output_path = output_dir / "visualization14.png"
plt.savefig(output_path, dpi=150, bbox_inches='tight')
print(f"Figure saved to: {output_path}")
plt.show()