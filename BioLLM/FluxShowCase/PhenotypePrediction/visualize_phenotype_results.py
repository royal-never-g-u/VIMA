#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Phenotype Prediction Results Visualization Script

This script:
1. Loads model from downloads/e_coli_core.mat
2. Reads experimental conditions from CSV or JSON
3. Sets up medium conditions (carbon source, oxygen, inorganic exchanges)
4. Runs FBA: solution = model.optimize()
5. Extracts flux distribution: solution.fluxes.to_dict()
6. Generates 3 visualizations:
   a. Escher map: Flux distribution at FBA steady state
   b. Grouped histogram: Top 8 flux values
   c. Histogram: Main metabolite production rates (exchange reactions)

Usage:
    python BioLLM/FluxShowCase/PhenotypePrediction/visualize_phenotype_results.py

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
from matplotlib.ticker import MaxNLocator
# Match ShowFig.py (fba_top_8) + GeneKnockout biomass_comparison: clean sans-serif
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

# Input data paths
TEST_RESULTS_DIR = script_dir / "test_results" / "COBRA_PP_001_glucose" / "07_experiment_outputs"
PHENOTYPE_CSV = TEST_RESULTS_DIR / "phenotype_prediction_results.csv"
PARSE_RESULT_JSON = script_dir / "test_results" / "COBRA_PP_001_glucose" / "04_parse_result.json"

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

# Visualization settings (aligned with FBA/ShowFig.py + GeneKnockout flux_visualization)
DPI = 300
COLOR_FLUX_POS = "#C6CEE8"  # ShowFig / GK WT pastel
COLOR_FLUX_NEG = "#E8B8D0"  # ShowFig / GK KO pastel
COLOR_BAR_SINGLE = "#C6CEE8"
TEXT_COLOR = "#333333"
SPINE_COLOR = "#333333"
sns.set_style("white")
plt.rcParams["figure.dpi"] = DPI
plt.rcParams["savefig.dpi"] = DPI


def _style_axes_frame(ax: plt.Axes) -> None:
    """Match GeneKnockout biomass / ShowFig: white plot, visible spines."""
    ax.set_facecolor("white")
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color(SPINE_COLOR)
        spine.set_linewidth(1.0)

# Default uptake rates (from template defaults)
DEFAULT_CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h
DEFAULT_OXYGEN_UPTAKE_RATE = 20.0  # mmol/gDW/h

# Inorganic exchanges (from template)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# Main metabolites for production histogram
MAIN_METABOLITES = [
    "EX_co2_e",      # Carbon dioxide
    "EX_ac_e",       # Acetate
    "EX_lac__L_e",   # Lactate
    "EX_etoh_e",     # Ethanol
    "EX_for_e",      # Formate
    "EX_succ_e",     # Succinate
    "EX_h2o_e",      # Water
    "EX_h_e"         # Protons
]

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

def load_experimental_conditions(csv_path: Path, json_path: Optional[Path] = None) -> Dict:
    """Load experimental conditions from CSV or JSON."""
    conditions = {}
    
    # Try CSV first
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        if len(df) > 0:
            row = df.iloc[0]
            conditions['carbon_source'] = row.get('carbon_source', 'EX_glc__D_e')
            conditions['oxygen_availability'] = row.get('oxygen_availability', 'aerobic')
            conditions['gene_knockouts'] = row.get('gene_knockouts', None)
            conditions['growth_rate'] = row.get('growth_rate', None)
            print(f"✓ Loaded conditions from CSV:")
            print(f"  Carbon source: {conditions['carbon_source']}")
            print(f"  Oxygen: {conditions['oxygen_availability']}")
            print(f"  Gene knockouts: {conditions['gene_knockouts']}")
            return conditions
    
    # Fallback to JSON
    if json_path and json_path.exists():
        with open(json_path, 'r') as f:
            data = json.load(f)
        if 'value' in data:
            conditions['carbon_source'] = 'EX_glc__D_e'  # Default
            conditions['oxygen_availability'] = 'aerobic'  # Default
            conditions['gene_knockouts'] = None
            print(f"✓ Loaded conditions from JSON (using defaults)")
            return conditions
    
    # Use defaults
    print("⚠️  Using default conditions")
    conditions['carbon_source'] = 'EX_glc__D_e'
    conditions['oxygen_availability'] = 'aerobic'
    conditions['gene_knockouts'] = None
    return conditions

def setup_model_medium(model: cobra.Model, conditions: Dict) -> None:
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
    
    print(f"✓ Blocked {blocked_count} alternative carbon sources")
    
    # Setup carbon source
    carbon_exchange = None
    for rxn in model.exchanges:
        if rxn.id == carbon_source:
            carbon_exchange = rxn
            break
    
    if carbon_exchange:
        carbon_exchange.lower_bound = -DEFAULT_CARBON_UPTAKE_RATE
        print(f"✓ Set carbon source uptake: {carbon_source} = {DEFAULT_CARBON_UPTAKE_RATE} mmol/gDW/h")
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
    
    # Apply gene knockouts if any
    if conditions['gene_knockouts'] and conditions['gene_knockouts'] != 'None':
        gene_list = [g.strip() for g in str(conditions['gene_knockouts']).split(',')]
        knocked_out = 0
        for gene_id in gene_list:
            try:
                gene = model.genes.get_by_id(gene_id)
                gene.knock_out()
                knocked_out += 1
            except KeyError:
                print(f"  ⚠️  Gene {gene_id} not found in model")
        if knocked_out > 0:
            print(f"✓ Knocked out {knocked_out} gene(s)")
    
    print("✓ Medium configuration complete")

def run_fba(model: cobra.Model) -> cobra.Solution:
    """Run FBA optimization."""
    print("\n" + "=" * 70)
    print("Running FBA optimization...")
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

def plot_top_8_fluxes_histogram(flux_dict: Dict[str, float],
                                model: cobra.Model,
                                output_path: Path) -> str:
    """
    Top 8 fluxes by |flux| — same data as before; layout matches FBA/ShowFig.py
    (horizontal bars, pastel pos/neg, reaction IDs on the right).
    """
    print(f"\nGenerating Top 8 flux histogram...")
    
    flux_abs = {k: abs(v) for k, v in flux_dict.items()}
    top_reactions = sorted(flux_abs.items(), key=lambda x: x[1], reverse=True)[:8]
    top_reaction_ids = [rxn_id for rxn_id, _ in top_reactions]
    values = [float(flux_dict.get(rxn_id, 0.0)) for rxn_id in top_reaction_ids]

    fig, ax = plt.subplots(figsize=(9, 6))
    y_positions = np.arange(len(top_reaction_ids))
    colors = [COLOR_FLUX_POS if v >= 0 else COLOR_FLUX_NEG for v in values]
    ax.barh(y_positions, values, height=0.85, color=colors, edgecolor="none", zorder=3)

    ax.set_yticks(y_positions)
    ax.set_yticklabels(top_reaction_ids, fontsize=15, color=TEXT_COLOR)
    ax.yaxis.tick_right()
    ax.invert_yaxis()

    min_val = min(values) if values else 0.0
    max_val = max(values) if values else 0.0
    data_range = max_val - min_val
    padding = data_range * 0.1 if data_range > 0 else max(abs(min_val), abs(max_val)) * 0.1
    if min_val >= 0:
        x_min, x_max = 0.0, max_val + padding
    elif max_val <= 0:
        x_min, x_max = min_val - padding, 0.0
    else:
        x_min, x_max = min_val - padding, max_val + padding
    ax.set_xlim(x_min, x_max)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=8))
    ax.set_xlabel("Flux Value (mmol/gDW/h)", fontsize=17, color=TEXT_COLOR, labelpad=8)
    ax.tick_params(axis="x", labelsize=16, colors=TEXT_COLOR)
    ax.tick_params(axis="y", length=0)

    text_offset = data_range * 0.03 if data_range > 0 else (abs(max_val) * 0.03 if max_val else 0.03)
    for i, val in enumerate(values):
        if abs(val) <= 0.001:
            continue
        if val > 0:
            ax.text(
                val - text_offset,
                i,
                f"{val:.1f}",
                va="center",
                ha="right",
                color="black",
                fontsize=17,
            )
        else:
            ax.text(
                val + text_offset,
                i,
                f"{val:.1f}",
                va="center",
                ha="left",
                color="black",
                fontsize=17,
            )

    if min_val < 0 < max_val:
        ax.axvline(x=0, color=SPINE_COLOR, linewidth=1.0, zorder=2)

    ax.set_title(
        "Top 8 Flux Values at FBA Steady State",
        fontsize=18,
        fontweight="bold",
        color=TEXT_COLOR,
        pad=14,
    )
    legend_elements = [
        Patch(facecolor=COLOR_FLUX_POS, edgecolor="none", label="Positive flux"),
        Patch(facecolor=COLOR_FLUX_NEG, edgecolor="none", label="Negative flux"),
    ]
    ax.legend(
        handles=legend_elements,
        loc="lower right",
        fontsize=14,
        frameon=True,
        framealpha=0.95,
        edgecolor="#DDDDDD",
    )

    _style_axes_frame(ax)
    ax.grid(False)
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    plt.savefig(output_path, dpi=DPI, bbox_inches="tight", pad_inches=0.12, facecolor="white")
    plt.close()

    print(f"✓ Top 8 flux histogram saved to: {output_path}")
    return str(output_path)

def _exchange_short_label(exchange_id: str) -> str:
    """Short axis label from BiGG-style exchange id."""
    return exchange_id.replace("EX_", "").replace("_e", "")


def plot_metabolite_production_histogram(flux_dict: Dict[str, float],
                                         model: cobra.Model,
                                         output_path: Path) -> str:
    """
    Metabolite secretion (flux > 0 only on plot): scan MAIN_METABOLITES, drop zeros,
    then add one extra exchange (not in MAIN_METABOLITES) with positive secretion
    if the model solution has any. Style unchanged (biomass_comparison-like).
    """
    print(f"\nGenerating metabolite production histogram...")

    eps = 1e-9
    main_set = set(MAIN_METABOLITES)
    exchange_ids = {r.id for r in model.exchanges}

    metabolite_rows: List[Dict] = []
    for metabolite_id in MAIN_METABOLITES:
        if metabolite_id not in flux_dict:
            continue
        flux_value = float(flux_dict[metabolite_id])
        production = flux_value if flux_value > 0 else 0.0
        if production <= eps:
            continue
        metabolite_rows.append({
            "exchange_id": metabolite_id,
            "metabolite": _exchange_short_label(metabolite_id),
            "production": production,
        })

    plotted_ids = {r["exchange_id"] for r in metabolite_rows}
    extra_candidates = [
        (rid, float(v))
        for rid, v in flux_dict.items()
        if rid in exchange_ids
        and rid not in main_set
        and float(v) > eps
    ]
    if extra_candidates:
        rid, v = max(extra_candidates, key=lambda t: t[1])
        if rid not in plotted_ids:
            metabolite_rows.append({
                "exchange_id": rid,
                "metabolite": _exchange_short_label(rid),
                "production": v,
            })
            print(f"  ✓ Extra exchange (secretion): {rid} = {v:.4f} mmol/gDW/h")

    if not metabolite_rows:
        print("  ⚠️  No non-zero secretion among main list and no extra exchange found")
        return None

    metabolites = [m["metabolite"] for m in metabolite_rows]
    production_rates = [m["production"] for m in metabolite_rows]

    n = len(metabolites)
    fig, ax = plt.subplots(figsize=(9.5, 5.8))
    x = np.arange(n, dtype=float)
    bar_width = 0.62
    bars = ax.bar(
        x,
        production_rates,
        width=bar_width,
        color=COLOR_BAR_SINGLE,
        edgecolor="none",
        linewidth=0,
        zorder=3,
    )

    max_val = max(production_rates) if production_rates else 0.0
    for bar, value in zip(bars, production_rates):
        height = bar.get_height()
        if height > 0.001:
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

    ax.set_xticks(x)
    ax.set_xticklabels(metabolites, rotation=45, ha="right", fontsize=15, color=TEXT_COLOR)
    ax.set_ylabel("Production Rate (mmol/gDW/h)", fontsize=17, color=TEXT_COLOR, labelpad=10)
    ax.set_xlabel("Metabolite (exchange suffix)", fontsize=16, color=TEXT_COLOR, labelpad=6)
    ax.set_title(
        "Main Metabolite Production Rates",
        fontsize=18,
        fontweight="bold",
        color=TEXT_COLOR,
        pad=14,
    )
    ax.tick_params(axis="y", labelsize=16, colors=TEXT_COLOR)
    ax.tick_params(axis="x", length=0)

    half = bar_width / 2.0
    ax.set_xlim(x.min() - half - 0.35, x.max() + half + 0.35)
    if max_val > 0:
        ax.set_ylim(0, max_val * 1.14)
    else:
        ax.set_ylim(0, 1.0)

    _style_axes_frame(ax)
    ax.grid(False)

    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    plt.savefig(output_path, dpi=DPI, bbox_inches="tight", pad_inches=0.12, facecolor="white")
    plt.close()
    
    print(f"✓ Metabolite production histogram saved to: {output_path}")
    return str(output_path)

# =============================================================================
# MAIN WORKFLOW
# =============================================================================

def main():
    """Main workflow function."""
    print("=" * 70)
    print("Phenotype Prediction Results Visualization")
    print("=" * 70)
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
    conditions = load_experimental_conditions(PHENOTYPE_CSV, PARSE_RESULT_JSON)
    
    # Step 3: Setup medium
    print("\n" + "=" * 70)
    print("Step 3: Setting up experimental conditions")
    print("=" * 70)
    setup_model_medium(model, conditions)
    
    # Step 4: Run FBA
    print("\n" + "=" * 70)
    print("Step 4: Running FBA")
    print("=" * 70)
    solution = run_fba(model)
    flux_dict = solution.fluxes.to_dict()
    growth_rate = solution.objective_value
    
    # Step 5: Generate visualizations
    print("\n" + "=" * 70)
    print("Step 5: Generating visualizations")
    print("=" * 70)
    
    visualization_files = []
    
    # 5a. Escher map: Flux distribution
    if ESCHER_AVAILABLE:
        escher_map_path = OUTPUT_DIR / "phenotype_flux_distribution_map.html"
        generate_escher_map_html(
            flux_dict, model, escher_map_path,
            escher_map_path=str(ESCHER_MAP_PATH) if ESCHER_MAP_PATH.exists() else None,
            map_name=ESCHER_MAP_NAME,
            title="Phenotype Prediction Flux Distribution (FBA Steady State)"
        )
        visualization_files.append(str(escher_map_path))
    else:
        print("⚠️  Skipping Escher map (escher library not available)")
    
    # 5b. Top 8 flux histogram
    top_flux_path = OUTPUT_DIR / "phenotype_top_8_fluxes_histogram.png"
    plot_top_8_fluxes_histogram(flux_dict, model, top_flux_path)
    visualization_files.append(str(top_flux_path))
    
    # 5c. Metabolite production histogram
    metabolite_path = OUTPUT_DIR / "phenotype_metabolite_production_histogram.png"
    result = plot_metabolite_production_histogram(flux_dict, model, metabolite_path)
    if result:
        visualization_files.append(result)
    
    # Summary
    print("\n" + "=" * 70)
    print("Summary")
    print("=" * 70)
    print(f"Growth rate: {growth_rate:.6f} h⁻¹")
    print(f"Carbon source: {conditions['carbon_source']}")
    print(f"Oxygen availability: {conditions['oxygen_availability']}")
    print(f"\nGenerated {len(visualization_files)} visualization files:")
    for file_path in visualization_files:
        print(f"  - {file_path}")
    
    print("\n✓ Analysis complete!")

if __name__ == "__main__":
    main()
