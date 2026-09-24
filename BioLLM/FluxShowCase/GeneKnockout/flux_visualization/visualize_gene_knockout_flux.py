#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gene Knockout Flux Visualization Script

This script:
1. Loads the model and experimental configuration
2. Sets experimental conditions (glucose=-10, O2=-20)
3. Runs Wild-type FBA → obtains flux distribution 1
4. Knocks out gene b0008
5. Runs Knockout FBA → obtains flux distribution 2
6. Generates 4 visualization files:
   a. Escher map: Pre-knockout flux distribution (FBA steady state)
   b. Escher map: Post-knockout flux distribution (gene-disrupted condition)
   c. Bar chart: Biomass comparison (2 bars: WT vs KO)
   d. Grouped bar chart: Top 8 flux comparison (4 WT + 4 KO)

Usage:
    python BioLLM/FluxShowCase/GeneKnockout/flux_visualization/visualize_gene_knockout_flux.py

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
from matplotlib.patches import Patch
# Match fba_top_8_fluxes_histogram.png (ShowFig.py): Arial / clean sans-serif
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "Helvetica", "DejaVu Sans"]
plt.rcParams["font.size"] = 16
import seaborn as sns

warnings.filterwarnings('ignore')

# Add project root to path
script_dir = Path(__file__).parent.absolute()
project_root = script_dir.parent.parent.parent.parent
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

# Target gene
TARGET_GENE_ID = "b1779"

# Experimental conditions (matching COBRA_GK_b1779)
# Note: this local iAF1260 model uses EX_glc__D_e as the glucose exchange ID.
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h (negative for uptake: -10)
OXYGEN_AVAILABILITY = "aerobic"
OXYGEN_UPTAKE_RATE = 20.0  # mmol/gDW/h (negative for uptake: -20)
MEDIUM_TYPE = "minimal"
BLOCK_ALTERNATIVE_CARBON_SOURCES = True
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# Model file path
def find_model_file() -> str:
    """Find the model file in downloads directory."""
    downloads_dir = project_root / "downloads"
    possible_names = [
        "e_coli_core.mat",
        "E_coli_Core.mat",
        "e_coli_core.xml",
        "E_coli_Core.xml",
        "iAF1260.mat",
        "iAF1260.xml"
    ]
    
    for name in possible_names:
        model_path = downloads_dir / name
        if model_path.exists():
            return str(model_path)
    
    raise FileNotFoundError(f"Model file not found in {downloads_dir}")

MODEL_PATH = find_model_file()

# Escher map configuration
ESCHER_MAP_PATH = script_dir.parent.parent / "e_coli_core.Core metabolism.json"
ESCHER_MAP_NAME = "e_coli_core.Core metabolism"
MODEL_NAME = "E_coli_Core"

# Output directory
OUTPUT_DIR = script_dir

# Visualization settings (aligned with FluxShowCase/FBA/ShowFig.py → fba_top_8_fluxes_histogram.png)
FIGURE_SIZE = (12, 8)
DPI = 300
# Pastel palette: WT / positive-style, KO / contrast (same pairing as reference histogram)
COLOR_WT = "#C6CEE8"
COLOR_KO = "#E8B8D0"
TEXT_COLOR = "#333333"
SPINE_COLOR = "#333333"

# Bar thickness vs spacing — same ratios as Refer/Visualization/script25.py
# (bar_height = 0.13*0.3, gap = 0.032*0.3, step = bar_height + gap)
_V25_BAR = 0.13 * 0.3
_V25_GAP = 0.032 * 0.3
_V25_STEP = _V25_BAR + _V25_GAP
# Scale script25 data-units into matplotlib x-units for vertical bars
_V25_XSCALE = 4.25

sns.set_style("white")
plt.rcParams["figure.dpi"] = DPI
plt.rcParams["savefig.dpi"] = DPI


def _style_axes_frame(ax: plt.Axes) -> None:
    """Match ShowFig.py: visible frame, subtle dark gray border."""
    ax.set_facecolor("white")
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color(SPINE_COLOR)
        spine.set_linewidth(1.0)


def _x_outer_pad(bar_width: float, *, half_offset: float = 0.0) -> float:
    """Horizontal padding so bars centered ±half_offset from tick are not clipped at figure edge."""
    return half_offset + bar_width / 2.0 + max(bar_width * 0.12, 0.02)


def _get_compatible_escher_map_path(model_name: str) -> Optional[str]:
    """
    Return a local escher map path only when it is likely compatible with the model.
    Avoid using e_coli_core map as fallback for iAF1260, which can make maps look zeroed.
    """
    if not ESCHER_MAP_PATH.exists():
        return None

    map_name_lower = ESCHER_MAP_PATH.name.lower()
    model_lower = model_name.lower()

    # Conservative compatibility check for local fallback maps.
    if "iaf1260" in model_lower and "iaf1260" not in map_name_lower:
        return None
    if "e_coli_core" in model_lower and "e_coli_core" not in map_name_lower:
        return None

    return str(ESCHER_MAP_PATH)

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

def setup_model_medium(model: cobra.Model) -> None:
    """Set up the model medium configuration."""
    print("\n" + "=" * 70)
    print("Setting up experimental medium...")
    print("=" * 70)
    
    # Setup inorganic exchanges
    opened_count = 0
    for rxn in model.exchanges:
        if rxn.id in INORGANIC_EXCHANGES:
            rxn.lower_bound = -1000.0
            opened_count += 1
    print(f"✓ Opened {opened_count}/{len(INORGANIC_EXCHANGES)} inorganic exchanges")
    
    # Block alternative carbon sources
    if BLOCK_ALTERNATIVE_CARBON_SOURCES:
        primary_carbon_sources = [
            'glc', 'fru', 'gal', 'man', 'xyl', 'arab', 'rib', 'suc',
            'mal', 'fum', 'cit', 'lac', 'pyr', 'ac_', 'for_',
            'etoh', 'glyc', 'g6p', 'f6p', 'g1p',
        ]
        
        blocked_count = 0
        for rxn in model.exchanges:
            if rxn.id == CARBON_SOURCE_EXCHANGE:
                continue
            
            rxn_id_lower = rxn.id.lower()
            for carbon_pattern in primary_carbon_sources:
                if carbon_pattern in rxn_id_lower:
                    rxn.lower_bound = 0
                    blocked_count += 1
                    break
        
        print(f"✓ Blocked {blocked_count} alternative carbon sources")
    
    # Setup carbon source
    carbon_exchange = None
    for rxn in model.exchanges:
        if rxn.id == CARBON_SOURCE_EXCHANGE:
            carbon_exchange = rxn
            break
    
    if carbon_exchange:
        carbon_exchange.lower_bound = -CARBON_UPTAKE_RATE
        print(f"✓ Set carbon source uptake: {CARBON_UPTAKE_RATE} mmol/gDW/h")
    else:
        print(f"⚠️  Warning: Carbon source exchange {CARBON_SOURCE_EXCHANGE} not found")
    
    # Setup oxygen
    oxygen_exchange = None
    for rxn in model.exchanges:
        if rxn.id == "EX_o2_e":
            oxygen_exchange = rxn
            break
    
    if oxygen_exchange:
        if OXYGEN_AVAILABILITY == "aerobic":
            oxygen_exchange.lower_bound = -OXYGEN_UPTAKE_RATE
            print(f"✓ Set oxygen uptake: {OXYGEN_UPTAKE_RATE} mmol/gDW/h")
        else:
            oxygen_exchange.lower_bound = 0
            print(f"✓ Set anaerobic conditions (O2 blocked)")
    else:
        print(f"⚠️  Warning: Oxygen exchange EX_o2_e not found")
    
    print("✓ Medium configuration complete")

def run_wildtype_fba(model: cobra.Model) -> cobra.Solution:
    """Run Wild-type FBA and return solution."""
    print("\n" + "=" * 70)
    print("Running Wild-type FBA...")
    print("=" * 70)
    
    solution = model.optimize()
    
    print(f"  Status: {solution.status}")
    print(f"  Growth rate: {solution.objective_value:.6f} h⁻¹")
    
    if solution.status != 'optimal':
        print(f"  ⚠️  Warning: FBA did not find optimal solution")
    
    return solution

def knockout_gene(model: cobra.Model, gene_id: str) -> None:
    """Knock out a specific gene."""
    print("\n" + "=" * 70)
    print(f"Knocking out gene: {gene_id}")
    print("=" * 70)
    
    try:
        gene = model.genes.get_by_id(gene_id)
        gene.knock_out()
        print(f"✓ Gene {gene_id} knocked out successfully")
    except KeyError:
        print(f"  ⚠️  Gene {gene_id} not found in model")
        raise
    except Exception as e:
        print(f"  ⚠️  Error knocking out {gene_id}: {e}")
        raise

def run_knockout_fba(model: cobra.Model) -> cobra.Solution:
    """Run Knockout FBA and return solution."""
    print("\n" + "=" * 70)
    print("Running Knockout FBA...")
    print("=" * 70)
    
    solution = model.optimize()
    
    print(f"  Status: {solution.status}")
    print(f"  Growth rate: {solution.objective_value:.6f} h⁻¹")
    
    if solution.status != 'optimal':
        print(f"  ⚠️  Warning: FBA did not find optimal solution")
    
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

def plot_biomass_comparison(wt_growth_rate: float,
                            ko_growth_rate: float,
                            output_path: Path) -> str:
    """Plot Biomass comparison (2 bars: WT vs KO). Style aligned with fba_top_8_fluxes_histogram.png."""
    print(f"\nGenerating Biomass comparison chart...")
    
    # Bar width & spacing match script25 (thin bar + small gap per step)
    bar_width = _V25_BAR * _V25_XSCALE
    x_sep = _V25_STEP * _V25_XSCALE  # center-to-center = one "step" like script25
    x = np.array([0.0, x_sep])

    fig, ax = plt.subplots(figsize=(4.4, 5.2))

    categories = ["Wild-type", "Knockout"]
    values = [wt_growth_rate, ko_growth_rate]
    colors = [COLOR_WT, COLOR_KO]

    bars = ax.bar(
        x,
        values,
        width=bar_width,
        color=colors,
        edgecolor="none",
        linewidth=0,
        zorder=3,
    )

    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=16, color=TEXT_COLOR)
    # Margin must be ≥ bar half-width (using only _V25_GAP was too small → bars clipped)
    _pad = _x_outer_pad(bar_width)
    ax.set_xlim(x.min() - _pad, x.max() + _pad)
    ax.set_ylabel(r"Growth Rate ($h^{-1}$)", fontsize=17, color=TEXT_COLOR, labelpad=10)
    ax.set_title(
        f"Biomass Comparison: Wild-type vs Knockout ({TARGET_GENE_ID})",
        fontsize=18,
        fontweight="bold",
        color=TEXT_COLOR,
        pad=14,
    )
    ax.tick_params(axis="y", labelsize=16, colors=TEXT_COLOR)
    ax.tick_params(axis="x", length=0)

    # Value labels above bars (same scale as ShowFig numeric labels ~17pt)
    max_val = max(values) if values else 0
    for bar, value in zip(bars, values):
        height = bar.get_height()
        pad = max_val * 0.02 if max_val > 0 else 0.01
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            height + pad,
            f"{value:.1f}",
            ha="center",
            va="bottom",
            fontsize=17,
            color="black",
        )

    if max_val > 0:
        ax.set_ylim(0, max_val * 1.14)

    _style_axes_frame(ax)
    ax.grid(False)

    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    plt.savefig(output_path, dpi=DPI, bbox_inches="tight", pad_inches=0.12, facecolor="white")
    plt.close()

    print(f"✓ Biomass comparison chart saved to: {output_path}")
    return str(output_path)

def plot_top_fluxes_comparison(wt_flux_dict: Dict[str, float],
                               ko_flux_dict: Dict[str, float],
                               model: cobra.Model,
                               top_n: int = 4,
                               output_path: Path = None) -> str:
    """Plot grouped bar chart comparing top N fluxes (WT vs KO)."""
    print(f"\nGenerating Top {top_n * 2} flux comparison chart...")
    
    # Get top N reactions by absolute flux value (from WT)
    wt_flux_abs = {k: abs(v) for k, v in wt_flux_dict.items()}
    top_reactions = sorted(wt_flux_abs.items(), key=lambda x: x[1], reverse=True)[:top_n]
    top_reaction_ids = [rxn_id for rxn_id, _ in top_reactions]
    
    # Get reaction names
    reaction_names = []
    for rxn_id in top_reaction_ids:
        try:
            rxn = model.reactions.get_by_id(rxn_id)
            name = rxn.name if rxn.name else rxn_id
            reaction_names.append(name[:30])  # Truncate long names
        except KeyError:
            reaction_names.append(rxn_id)
    
    # Get flux values
    wt_values = [wt_flux_dict.get(rxn_id, 0.0) for rxn_id in top_reaction_ids]
    ko_values = [ko_flux_dict.get(rxn_id, 0.0) for rxn_id in top_reaction_ids]
    
    # Grouped bars: each bar width = script25 bar_height * scale; WT/KO separated by one "step"
    n = len(top_reaction_ids)
    bar_width = _V25_BAR * _V25_XSCALE
    half_step = _V25_STEP * _V25_XSCALE / 2.0
    # One group spans two script25 steps (WT + gap + KO layout uses step between centers)
    group_pitch = 2.0 * _V25_STEP * _V25_XSCALE
    x = np.arange(n, dtype=float) * group_pitch

    fig, ax = plt.subplots(figsize=(6.4, 6.0))

    bars1 = ax.bar(
        x - half_step,
        wt_values,
        bar_width,
        label="Wild-type",
        color=COLOR_WT,
        edgecolor="none",
        zorder=3,
    )
    bars2 = ax.bar(
        x + half_step,
        ko_values,
        bar_width,
        label="Knockout",
        color=COLOR_KO,
        edgecolor="none",
        zorder=3,
    )

    def _label_grouped_bar(bar, height: float, ymax_abs: float) -> None:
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

    all_values = wt_values + ko_values
    ymax_abs = max(abs(v) for v in all_values) if all_values else 1.0
    for bar, v in zip(bars1, wt_values):
        _label_grouped_bar(bar, v, ymax_abs)
    for bar, v in zip(bars2, ko_values):
        _label_grouped_bar(bar, v, ymax_abs)

    ax.set_ylabel("Flux Value (mmol/gDW/h)", fontsize=17, color=TEXT_COLOR, labelpad=10)
    ax.set_title(
        f"Top {top_n * 2} Flux Comparison: Wild-type vs Knockout ({TARGET_GENE_ID})",
        fontsize=18,
        fontweight="bold",
        color=TEXT_COLOR,
        pad=14,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(top_reaction_ids, rotation=45, ha="right", fontsize=15, color=TEXT_COLOR)
    # Outer bars extend to x.min()-half_step-bar_width/2 and x.max()+half_step+bar_width/2
    _pad = _x_outer_pad(bar_width, half_offset=half_step)
    ax.set_xlim(x.min() - _pad, x.max() + _pad)
    ax.tick_params(axis="y", labelsize=16, colors=TEXT_COLOR)

    legend_elements = [
        Patch(facecolor=COLOR_WT, edgecolor="none", label="Wild-type"),
        Patch(facecolor=COLOR_KO, edgecolor="none", label="Knockout"),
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
    
    print(f"✓ Top {top_n * 2} flux comparison chart saved to: {output_path}")
    return str(output_path)

# =============================================================================
# MAIN WORKFLOW
# =============================================================================

def main():
    """Main workflow function."""
    print("=" * 70)
    print("Gene Knockout Flux Visualization")
    print("=" * 70)
    print(f"Target gene: {TARGET_GENE_ID}")
    print(f"Output directory: {OUTPUT_DIR}")
    
    # 1. Load model
    print("\n" + "=" * 70)
    print("Step 1: Loading model")
    print("=" * 70)
    model = load_model(MODEL_PATH)
    
    # 2. Setup medium (create a copy for WT)
    print("\n" + "=" * 70)
    print("Step 2: Setting up experimental conditions")
    print("=" * 70)
    setup_model_medium(model)
    
    # 3. Run Wild-type FBA
    print("\n" + "=" * 70)
    print("Step 3: Running Wild-type FBA")
    print("=" * 70)
    # cobra Model.copy() may fail in some environments; load a fresh model for WT.
    wt_model = load_model(MODEL_PATH)
    setup_model_medium(wt_model)
    wt_solution = run_wildtype_fba(wt_model)
    wt_flux_dict = wt_solution.fluxes.to_dict()
    wt_growth_rate = wt_solution.objective_value
    
    # 4. Knock out gene
    print("\n" + "=" * 70)
    print("Step 4: Knocking out gene")
    print("=" * 70)
    # Load another fresh model instance for KO workflow.
    ko_model = load_model(MODEL_PATH)
    setup_model_medium(ko_model)
    knockout_gene(ko_model, TARGET_GENE_ID)
    
    # 5. Run Knockout FBA
    print("\n" + "=" * 70)
    print("Step 5: Running Knockout FBA")
    print("=" * 70)
    ko_solution = run_knockout_fba(ko_model)
    ko_flux_dict = ko_solution.fluxes.to_dict()
    ko_growth_rate = ko_solution.objective_value
    
    # 6. Generate visualizations
    print("\n" + "=" * 70)
    print("Step 6: Generating visualizations")
    print("=" * 70)
    
    visualization_files = []
    
    # 6a. Escher map: Pre-knockout flux distribution
    if ESCHER_AVAILABLE:
        compatible_map_path = _get_compatible_escher_map_path(MODEL_NAME)
        if compatible_map_path is None:
            print("⚠️  No compatible local Escher map found for this model; using map_name/online map only.")

        wt_map_path = OUTPUT_DIR / "escher_map_wildtype_flux.html"
        generate_escher_map_html(
            wt_flux_dict, wt_model, wt_map_path,
            escher_map_path=compatible_map_path,
            map_name=ESCHER_MAP_NAME,
            title=f"Wild-type Flux Distribution (Pre-knockout)"
        )
        visualization_files.append(str(wt_map_path))
        
        # 6b. Escher map: Post-knockout flux distribution
        ko_map_path = OUTPUT_DIR / "escher_map_knockout_flux.html"
        generate_escher_map_html(
            ko_flux_dict, ko_model, ko_map_path,
            escher_map_path=compatible_map_path,
            map_name=ESCHER_MAP_NAME,
            title=f"Knockout Flux Distribution (Post-knockout: {TARGET_GENE_ID})"
        )
        visualization_files.append(str(ko_map_path))

        # 6c. Escher map: Flux difference (WT - KO) for direct visual comparison
        diff_flux_dict = {
            rid: wt_flux_dict.get(rid, 0.0) - ko_flux_dict.get(rid, 0.0)
            for rid in wt_flux_dict.keys()
        }
        diff_map_path = OUTPUT_DIR / "escher_map_flux_difference_wt_minus_ko.html"
        generate_escher_map_html(
            diff_flux_dict, wt_model, diff_map_path,
            escher_map_path=compatible_map_path,
            map_name=ESCHER_MAP_NAME,
            title=f"Flux Difference (WT - KO: {TARGET_GENE_ID})"
        )
        visualization_files.append(str(diff_map_path))
    else:
        print("⚠️  Skipping Escher maps (escher library not available)")
    
    # 6d. Biomass comparison chart
    biomass_chart_path = OUTPUT_DIR / "biomass_comparison.png"
    plot_biomass_comparison(wt_growth_rate, ko_growth_rate, biomass_chart_path)
    visualization_files.append(str(biomass_chart_path))
    
    # 6e. Top flux comparison chart
    flux_comparison_path = OUTPUT_DIR / "top_flux_comparison.png"
    plot_top_fluxes_comparison(wt_flux_dict, ko_flux_dict, wt_model, top_n=4, 
                               output_path=flux_comparison_path)
    visualization_files.append(str(flux_comparison_path))
    
    # Summary
    print("\n" + "=" * 70)
    print("Summary")
    print("=" * 70)
    print(f"Wild-type growth rate: {wt_growth_rate:.6f} h⁻¹")
    print(f"Knockout growth rate: {ko_growth_rate:.6f} h⁻¹")
    if abs(wt_growth_rate) < 1e-12:
        print("Growth reduction: N/A (wild-type growth rate is zero)")
    else:
        print(f"Growth reduction: {(1 - ko_growth_rate / wt_growth_rate) * 100:.2f}%")
    print(f"\nGenerated {len(visualization_files)} visualization files:")
    for file_path in visualization_files:
        print(f"  - {file_path}")
    
    print("\n✓ Analysis complete!")

if __name__ == "__main__":
    main()

