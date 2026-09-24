import matplotlib.pyplot as plt
import numpy as np

# ==========================================
# Data Initialization (Estimated from Image)
# ==========================================
# Categories on the X-axis
categories = ['DeepEvidence', 'Biomni', 'ToolUniverse', 'LLMs']

# Mean values (height of the bars)
means = [73.0, 61.0, 62.0, 59.0]

# Error bar values (half-length of the error bar)
# Estimated by measuring from the top of the bar to the top cap
yerr = [11.5, 14.0, 11.0, 13.5]

# ==========================================
# Style and Color Definition
# ==========================================
# Custom hex codes to match the pastel colors in the original image precisely
colors = [
    '#DEEBF7',  # Pale blue (DeepEvidence)
    '#FFF2E1',  # Pale orange/peach (Biomni)
    '#F2F2F2',  # Pale gray/off-white (ToolUniverse)
    '#EDF7ED'   # Pale green (LLMs)
]

# Font settings to match the original image
label_font = {'fontname': 'DejaVu Sans', 'size': 14, 'weight': 'bold'}
tick_font_size = 12

# ==========================================
# Plot Generation
# ==========================================
# Create figure with a portrait aspect ratio similar to the image
fig, ax = plt.subplots(figsize=(4, 5.5))

# X positions for the bars
x_pos = np.arange(len(categories))

# Create the bar chart with error bars
# width=0.6 makes the bars slightly narrower than default, matching the image
ax.bar(x_pos, means, yerr=yerr, color=colors,
       edgecolor='black', linewidth=1.2,  # Black borders around bars
       capsize=4,  # Size of the horizontal caps on error bars
       width=0.6,
       error_kw={'elinewidth': 1.2, 'markeredgewidth': 1.2}) # Style for error bars

# ==========================================
# Axes Customization
# ==========================================
# Customizing the Y-axis
ax.set_ylabel('Average F1 Score (%)', **label_font, labelpad=12)
ax.set_yticks(np.arange(0, 120, 20))  # Ticks at 0, 20, 40, 60, 80, 100
ax.set_ylim(0, 110)  # Set limit just above 100 to accommodate top error bar
ax.tick_params(axis='y', labelsize=tick_font_size)

# Customizing the X-axis
ax.set_xticks(x_pos)
# Rotate labels by 45 degrees and align them right to match the slanted look
ax.set_xticklabels(categories, rotation=45, ha='right', fontsize=tick_font_size)

# Removing the top and right spines (borders) to make it cleaner
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

# Increase thickness of remaining spines for emphasis
ax.spines['left'].set_linewidth(1.2)
ax.spines['bottom'].set_linewidth(1.2)

# Adjust layout to prevent clipping of rotated labels
plt.tight_layout()

# Save figure
plt.savefig('Refer/Visualization/visualization21.png', dpi=300, bbox_inches='tight')

# ==========================================
# Display Plot
# ==========================================
plt.show()