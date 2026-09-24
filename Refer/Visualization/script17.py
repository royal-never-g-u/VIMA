import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.colors as mcolors
import numpy as np
import colorsys
from pathlib import Path

# --- Helper Function: Adjust Color Brightness ---
def adjust_color_lightness(color_hex, factor):
    """
    Adjusts the brightness of a hex color.
    factor > 1 lightens the color; factor < 1 darkens it.
    """
    c = mcolors.to_rgb(color_hex)
    # Convert RGB to HLS (Hue, Lightness, Saturation)
    h, l, s = colorsys.rgb_to_hls(*c)
    # Adjust lightness and clamp between 0 and 1
    l = max(min(l * factor, 1.0), 0.0)
    # Convert back to RGB
    return colorsys.hls_to_rgb(h, l, s)

# --- Core Function: Draw Donut with Gradient & Texture ---
def draw_gradient_donut(ax, sizes, colors, inner_r, outer_r, start_angle=90):
    """
    Draws donut segments using pcolormesh to create a radial gradient 
    simulating watercolor depth (darker inside, lighter outside).
    """
    total = sum(sizes)
    # Calculate angle span for each segment
    angles = [(s / total) * 360 for s in sizes]
    
    current_angle = start_angle

    # --- Create Grid for Gradient ---
    # High resolution for smooth gradients
    N_rad = 150 
    N_ang = 300
    r_grid = np.linspace(inner_r, outer_r, N_rad)
    a_grid = np.linspace(0, 2*np.pi, N_ang)
    R, A = np.meshgrid(r_grid, a_grid)
    
    # Convert polar to cartesian for plotting
    X = R * np.cos(A)
    Y = R * np.sin(A)

    # --- Generate Base Texture ---
    # 1. Radial Gradient: Darker at inner_r, Lighter at outer_r
    radial_gradient = (R - inner_r) / (outer_r - inner_r)
    
    # 2. Add Noise to simulate watercolor paper grain
    noise = np.random.rand(*R.shape) * 0.15  # Noise intensity
    textured_gradient = radial_gradient + noise
    
    # Normalize to 0-1 range
    textured_gradient = (textured_gradient - textured_gradient.min()) / (textured_gradient.max() - textured_gradient.min())
    
    # --- Draw Each Segment ---
    for angle_span, color in zip(angles, colors):
        end_angle = current_angle - angle_span
        
        # 1. Define Gradient Colors
        # Inner edge is darker (0.8x), Outer edge is lighter (1.1x)
        dark_color = adjust_color_lightness(color, 0.8)
        light_color = adjust_color_lightness(color, 1.1)
        
        # Create a custom colormap from dark to light
        cmap = mcolors.LinearSegmentedColormap.from_list("custom", [dark_color, light_color])

        # 2. Define the Wedge Shape (Mask)
        # Note: Wedge takes angles in counter-clockwise, so we handle the logic carefully
        wedge_patch = mpatches.Wedge(center=(0, 0), r=outer_r, 
                                     theta1=min(current_angle, end_angle), 
                                     theta2=max(current_angle, end_angle), 
                                     width=outer_r - inner_r,
                                     facecolor='none', # No fill, used for clipping only
                                     edgecolor='black', 
                                     linewidth=1.0,     # Distinct black border
                                     zorder=10)         # Keep borders on top

        ax.add_patch(wedge_patch)

        # 3. Draw the Textured Gradient
        # Use pcolormesh for the gradient
        mesh = ax.pcolormesh(X, Y, textured_gradient, cmap=cmap, shading='gouraud', zorder=1)
        # Clip the gradient so it only appears inside the wedge shape
        mesh.set_clip_path(wedge_patch)

        # Update angle for next segment
        current_angle = end_angle

# --- Main Execution ---

# Setup Figure
fig, ax = plt.subplots(figsize=(8, 8), dpi=200)
ax.set_aspect('equal')
# Set background to transparent
fig.patch.set_facecolor('none') 
ax.set_facecolor('none')

# --- Data Definition ---
# Inner Ring: Five segments with percentages 22, 22, 22, 17, 17
inner_sizes = [22, 22, 22, 17, 17]
inner_colors = ['#F9E683', '#F6C887', '#AFD696', '#8CCCD9', '#5EA9A3']

# Outer Ring: Three segments with pure white
outer_sizes = [37, 29, 34]
outer_colors = ['#FFFFFF', '#FFFFFF', '#FFFFFF']  # Pure white for all segments

# --- Draw ---

# Draw Outer Ring (Radius 0.8 to 1.0)
draw_gradient_donut(ax, outer_sizes, outer_colors, inner_r=0.8, outer_r=1.0, start_angle=90)

# Draw Inner Ring (Radius 0 to 0.8) - No gap between rings
draw_gradient_donut(ax, inner_sizes, inner_colors, inner_r=0.0, outer_r=0.8, start_angle=90)

# --- Finalize ---
ax.set_xlim(-1.1, 1.1)
ax.set_ylim(-1.1, 1.1)
plt.axis('off')
plt.tight_layout()

# Save the figure
output_dir = Path(__file__).parent
output_path = output_dir / "visualization17.png"
plt.savefig(output_path, dpi=200, bbox_inches='tight', transparent=True)
print(f"Figure saved to: {output_path}")
plt.show()