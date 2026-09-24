#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FBA Results Visualization Script

This script visualizes Flux Balance Analysis (FBA) results from COBRA_FBA_001.
It generates 4 types of visualizations:
1. Escher Map - Model structure (without flux data)
2. Escher Map - FBA flux distribution (with flux data)
3. Grouped histogram - Top 8 flux values
4. Line plot - Multiple fluxes vs glucose constraint

Usage:
    python BioLLM/FluxShowCase/FBA/visualize_fba_results.py

Author: BioLLM Team
Date: 2024
"""

import os
import sys
import json
import pandas as pd
import numpy as np
import cobra
import warnings
from pathlib import Path
from typing import Dict, Optional, List
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
# Set font to Times New Roman for all plots
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.serif'] = ['Times New Roman']
import seaborn as sns

warnings.filterwarnings('ignore')

# Add project root to path
script_dir = Path(__file__).parent.absolute()
project_root = script_dir.parent.parent.parent
sys.path.insert(0, str(project_root))

# Import escher if available
try:
    import escher
    ESCHER_AVAILABLE = True
except ImportError:
    ESCHER_AVAILABLE = False
    print("Warning: escher library not available. Escher maps will not be generated.")
    print("Install with: pip install escher")

# =============================================================================
# CONFIGURATION
# =============================================================================

# Input data paths
TEST_RESULTS_DIR = script_dir / "test_results" / "COBRA_FBA_001" / "07_experiment_outputs"
FLUX_DISTRIBUTION_CSV = TEST_RESULTS_DIR / "flux_distribution.csv"
DETAILED_FLUX_RESULTS_CSV = TEST_RESULTS_DIR / "detailed_flux_results.csv"
SENSITIVITY_ANALYSIS_CSV = TEST_RESULTS_DIR / "sensitivity_analysis.csv"

# Model file path
def find_model_file() -> str:
    """Find the model file in downloads directory."""
    downloads_dir = project_root / "downloads"
    possible_names = [
        "e_coli_core.mat",
        "E_coli_Core.mat",
        "e_coli_core.xml",
        "E_coli_Core.xml"
    ]
    
    for name in possible_names:
        model_path = downloads_dir / name
        if model_path.exists():
            return str(model_path)
    
    raise FileNotFoundError(f"Model file not found in {downloads_dir}")

MODEL_PATH = find_model_file()

# Escher map configuration
ESCHER_MAP_PATH = script_dir.parent / "e_coli_core.Core metabolism.json"
ESCHER_MAP_NAME = "e_coli_core.Core metabolism"
MODEL_NAME = "E_coli_Core"

# Output directory
OUTPUT_DIR = script_dir

# Visualization settings
FIGURE_SIZE = (16, 10)
DPI = 300  # Ensure DPI >= 300 (example image has ~300 DPI)
sns.set_style("whitegrid")
plt.rcParams['figure.dpi'] = DPI
plt.rcParams['savefig.dpi'] = DPI

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def load_model(model_path: str) -> cobra.Model:
    """Load metabolic model from file."""
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")
    
    file_ext = Path(model_path).suffix.lower()
    
    try:
        if file_ext == '.xml' or file_ext == '.sbml':
            model = cobra.io.read_sbml_model(model_path)
        elif file_ext == '.json':
            model = cobra.io.load_json_model(model_path)
        elif file_ext == '.mat':
            model = cobra.io.load_matlab_model(model_path)
        else:
            model = cobra.io.load_model(model_path)
        
        print(f"✓ Loaded model: {model.id}")
        print(f"  Reactions: {len(model.reactions)}")
        print(f"  Metabolites: {len(model.metabolites)}")
        
        return model
        
    except Exception as e:
        raise RuntimeError(f"Failed to load model: {e}")


def find_escher_map(map_name: str, model_name: str, custom_map_path: Optional[Path] = None) -> Optional[str]:
    """Find Escher map file."""
    # Priority 1: Custom map path
    if custom_map_path and custom_map_path.exists():
        return str(custom_map_path)
    
    # Priority 2: Check in FluxShowCase directory
    script_dir = Path(__file__).parent.absolute()
    possible_paths = [
        script_dir.parent / f"{map_name}.json",
        script_dir.parent / "escher_maps" / f"{map_name}.json",
    ]
    
    for path in possible_paths:
        if path.exists():
            return str(path)
    
    return None


def generate_model_structure_map(model: cobra.Model, 
                                 output_path: str,
                                 escher_map_path: Optional[str] = None,
                                 map_name: Optional[str] = None) -> str:
    """
    Generate Escher Map showing model structure without flux data.
    
    Args:
        model: COBRA model object
        output_path: Path to save HTML file
        escher_map_path: Path to local Escher map file (optional)
        map_name: Name of Escher map to fetch online (optional)
    
    Returns:
        Path to generated HTML file
    """
    if not ESCHER_AVAILABLE:
        raise ImportError("escher library is required. Install with: pip install escher")
    
    print("\n" + "=" * 70)
    print("Generating Model Structure Map (without flux data)...")
    print("=" * 70)
    
    # Handle SSL verification for Escher server access
    import ssl
    import urllib.request
    
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    original_urlopen = urllib.request.urlopen
    def unverified_urlopen(*args, **kwargs):
        if 'context' not in kwargs:
            kwargs['context'] = ssl_context
        return original_urlopen(*args, **kwargs)
    
    try:
        urllib.request.urlopen = unverified_urlopen
        
        print(f"  Creating Escher Builder (model structure only)...")
        print(f"    Model: {model.id}")
        
        # Create builder WITHOUT reaction_data to show structure only
        if map_name:
            print(f"    Map name: {map_name}")
            try:
                builder = escher.Builder(
                    model=model,
                    map_name=map_name  # No reaction_data - structure only
                )
                print(f"    ✓ Builder created with map_name")
            except Exception as e:
                print(f"    ⚠️  Failed to use map_name ({e}), trying local map...")
                if escher_map_path and os.path.exists(escher_map_path):
                    builder = escher.Builder(
                        model=model,
                        map_json=escher_map_path
                    )
                    print(f"    ✓ Builder created with local map file")
                else:
                    builder = escher.Builder(model=model)
                    print(f"    ✓ Builder created (model-only)")
        elif escher_map_path and os.path.exists(escher_map_path):
            print(f"    Using local map file: {escher_map_path}")
            builder = escher.Builder(
                model=model,
                map_json=escher_map_path
            )
            print(f"    ✓ Builder created with local map file")
        else:
            print(f"    Using model-only (no predefined map)")
            builder = escher.Builder(model=model)
            print(f"    ✓ Builder created (model-only)")
        
        # Configure builder
        builder.title = f"Metabolic Model Structure - {model.id}"
        
        # Save HTML file
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        print(f"  Saving HTML file...")
        
        try:
            import inspect
            sig = inspect.signature(builder.save_html)
            if 'embed_data' in sig.parameters:
                builder.save_html(output_path, embed_data=True)
            else:
                builder.save_html(output_path)
        except Exception as e:
            print(f"    ⚠️  Error saving HTML: {e}")
            builder.save_html(output_path)
        
        print(f"✓ Model structure map saved to: {output_path}")
        return output_path
        
    finally:
        urllib.request.urlopen = original_urlopen


def generate_flux_distribution_map(model: cobra.Model,
                                   flux_dict: Dict[str, float],
                                   output_path: str,
                                   escher_map_path: Optional[str] = None,
                                   map_name: Optional[str] = None) -> str:
    """
    Generate Escher Map showing FBA flux distribution.
    
    Args:
        model: COBRA model object
        flux_dict: Dictionary mapping reaction IDs to flux values
        output_path: Path to save HTML file
        escher_map_path: Path to local Escher map file (optional)
        map_name: Name of Escher map to fetch online (optional)
    
    Returns:
        Path to generated HTML file
    """
    if not ESCHER_AVAILABLE:
        raise ImportError("escher library is required. Install with: pip install escher")
    
    print("\n" + "=" * 70)
    print("Generating FBA Flux Distribution Map...")
    print("=" * 70)
    
    # Handle SSL verification
    import ssl
    import urllib.request
    
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    original_urlopen = urllib.request.urlopen
    def unverified_urlopen(*args, **kwargs):
        if 'context' not in kwargs:
            kwargs['context'] = ssl_context
        return original_urlopen(*args, **kwargs)
    
    try:
        urllib.request.urlopen = unverified_urlopen
        
        print(f"  Creating Escher Builder with flux data...")
        print(f"    Model: {model.id}")
        print(f"    Reactions with flux data: {len(flux_dict)}")
        
        # Create builder WITH reaction_data to show flux distribution
        if map_name:
            print(f"    Map name: {map_name}")
            try:
                builder = escher.Builder(
                    model=model,
                    map_name=map_name,
                    reaction_data=flux_dict  # Include flux data
                )
                print(f"    ✓ Builder created with map_name and flux data")
            except Exception as e:
                print(f"    ⚠️  Failed to use map_name ({e}), trying local map...")
                if escher_map_path and os.path.exists(escher_map_path):
                    builder = escher.Builder(
                        model=model,
                        map_json=escher_map_path,
                        reaction_data=flux_dict
                    )
                    print(f"    ✓ Builder created with local map and flux data")
                else:
                    builder = escher.Builder(
                        model=model,
                        reaction_data=flux_dict
                    )
                    print(f"    ✓ Builder created (model-only with flux data)")
        elif escher_map_path and os.path.exists(escher_map_path):
            print(f"    Using local map file: {escher_map_path}")
            try:
                import json
                with open(escher_map_path, 'r') as f:
                    map_file_data = json.load(f)
                
                if isinstance(map_file_data, list) and len(map_file_data) >= 2:
                    map_data_dict = map_file_data[1]
                elif isinstance(map_file_data, dict):
                    map_data_dict = map_file_data
                else:
                    map_data_dict = escher_map_path
                
                builder = escher.Builder(
                    model=model,
                    map_json=map_data_dict,
                    reaction_data=flux_dict
                )
                print(f"    ✓ Builder created with local map and flux data")
            except Exception as e:
                print(f"    ⚠️  Error loading map ({e}), using file path...")
                builder = escher.Builder(
                    model=model,
                    map_json=escher_map_path,
                    reaction_data=flux_dict
                )
        else:
            print(f"    Using model-only (no predefined map)")
            builder = escher.Builder(
                model=model,
                reaction_data=flux_dict
            )
            print(f"    ✓ Builder created (model-only with flux data)")
        
        # Configure builder
        builder.title = f"FBA Flux Distribution - {model.id}"
        builder.reaction_data = flux_dict
        
        # Save HTML file
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        print(f"  Saving HTML file...")
        
        try:
            import inspect
            sig = inspect.signature(builder.save_html)
            if 'embed_data' in sig.parameters:
                builder.save_html(output_path, embed_data=True)
            else:
                builder.save_html(output_path)
        except Exception as e:
            print(f"    ⚠️  Error saving HTML: {e}")
            builder.save_html(output_path)
        
        print(f"✓ Flux distribution map saved to: {output_path}")
        return output_path
        
    finally:
        urllib.request.urlopen = original_urlopen


def plot_top_fluxes_histogram(flux_df: pd.DataFrame, output_path: str) -> str:
    """
    Generate grouped histogram showing Top 8 flux values.
    
    Args:
        flux_df: DataFrame with columns Reaction_ID, Reaction_Name, Flux_Value
        output_path: Path to save PNG file
    
    Returns:
        Path to generated PNG file
    """
    print("\n" + "=" * 70)
    print("Generating Top 8 Fluxes Histogram...")
    print("=" * 70)
    
    # Calculate absolute flux values
    flux_df = flux_df.copy()
    flux_df['Abs_Flux'] = flux_df['Flux_Value'].abs()
    
    # Get top 8 reactions by absolute flux
    top8 = flux_df.nlargest(8, 'Abs_Flux').copy()
    top8 = top8.sort_values('Abs_Flux', ascending=False)
    
    print(f"  Top 8 reactions by absolute flux:")
    for idx, row in top8.iterrows():
        print(f"    {row['Reaction_ID']:15s}: {row['Flux_Value']:10.4f} mmol/gDW/h")
    
    # Prepare data for plotting
    reactions = top8['Reaction_ID'].values
    flux_values = top8['Flux_Value'].values
    reaction_names = top8['Reaction_Name'].values
    
    # Create figure
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Create color map: positive = steelblue, negative = lightcoral (consistent with reference style)
    colors = ['steelblue' if v >= 0 else 'lightcoral' for v in flux_values]
    
    # Create bars
    bars = ax.bar(range(len(reactions)), flux_values, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
    
    # Add value labels on bars (horizontal, larger font)
    for i, (bar, val) in enumerate(zip(bars, flux_values)):
        height = bar.get_height()
        if abs(height) > 0.001:
            # Add spacing between label and bar top
            y_offset = abs(height) * 0.01 if height >= 0 else -abs(height) * 0.01
            ax.text(bar.get_x() + bar.get_width()/2., height + y_offset,
                   f'{val:.1f}',
                   ha='center', va='bottom' if height >= 0 else 'top',
                   fontsize=20, fontweight='bold')
    
    # Customize axes (large fonts for readability)
    ax.set_xlabel('Reaction', fontsize=24, fontweight='bold')
    ax.set_ylabel('Flux Value (mmol/gDW/h)', fontsize=24, fontweight='bold')
    ax.set_title('Top 8 Flux Values in FBA Solution', fontsize=28, fontweight='bold', pad=20)
    ax.set_xticks(range(len(reactions)))
    ax.set_xticklabels(reactions, rotation=45, ha='right', fontsize=20)
    ax.tick_params(axis='y', labelsize=20)
    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax.grid(True, alpha=0.3, axis='y')
    
    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='steelblue', alpha=0.7, label='Positive Flux (Forward)'),
        Patch(facecolor='lightcoral', alpha=0.7, label='Negative Flux (Reverse)')
    ]
    ax.legend(handles=legend_elements, loc='best', fontsize=20)
    
    # Increase top margin to accommodate value labels
    # Set y-axis limit to accommodate labels (add 15% space above max value)
    if flux_values and len(flux_values) > 0:
        flux_array = np.array(flux_values)
        max_val = np.max(np.abs(flux_array))
        if max_val > 0:
            min_val = np.min(flux_array)
            ax.set_ylim(bottom=-max_val * 1.15 if min_val < 0 else None,
                       top=max_val * 1.15)
    plt.subplots_adjust(top=0.88)
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.savefig(output_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    
    print(f"✓ Histogram saved to: {output_path}")
    return output_path


def plot_flux_sensitivity_lines(detailed_df: pd.DataFrame, output_path: str) -> str:
    """
    Generate line plot showing multiple fluxes vs glucose constraint.
    
    Args:
        detailed_df: DataFrame with glucose_Rate and multiple flux columns
        output_path: Path to save PNG file
    
    Returns:
        Path to generated PNG file
    """
    print("\n" + "=" * 70)
    print("Generating Flux Sensitivity Line Plot...")
    print("=" * 70)
    
    # Select flux columns (exclude glucose_Rate and Growth_Rate)
    flux_columns = [col for col in detailed_df.columns 
                   if col not in ['glucose_Rate', 'Growth_Rate', 'Glucose_Rate']]
    
    # Filter out columns with all zeros
    flux_columns = [col for col in flux_columns if detailed_df[col].abs().sum() > 0.001]
    
    print(f"  Plotting {len(flux_columns)} flux variables:")
    for col in flux_columns:
        print(f"    - {col}")
    
    if len(flux_columns) == 0:
        print("  ⚠️  No flux columns found to plot")
        return None
    
    # Create figure
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Get glucose rates
    x_data = detailed_df['glucose_Rate'].values if 'glucose_Rate' in detailed_df.columns else detailed_df['Glucose_Rate'].values
    
    # Define color palette (consistent with reference style)
    colors = plt.cm.tab10(np.linspace(0, 1, len(flux_columns)))
    
    # Plot each flux
    for i, col in enumerate(flux_columns):
        y_data = detailed_df[col].values
        ax.plot(x_data, y_data, marker='o', linewidth=2.5, markersize=8,
                label=col, color=colors[i], alpha=0.8, markeredgecolor='black', markeredgewidth=1.5)
    
    # Customize axes (large fonts for readability)
    ax.set_xlabel('Glucose Uptake Rate (mmol/gDW/h)', fontsize=24, fontweight='bold')
    ax.set_ylabel('Flux Value (mmol/gDW/h)', fontsize=24, fontweight='bold')
    ax.set_title('Flux Sensitivity to Glucose Uptake Rate', fontsize=28, fontweight='bold', pad=20)
    ax.tick_params(axis='both', labelsize=20)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='best', fontsize=20)
    
    # Add annotation for default condition
    default_glucose = 10.0
    if default_glucose in x_data:
        ax.axvline(x=default_glucose, color='red', linestyle='--', linewidth=2, alpha=0.5, label='Default condition')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    
    print(f"✓ Line plot saved to: {output_path}")
    return output_path


# =============================================================================
# MAIN WORKFLOW
# =============================================================================

def main():
    """Main function to generate all FBA visualizations."""
    print("=" * 70)
    print("FBA Results Visualization")
    print("=" * 70)
    print(f"\nInput data directory: {TEST_RESULTS_DIR}")
    print(f"Output directory: {OUTPUT_DIR}")
    
    # Step 1: Load data files
    print("\n" + "=" * 70)
    print("Step 1: Loading data files...")
    print("=" * 70)
    
    if not FLUX_DISTRIBUTION_CSV.exists():
        raise FileNotFoundError(f"Flux distribution CSV not found: {FLUX_DISTRIBUTION_CSV}")
    
    flux_df = pd.read_csv(FLUX_DISTRIBUTION_CSV)
    print(f"✓ Loaded flux distribution: {len(flux_df)} reactions")
    
    if DETAILED_FLUX_RESULTS_CSV.exists():
        detailed_df = pd.read_csv(DETAILED_FLUX_RESULTS_CSV)
        print(f"✓ Loaded detailed flux results: {len(detailed_df)} data points")
    else:
        print(f"⚠️  Detailed flux results not found: {DETAILED_FLUX_RESULTS_CSV}")
        detailed_df = None
    
    # Step 2: Load model
    print("\n" + "=" * 70)
    print("Step 2: Loading metabolic model...")
    print("=" * 70)
    
    model = load_model(MODEL_PATH)
    
    # Step 3: Find Escher map
    print("\n" + "=" * 70)
    print("Step 3: Locating Escher map...")
    print("=" * 70)
    
    escher_map_path = find_escher_map(ESCHER_MAP_NAME, MODEL_NAME, ESCHER_MAP_PATH)
    if escher_map_path:
        print(f"✓ Found Escher map: {escher_map_path}")
    else:
        print(f"⚠️  Escher map not found locally, will try online fetch")
    
    # Step 4: Generate visualizations
    print("\n" + "=" * 70)
    print("Step 4: Generating visualizations...")
    print("=" * 70)
    
    generated_files = []
    
    # 4.1: Model structure map (without flux data)
    if ESCHER_AVAILABLE:
        try:
            output_path = OUTPUT_DIR / "fba_model_structure_map.html"
            generate_model_structure_map(
                model=model,
                output_path=str(output_path),
                escher_map_path=escher_map_path,
                map_name=ESCHER_MAP_NAME
            )
            generated_files.append(output_path)
        except Exception as e:
            print(f"⚠️  Error generating model structure map: {e}")
    
    # 4.2: Flux distribution map (with flux data)
    if ESCHER_AVAILABLE:
        try:
            # Create flux dictionary
            flux_dict = {}
            for _, row in flux_df.iterrows():
                reaction_id = str(row['Reaction_ID'])
                flux_value = float(row['Flux_Value'])
                flux_dict[reaction_id] = flux_value
            
            output_path = OUTPUT_DIR / "fba_flux_distribution_map.html"
            generate_flux_distribution_map(
                model=model,
                flux_dict=flux_dict,
                output_path=str(output_path),
                escher_map_path=escher_map_path,
                map_name=ESCHER_MAP_NAME
            )
            generated_files.append(output_path)
        except Exception as e:
            print(f"⚠️  Error generating flux distribution map: {e}")
    
    # 4.3: Top 8 fluxes histogram
    try:
        output_path = OUTPUT_DIR / "fba_top_8_fluxes_histogram.png"
        plot_top_fluxes_histogram(flux_df, str(output_path))
        generated_files.append(output_path)
    except Exception as e:
        print(f"⚠️  Error generating histogram: {e}")
        import traceback
        traceback.print_exc()
    
    # 4.4: Flux sensitivity line plot
    if detailed_df is not None:
        try:
            output_path = OUTPUT_DIR / "fba_flux_sensitivity_lines.png"
            plot_flux_sensitivity_lines(detailed_df, str(output_path))
            generated_files.append(output_path)
        except Exception as e:
            print(f"⚠️  Error generating line plot: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("⚠️  Skipping flux sensitivity plot (data not available)")
    
    # Summary
    print("\n" + "=" * 70)
    print("✓ SUCCESS: FBA visualization completed!")
    print("=" * 70)
    print(f"\nGenerated {len(generated_files)} files:")
    for file_path in generated_files:
        if file_path.exists():
            size = file_path.stat().st_size
            print(f"  ✓ {file_path.name} ({size:,} bytes)")
        else:
            print(f"  ✗ {file_path.name} (not found)")
    
    print(f"\nAll files saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n✗ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
