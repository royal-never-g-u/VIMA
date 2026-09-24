import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# =========================================
# Configuration: Data for all 5 visualizations
# =========================================
VISUALIZATION_CONFIG = {
    8: {
        'output_name': 'visualization8.png',
        'task_type': 'FBA',
        'data': {
            'LLMOnly':   23.0,
            'ReAct':     35.0,
            'ReActCode': 14.0,
            'Biomni':    21.0,
            'BioAgent':  78.0
        }
    },
    9: {
        'output_name': 'visualization9.png',
        'task_type': 'Gene Knockout',
        'data': {
            'LLMOnly':   16.3,
            'ReAct':     14.5,
            'ReActCode': 5.4,
            'Biomni':    47.2,
            'BioAgent':  91.8
        }
    },
    10: {
        'output_name': 'visualization10.png',
        'task_type': 'Phenotype Prediction',
        'data': {
            'LLMOnly':   57.7,
            'ReAct':     56.9,
            'ReActCode': 2.5,
            'Biomni':    31.0,
            'BioAgent':  94.8
        }
    },
    11: {
        'output_name': 'visualization11.png',
        'task_type': 'Pathway Analysis',
        'data': {
            'LLMOnly':   76.9,
            'ReAct':     67.3,
            'ReActCode': 0.0,
            'Biomni':    51.9,
            'BioAgent':  96.1
        }
    },
    12: {
        'output_name': 'visualization12.png',
        'task_type': 'Constraint Based Analysis',
        'data': {
            'LLMOnly':   83.0,
            'ReAct':     77.3,
            'ReActCode': 5.6,
            'Biomni':    58.4,
            'BioAgent':  88.6
        }
    }
}

# Colors for each model (consistent across all visualizations)
# RGB values converted to 0-1 range for matplotlib
COLORS = {
    'LLMOnly':   (222/255, 220/255, 235/255),  # RGB(222, 220, 235)
    'ReAct':     (239/255, 228/255, 228/255),  # RGB(239, 228, 228)
    'ReActCode': (244/255, 240/255, 224/255),  # RGB(244, 240, 224)
    'Biomni':    (226/255, 232/255, 229/255),  # RGB(226, 232, 229)
    'BioAgent':  (108/255, 112/255, 148/255)   # RGB(108, 112, 148)
}

# Model order (consistent across all visualizations)
MODELS = ['LLMOnly', 'ReAct', 'ReActCode', 'Biomni', 'BioAgent']


def generate_visualization(config_num: int, config: dict):
    """
    Generate a single visualization bar chart.
    
    Args:
        config_num: Visualization number (8-12)
        config: Configuration dictionary with 'output_name', 'task_type', and 'data'
    """
    output_name = config['output_name']
    task_type = config['task_type']
    data = config['data']
    
    # =========================================
    # Global Style Settings
    # =========================================
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
    plt.rcParams['text.color'] = 'black'
    plt.rcParams['axes.labelcolor'] = 'black'
    plt.rcParams['xtick.color'] = 'black'
    plt.rcParams['ytick.color'] = 'black'
    
    # =========================================
    # Plotting Logic
    # =========================================
    # Reduce height, increase width to make y-axis less tall
    # Original: (4, 6) -> New: (5, 4) for wider, shorter aspect ratio
    fig, ax = plt.subplots(figsize=(5, 4), dpi=150)
    
    # Define geometry
    bar_width = 0.20  # Width of the actual bar
    gap = 0.04        # Gap between bars
    step = bar_width + gap  # Total distance between bar centers
    
    # Center position
    group_center = 0
    
    # Calculate offsets for 5 bars centered around 0
    indices = np.arange(-2, 3)
    offsets = indices * step
    all_x_positions = group_center + offsets  # Store all X positions for ticks
    
    # Loop to plot bars
    for i, model in enumerate(MODELS):
        x_pos = all_x_positions[i]
        value = data[model]
        model_color = COLORS[model]
        
        # Plot bar
        bars = ax.bar(x_pos, value, width=bar_width,
                      color=model_color, edgecolor=None,
                      linewidth=0,
                      label=model, zorder=3)
        
        # Add value labels on top
        # Handle case where value is 0 (bar height is 0)
        height = bars[0].get_height() if value > 0 else 0
        ax.text(x_pos, height + 1.5,
                f'{value:.1f}',
                ha='center', va='bottom', rotation=90, fontsize=11)
    
    # =========================================
    # Axis and Label Adjustments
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
    for i, model in enumerate(MODELS):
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
    # Final Layout Adjustments
    # =========================================
    plt.tight_layout()
    plt.subplots_adjust(top=0.95, bottom=0.25, left=0.20, right=0.95)
    
    # Save
    output_dir = Path(__file__).parent
    output_path = output_dir / output_name
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()  # Close figure to free memory
    
    print(f"✓ Generated: {output_name} ({task_type})")


def main():
    """Generate all 5 visualizations (8-12)."""
    print("=" * 70)
    print("Generating Visualizations 8-12")
    print("=" * 70)
    print()
    
    output_dir = Path(__file__).parent
    
    # Generate each visualization
    for config_num in sorted(VISUALIZATION_CONFIG.keys()):
        config = VISUALIZATION_CONFIG[config_num]
        generate_visualization(config_num, config)
    
    print()
    print("=" * 70)
    print("✓ All visualizations generated successfully!")
    print(f"Output directory: {output_dir}")
    print("=" * 70)


if __name__ == "__main__":
    main()

