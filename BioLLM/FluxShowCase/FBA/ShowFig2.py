import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path

# =========================================
# 1. Load FBA Sensitivity Data
# =========================================
def load_fba_sensitivity_data():
    """Load FBA flux sensitivity data."""
    script_dir = Path(__file__).parent
    data_file = script_dir / "test_results" / "COBRA_FBA_001" / "07_experiment_outputs" / "detailed_flux_results.csv"
    
    if not data_file.exists():
        raise FileNotFoundError(f"Data file not found: {data_file}")
    
    detailed_df = pd.read_csv(data_file)
    return detailed_df

# =========================================
# 2. Prepare the Data
# =========================================
# Load FBA sensitivity data
detailed_df = load_fba_sensitivity_data()

# Get glucose rates (x-axis)
condition_col = 'glucose_Rate' if 'glucose_Rate' in detailed_df.columns else 'Glucose_Rate'
x_data = detailed_df[condition_col].values

# Select flux columns (exclude glucose_Rate and Growth_Rate)
flux_columns = [col for col in detailed_df.columns 
               if col not in ['glucose_Rate', 'Growth_Rate', 'Glucose_Rate']]

# Filter out columns with all zeros
flux_columns = [col for col in flux_columns if detailed_df[col].abs().sum() > 0.001]

# Select top 4 fluxes for visualization (to match the style of ShowFig2 with 4 lines)
# Get top 4 by maximum absolute value
flux_max_abs = {}
for col in flux_columns:
    flux_max_abs[col] = detailed_df[col].abs().max()

# Sort by maximum absolute value and take top 4
top_fluxes = sorted(flux_max_abs.items(), key=lambda x: x[1], reverse=True)[:4]
selected_fluxes = [col for col, _ in top_fluxes]

print("Selected fluxes for visualization:")
for i, flux in enumerate(selected_fluxes):
    print(f"  {i+1}. {flux}")

# Prepare data for 4 lines
# Convert to absolute values and determine line styles based on original sign
y_data_list = []
line_styles = []
flux_signs = []  # Track original signs for line style
for flux in selected_fluxes:
    original_data = detailed_df[flux].values
    # Store absolute values
    y_data_list.append(np.abs(original_data))
    # Determine line style: solid for positive, dashed for negative
    # Check if flux is predominantly negative
    if np.mean(original_data) < 0:
        line_styles.append('--')  # Dashed for negative
        flux_signs.append('negative')
    else:
        line_styles.append('-')   # Solid for positive
        flux_signs.append('positive')

# =========================================
# 3. Figure Configuration
# =========================================
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Helvetica', 'DejaVu Sans']
# Increase base font size for better readability
plt.rcParams['font.size'] = 14
# Make the overall figure slightly smaller to reduce white space while keeping elements large
fig, ax = plt.subplots(figsize=(10, 5))

# Define a cooler palette: 2 blues + 2 cool reds
cool_colors = [
    '#C6CEE8',  # light cool blue
    '#7A99D4',  # deeper cool blue
    '#E8B8D0',  # cool pink/mauve
    '#C98AB4',  # deeper cool mauve
]
colors = cool_colors[:len(selected_fluxes)]

# =========================================
# 4. Plot Lines with Markers
# =========================================
# Plot each flux with markers, using absolute values and line styles based on sign
for i, (y_data, flux_name, linestyle) in enumerate(zip(y_data_list, selected_fluxes, line_styles)):
    ax.plot(
        x_data,
        y_data,
        marker='o',
        linewidth=3.5,        # thicker lines
        markersize=9,         # slightly larger markers
        linestyle=linestyle,  # Solid for positive, dashed for negative
        label=flux_name,
        color=colors[i],
        alpha=0.9,
        markeredgecolor='black',
        markeredgewidth=1.3,
        zorder=2,
    )

# =========================================
# 5. Axes and Spine Styling
# =========================================
# Set x-axis limits with minimal padding to reduce white space
x_min, x_max = x_data.min(), x_data.max()
x_padding = (x_max - x_min) * 0.02
ax.set_xlim(x_min - x_padding, x_max + x_padding)

# Set x-axis ticks to only show original data points (no midpoints)
# Use unique glucose values as ticks
unique_x = np.unique(x_data)
xticks = np.sort(unique_x)
ax.set_xticks(xticks)
formatted_xticks = []
for t in xticks:
    if float(t).is_integer():
        formatted_xticks.append(str(int(t)))
    else:
        formatted_xticks.append(f"{t:g}")
ax.set_xticklabels(formatted_xticks)

# Set y-axis limits based on absolute values (all positive now)
all_y_values = np.concatenate(y_data_list)
y_min, y_max = 0, all_y_values.max()  # Start from 0 since all are absolute values
y_padding = y_max * 0.05
ax.set_ylim(y_min, y_max + y_padding)

# Hide top and right spines
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_color('#333333')
ax.spines['bottom'].set_color('#333333')

# Tick styling (larger)
ax.tick_params(axis='both', labelsize=13, colors='#333333')

# =========================================
# 6. Labels and Text
# =========================================
# Customize axes (increase label font size)
ax.set_xlabel('Glucose Uptake Rate (mmol/gDW/h)', fontsize=16, color='#333333')
ax.set_ylabel('Flux Value (Absolute, mmol/gDW/h)', fontsize=16, color='#333333')
# Remove title to match dose_response_curve style
# ax.set_title('Flux Sensitivity to Glucose Uptake Rate', fontsize=28, fontweight='bold', pad=20)

# =========================================
# 7. Grid and Legend
# =========================================
# Add grid so that each x tick (including "gaps") has a visible dashed grid line
ax.grid(True, alpha=0.3, linestyle='--')

# Add annotation for default condition (if exists, before legend)
default_glucose = 10.0
if default_glucose in x_data:
    ax.axvline(x=default_glucose, color='red', linestyle='--', linewidth=2, alpha=0.5)

# Legend positioned on the right side, outside the plot area
# Use bbox_to_anchor to place it in the right margin (matching dose_response_curve style: fontsize=9)
ax.legend(loc='center left', bbox_to_anchor=(1.02, 0.5), fontsize=9, framealpha=0.9)

# =========================================
# 8. Adjust Layout and Save
# =========================================
# Adjust subplot parameters: leave right margin for legend
# right=0.75 means plot takes 75% of width, leaving 25% for legend
plt.subplots_adjust(left=0.1, right=0.75, top=0.92, bottom=0.12)

# Save to BioLLM/FluxShowCase/FBA directory
output_dir = Path(__file__).parent
output_path = output_dir / "fba_flux_sensitivity_lines.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\n✓ Saved: {output_path}")
plt.close()
