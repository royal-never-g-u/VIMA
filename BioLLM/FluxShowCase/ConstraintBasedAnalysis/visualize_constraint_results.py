#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Constraint-Based Analysis Visualization Script

This script:
1. Loads model from downloads/e_coli_core.mat
2. Reads experimental conditions from FBA test results
3. Sets up baseline medium conditions (glucose=10 mmol/gDW/h)
4. Runs Baseline FBA → obtains flux distribution 1
5. Applies constraint (changes glucose uptake rate, e.g., to 5 mmol/gDW/h)
6. Runs Constrained FBA → obtains flux distribution 2
7. Generates multiple constraint levels for line plot (glucose: 5, 10, 15, 20, 25)
8. Generates 4 visualization files:
   a. Escher map: Initial FBA flux distribution (baseline)
   b. Escher map: Constrained flux distribution
   c. Grouped histogram: Top N flux comparison (baseline vs constrained)
   d. Line plot: Growth rate vs constraint value (glucose uptake rate)

Usage:
    python BioLLM/FluxShowCase/ConstraintBasedAnalysis/visualize_constraint_results.py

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
from typing import Dict, Optional, List, Tuple
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
# Match PathwayAnalysis flux comparison typography
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "Helvetica", "DejaVu Sans"]
plt.rcParams["font.size"] = 16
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

# Input data paths (from FBA test results)
FBA_TEST_RESULTS_DIR = script_dir.parent / "FBA" / "test_results" / "COBRA_FBA_001"
FBA_FLUX_CSV = FBA_TEST_RESULTS_DIR / "07_experiment_outputs" / "flux_distribution.csv"
FBA_DETAILED_CSV = FBA_TEST_RESULTS_DIR / "07_experiment_outputs" / "detailed_flux_results.csv"
FBA_PARSE_RESULT_JSON = FBA_TEST_RESULTS_DIR / "04_parse_result.json"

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

# Constraint configuration
# Baseline: glucose = 10 mmol/gDW/h (from flux_distribution.csv)
BASELINE_GLUCOSE_RATE = 10.0  # mmol/gDW/h
# Constrained: glucose = 5 mmol/gDW/h (for comparison)
CONSTRAINED_GLUCOSE_RATE = 5.0  # mmol/gDW/h
# Constraint levels for line plot (from detailed_flux_results.csv)
CONSTRAINT_LEVELS = [5.0, 10.0, 15.0, 20.0, 25.0]  # mmol/gDW/h

# Output directory
OUTPUT_DIR = script_dir

# Visualization settings
FIGURE_SIZE = (14, 10)
DPI = 300
COLOR_BASELINE = "#C6CEE8"
COLOR_CONSTRAINED = "#E8B8D0"
TEXT_COLOR = "#333333"
SPINE_COLOR = "#333333"
_V25_BAR = 0.13 * 0.3
_V25_GAP = 0.032 * 0.3
_V25_STEP = _V25_BAR + _V25_GAP
_V25_XSCALE = 4.25

sns.set_style("white")
plt.rcParams["figure.dpi"] = DPI
plt.rcParams["savefig.dpi"] = DPI


def _style_axes_frame(ax: plt.Axes) -> None:
    ax.set_facecolor("white")
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color(SPINE_COLOR)
        spine.set_linewidth(1.0)


def _x_outer_pad(bar_width: float, *, half_offset: float = 0.0) -> float:
    return half_offset + bar_width / 2.0 + max(bar_width * 0.12, 0.02)

# Default uptake rates
DEFAULT_OXYGEN_UPTAKE_RATE = 20.0  # mmol/gDW/h

# Inorganic exchanges
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# Number of top reactions to compare (match PathwayAnalysis style)
TOP_N_REACTIONS = 4

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def load_model(model_path: str) -> cobra.Model:
    """Load metabolic model from file."""
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")
    
    file_ext = Path(model_path).suffix.lower()
    
    if file_ext == '.xml' or file_ext == '.sbml':
        model = cobra.io.read_sbml_model(model_path)
    elif file_ext == '.json':
        model = cobra.io.load_json_model(model_path)
    elif file_ext == '.mat':
        model = cobra.io.load_matlab_model(model_path)
    else:
        model = cobra.io.load_model(model_path)
    
    print(f"✓ Loaded model: {model.id}")
    return model

def load_experimental_conditions(json_path: Optional[Path] = None) -> Dict:
    """Load experimental conditions from JSON or use defaults."""
    conditions = {}
    
    if json_path and json_path.exists():
        with open(json_path, 'r') as f:
            data = json.load(f)
        conditions['carbon_source'] = 'EX_glc__D_e'  # Default from FBA
        conditions['oxygen_availability'] = 'aerobic'  # Default from FBA
    else:
        conditions['carbon_source'] = 'EX_glc__D_e'
        conditions['oxygen_availability'] = 'aerobic'
    
    print(f"✓ Experimental conditions:")
    print(f"  Carbon source: {conditions['carbon_source']}")
    print(f"  Oxygen: {conditions['oxygen_availability']}")
    return conditions

def setup_model_medium(model: cobra.Model, conditions: Dict, glucose_rate: float) -> None:
    """Set up the model medium configuration with specified glucose rate."""
    print(f"\nSetting up medium (glucose = {glucose_rate} mmol/gDW/h)...")
    
    # Setup inorganic exchanges
    opened_count = 0
    for rxn in model.exchanges:
        if rxn.id in INORGANIC_EXCHANGES:
            rxn.lower_bound = -1000.0
            opened_count += 1
    
    # Block alternative carbon sources
    primary_carbon_sources = [
        'glc', 'fru', 'gal', 'man', 'xyl', 'arab', 'rib', 'suc',
        'mal', 'fum', 'cit', 'lac', 'pyr', 'ac_', 'for_',
        'etoh', 'glyc', 'g6p', 'f6p', 'g1p',
    ]
    
    blocked_count = 0
    carbon_source = conditions['carbon_source']
    for rxn in model.exchanges:
        if rxn.id == carbon_source:
            continue
        
        rxn_id_lower = rxn.id.lower()
        for carbon_pattern in primary_carbon_sources:
            if carbon_pattern in rxn_id_lower:
                rxn.lower_bound = 0
                blocked_count += 1
                break
    
    # Setup carbon source with specified rate
    carbon_exchange = None
    for rxn in model.exchanges:
        if rxn.id == carbon_source:
            carbon_exchange = rxn
            break
    
    if carbon_exchange:
        carbon_exchange.lower_bound = -glucose_rate
        print(f"✓ Set carbon source uptake: {carbon_source} = {glucose_rate} mmol/gDW/h")
    else:
        print(f"⚠️  Warning: Carbon source exchange {carbon_source} not found")
    
    # Setup oxygen
    oxygen_exchange = None
    for rxn in model.exchanges:
        if rxn.id == "EX_o2_e":
            oxygen_exchange = rxn
            break
    
    if oxygen_exchange:
        if conditions['oxygen_availability'] == "aerobic":
            oxygen_exchange.lower_bound = -DEFAULT_OXYGEN_UPTAKE_RATE
            print(f"✓ Set oxygen uptake: {DEFAULT_OXYGEN_UPTAKE_RATE} mmol/gDW/h")
        else:
            oxygen_exchange.lower_bound = 0
            print(f"✓ Set anaerobic conditions (O2 blocked)")
    else:
        print(f"⚠️  Warning: Oxygen exchange EX_o2_e not found")

def run_fba(model: cobra.Model) -> cobra.Solution:
    """Run FBA optimization."""
    solution = model.optimize()
    
    if solution.status != 'optimal':
        print(f"  ⚠️  Warning: FBA status: {solution.status}")
    
    return solution

def generate_escher_map_html(flux_dict: Dict[str, float],
                             model: cobra.Model,
                             output_path: Path,
                             escher_map_path: Optional[str] = None,
                             map_name: Optional[str] = None,
                             title: str = "Flux Distribution") -> str:
    """Generate Escher Map HTML file."""
    if not ESCHER_AVAILABLE:
        raise ImportError("escher library is required. Install with: pip install escher")
    
    print(f"\nGenerating Escher map: {title}...")
    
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
        
        # Create builder with flux data
        if map_name:
            try:
                builder = escher.Builder(
                    model=model,
                    map_name=map_name,
                    reaction_data=flux_dict
                )
            except Exception as e:
                print(f"  ⚠️  Failed to use map_name ({e}), trying local map...")
                if escher_map_path and os.path.exists(escher_map_path):
                    builder = escher.Builder(
                        model=model,
                        map_json=escher_map_path,
                        reaction_data=flux_dict
                    )
                else:
                    builder = escher.Builder(
                        model=model,
                        reaction_data=flux_dict
                    )
        elif escher_map_path and os.path.exists(escher_map_path):
            builder = escher.Builder(
                model=model,
                map_json=escher_map_path,
                reaction_data=flux_dict
            )
        else:
            builder = escher.Builder(
                model=model,
                reaction_data=flux_dict
            )
        
        builder.title = title
        
        # Save HTML file
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        try:
            import inspect
            sig = inspect.signature(builder.save_html)
            if 'embed_data' in sig.parameters:
                builder.save_html(str(output_path), embed_data=True)
            else:
                builder.save_html(str(output_path))
        except Exception as e:
            print(f"    ⚠️  Error saving HTML: {e}")
            builder.save_html(str(output_path))
        
        print(f"✓ Escher map saved to: {output_path}")
        return str(output_path)
        
    finally:
        urllib.request.urlopen = original_urlopen

def plot_flux_comparison_histogram(flux_baseline: Dict[str, float],
                                   flux_constrained: Dict[str, float],
                                   model: cobra.Model,
                                   output_path: Path,
                                   top_n: int = TOP_N_REACTIONS) -> str:
    """Grouped bar chart comparing top fluxes (baseline vs constrained), styled like PathwayAnalysis."""
    print(f"\nGenerating flux comparison histogram...")

    flux_abs_baseline = {k: abs(v) for k, v in flux_baseline.items()}
    top_reactions = sorted(flux_abs_baseline.items(), key=lambda x: x[1], reverse=True)[:top_n]
    top_reaction_ids = [rxn_id for rxn_id, _ in top_reactions]

    baseline_flux_values = [flux_baseline.get(rxn_id, 0.0) for rxn_id in top_reaction_ids]
    constrained_flux_values = [flux_constrained.get(rxn_id, 0.0) for rxn_id in top_reaction_ids]

    n = len(top_reaction_ids)
    bar_width = _V25_BAR * _V25_XSCALE
    half_step = _V25_STEP * _V25_XSCALE / 2.0
    group_pitch = 2.0 * _V25_STEP * _V25_XSCALE
    x = np.arange(n, dtype=float) * group_pitch

    if n <= 4:
        fig_w, fig_h = 6.4, 6.0
    else:
        fig_w, fig_h = max(6.4, 3.2 + n * 1.05), 6.2
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))

    bars1 = ax.bar(
        x - half_step,
        baseline_flux_values,
        bar_width,
        label="Baseline",
        color=COLOR_BASELINE,
        edgecolor="none",
        zorder=3,
    )
    bars2 = ax.bar(
        x + half_step,
        constrained_flux_values,
        bar_width,
        label="Constrained",
        color=COLOR_CONSTRAINED,
        edgecolor="none",
        zorder=3,
    )

    def _label_bar(bar, height: float, ymax_abs: float) -> None:
        if abs(height) <= 1e-9:
            return
        pad = ymax_abs * 0.015 if ymax_abs > 0 else 0.02
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            height + (pad if height >= 0 else -pad),
            f"{height:.1f}",
            ha="center",
            va="bottom" if height >= 0 else "top",
            fontsize=15,
            color="black",
        )

    all_values = baseline_flux_values + constrained_flux_values
    ymax_abs = max(abs(v) for v in all_values) if all_values else 1.0
    for bar, v in zip(bars1, baseline_flux_values):
        _label_bar(bar, v, ymax_abs)
    for bar, v in zip(bars2, constrained_flux_values):
        _label_bar(bar, v, ymax_abs)

    ax.set_ylabel("Flux Value (mmol/gDW/h)", fontsize=17, color=TEXT_COLOR, labelpad=10)
    ax.set_title(
        f"Top {top_n} Flux Comparison: Baseline vs Constrained",
        fontsize=18,
        fontweight="bold",
        color=TEXT_COLOR,
        pad=14,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(top_reaction_ids, rotation=45, ha="right", fontsize=15, color=TEXT_COLOR)
    _pad = _x_outer_pad(bar_width, half_offset=half_step)
    ax.set_xlim(x.min() - _pad, x.max() + _pad)
    ax.tick_params(axis="y", labelsize=16, colors=TEXT_COLOR)

    legend_elements = [
        Patch(facecolor=COLOR_BASELINE, edgecolor="none", label="Baseline"),
        Patch(facecolor=COLOR_CONSTRAINED, edgecolor="none", label="Constrained"),
    ]
    ax.legend(
        handles=legend_elements,
        loc="upper right",
        fontsize=15,
        frameon=True,
        framealpha=0.95,
        edgecolor="#DDDDDD",
    )

    ax.yaxis.grid(True, linestyle="--", linewidth=0.8, color="#CCCCCC", alpha=0.7, zorder=0)
    ax.set_axisbelow(True)
    ax.axhline(y=0, color=SPINE_COLOR, linestyle="-", linewidth=1.0, zorder=2)

    if all_values:
        abs_max = max(abs(v) for v in all_values)
        lo = min(all_values)
        hi = max(all_values)
        pad = abs_max * 0.15 if abs_max > 0 else 0.1
        if lo < 0:
            ax.set_ylim(lo - pad, hi + pad)
        else:
            ax.set_ylim(0, hi + pad)

    _style_axes_frame(ax)
    fig.subplots_adjust(bottom=0.24, top=0.90, left=0.12, right=0.97)

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    plt.savefig(output_path, dpi=DPI, bbox_inches="tight", pad_inches=0.15, facecolor="white")
    plt.close()

    print(f"✓ Flux comparison histogram saved to: {output_path}")
    return str(output_path)

def plot_growth_vs_constraint_line(constraint_levels: List[float],
                                   growth_rates_baseline: List[float],
                                   growth_rates_constrained: List[float],
                                   output_path: Path) -> str:
    """Line chart (baseline vs constrained) styled like fba_flux_sensitivity_lines.png."""
    print("\nGenerating growth vs constraint line plot (two lines)...")

    fig, ax = plt.subplots(figsize=(12, 8))

    colors = plt.cm.tab10(np.linspace(0, 1, 2))

    ax.plot(
        constraint_levels,
        growth_rates_baseline,
        marker='o',
        linewidth=2.5,
        markersize=8,
        label='Baseline condition',
        color=colors[0],
        alpha=0.85,
        markeredgecolor='black',
        markeredgewidth=1.5,
        linestyle='-',
    )

    ax.plot(
        constraint_levels,
        growth_rates_constrained,
        marker='o',
        linewidth=2.5,
        markersize=8,
        label='Constrained condition',
        color=colors[1],
        alpha=0.85,
        markeredgecolor='black',
        markeredgewidth=1.5,
        linestyle='--',
    )

    ax.set_xlabel('Glucose Uptake Rate (mmol/gDW/h)', fontsize=24, fontweight='bold')
    ax.set_ylabel('Growth Rate ($h^{-1}$)', fontsize=24, fontweight='bold')
    ax.set_title('Growth Sensitivity to Glucose Uptake Rate', fontsize=28, fontweight='bold', pad=20)
    ax.tick_params(axis='both', labelsize=20)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='best', fontsize=20)

    max_growth = max(growth_rates_baseline + growth_rates_constrained) if (growth_rates_baseline or growth_rates_constrained) else 0
    if max_growth > 0:
        ax.set_ylim(top=max_growth * 1.15)

    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=DPI, bbox_inches='tight')
    plt.close()

    print(f"✓ Growth vs constraint line plot saved to: {output_path}")
    return str(output_path)

# =============================================================================
# MAIN WORKFLOW
# =============================================================================

def main():
    """Main workflow function."""
    print("=" * 70)
    print("Constraint-Based Analysis Visualization")
    print("=" * 70)
    print(f"Baseline glucose rate: {BASELINE_GLUCOSE_RATE} mmol/gDW/h")
    print(f"Constrained glucose rate: {CONSTRAINED_GLUCOSE_RATE} mmol/gDW/h")
    print(f"Output directory: {OUTPUT_DIR}")
    
    # Step 1: Load model
    print("\n" + "=" * 70)
    print("Step 1: Loading model")
    print("=" * 70)
    model = load_model(MODEL_PATH)
    
    # Step 2: Load experimental conditions
    print("\n" + "=" * 70)
    print("Step 2: Loading experimental conditions")
    print("=" * 70)
    conditions = load_experimental_conditions(FBA_PARSE_RESULT_JSON)
    
    # Step 3: Setup baseline medium and run Baseline FBA
    print("\n" + "=" * 70)
    print("Step 3: Running Baseline FBA")
    print("=" * 70)
    model_baseline = load_model(MODEL_PATH)  # Reload model instead of copying
    setup_model_medium(model_baseline, conditions, BASELINE_GLUCOSE_RATE)
    solution_baseline = run_fba(model_baseline)
    flux_baseline = solution_baseline.fluxes.to_dict()
    growth_baseline = solution_baseline.objective_value
    
    print(f"  Growth rate: {growth_baseline:.6f} h⁻¹")
    
    # Step 4: Setup constrained medium and run Constrained FBA
    print("\n" + "=" * 70)
    print("Step 4: Running Constrained FBA")
    print("=" * 70)
    model_constrained = load_model(MODEL_PATH)  # Reload model instead of copying
    setup_model_medium(model_constrained, conditions, CONSTRAINED_GLUCOSE_RATE)
    solution_constrained = run_fba(model_constrained)
    flux_constrained = solution_constrained.fluxes.to_dict()
    growth_constrained = solution_constrained.objective_value
    
    print(f"  Growth rate: {growth_constrained:.6f} h⁻¹")
    print(f"  Growth reduction: {(growth_baseline - growth_constrained) / growth_baseline * 100:.2f}%")
    
    # Step 5: Generate multiple constraint levels for line plot
    # Need to calculate growth rates for both baseline and constrained conditions
    print("\n" + "=" * 70)
    print("Step 5: Generating constraint levels for line plot")
    print("=" * 70)
    
    constraint_levels = []
    growth_rates_baseline = []
    growth_rates_constrained = []
    
    print("Calculating growth rates for baseline condition (standard medium)...")
    for glc_rate in CONSTRAINT_LEVELS:
        model_temp = load_model(MODEL_PATH)
        setup_model_medium(model_temp, conditions, glc_rate)
        solution_temp = run_fba(model_temp)
        growth_temp = solution_temp.objective_value
        constraint_levels.append(glc_rate)
        growth_rates_baseline.append(growth_temp)
        print(f"  Baseline - Glucose {glc_rate:.1f} mmol/gDW/h → Growth {growth_temp:.6f} h⁻¹")
    
    print("\nCalculating growth rates for constrained condition (with additional constraint)...")
    # For constrained condition, we apply an additional constraint
    # Example: limit a specific reaction or apply nutrient limitation
    # Here we'll use a different approach: apply a constraint on ATP maintenance or another reaction
    # For demonstration, we'll use the same glucose rates but with a different constraint
    # Actually, let's use oxygen constraint as the additional constraint for comparison
    
    # Constrained condition: reduce oxygen availability
    constrained_oxygen_rate = DEFAULT_OXYGEN_UPTAKE_RATE * 0.5  # 50% oxygen
    
    for glc_rate in CONSTRAINT_LEVELS:
        model_temp = load_model(MODEL_PATH)
        setup_model_medium(model_temp, conditions, glc_rate)
        # Apply additional constraint: reduce oxygen
        for rxn in model_temp.exchanges:
            if rxn.id == "EX_o2_e":
                rxn.lower_bound = -constrained_oxygen_rate
                break
        solution_temp = run_fba(model_temp)
        growth_temp = solution_temp.objective_value
        growth_rates_constrained.append(growth_temp)
        print(f"  Constrained - Glucose {glc_rate:.1f} mmol/gDW/h (O2={constrained_oxygen_rate:.1f}) → Growth {growth_temp:.6f} h⁻¹")
    
    # Step 6: Generate visualizations
    print("\n" + "=" * 70)
    print("Step 6: Generating visualizations")
    print("=" * 70)
    
    visualization_files = []
    
    # 6a. Escher map: Baseline FBA flux distribution
    if ESCHER_AVAILABLE:
        escher_map_baseline_path = OUTPUT_DIR / "constraint_baseline_flux_map.html"
        generate_escher_map_html(
            flux_baseline, model_baseline, escher_map_baseline_path,
            escher_map_path=str(ESCHER_MAP_PATH) if ESCHER_MAP_PATH.exists() else None,
            map_name=ESCHER_MAP_NAME,
            title=f"Baseline FBA Flux Distribution (Glucose {BASELINE_GLUCOSE_RATE} mmol/gDW/h)"
        )
        visualization_files.append(str(escher_map_baseline_path))
    else:
        print("⚠️  Skipping Escher maps (escher library not available)")
    
    # 6b. Escher map: Constrained FBA flux distribution
    if ESCHER_AVAILABLE:
        escher_map_constrained_path = OUTPUT_DIR / "constraint_constrained_flux_map.html"
        generate_escher_map_html(
            flux_constrained, model_constrained, escher_map_constrained_path,
            escher_map_path=str(ESCHER_MAP_PATH) if ESCHER_MAP_PATH.exists() else None,
            map_name=ESCHER_MAP_NAME,
            title=f"Constrained FBA Flux Distribution (Glucose {CONSTRAINED_GLUCOSE_RATE} mmol/gDW/h)"
        )
        visualization_files.append(str(escher_map_constrained_path))
    
    # 6c. Histogram: Flux comparison
    flux_comparison_path = OUTPUT_DIR / "constraint_flux_comparison.png"
    plot_flux_comparison_histogram(flux_baseline, flux_constrained, model, flux_comparison_path)
    visualization_files.append(str(flux_comparison_path))
    
    # 6d. Line plot: Growth vs constraint (two lines: baseline vs constrained)
    growth_line_path = OUTPUT_DIR / "constraint_growth_vs_glucose.png"
    plot_growth_vs_constraint_line(constraint_levels, growth_rates_baseline, growth_rates_constrained, growth_line_path)
    visualization_files.append(str(growth_line_path))
    
    # Summary
    print("\n" + "=" * 70)
    print("Summary")
    print("=" * 70)
    print(f"Baseline glucose rate: {BASELINE_GLUCOSE_RATE} mmol/gDW/h")
    print(f"Baseline growth rate: {growth_baseline:.6f} h⁻¹")
    print(f"Constrained glucose rate: {CONSTRAINED_GLUCOSE_RATE} mmol/gDW/h")
    print(f"Constrained growth rate: {growth_constrained:.6f} h⁻¹")
    print(f"Growth reduction: {(growth_baseline - growth_constrained) / growth_baseline * 100:.2f}%")
    print(f"\nGenerated {len(visualization_files)} visualization files:")
    for file_path in visualization_files:
        print(f"  - {file_path}")
    
    print("\n✓ Analysis complete!")

if __name__ == "__main__":
    main()
