import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from pathlib import Path

# ==========================================
# 1. Data and Color Preparation
# ==========================================
# Slice sizes based on visual estimation
sizes = [
    11,  # Drug handling
    11,  # Drug labels
    13,  # Use in specific populations (The breakout slice)
    2, 2, 2, 2, 2, # Green slices (correspond to right legend)
    2, 2, 2, 2, 2, # Blue slices (correspond to left legend)
    29,  # Adverse reactions (Large red area)
    15   # Drug target
]

# Color definitions using Hex codes from the original image
colors = [
    '#FDBF6F', '#FDC04E', '#FEE060', 
    '#E6F598', '#C6E97D', '#9BCC5E', '#74B84F', '#558B58', # Greens
    '#628BCB', '#5966C7', '#7A64C8', '#9E68C6', '#B666B8', # Blues
    '#FF4D4D', '#FF7F50'
]

# Colors for the breakout/explosion segments
breakout_colors = ['#FFE082', '#FFF176', '#FFF59D']

# ==========================================
# 2. Plotting Setup
# ==========================================
# Slightly increased height to accommodate the larger gap
fig, ax = plt.subplots(figsize=(10, 9)) 
fig.patch.set_facecolor('none')  # Transparent background
ax.patch.set_facecolor('none')  # Transparent axes background

# Draw the main Pie Chart (No labels)
wedges, texts = ax.pie(sizes, colors=colors, startangle=95, counterclock=False,
                       wedgeprops={'linewidth': 0.5, 'edgecolor': 'white'})

# ==========================================
# 3. Draw "Explosion" / Breakout Effect (Color blocks only)
# ==========================================
pop_wedge = wedges[2] # The "Specific populations" slice
theta1, theta2 = pop_wedge.theta1, pop_wedge.theta2
angle_step = (theta1 - theta2) / 3

# Draw 3 trapezoidal polygons extending outward
for j in range(3):
    a_top = theta1 - j * angle_step
    a_bot = theta1 - (j + 1) * angle_step
    
    r_inner = 1.02 # Start slightly off the main pie
    r_outer = 1.55 # End radius
    
    rat, rab = np.deg2rad(a_top), np.deg2rad(a_bot)
    
    # Define polygon vertices
    p1 = (r_inner * np.cos(rat), r_inner * np.sin(rat))
    p2 = (r_outer * np.cos(rat), r_outer * np.sin(rat))
    p3 = (r_outer * np.cos(rab), r_outer * np.sin(rab))
    p4 = (r_inner * np.cos(rab), r_inner * np.sin(rab))
    
    poly = patches.Polygon([p1, p2, p3, p4], closed=True, 
                           facecolor=breakout_colors[j], edgecolor='white', linewidth=0.8)
    ax.add_patch(poly)

# ==========================================
# 4. Draw Bottom Legend Blocks (Lowered position, no text)
# ==========================================

# Define color groups
legend_left_colors = [colors[8], colors[9], colors[10], colors[11], colors[12]]
legend_right_colors = [colors[3], colors[4], colors[5], colors[6], colors[7]]

# Parameters for positioning
# start_y set to -1.5 to increase vertical distance from the pie chart
start_x = -0.9  # Left column X position (moved right to shorten distance)
start_y = -1.5 
row_h = 0.14
start_x_r = 0.1

# Draw Left Column Blocks
for k, col in enumerate(legend_left_colors):
    y_pos = start_y - k * row_h
    rect = patches.Rectangle((start_x, y_pos), 0.12, 0.08, facecolor=col, edgecolor='none')
    ax.add_patch(rect)

# Draw Right Column Blocks
for k, col in enumerate(legend_right_colors):
    y_pos = start_y - k * row_h
    rect = patches.Rectangle((start_x_r, y_pos), 0.12, 0.08, facecolor=col, edgecolor='none')
    ax.add_patch(rect)

# ==========================================
# 5. Final Adjustments
# ==========================================
ax.set_xlim(-1.5, 1.8)
# Adjusted Y limit to ensure the lowered legend is visible
ax.set_ylim(-2.3, 1.5)
ax.axis('off')

plt.tight_layout()

# Save figure to the same folder as the script
output_dir = Path(__file__).parent  # Get the directory where this script is located
output_dir.mkdir(parents=True, exist_ok=True)  # Ensure directory exists

# Save the figure as visualization4.png with transparent background
output_path = output_dir / "visualization4.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight', transparent=True)
print(f"Figure saved to: {output_path}")

plt.show()