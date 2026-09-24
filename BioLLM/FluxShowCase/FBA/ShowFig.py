import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path

# =========================================
# 1. Load FBA Results Data
# =========================================
def load_fba_data():
    """Load FBA flux distribution data."""
    script_dir = Path(__file__).parent
    data_file = script_dir / "test_results" / "COBRA_FBA_001" / "07_experiment_outputs" / "flux_distribution.csv"
    
    if not data_file.exists():
        raise FileNotFoundError(f"Data file not found: {data_file}")
    
    flux_df = pd.read_csv(data_file)
    return flux_df

# =========================================
# 2. Prepare the Data (Top 8 Fluxes)
# =========================================
# Load FBA data
flux_df = load_fba_data()

# Calculate absolute flux values
flux_df = flux_df.copy()
flux_df['Abs_Flux'] = flux_df['Flux_Value'].abs()

# Get top 8 reactions by absolute flux
top8 = flux_df.nlargest(8, 'Abs_Flux').copy()
top8 = top8.sort_values('Abs_Flux', ascending=False)

# Prepare labels and values
labels = top8['Reaction_ID'].values.tolist()
values = top8['Flux_Value'].values.tolist()

print("Top 8 reactions by absolute flux:")
for i, (label, val) in enumerate(zip(labels, values)):
    print(f"  {i+1}. {label:15s}: {val:10.4f} mmol/gDW/h")

# =========================================
# 3. Set Font Properties
# =========================================
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Helvetica', 'DejaVu Sans']
# Increase font size by 30%: 12 * 1.3 = 15.6, round to 16
plt.rcParams['font.size'] = 16

# =========================================
# 4. Create Figure and Axis
# =========================================
# Slightly more compact horizontally, similar height
fig, ax = plt.subplots(figsize=(9, 6))

# =========================================
# 5. Define Colors based on value (custom pastel palette)
# =========================================
# Positive flux:  C6CEE8
# Negative flux:  E8B8D0
colors = ['#C6CEE8' if val >= 0 else '#E8B8D0' for val in values]

# =========================================
# 6. Plot the Horizontal Bars
# =========================================
# y_positions defines the vertical placement of each bar
y_positions = np.arange(len(labels))
bars = ax.barh(y_positions, values, height=0.85, color=colors, edgecolor='none')

# =========================================
# 7. Configure the Y-Axis (Right-side labels)
# =========================================
ax.set_yticks(y_positions)
ax.set_yticklabels(labels)
ax.yaxis.tick_right()
ax.invert_yaxis()  # Invert so the largest positive value is at the top

# =========================================
# 8. Configure the X-Axis
# =========================================
# Calculate appropriate x-axis range based on actual data range (not symmetric)
min_val = min(values)
max_val = max(values)

# Add padding based on data range
data_range = max_val - min_val
if data_range > 0:
    padding = data_range * 0.1  # 10% padding
else:
    padding = max(abs(min_val), abs(max_val)) * 0.1

# Set x-axis limits based on actual data range (non-symmetric to avoid empty space)
if min_val >= 0:
    # All values are positive or zero - start from 0
    x_min = 0
    x_max = max_val + padding
elif max_val <= 0:
    # All values are negative or zero - end at 0
    x_min = min_val - padding
    x_max = 0
else:
    # Mixed positive and negative values - use non-symmetric range based on actual data
    # Only extend to cover actual data range, not forced symmetry
    x_min = min_val - padding
    x_max = max_val + padding

# Set x-axis ticks (dynamic based on data range)
abs_max = max(abs(min_val), abs(max_val))
if abs_max > 20:
    tick_step = 10
elif abs_max > 10:
    tick_step = 5
else:
    tick_step = 2

x_ticks = []
x_tick_labels = []

# Generate ticks based on actual range
if x_min < 0:
    # Add negative ticks
    for i in range(0, int(abs(x_min)) + 1, tick_step):
        if i > 0:
            x_ticks.append(-i)
            x_tick_labels.append(f'-{i}')

# Add zero if it's in the range
if x_min <= 0 <= x_max:
    x_ticks.append(0)
    x_tick_labels.append('0')

# Add positive ticks
for i in range(tick_step, int(x_max) + 1, tick_step):
    x_ticks.append(i)
    x_tick_labels.append(f'{i}')

ax.set_xticks(x_ticks)
# Increase font size by 30%: 12 * 1.3 = 15.6, round to 16
ax.set_xticklabels(x_tick_labels, fontsize=16, color='#333333')
# Increase font size by 30%: 13 * 1.3 = 16.9, round to 17
ax.set_xlabel('Flux Value (mmol/gDW/h)', fontsize=17, color='#333333')
ax.set_xlim(x_min, x_max)

# =========================================
# 9. Add Data Text Labels inside/near the bars
# =========================================
# Calculate data range for text positioning
data_range_for_text = max_val - min_val
text_offset = data_range_for_text * 0.03 if data_range_for_text > 0 else abs(max_val) * 0.03

for i, val in enumerate(values):
    if val > 0:
        # For positive values: place text slightly to the left of the bar's end
        # Increase font size by 30%: 13 * 1.3 = 16.9, round to 17
        ax.text(val - text_offset, i, f'{val:.2f}',
                va='center', ha='right', color='black', fontsize=17)
    else:
        # For negative values: place text slightly to the right of the bar's end
        # Increase font size by 30%: 13 * 1.3 = 16.9, round to 17
        ax.text(val + text_offset, i, f'{val:.2f}',
                va='center', ha='left', color='black', fontsize=17)

# =========================================
# 10. Add the Title
# =========================================
# Remove title to match dose_response_curve style (no title)
# plt.title(
#     'Top 8 Flux Values in FBA Solution', 
#     loc='left', 
#     fontsize=14, 
#     fontweight='bold', 
#     pad=10
# )

# =========================================
# 11. Frame Styling
# =========================================
# Ensure the box/frame is visible but with a subtle border color to match the image
for spine in ax.spines.values():
    spine.set_visible(True)
    spine.set_color('#333333')
    spine.set_linewidth(1.0)

# Add a vertical line at x=0 only if there are both positive and negative values
if min_val < 0 < max_val:
    ax.axvline(x=0, color='#333333', linewidth=1.0)

# =========================================
# 12. Adjust Layout and Save
# =========================================
plt.tight_layout()

# Save to BioLLM/FluxShowCase/FBA directory
output_dir = Path(__file__).parent
output_path = output_dir / "fba_top_8_fluxes_histogram.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"\n✓ Saved: {output_path}")
plt.close()
