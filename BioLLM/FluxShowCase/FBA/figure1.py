#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Figure 1: Flux Sensitivity Line Plots

This script generates 6 line plots showing flux changes vs condition (glucose uptake rate):
- 3 plots for positive fluxes (blue shades)
- 3 plots for negative fluxes (red shades)

Each plot shows a single line with a colored circle on the left side
(mimicking the reference diagram style).

Plus a four-bar histogram showing final steady-state flux values.

Data source: detailed_flux_results.csv (glucose sensitivity scan) + additional FBA calculations
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import warnings
import sys
import json
warnings.filterwarnings('ignore')

# Try to import cobra
try:
 import cobra
 COBRA_AVAILABLE = True
except ImportError:
 COBRA_AVAILABLE = False
 print("Warning: cobra not available. Will use existing data only.")

# Configuration
SCRIPT_DIR = Path(__file__).parent.absolute()
PROJECT_ROOT = SCRIPT_DIR.parent.parent.parent
DATA_DIR = SCRIPT_DIR / "test_results" / "COBRA_FBA_001" / "07_experiment_outputs"
DETAILED_FLUX_CSV = DATA_DIR / "detailed_flux_results.csv"
FLUX_DISTRIBUTION_CSV = DATA_DIR / "flux_distribution.csv"
EXPERIMENT_RESULT_JSON = SCRIPT_DIR / "test_results" / "COBRA_FBA_001" / "05_experiment_result.json"
OUTPUT_DIR = SCRIPT_DIR

# Color schemes (3 shades with good gradient)
BLUE_SHADES = ['#001f4d', '#2d5aa0', '#6ba3e8'] # Dark to light blue for positive fluxes
RED_SHADES = ['#5a0000', '#b91c1c', '#ff6b6b'] # Dark to light red for negative fluxes

# Plot style (minimal, no text, clean background)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Helvetica', 'DejaVu Sans']
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'


def load_flux_data():
 """Load flux data from CSV files."""
 detailed_df = pd.read_csv(DETAILED_FLUX_CSV)
 flux_df = pd.read_csv(FLUX_DISTRIBUTION_CSV)
 return detailed_df, flux_df


def run_additional_fba_calculations(glucose_rates, target_reactions):
 """
 Run additional FBA calculations for target reactions at different glucose rates.
 
 Args:
 glucose_rates: List of glucose uptake rates to test
 target_reactions: List of reaction IDs to track
 
 Returns:
 DataFrame with columns: glucose_Rate, Growth_Rate, and one column per target_reaction
 """
 if not COBRA_AVAILABLE:
 print("⚠️ COBRApy not available, skipping additional FBA calculations")
 return None
 
 # Load model path from experiment result
 model_path = None
 if EXPERIMENT_RESULT_JSON.exists():
 try:
 with open(EXPERIMENT_RESULT_JSON, 'r') as f:
 result_data = json.load(f)
 model_path = result_data.get('model_location')
 except Exception as e:
 print(f"⚠️ Could not read experiment result JSON: {e}")
 
 if not model_path or not Path(model_path).exists():
 # Try to find model in downloads
 downloads_dir = PROJECT_ROOT / "downloads"
 possible_names = ["e_coli_core.mat", "E_coli_Core.mat"]
 for name in possible_names:
 candidate = downloads_dir / name
 if candidate.exists():
 model_path = str(candidate)
 break
 
 if not model_path or not Path(model_path).exists():
 print("⚠️ Model file not found, skipping additional FBA calculations")
 return None
 
 print(f"\nRunning additional FBA calculations with model: {model_path}")
 print(f" Testing {len(glucose_rates)} glucose rates")
 print(f" Tracking {len(target_reactions)} reactions: {target_reactions}")
 
 try:
 # Load model
 model = cobra.io.load_matlab_model(model_path)
 
 # Get glucose and oxygen exchange reactions
 try:
 glucose_rxn = model.reactions.get_by_id('EX_glc__D_e')
 except KeyError:
 print("⚠️ EX_glc__D_e not found in model")
 return None
 
 try:
 oxygen_rxn = model.reactions.get_by_id('EX_o2_e')
 except KeyError:
 oxygen_rxn = None
 print("⚠️ EX_o2_e not found, using default oxygen constraint")
 
 # Store original bounds
 original_glucose_bound = glucose_rxn.lower_bound
 original_oxygen_bound = oxygen_rxn.lower_bound if oxygen_rxn else None
 
 # Set oxygen constraint (aerobic)
 if oxygen_rxn:
 oxygen_rxn.lower_bound = -20.0
 
 # Run FBA for each glucose rate
 results = []
 for glucose_rate in glucose_rates:
 # Set glucose uptake
 glucose_rxn.lower_bound = -glucose_rate
 
 # Optimize
 solution = model.optimize()
 
 if solution.status == 'optimal':
 row_data = {
 'glucose_Rate': glucose_rate,
 'Growth_Rate': solution.objective_value
 }
 
 # Get fluxes for target reactions
 for rxn_id in target_reactions:
 try:
 rxn = model.reactions.get_by_id(rxn_id)
 flux_value = solution.fluxes[rxn_id]
 row_data[rxn_id] = flux_value
 except KeyError:
 row_data[rxn_id] = 0.0
 
 results.append(row_data)
 else:
 print(f"⚠️ FBA failed for glucose_rate={glucose_rate}, status={solution.status}")
 
 # Restore original bounds
 glucose_rxn.lower_bound = original_glucose_bound
 if oxygen_rxn and original_oxygen_bound is not None:
 oxygen_rxn.lower_bound = original_oxygen_bound
 
 if results:
 df = pd.DataFrame(results)
 print(f"✓ Successfully computed {len(results)} FBA solutions")
 return df
 else:
 print("⚠️ No successful FBA solutions")
 return None
 
 except Exception as e:
 print(f"⚠️ Error running FBA calculations: {e}")
 import traceback
 traceback.print_exc()
 return None


def select_top_fluxes(detailed_df, flux_df, additional_fba_df=None):
 """
 Select top 3 positive and top 3 negative fluxes.
 
 Strategy:
 1. Use fluxes available in detailed_flux_results.csv (with sensitivity data)
 2. If additional FBA data available, merge it
 3. Select the ones with largest absolute flux values
 """
 # Get condition column (x-axis)
 condition_col = 'glucose_Rate' if 'glucose_Rate' in detailed_df.columns else 'Glucose_Rate'
 
 # Merge additional FBA data if available
 if additional_fba_df is not None and len(additional_fba_df) > 0:
 # Merge on glucose_Rate
 detailed_df = pd.merge(detailed_df, additional_fba_df, on='glucose_Rate', how='outer', suffixes=('', '_new'))
 # For overlapping columns, prefer new data
 for col in additional_fba_df.columns:
 if col != 'glucose_Rate' and col != 'Growth_Rate':
 if col in detailed_df.columns and f'{col}_new' in detailed_df.columns:
 detailed_df[col] = detailed_df[f'{col}_new'].fillna(detailed_df[col])
 detailed_df = detailed_df.drop(columns=[f'{col}_new'])
 # Sort by glucose_Rate
 detailed_df = detailed_df.sort_values(condition_col).reset_index(drop=True)
 
 x_data = detailed_df[condition_col].values
 
 # Available flux columns in detailed_flux_results.csv (excluding condition and growth rate)
 available_flux_cols = [c for c in detailed_df.columns 
 if c not in [condition_col, 'Growth_Rate', 'Glucose_Rate', 'glucose_Rate']]
 
 # Get top positive and negative fluxes from flux_distribution.csv
 top_pos_fluxes = flux_df[flux_df['Flux_Value'] > 0].nlargest(15, 'Flux_Value')
 top_neg_fluxes = flux_df[flux_df['Flux_Value'] < 0].nsmallest(15, 'Flux_Value')
 
 # Select positive fluxes (prioritize those with sensitivity data)
 positive_fluxes = []
 positive_labels = []
 
 # First, try to find fluxes in detailed_flux_results.csv
 for _, row in top_pos_fluxes.iterrows():
 flux_id = row['Reaction_ID']
 # Check if this flux exists in detailed_flux_results.csv (exact match or similar)
 for col in available_flux_cols:
 if flux_id == col or flux_id in col or col in flux_id:
 if col not in positive_fluxes:
 # Check if we have data for this flux
 if col in detailed_df.columns and detailed_df[col].notna().any():
 max_val = detailed_df[col].max()
 if max_val > 0: # Ensure it's positive
 positive_fluxes.append(col)
 positive_labels.append(flux_id)
 if len(positive_fluxes) >= 3:
 break
 if len(positive_fluxes) >= 3:
 break
 
 # If not enough, use available positive columns from detailed_flux_results.csv
 for col in available_flux_cols:
 if col not in positive_fluxes:
 if col in detailed_df.columns and detailed_df[col].notna().any():
 max_val = detailed_df[col].max()
 if max_val > 0: # Ensure it's positive
 positive_fluxes.append(col)
 # Try to find matching reaction ID
 matching_id = None
 for _, row in top_pos_fluxes.iterrows():
 if row['Reaction_ID'] == col or row['Reaction_ID'] in col or col in row['Reaction_ID']:
 matching_id = row['Reaction_ID']
 break
 positive_labels.append(matching_id if matching_id else col)
 if len(positive_fluxes) >= 3:
 break
 
 # Select negative fluxes (prioritize those with sensitivity data)
 negative_fluxes = []
 negative_labels = []
 
 for _, row in top_neg_fluxes.iterrows():
 flux_id = row['Reaction_ID']
 for col in available_flux_cols:
 if flux_id == col or flux_id in col or col in flux_id:
 if col not in negative_fluxes:
 # Check if we have data for this flux
 if col in detailed_df.columns and detailed_df[col].notna().any():
 min_val = detailed_df[col].min()
 if min_val < 0: # Ensure it's negative
 negative_fluxes.append(col)
 negative_labels.append(flux_id)
 if len(negative_fluxes) >= 3:
 break
 if len(negative_fluxes) >= 3:
 break
 
 # If not enough, use available negative columns from detailed_flux_results.csv
 for col in available_flux_cols:
 if col not in negative_fluxes:
 if col in detailed_df.columns and detailed_df[col].notna().any():
 min_val = detailed_df[col].min()
 if min_val < 0: # Ensure it's negative
 negative_fluxes.append(col)
 matching_id = None
 for _, row in top_neg_fluxes.iterrows():
 if row['Reaction_ID'] == col or row['Reaction_ID'] in col or col in row['Reaction_ID']:
 matching_id = row['Reaction_ID']
 break
 negative_labels.append(matching_id if matching_id else col)
 if len(negative_fluxes) >= 3:
 break
 
 return positive_fluxes, positive_labels, negative_fluxes, negative_labels, x_data, detailed_df


def plot_single_flux_line(x_data, flux_data, color, output_path):
 """
 Plot a single flux line mimicking reference diagram style.
 
 Args:
 x_data: Condition values (glucose uptake rates)
 flux_data: Flux value array (single array)
 color: Color for the line
 output_path: Output file path
 """
 # 5:2 aspect ratio
 fig, ax = plt.subplots(figsize=(7.5, 3), dpi=300)
 fig.patch.set_facecolor('white')
 ax.set_facecolor('white')
 
 # Remove all spines except left and bottom
 ax.spines['top'].set_visible(False)
 ax.spines['right'].set_visible(False)
 ax.spines['left'].set_linewidth(7.0) # Thicker axis
 ax.spines['bottom'].set_linewidth(7.0) # Thicker axis
 
 # Plot single line (thicker)
 ax.plot(x_data, flux_data, color=color, linewidth=8.0, alpha=0.8)
 
 # Add vertical dashed line (threshold marker, like in reference diagram)
 # Position at middle of x-axis range
 x_mid = (x_data.min() + x_data.max()) / 2
 ax.axvline(x=x_mid, color='gray', linestyle='--', linewidth=4.0, alpha=0.5)
 
 # Set axis limits (data range with padding for arrows)
 x_range = x_data.max() - x_data.min()
 y_range = flux_data.max() - flux_data.min()
 x_padding = x_range * 0.05
 y_padding = y_range * 0.05
 arrow_length_x = x_range * 0.08
 arrow_length_y = y_range * 0.08
 
 # Calculate axis end positions (where spine should end, before arrow)
 x_axis_end = x_data.max() + x_padding
 y_axis_end = flux_data.max() + y_padding
 x_axis_start = x_data.min() - x_padding
 y_axis_start = flux_data.min() - y_padding
 
 # Set limits to include arrow space
 ax.set_xlim(x_axis_start, x_axis_end + arrow_length_x)
 ax.set_ylim(y_axis_start, y_axis_end + arrow_length_y)
 
 # Limit spine length to end before arrow
 ax.spines['bottom'].set_bounds(x_axis_start, x_axis_end)
 ax.spines['left'].set_bounds(y_axis_start, y_axis_end)
 
 # Get axis limits after setting
 x_min, x_max = ax.get_xlim()
 y_min, y_max = ax.get_ylim()
 
 # Add arrows at axis ends (positive directions)
 # X-axis arrow (right direction) - starts at axis end
 ax.annotate('', xy=(x_axis_end + arrow_length_x, y_axis_start), xytext=(x_axis_end, y_axis_start),
 arrowprops=dict(arrowstyle='->', lw=7.0, color='black', zorder=10))
 
 # Y-axis arrow (up direction) - starts at axis end
 ax.annotate('', xy=(x_axis_start, y_axis_end + arrow_length_y), xytext=(x_axis_start, y_axis_end),
 arrowprops=dict(arrowstyle='->', lw=7.0, color='black', zorder=10))
 
 # Remove all labels and ticks (mimicking reference diagram - no text)
 ax.set_xticks([])
 ax.set_yticks([])
 ax.set_xlabel('')
 ax.set_ylabel('')
 ax.set_title('')
 
 # Remove tick marks
 ax.tick_params(axis='both', which='both', length=0)
 
 # Save figure
 plt.tight_layout()
 plt.savefig(output_path, dpi=300, bbox_inches='tight', pad_inches=0.1)
 plt.close()
 
 print(f"Saved: {output_path}")


def plot_four_bar_histogram(flux_df, pos_fluxes, neg_fluxes, pos_labels, neg_labels, output_path):
 """
 Plot a four-bar histogram showing final steady-state flux values.
 
 Args:
 flux_df: DataFrame with flux distribution
 pos_fluxes: List of positive flux column names (from detailed_flux_results)
 neg_fluxes: List of negative flux column names (from detailed_flux_results)
 pos_labels: List of positive flux reaction IDs
 neg_labels: List of negative flux reaction IDs
 output_path: Output file path
 """
 # Get flux values from flux_distribution.csv
 # Order: dark red (neg[0]), light red (neg[1]), light blue (pos[1]), dark blue (pos[0])
 flux_values = []
 colors = []
 
 def get_flux_value(reaction_id, flux_col):
 """Helper function to get flux value from flux_df."""
 flux_row = flux_df[flux_df['Reaction_ID'] == reaction_id]
 if not flux_row.empty:
 return abs(flux_row.iloc[0]['Flux_Value'])
 # Try direct match with column name
 flux_row = flux_df[flux_df['Reaction_ID'] == flux_col]
 if not flux_row.empty:
 return abs(flux_row.iloc[0]['Flux_Value'])
 return 0
 
 # Order: dark red, light red, light blue, dark blue
 # 1. dark red: neg_fluxes[0] (EX_o2_e)
 if len(neg_fluxes) > 0:
 reaction_id = neg_labels[0] if len(neg_labels) > 0 else neg_fluxes[0]
 flux_values.append(get_flux_value(reaction_id, neg_fluxes[0]))
 colors.append(RED_SHADES[0]) # dark red
 
 # 2. light red: neg_fluxes[1] (EX_glc__D_e)
 if len(neg_fluxes) > 1:
 reaction_id = neg_labels[1] if len(neg_labels) > 1 else neg_fluxes[1]
 flux_values.append(get_flux_value(reaction_id, neg_fluxes[1]))
 colors.append(RED_SHADES[1]) # light red
 
 # 3. light blue: pos_fluxes[1] (EX_co2_e)
 if len(pos_fluxes) > 1:
 reaction_id = pos_labels[1] if len(pos_labels) > 1 else pos_fluxes[1]
 flux_values.append(get_flux_value(reaction_id, pos_fluxes[1]))
 colors.append(BLUE_SHADES[1]) # light blue
 
 # 4. dark blue: pos_fluxes[0] (EX_h2o_e)
 if len(pos_fluxes) > 0:
 reaction_id = pos_labels[0] if len(pos_labels) > 0 else pos_fluxes[0]
 flux_values.append(get_flux_value(reaction_id, pos_fluxes[0]))
 colors.append(BLUE_SHADES[0]) # dark blue
 
 # Create figure (5:2 aspect ratio)
 fig, ax = plt.subplots(figsize=(7.5, 3), dpi=300)
 fig.patch.set_facecolor('white')
 ax.set_facecolor('white')
 
 # Remove all spines except left and bottom
 ax.spines['top'].set_visible(False)
 ax.spines['right'].set_visible(False)
 ax.spines['left'].set_linewidth(7.0) # Thicker axis
 ax.spines['bottom'].set_linewidth(7.0) # Thicker axis
 
 # Create bars with smaller spacing (larger width = smaller gaps)
 x_positions = np.arange(4)
 bars = ax.bar(x_positions, flux_values, color=colors, width=0.75, alpha=0.8, edgecolor='none')
 
 # Remove all labels and ticks (no text)
 ax.set_xticks([])
 ax.set_yticks([])
 ax.set_xlabel('')
 ax.set_ylabel('')
 ax.set_title('')
 
 # Remove tick marks
 ax.tick_params(axis='both', which='both', length=0)
 
 # Set y-axis to start from 0, with padding for arrows
 y_max = max(flux_values) if flux_values else 1
 y_padding = y_max * 0.05
 x_padding = 0.1
 arrow_length_x = 0.3
 arrow_length_y = y_max * 0.08
 
 # Calculate axis end positions (where spine should end, before arrow)
 x_axis_start = -0.5 - x_padding
 x_axis_end = 3.5 + x_padding
 y_axis_start = 0
 y_axis_end = y_max + y_padding
 
 # Set limits to include arrow space
 ax.set_ylim(bottom=y_axis_start, top=y_axis_end + arrow_length_y)
 ax.set_xlim(left=x_axis_start, right=x_axis_end + arrow_length_x)
 
 # Limit spine length to end before arrow
 ax.spines['bottom'].set_bounds(x_axis_start, x_axis_end)
 ax.spines['left'].set_bounds(y_axis_start, y_axis_end)
 
 # Get axis limits after setting
 x_min, x_max = ax.get_xlim()
 y_min, y_max_lim = ax.get_ylim()
 
 # Add arrows at axis ends (positive directions)
 # X-axis arrow (right direction) - starts at axis end
 ax.annotate('', xy=(x_axis_end + arrow_length_x, y_axis_start), xytext=(x_axis_end, y_axis_start),
 arrowprops=dict(arrowstyle='->', lw=7.0, color='black', zorder=10))
 
 # Y-axis arrow (up direction) - starts at axis end
 ax.annotate('', xy=(x_axis_start, y_axis_end + arrow_length_y), xytext=(x_axis_start, y_axis_end),
 arrowprops=dict(arrowstyle='->', lw=7.0, color='black', zorder=10))
 
 # Save figure
 plt.tight_layout()
 plt.savefig(output_path, dpi=300, bbox_inches='tight', pad_inches=0.1)
 plt.close()
 
 print(f"Saved: {output_path}")


def main():
 """Main function to generate 6 plots (3 positive, 3 negative) and 1 histogram."""
 print("=" * 70)
 print("Generating Figure 1: Flux Sensitivity Line Plots")
 print("=" * 70)
 
 # Load data
 print("\nLoading flux data...")
 detailed_df, flux_df = load_flux_data()
 print(f" Loaded {len(detailed_df)} condition points")
 print(f" Found {len(flux_df)} reactions in flux distribution")
 
 # Get top fluxes from flux_distribution to determine which ones to calculate
 top_pos_fluxes = flux_df[flux_df['Flux_Value'] > 0].nlargest(10, 'Flux_Value')
 top_neg_fluxes = flux_df[flux_df['Flux_Value'] < 0].nsmallest(10, 'Flux_Value')
 
 # Identify target reactions that need additional FBA calculations
 condition_col = 'glucose_Rate' if 'glucose_Rate' in detailed_df.columns else 'Glucose_Rate'
 available_flux_cols = [c for c in detailed_df.columns 
 if c not in [condition_col, 'Growth_Rate', 'Glucose_Rate', 'glucose_Rate']]
 
 target_reactions = []
 # Check which top positive fluxes are missing from available data (need 3)
 pos_count = 0
 for _, row in top_pos_fluxes.iterrows():
 if pos_count >= 3:
 break
 flux_id = row['Reaction_ID']
 found = False
 for col in available_flux_cols:
 if flux_id == col or flux_id in col or col in flux_id:
 found = True
 break
 if not found:
 target_reactions.append(flux_id)
 pos_count += 1
 
 # Check which top negative fluxes are missing from available data (need 3)
 neg_count = 0
 for _, row in top_neg_fluxes.iterrows():
 if neg_count >= 3:
 break
 flux_id = row['Reaction_ID']
 found = False
 for col in available_flux_cols:
 if flux_id == col or flux_id in col or col in flux_id:
 found = True
 break
 if not found:
 target_reactions.append(flux_id)
 neg_count += 1
 
 # Run additional FBA calculations if needed
 additional_fba_df = None
 if target_reactions and COBRA_AVAILABLE:
 glucose_rates = detailed_df[condition_col].values.tolist()
 additional_fba_df = run_additional_fba_calculations(glucose_rates, target_reactions)
 
 # Select top fluxes (now with additional data if available)
 print("\nSelecting top fluxes...")
 pos_fluxes, pos_labels, neg_fluxes, neg_labels, x_data, detailed_df = select_top_fluxes(
 detailed_df, flux_df, additional_fba_df
 )
 
 print(f"\nSelected positive fluxes: {pos_fluxes}")
 print(f" Labels: {pos_labels}")
 print(f"\nSelected negative fluxes: {neg_fluxes}")
 print(f" Labels: {neg_labels}")
 
 # Generate positive flux plots (3 plots, each with 1 line)
 print("\n" + "=" * 70)
 print("Generating positive flux plots (blue shades)...")
 print("=" * 70)
 
 for plot_idx, (flux_col, label) in enumerate(zip(pos_fluxes[:3], pos_labels[:3])):
 # Get flux data
 flux_data = detailed_df[flux_col].values
 
 # Generate output path
 output_path = OUTPUT_DIR / f"figure1_positive_flux_{plot_idx + 1}.png"
 
 # Plot (use corresponding blue shade)
 plot_single_flux_line(x_data, flux_data, BLUE_SHADES[plot_idx], output_path)
 
 # Generate negative flux plots (3 plots, each with 1 line)
 print("\n" + "=" * 70)
 print("Generating negative flux plots (red shades)...")
 print("=" * 70)
 
 for plot_idx, (flux_col, label) in enumerate(zip(neg_fluxes[:3], neg_labels[:3])):
 # Get flux data
 flux_data = detailed_df[flux_col].values
 
 # Generate output path
 output_path = OUTPUT_DIR / f"figure1_negative_flux_{plot_idx + 1}.png"
 
 # Plot (use corresponding red shade)
 plot_single_flux_line(x_data, flux_data, RED_SHADES[plot_idx], output_path)
 
 # Generate four-bar histogram
 print("\n" + "=" * 70)
 print("Generating four-bar histogram (final steady-state fluxes)...")
 print("=" * 70)
 
 histogram_path = OUTPUT_DIR / "figure1_four_bar_histogram.png"
 plot_four_bar_histogram(flux_df, pos_fluxes, neg_fluxes, pos_labels, neg_labels, histogram_path)
 
 print("\n" + "=" * 70)
 print("✓ SUCCESS: All 7 plots generated!")
 print("=" * 70)
 print(f"\nOutput directory: {OUTPUT_DIR}")
 print("\nGenerated files:")
 for i in range(1, 4):
 print(f" - figure1_positive_flux_{i}.png")
 for i in range(1, 4):
 print(f" - figure1_negative_flux_{i}.png")
 print(f" - figure1_four_bar_histogram.png")


if __name__ == "__main__":
 main()

