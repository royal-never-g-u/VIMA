import matplotlib.pyplot as plt

# Set figure size and resolution for high quality
plt.figure(figsize=(8, 8), dpi=150)

# --- Data Preparation ---

# 1. Inner Ring Data (5 segments, assuming equal size)
# Order: Clockwise starting from 12 o'clock: Yellow -> Orange -> Green -> Blue -> Teal
inner_sizes = [1, 1, 1, 1, 1] 
inner_colors = [
    '#F9E683', # Yellow (Top Right)
    '#F6C887', # Orange (Bottom Right)
    '#AFD696', # Light Green (Bottom)
    '#8CCCD9', # Light Blue (Bottom Left)
    '#5EA9A3'  # Teal (Top Left)
]

# 2. Outer Ring Data (3 segments, uneven sizes)
# Order: Clockwise starting from 12 o'clock: Olive Green -> Beige -> Muted Red
# Estimated proportions: Olive ~37%, Beige ~29%, Red ~34%
outer_sizes = [37, 29, 34]
outer_colors = [
    '#9CB66C', # Olive Green
    '#F6EBC1', # Beige/Cream
    '#DC8991'  # Muted Red/Pink
]

# --- Plotting Logic ---

# Create axis object
ax = plt.gca()
ax.set_aspect('equal')

# Draw Outer Ring
# radius=1.0 (Outer edge), width=0.3 (Thickness), startangle=90 (12 o'clock), counterclock=False (Clockwise)
ax.pie(outer_sizes, 
       radius=1.0, 
       colors=outer_colors, 
       startangle=90, 
       counterclock=False,
       wedgeprops=dict(width=0.3, edgecolor='black', linewidth=0.8),
       labels=None)

# Draw Inner Ring
# radius=0.7 (Fits inside outer ring), width=0.3 (Thickness, leaving center hole)
ax.pie(inner_sizes, 
       radius=0.7, 
       colors=inner_colors, 
       startangle=90, 
       counterclock=False,
       wedgeprops=dict(width=0.3, edgecolor='black', linewidth=0.8),
       labels=None)

# --- Final Touches ---
plt.axis('off') # Hide axes
plt.tight_layout()
plt.show()