#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate Local Escher Maps and Heatmap for Pathway Knockout

This script generates:
1. Local Escher maps showing only pathway-related reactions (before/after knockout)
2. Heatmap showing flux changes for all reactions (before/after knockout)

Usage:
    python BioLLM/FluxShowCase/PathwayAnalysis/generate_local_maps_and_heatmap.py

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
from typing import Dict, Optional, List, Set
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import seaborn as sns
# Heatmap text: match PathwayAnalysis / GeneKnockout bar figures (Arial hierarchy)
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "Helvetica", "DejaVu Sans"]
plt.rcParams["font.size"] = 16

warnings.filterwarnings('ignore')

# Add project root to path
script_dir = Path(__file__).parent.absolute()
project_root = script_dir.parent.parent.parent
sys.path.insert(0, str(project_root))

# Try to import escher
try:
    import escher
    ESCHER_AVAILABLE = True
except ImportError:
    ESCHER_AVAILABLE = False
    print("⚠️  Warning: escher library not available. Install with: pip install escher")

# =============================================================================
# CONFIGURATION
# =============================================================================

# Directories
OUTPUT_DIR = script_dir
FBA_TEST_RESULTS_DIR = OUTPUT_DIR / "test_results" / "COBRA_PA_001_Glycolysis"
FBA_PARSE_RESULT_JSON = FBA_TEST_RESULTS_DIR / "04_parse_result.json"
# Use FBA pathway_analysis.csv which has Category column
FBA_PATHWAY_CSV = script_dir.parent / "FBA" / "test_results" / "COBRA_FBA_001" / "07_experiment_outputs" / "pathway_analysis.csv"

# Model configuration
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

# Target pathway
TARGET_PATHWAY = "Glycolysis"

# Escher map configuration
ESCHER_MAP_NAME = "e_coli_core.Core metabolism"
ESCHER_MAP_PATH = script_dir.parent / "e_coli_core.Core metabolism.json"

# Visualization settings
DPI = 300
FIGURE_SIZE = (16, 12)

# Heatmap typography only (aligned with visualize_fba_pathway_knockout bar charts). Do not use for figsize/layout.
TEXT_COLOR = "#333333"
HM_TITLE_FS = 18
HM_AXIS_FS = 15
HM_TICK_FS = 15
HM_ANNOT_FS_FULL = 11
HM_ANNOT_FS_COMPACT = 9
HM_TITLE_PAD = 14
HM_LABELPAD = 10


def _flux_heatmap_cmap():
    """RdBu-like diverging map with a lighter blue end than default RdBu_r (cell labels stay legible)."""
    return sns.diverging_palette(220, 20, s=65, l=62, as_cmap=True, center="light")


def _apply_heatmap_cell_text_colors(ax, data: np.ndarray, cmap, center: float = 0.0) -> None:
    """Set annotation text to light or dark based on cell color luminance (after fmt rounding)."""
    arr = np.asarray(data, dtype=float)
    vmin = float(np.nanmin(arr))
    vmax = float(np.nanmax(arr))
    if not (np.isfinite(vmin) and np.isfinite(vmax)):
        return
    if abs(vmax - vmin) < 1e-15:
        vmax = vmin + 1e-9
    if vmin < center < vmax:
        norm = mcolors.TwoSlopeNorm(vmin=vmin, vcenter=center, vmax=vmax)
    else:
        norm = mcolors.Normalize(vmin=vmin, vmax=vmax)
    nrows, ncols = arr.shape
    for t in ax.texts:
        x, y = t.get_position()
        j = int(round(float(x) - 0.5))
        i = int(round(float(y) - 0.5))
        if not (0 <= i < nrows and 0 <= j < ncols):
            continue
        v = arr[i, j]
        if not np.isfinite(v):
            continue
        rgba = cmap(norm(v))
        lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
        t.set_color("#f5f5f5" if lum < 0.48 else "#1a1a1a")

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def load_model(model_path: str) -> cobra.Model:
    """Load metabolic model."""
    return cobra.io.load_matlab_model(model_path)

def load_experimental_conditions(parse_json: Path) -> Dict:
    """Load experimental conditions from parse result JSON."""
    with open(parse_json, 'r') as f:
        data = json.load(f)
    return data.get('experimental_conditions', {})

def setup_model_medium(model: cobra.Model, conditions: Dict) -> None:
    """Set up model medium based on experimental conditions."""
    # Setup inorganic exchanges
    inorganic_exchanges = ["EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
                          "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"]
    for rxn in model.exchanges:
        if rxn.id in inorganic_exchanges:
            rxn.lower_bound = -1000.0
    
    # Block alternative carbon sources
    primary_carbon_sources = ['glc', 'fru', 'gal', 'man', 'xyl', 'arab', 'rib', 'suc',
                             'mal', 'fum', 'cit', 'lac', 'pyr', 'ac_', 'for_',
                             'etoh', 'glyc', 'g6p', 'f6p', 'g1p']
    
    carbon_source = conditions.get('carbon_source', 'EX_glc__D_e')
    for rxn in model.exchanges:
        if rxn.id == carbon_source:
            continue
        rxn_id_lower = rxn.id.lower()
        for carbon_pattern in primary_carbon_sources:
            if carbon_pattern in rxn_id_lower:
                rxn.lower_bound = 0
                break
    
    # Setup carbon source
    for rxn in model.exchanges:
        if rxn.id == carbon_source:
            rxn.lower_bound = -conditions.get('carbon_uptake_rate', 10.0)
            break
    
    # Setup oxygen
    oxygen_availability = conditions.get('oxygen_availability', 'aerobic')
    for rxn in model.exchanges:
        if rxn.id == "EX_o2_e":
            if oxygen_availability == "aerobic":
                rxn.lower_bound = -conditions.get('oxygen_uptake_rate', 20.0)
            else:
                rxn.lower_bound = 0
            break

def identify_pathway_reactions(pathway_csv: Path, pathway_name: str) -> List[str]:
    """Identify reactions belonging to the target pathway."""
    if not pathway_csv.exists():
        print(f"  ⚠️  Pathway CSV not found: {pathway_csv}")
        return []
    
    df = pd.read_csv(pathway_csv)
    
    # Check available columns
    print(f"  CSV columns: {list(df.columns)}")
    
    # Try different column names
    category_col = None
    reaction_col = None
    
    for col in df.columns:
        if col == 'Category' or 'category' in col.lower():
            category_col = col
        if col == 'Reaction_ID' or ('reaction' in col.lower() and 'id' in col.lower()):
            reaction_col = col
    
    if category_col and reaction_col:
        pathway_reactions = df[df[category_col] == pathway_name][reaction_col].tolist()
        print(f"  ✓ Found {len(pathway_reactions)} reactions using columns: {category_col}, {reaction_col}")
    else:
        # Fallback: use model's subsystem information
        print(f"  ⚠️  CSV columns not found, using model subsystem information")
        pathway_reactions = []
    
    return pathway_reactions

def get_related_reactions(model: cobra.Model, pathway_reactions: List[str], 
                         max_depth: int = 2) -> Set[str]:
    """Get pathway reactions and their directly connected reactions."""
    related = set(pathway_reactions)
    
    # Get metabolites in pathway reactions
    pathway_metabolites = set()
    for rxn_id in pathway_reactions:
        try:
            rxn = model.reactions.get_by_id(rxn_id)
            pathway_metabolites.update([met.id for met in rxn.metabolites])
        except KeyError:
            continue
    
    # Find reactions that share metabolites with pathway reactions
    for rxn in model.reactions:
        if rxn.id in pathway_reactions:
            continue
        rxn_metabolites = set([met.id for met in rxn.metabolites])
        if rxn_metabolites & pathway_metabolites:  # Intersection
            related.add(rxn.id)
    
    return related

def run_fba(model: cobra.Model) -> cobra.Solution:
    """Run FBA optimization."""
    return model.optimize()

def knock_out_pathway(model: cobra.Model, pathway_reactions: List[str]) -> int:
    """Knock out all reactions in a pathway."""
    knocked_out = 0
    for rxn_id in pathway_reactions:
        try:
            rxn = model.reactions.get_by_id(rxn_id)
            rxn.lower_bound = 0
            rxn.upper_bound = 0
            knocked_out += 1
        except KeyError:
            continue
    return knocked_out

# =============================================================================
# LOCAL ESCHER MAP GENERATION
# =============================================================================

def generate_local_escher_map(flux_dict: Dict[str, float],
                              model: cobra.Model,
                              pathway_reactions: List[str],
                              related_reactions: Set[str],
                              output_path: Path,
                              title: str = "Local Flux Distribution") -> str:
    """Generate local Escher map showing only pathway-related reactions."""
    if not ESCHER_AVAILABLE:
        raise ImportError("escher library is required")
    
    print(f"  Generating local Escher map: {title}...")
    
    # Filter flux dict to only include pathway and related reactions
    local_flux_dict = {
        rxn_id: flux_dict.get(rxn_id, 0.0)
        for rxn_id in related_reactions
        if rxn_id in flux_dict
    }
    
    print(f"    Reactions in local map: {len(local_flux_dict)}")
    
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
        
        # Create builder with filtered flux data
        if ESCHER_MAP_PATH.exists():
            try:
                builder = escher.Builder(
                    model=model,
                    map_json=str(ESCHER_MAP_PATH),
                    reaction_data=local_flux_dict
                )
            except Exception as e:
                print(f"    ⚠️  Failed to use local map ({e}), trying map_name...")
                builder = escher.Builder(
                    model=model,
                    map_name=ESCHER_MAP_NAME,
                    reaction_data=local_flux_dict
                )
        else:
            builder = escher.Builder(
                model=model,
                map_name=ESCHER_MAP_NAME,
                reaction_data=local_flux_dict
            )
        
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
        
        print(f"    ✓ Saved: {output_path.name}")
        return str(output_path)
        
    finally:
        urllib.request.urlopen = original_urlopen

# =============================================================================
# HEATMAP GENERATION
# =============================================================================

def generate_flux_change_heatmap(flux_wt: Dict[str, float],
                                 flux_ko: Dict[str, float],
                                 model: cobra.Model,
                                 output_path: Path,
                                 top_n: int = 50) -> str:
    """Generate heatmap showing flux changes for top N reactions."""
    print(f"\nGenerating flux change heatmap...")
    
    # Calculate flux changes
    all_reactions = set(flux_wt.keys()) | set(flux_ko.keys())
    flux_changes = {}
    
    for rxn_id in all_reactions:
        wt_flux = flux_wt.get(rxn_id, 0.0)
        ko_flux = flux_ko.get(rxn_id, 0.0)
        flux_changes[rxn_id] = {
            'wt_flux': wt_flux,
            'ko_flux': ko_flux,
            'change': ko_flux - wt_flux,
            'change_pct': ((ko_flux - wt_flux) / abs(wt_flux) * 100) if abs(wt_flux) > 1e-6 else 0.0,
            'abs_change': abs(ko_flux - wt_flux)
        }
    
    # Select top N reactions by absolute change
    sorted_reactions = sorted(flux_changes.items(), 
                             key=lambda x: x[1]['abs_change'], 
                             reverse=True)[:top_n]
    
    reaction_ids = [rxn_id for rxn_id, _ in sorted_reactions]
    wt_values = [flux_changes[rxn_id]['wt_flux'] for rxn_id in reaction_ids]
    ko_values = [flux_changes[rxn_id]['ko_flux'] for rxn_id in reaction_ids]
    change_values = [flux_changes[rxn_id]['change'] for rxn_id in reaction_ids]
    
    # Get reaction names
    reaction_names = []
    for rxn_id in reaction_ids:
        try:
            rxn = model.reactions.get_by_id(rxn_id)
            name = rxn.name if rxn.name else rxn_id
            reaction_names.append(name[:30])  # Truncate
        except KeyError:
            reaction_names.append(rxn_id)
    
    # Create heatmap data
    heatmap_data = np.array([wt_values, ko_values, change_values])
    
    # Create figure
    fig, ax = plt.subplots(figsize=(max(16, top_n * 0.3), 8))
    
    cmap = _flux_heatmap_cmap()
    hm = sns.heatmap(heatmap_data,
                     xticklabels=reaction_ids,
                     yticklabels=['Wild-type\nFlux', 'Knockout\nFlux', 'Change\n(Δ)'],
                     cmap=cmap,
                     center=0,
                     cbar_kws={'label': 'Flux Value (mmol/gDW/h)'},
                     ax=ax,
                     fmt='.2f',
                     annot=True,
                     annot_kws={'fontsize': HM_ANNOT_FS_FULL})
    _apply_heatmap_cell_text_colors(hm, heatmap_data, cmap, center=0.0)
    
    ax.set_title(
        f'Flux Change Heatmap: Top {top_n} Reactions (Wild-type vs Pathway Knockout)',
        fontsize=HM_TITLE_FS,
        fontweight='bold',
        color=TEXT_COLOR,
        pad=HM_TITLE_PAD,
    )
    ax.set_xlabel('Reaction ID', fontsize=HM_AXIS_FS, color=TEXT_COLOR, labelpad=HM_LABELPAD)
    ax.set_ylabel('Condition', fontsize=HM_AXIS_FS, color=TEXT_COLOR, labelpad=HM_LABELPAD)
    
    plt.setp(
        ax.get_xticklabels(),
        rotation=90,
        ha='right',
        fontsize=HM_TICK_FS,
        color=TEXT_COLOR,
    )
    plt.setp(ax.get_yticklabels(), fontsize=HM_TICK_FS, color=TEXT_COLOR)
    
    cb = hm.collections[0].colorbar
    if cb is not None:
        cb.set_label(
            'Flux Value (mmol/gDW/h)',
            fontsize=HM_AXIS_FS,
            color=TEXT_COLOR,
            labelpad=HM_LABELPAD,
        )
        cb.ax.tick_params(labelsize=HM_TICK_FS - 1, colors=TEXT_COLOR)
    
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    
    print(f"✓ Heatmap saved: {output_path.name}")
    return str(output_path)

def generate_flux_change_heatmap_compact(flux_wt: Dict[str, float],
                                        flux_ko: Dict[str, float],
                                        model: cobra.Model,
                                        output_path: Path,
                                        top_n: int = 30) -> str:
    """Generate compact heatmap showing only flux changes (difference)."""
    print(f"\nGenerating compact flux change heatmap...")
    
    # Calculate flux changes
    all_reactions = set(flux_wt.keys()) | set(flux_ko.keys())
    flux_changes = {}
    
    for rxn_id in all_reactions:
        wt_flux = flux_wt.get(rxn_id, 0.0)
        ko_flux = flux_ko.get(rxn_id, 0.0)
        change = ko_flux - wt_flux
        flux_changes[rxn_id] = {
            'change': change,
            'abs_change': abs(change)
        }
    
    # Select top N reactions by absolute change
    sorted_reactions = sorted(flux_changes.items(), 
                             key=lambda x: x[1]['abs_change'], 
                             reverse=True)[:top_n]
    
    reaction_ids = [rxn_id for rxn_id, _ in sorted_reactions]
    change_values = [flux_changes[rxn_id]['change'] for rxn_id in reaction_ids]
    
    # Get reaction names
    reaction_names = []
    for rxn_id in reaction_ids:
        try:
            rxn = model.reactions.get_by_id(rxn_id)
            name = rxn.name if rxn.name else rxn_id
            reaction_names.append(f"{rxn_id}\n{name[:25]}")
        except KeyError:
            reaction_names.append(rxn_id)
    
    # Create heatmap data (single row)
    heatmap_data = np.array([change_values])
    
    # Create figure
    fig, ax = plt.subplots(figsize=(max(16, top_n * 0.4), 4))
    
    cmap = _flux_heatmap_cmap()
    hm = sns.heatmap(heatmap_data,
                     xticklabels=reaction_ids,
                     yticklabels=['Flux Change\n(Δ = KO - WT)'],
                     cmap=cmap,
                     center=0,
                     cbar_kws={'label': 'Flux Change (mmol/gDW/h)'},
                     ax=ax,
                     fmt='.2f',
                     annot=True,
                     annot_kws={'fontsize': HM_ANNOT_FS_COMPACT})
    _apply_heatmap_cell_text_colors(hm, heatmap_data, cmap, center=0.0)
    
    ax.set_title(
        f'Flux Change Heatmap: Top {top_n} Reactions with Largest Changes',
        fontsize=HM_TITLE_FS,
        fontweight='bold',
        color=TEXT_COLOR,
        pad=HM_TITLE_PAD,
    )
    ax.set_xlabel('Reaction ID', fontsize=HM_AXIS_FS, color=TEXT_COLOR, labelpad=HM_LABELPAD)
    
    plt.setp(
        ax.get_xticklabels(),
        rotation=90,
        ha='right',
        fontsize=HM_TICK_FS,
        color=TEXT_COLOR,
    )
    plt.setp(ax.get_yticklabels(), fontsize=HM_TICK_FS, color=TEXT_COLOR)
    
    cb = hm.collections[0].colorbar
    if cb is not None:
        cb.set_label(
            'Flux Change (mmol/gDW/h)',
            fontsize=HM_AXIS_FS,
            color=TEXT_COLOR,
            labelpad=HM_LABELPAD,
        )
        cb.ax.tick_params(labelsize=HM_TICK_FS - 1, colors=TEXT_COLOR)
    
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=DPI, bbox_inches='tight')
    plt.close()
    
    print(f"✓ Compact heatmap saved: {output_path.name}")
    return str(output_path)

# =============================================================================
# MAIN WORKFLOW
# =============================================================================

def main():
    """Main function to generate local maps and heatmap."""
    print("=" * 70)
    print("Generating Local Escher Maps and Heatmap for Pathway Knockout")
    print("=" * 70)
    print(f"Target pathway: {TARGET_PATHWAY}")
    print(f"Output directory: {OUTPUT_DIR}")
    
    # Step 1: Load model
    print("\n" + "=" * 70)
    print("Step 1: Loading model")
    print("=" * 70)
    model = load_model(MODEL_PATH)
    print(f"✓ Loaded model: {model.id}")
    
    # Step 2: Load experimental conditions
    print("\n" + "=" * 70)
    print("Step 2: Loading experimental conditions")
    print("=" * 70)
    conditions = load_experimental_conditions(FBA_PARSE_RESULT_JSON)
    print("✓ Loaded experimental conditions")
    
    # Step 3: Setup medium
    print("\n" + "=" * 70)
    print("Step 3: Setting up experimental conditions")
    print("=" * 70)
    setup_model_medium(model, conditions)
    print("✓ Medium configuration complete")
    
    # Step 4: Run Wild-type FBA
    print("\n" + "=" * 70)
    print("Step 4: Running Wild-type FBA")
    print("=" * 70)
    solution_wt = run_fba(model)
    flux_wt = solution_wt.fluxes.to_dict()
    growth_wt = solution_wt.objective_value
    print(f"✓ Wild-type growth rate: {growth_wt:.6f} h⁻¹")
    
    # Step 5: Identify pathway reactions
    print("\n" + "=" * 70)
    print("Step 5: Identifying pathway reactions")
    print("=" * 70)
    
    pathway_reactions = identify_pathway_reactions(FBA_PATHWAY_CSV, TARGET_PATHWAY)
    
    # If no reactions found from CSV, try model subsystem
    if not pathway_reactions:
        print("  Trying model subsystem information...")
        for rxn in model.reactions:
            if hasattr(rxn, 'subsystem') and rxn.subsystem:
                if TARGET_PATHWAY.lower() in rxn.subsystem.lower():
                    pathway_reactions.append(rxn.id)
        print(f"  ✓ Found {len(pathway_reactions)} reactions from model subsystem")
    
    if not pathway_reactions:
        # Manual list for Glycolysis in e_coli_core
        print("  Using manual Glycolysis reaction list for e_coli_core...")
        glycolysis_reactions = ['PGI', 'PFK', 'FBA', 'TPI', 'GAPD', 'PGK', 'PGM', 'ENO', 'PYK']
        pathway_reactions = [rxn_id for rxn_id in glycolysis_reactions 
                           if rxn_id in [r.id for r in model.reactions]]
        print(f"  ✓ Found {len(pathway_reactions)} reactions from manual list")
    
    print(f"\n✓ Total: {len(pathway_reactions)} reactions in pathway '{TARGET_PATHWAY}'")
    if pathway_reactions:
        print(f"  Reactions: {', '.join(pathway_reactions[:10])}")
        if len(pathway_reactions) > 10:
            print(f"  ... and {len(pathway_reactions) - 10} more")
    
    if not pathway_reactions:
        print("⚠️  Warning: No pathway reactions found. Cannot generate local maps.")
        return
    
    # Get related reactions (pathway + directly connected)
    related_reactions = get_related_reactions(model, pathway_reactions)
    print(f"✓ Found {len(related_reactions)} related reactions (pathway + connected)")
    
    # Step 6: Generate local wild-type Escher map
    print("\n" + "=" * 70)
    print("Step 6: Generating local wild-type Escher map")
    print("=" * 70)
    
    if ESCHER_AVAILABLE:
        local_wt_map_path = OUTPUT_DIR / "local_escher_map_wildtype_pathway.html"
        generate_local_escher_map(
            flux_wt,
            model,
            pathway_reactions,
            related_reactions,
            local_wt_map_path,
            title=f"Local Flux Distribution: {TARGET_PATHWAY} (Wild-type)"
        )
    else:
        print("⚠️  Skipping local Escher maps (escher library not available)")
    
    # Step 7: Knock out pathway
    print("\n" + "=" * 70)
    print("Step 7: Knocking out pathway")
    print("=" * 70)
    knocked_out = knock_out_pathway(model, pathway_reactions)
    print(f"✓ Knocked out {knocked_out} reactions")
    
    # Step 8: Run Knockout FBA
    print("\n" + "=" * 70)
    print("Step 8: Running Knockout FBA")
    print("=" * 70)
    solution_ko = run_fba(model)
    flux_ko = solution_ko.fluxes.to_dict()
    growth_ko = solution_ko.objective_value
    print(f"✓ Knockout growth rate: {growth_ko:.6f} h⁻¹")
    print(f"  Growth reduction: {(growth_wt - growth_ko) / growth_wt * 100:.2f}%")
    
    # Step 9: Generate local knockout Escher map
    print("\n" + "=" * 70)
    print("Step 9: Generating local knockout Escher map")
    print("=" * 70)
    
    if ESCHER_AVAILABLE:
        local_ko_map_path = OUTPUT_DIR / "local_escher_map_knockout_pathway.html"
        generate_local_escher_map(
            flux_ko,
            model,
            pathway_reactions,
            related_reactions,
            local_ko_map_path,
            title=f"Local Flux Distribution: {TARGET_PATHWAY} (Knocked Out)"
        )
    else:
        print("⚠️  Skipping local Escher maps (escher library not available)")
    
    # Step 10: Generate heatmaps
    print("\n" + "=" * 70)
    print("Step 10: Generating flux change heatmaps")
    print("=" * 70)
    
    # Full heatmap (WT, KO, Change)
    heatmap_full_path = OUTPUT_DIR / "flux_change_heatmap_full.png"
    generate_flux_change_heatmap(flux_wt, flux_ko, model, heatmap_full_path, top_n=50)
    
    # Compact heatmap (Change only)
    heatmap_compact_path = OUTPUT_DIR / "flux_change_heatmap_compact.png"
    generate_flux_change_heatmap_compact(flux_wt, flux_ko, model, heatmap_compact_path, top_n=30)
    
    # Summary
    print("\n" + "=" * 70)
    print("Summary")
    print("=" * 70)
    print(f"Pathway: {TARGET_PATHWAY}")
    print(f"Reactions in pathway: {len(pathway_reactions)}")
    print(f"Related reactions (for local maps): {len(related_reactions)}")
    print(f"\nGenerated files:")
    
    if ESCHER_AVAILABLE:
        print(f"  ✓ Local Escher maps:")
        print(f"    - local_escher_map_wildtype_pathway.html (before knockout)")
        print(f"    - local_escher_map_knockout_pathway.html (after knockout)")
    
    print(f"  ✓ Heatmaps:")
    print(f"    - flux_change_heatmap_full.png (WT, KO, Change - Top 50 reactions)")
    print(f"    - flux_change_heatmap_compact.png (Change only - Top 30 reactions)")
    
    print("\n✓ Analysis complete!")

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

