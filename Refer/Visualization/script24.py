import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from pathlib import Path

# ==========================================
# Configuration and Data Initialization
# ==========================================
# Set global font family to sans-serif (matches Arial/Helvetica style in image)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Helvetica', 'DejaVu Sans']
plt.rcParams['text.color'] = 'black'
plt.rcParams['axes.labelcolor'] = 'black'
plt.rcParams['xtick.color'] = 'black'
plt.rcParams['ytick.color'] = 'black'

# Data
labels = [
    "GPT-4o",
    "o1-mini",
    "Deepseek-R1:671B",
    "o3-mini",
    "Claude-3.7-Sonnet",
    "Medea (GPT-4o)",
    "Medea (Claude-3.7-Sonnet)"
]
values = [23.80, 17.62, 14.97, 13.81, 31.67, 26.67, 33.56]

# Precisely sampled hex color codes from the original image
colors = [
    '#DEDCEB',  # Pale purple
    '#EFE4E4',  # Pale pinkish-beige
    '#F4F0E1',  # Pale warm beige
    '#E2E8E5',  # Pale greenish-gray
    '#EDEDED',  # Very pale gray
    '#8BAACD',  # Medium muted blue
    '#6C7094'   # Medium muted grayish-purple
]

# ==========================================
# Plot Generation
# ==========================================
# Create figure with specific dimensions to match aspect ratio (wider than tall)
fig, ax = plt.subplots(figsize=(7.5, 4))
fig.patch.set_facecolor('white')
ax.set_facecolor('white')

# Bar settings
x_positions = np.arange(len(values))
bar_width = 0.88  # Bars are closely packed

# Create bars with very thin white edges for subtle separation
bars = ax.bar(x_positions, values, color=colors, width=bar_width,
              edgecolor='white', linewidth=0.5)

# ==========================================
# Axes Customization
# ==========================================
# Y-axis settings
ax.set_ylabel("Accuracy (%)", fontsize=14, labelpad=8)
# Set Y-ticks from 10 to 40 with a step of 6
yticks = np.arange(10, 41, 6)
ax.set_yticks(yticks)
ax.set_yticklabels(yticks, fontsize=11)
ax.set_ylim(10, 40.5) # Slightly above 40 to fit labels

# X-axis settings
ax.set_xticks([]) # Hide default X-ticks
# Manually place the X-axis label centered below the bars
center_x = np.mean(x_positions)
# Position text slightly below the y-axis minimum limit (y=10)
ax.text(center_x, 8.8, "Follicular lymphoma", fontsize=16, ha='center', va='top')

# Spine customization (hiding top and right border)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_linewidth(1.0)
ax.spines['bottom'].set_linewidth(1.0)

# Tick styling
ax.tick_params(axis='y', which='major', direction='out', length=5, width=1)
ax.tick_params(axis='x', which='both', length=0) # No X ticks

# ==========================================
# Add Value Labels to Bars
# ==========================================
for bar, value in zip(bars, values):
    height = bar.get_height()
    # Place text slightly above the top of the bar
    ax.text(bar.get_x() + bar.get_width() / 2, height + 0.4,
            f'{value:.2f}', ha='center', va='bottom', fontsize=11)

# ==========================================
# Legend Generation
# ==========================================
# Create legend patches
legend_patches = [
    mpatches.Patch(color=colors[i], label=labels[i])
    for i in range(len(labels))
]

# Place legend outside the plot area to the right
leg = ax.legend(handles=legend_patches, title="Settings",
                loc='center left', bbox_to_anchor=(1.03, 0.55),
                frameon=False, fontsize=12, title_fontsize=13,
                labelspacing=0.6, handletextpad=0.8)

# Align legend title to the left
leg._legend_title_box._text.set_ha('left')

# Adjust legend markers to be squarish and remove borders
legend_handles = getattr(leg, "legendHandles", None)
if legend_handles is None:
    legend_handles = getattr(leg, "legend_handles", [])

for handle in legend_handles:
    handle.set_width(12)
    handle.set_height(12)
    handle.set_edgecolor(None)

# ==========================================
# Final Layout Adjustment and Display
# ==========================================
# Adjust subplot parameters to make room for the legend and x-label
plt.subplots_adjust(left=0.1, right=0.72, top=0.95, bottom=0.15)

# Save figure
output_dir = Path(__file__).parent
output_dir.mkdir(parents=True, exist_ok=True)
output_path = output_dir / "visualization24.png"
plt.savefig(output_path, dpi=300, bbox_inches="tight")
print(f"Figure saved to: {output_path}")

plt.show()