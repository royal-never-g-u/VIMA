import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# =========================================
# Configuration
# =========================================
# RGB colors (convert to 0-1 range for matplotlib)
COLORS = [
    (110/255, 194/255, 200/255),  # Color 1
    (110/255, 194/255, 200/255),  # Color 2 (same as color 1)
    (147/255, 209/255, 213/255),  # Color 3
    (183/255, 224/255, 227/255),  # Color 4
    (218/255, 240/255, 242/255)   # Color 5
]

# Number of sectors
NUM_SECTORS = 5

# White gap between sectors (in degrees)
GAP_SIZE = 3  # degrees

# Calculate equal sizes for sectors
# Total degrees = 360
# Total gaps = 5 gaps * 3 degrees = 15 degrees
# Remaining for sectors = 360 - 15 = 345 degrees
# Each sector = 345 / 5 = 69 degrees
TOTAL_GAPS = NUM_SECTORS * GAP_SIZE
AVAILABLE_FOR_SECTORS = 360 - TOTAL_GAPS
SECTOR_SIZE = AVAILABLE_FOR_SECTORS / NUM_SECTORS

# All sectors have the same size
SIZES = [SECTOR_SIZE] * NUM_SECTORS

# =========================================
# Create Donut Chart
# =========================================
def create_donut_chart():
    """Generate a donut chart with 5 sectors separated by white lines."""
    
    # Normalize sizes to sum to 360 degrees (minus gaps)
    total_gaps = len(SIZES) * GAP_SIZE
    available_degrees = 360 - total_gaps
    
    # Normalize sizes
    total_size = sum(SIZES)
    normalized_sizes = [(s / total_size) * available_degrees for s in SIZES]
    
    # Create sizes with gaps
    sizes_with_gaps = []
    colors_with_gaps = []
    
    for i, (size, color) in enumerate(zip(normalized_sizes, COLORS)):
        sizes_with_gaps.append(size)
        colors_with_gaps.append(color)
        
        # Add gap after each sector (including after the last one to close the circle)
        sizes_with_gaps.append(GAP_SIZE)
        colors_with_gaps.append('white')
    
    # Create figure
    fig, ax = plt.subplots(figsize=(8, 8), dpi=150)
    
    # Create pie chart (donut style)
    # Use wedgeprops to create the donut effect
    wedges, texts = ax.pie(
        sizes_with_gaps,
        colors=colors_with_gaps,
        startangle=90,  # Start from top
        counterclock=False,
        wedgeprops=dict(
            width=0.5,  # Width of the ring (0.5 means inner radius is 0.5 of outer radius)
            edgecolor='white',
            linewidth=2  # White border between sectors
        )
    )
    
    # Remove text labels
    for text in texts:
        text.set_visible(False)
    
    # Set equal aspect ratio
    ax.set_aspect('equal')
    
    # Remove axes
    ax.axis('off')
    
    # Save figure
    output_dir = Path(__file__).parent
    output_path = output_dir / "visualization27.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    
    print(f"✓ Generated: visualization27.png")
    print(f"  Output directory: {output_dir}")
    print(f"  Number of sectors: {NUM_SECTORS}")
    print(f"  Each sector size: {SECTOR_SIZE:.1f} degrees")
    print(f"  Each gap size: {GAP_SIZE} degrees")
    print(f"  Total: {NUM_SECTORS * SECTOR_SIZE + NUM_SECTORS * GAP_SIZE:.1f} degrees")


if __name__ == "__main__":
    print("=" * 70)
    print("Generating Donut Chart (Visualization 27)")
    print("=" * 70)
    print()
    
    create_donut_chart()
    
    print()
    print("=" * 70)
    print("✓ Donut chart generated successfully!")
    print("=" * 70)

