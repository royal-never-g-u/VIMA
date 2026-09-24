#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FBA Pathway Knockout Visualization Script

This script:
1. Loads model from downloads/e_coli_core.mat
2. Reads experimental conditions from FBA test results
3. Sets up medium conditions (same as original FBA)
4. Runs Wild-type FBA → obtains flux distribution 1
5. Identifies pathway to knockout (from pathway_analysis.csv or user specification)
6. Knocks out pathway (sets all pathway reaction bounds to 0)
7. Runs Knockout FBA → obtains flux distribution 2
8. Generates 4 visualization files:
 a. Escher map: Initial FBA flux distribution (wild-type)
 b. Escher map: Post-knockout flux distribution
 c. Bar chart: Four main extracellular metabolite exchanges (WT vs pathway KO)
 d. Bar chart: Main reaction flux comparison (top N, WT vs KO)

Usage:
 python BioLLM/FluxShowCase/PathwayAnalysis/visualize_fba_pathway_knockout.py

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
matplotlib.use('Agg') # Use non-interactive backend
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
# Match GeneKnockout top_flux_comparison / fba_top_8: Arial, clean sans-serif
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
FBA_PATHWAY_CSV = FBA_TEST_RESULTS_DIR / "07_experiment_outputs" / "pathway_analysis.csv"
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

# Pathway to knockout (default: Glycolysis, can be changed)
# Options: "Glycolysis", "TCA_Cycle", "Pentose_Phosphate", etc.
TARGET_PATHWAY = "Glycolysis"

# Output directory
OUTPUT_DIR = script_dir

# Visualization settings
FIGURE_SIZE = (14, 10)
DPI = 300
# Pastel WT/KO for reaction flux comparison (aligned with GeneKnockout top_flux_comparison)
COLOR_WT = "#C6CEE8"
COLOR_KO = "#E8B8D0"
# Metabolite-only figure: same "soft cool vs warm" pairing, distinct hex from flux chart (side-by-side clarity)
METABOLITE_COLOR_WT = "#A8D4E8"
METABOLITE_COLOR_KO = "#E8CCAE"
TEXT_COLOR = "#333333"
SPINE_COLOR = "#333333"
# Bar thickness / spacing — same ratios as visualize_gene_knockout_flux.py (script25)
_V25_BAR = 0.13 * 0.3
_V25_GAP = 0.032 * 0.3
_V25_STEP = _V25_BAR + _V25_GAP
_V25_XSCALE = 4.25

# Metabolite exchange figure: prefer organic byproducts; thresholds for "non-zero in WT + changed after knockout"
METABOLITE_NUTRIENT_EXCLUDE = frozenset({
 "EX_glc__D_e", "EX_o2_e", "EX_nh4_e", "EX_pi_e",
})
METABOLITE_ORGANIC_PREFERENCE = [
 "EX_co2_e", "EX_ac_e", "EX_etoh_e", "EX_succ_e", "EX_for_e", "EX_pyr_e",
 "EX_lac__D_e", "EX_lac__L_e", "EX_acald_e", "EX_fum_e", "EX_mal__L_e", "EX_akg_e",
]
METABOLITE_EXCHANGE_LABELS = {
 "EX_co2_e": "CO2",
 "EX_ac_e": "Acetate",
 "EX_etoh_e": "Ethanol",
 "EX_succ_e": "Succinate",
 "EX_for_e": "Formate",
 "EX_pyr_e": "Pyruvate",
 "EX_lac__D_e": "D-Lactate",
 "EX_lac__L_e": "L-Lactate",
 "EX_acald_e": "Acetaldehyde",
 "EX_fum_e": "Fumarate",
 "EX_mal__L_e": "L-Malate",
 "EX_akg_e": "α-Ketoglutarate",
 "EX_h2o_e": "H2O",
 "EX_h_e": "H+",
 "EX_glu__L_e": "L-Glutamate",
 "EX_gln__L_e": "L-Glutamine",
}
METABOLITE_MIN_WT_ABS = 0.01 # mmol/gDW/h
METABOLITE_MIN_DELTA_ABS = 0.01
METABOLITE_EXCHANGE_PLOT_MAX = 4
TOP_N_REACTIONS = 4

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


def _safe_exchange_flux(flux_dict: Dict[str, float], rxn_id: str) -> float:
 v = flux_dict.get(rxn_id, 0.0)
 try:
 x = float(v)
 if np.isnan(x) or np.isinf(x):
 return 0.0
 return x
 except (TypeError, ValueError):
 return 0.0


def select_metabolite_exchanges_for_plot(
 flux_wt: Dict[str, float],
 flux_ko: Dict[str, float],
 model: cobra.Model,
 max_n: int = METABOLITE_EXCHANGE_PLOT_MAX,
) -> List[str]:
 """
 Exchanges to plot: require |WT| and |WT−KO| above thresholds; prefer organic byproducts
 then other extracellular flows (e.g. CO2 / acetate first, then H2O / H+ if needed).
 """
 model_ids = {r.id for r in model.reactions}

 def delta_score(rid: str) -> Optional[float]:
 if rid not in model_ids:
 return None
 fw = _safe_exchange_flux(flux_wt, rid)
 fk = _safe_exchange_flux(flux_ko, rid)
 if abs(fw) < METABOLITE_MIN_WT_ABS:
 return None
 if abs(fw - fk) < METABOLITE_MIN_DELTA_ABS:
 return None
 return abs(fw - fk)

 selected: List[str] = []
 seen = set()

 organic = [rid for rid in METABOLITE_ORGANIC_PREFERENCE if rid in model_ids]
 other: List[str] = []
 for r in model.exchanges:
 rid = r.id
 if not rid.startswith("EX_") or rid in METABOLITE_NUTRIENT_EXCLUDE:
 continue
 if rid in organic:
 continue
 other.append(rid)
 other.sort()

 for tier in (organic, other):
 scored: List[Tuple[float, str]] = []
 for rid in tier:
 s = delta_score(rid)
 if s is not None:
 scored.append((s, rid))
 scored.sort(reverse=True, key=lambda x: x[0])
 for _, rid in scored:
 if rid in seen:
 continue
 seen.add(rid)
 selected.append(rid)
 if len(selected) >= max_n:
 return selected
 return selected


def _swap_h2o_acetate_in_place(
 met_ids: List[str],
 labels: List[str],
 wt_values: List[float],
 ko_values: List[float],
) -> None:
 """Swap x-order of H2O vs acetate so labels/legend overlap the shorter acetate bars instead of H2O."""
 if "EX_h2o_e" not in met_ids or "EX_ac_e" not in met_ids:
 return
 i_h2o = met_ids.index("EX_h2o_e")
 i_ac = met_ids.index("EX_ac_e")
 for seq in (met_ids, labels, wt_values, ko_values):
 seq[i_h2o], seq[i_ac] = seq[i_ac], seq[i_h2o]


def _exchange_xtick_label(model: cobra.Model, rxn_id: str) -> str:
 if rxn_id in METABOLITE_EXCHANGE_LABELS:
 return METABOLITE_EXCHANGE_LABELS[rxn_id]
 try:
 rxn = model.reactions.get_by_id(rxn_id)
 name = (rxn.name or "").strip()
 if name:
 return (name[:22] + "…") if len(name) > 22 else name
 except KeyError:
 pass
 return rxn_id.replace("EX_", "").replace("_e", "")

# Default uptake rates (from FBA template defaults)
DEFAULT_CARBON_UPTAKE_RATE = 10.0 # mmol/gDW/h
DEFAULT_OXYGEN_UPTAKE_RATE = 20.0 # mmol/gDW/h

# Inorganic exchanges
INORGANIC_EXCHANGES = [
 "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
 "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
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

def load_experimental_conditions(json_path: Optional[Path] = None) -> Dict:
 """Load experimental conditions from JSON or use defaults."""
 conditions = {}
 
 if json_path and json_path.exists():
 with open(json_path, 'r') as f:
 data = json.load(f)
 # Extract conditions if available
 conditions['carbon_source'] = 'EX_glc__D_e' # Default from FBA
 conditions['oxygen_availability'] = 'aerobic' # Default from FBA
 else:
 # Use defaults from FBA template
 conditions['carbon_source'] = 'EX_glc__D_e'
 conditions['oxygen_availability'] = 'aerobic'
 
 print(f"✓ Experimental conditions:")
 print(f" Carbon source: {conditions['carbon_source']}")
 print(f" Oxygen: {conditions['oxygen_availability']}")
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
 print(f"⚠️ Warning: Carbon source exchange {carbon_source} not found")
 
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
 print(f"⚠️ Warning: Oxygen exchange EX_o2_e not found")
 
 print("✓ Medium configuration complete")

def identify_pathway_reactions(pathway_csv: Path, pathway_name: str) -> List[str]:
 """Identify reactions belonging to the target pathway."""
 if not pathway_csv.exists():
 print(f"⚠️ Warning: Pathway CSV not found: {pathway_csv}")
 return []
 
 df = pd.read_csv(pathway_csv)
 
 # Filter by pathway category
 pathway_reactions = df[df['Category'] == pathway_name]['Reaction_ID'].tolist()
 
 print(f"\n✓ Identified {len(pathway_reactions)} reactions in pathway '{pathway_name}':")
 for rxn_id in pathway_reactions[:10]: # Show first 10
 print(f" - {rxn_id}")
 if len(pathway_reactions) > 10:
 print(f" ... and {len(pathway_reactions) - 10} more")
 
 return pathway_reactions

def knock_out_pathway(model: cobra.Model, pathway_reactions: List[str]) -> int:
 """Knock out all reactions in a pathway by setting bounds to zero."""
 knocked_out = 0
 
 for rxn_id in pathway_reactions:
 try:
 rxn = model.reactions.get_by_id(rxn_id)
 rxn.lower_bound = 0
 rxn.upper_bound = 0
 knocked_out += 1
 except KeyError:
 print(f" ⚠️ Reaction {rxn_id} not found in model")
 
 print(f"✓ Knocked out {knocked_out}/{len(pathway_reactions)} reactions")
 return knocked_out

def run_fba(model: cobra.Model) -> cobra.Solution:
 """Run FBA optimization."""
 solution = model.optimize()
 
 if solution.status != 'optimal':
 print(f" ⚠️ Warning: FBA status: {solution.status}")
 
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
 print(f" ⚠️ Failed to use map_name ({e}), trying local map...")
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
 print(f" ⚠️ Error saving HTML: {e}")
 builder.save_html(str(output_path))
 
 print(f"✓ Escher map saved to: {output_path}")
 return str(output_path)
 
 finally:
 urllib.request.urlopen = original_urlopen

def plot_metabolite_exchange_comparison(flux_wt: Dict[str, float],
 flux_ko: Dict[str, float],
 model: cobra.Model,
 output_path: Path) -> str:
 """
 Grouped bar chart: up to four extracellular exchanges with non-negligible WT flux
 and |WT−KO| above threshold (organic byproducts first), style = GeneKnockout top_flux_comparison.
 """
 print(f"\nGenerating metabolite exchange comparison chart...")

 met_ids = select_metabolite_exchanges_for_plot(flux_wt, flux_ko, model, METABOLITE_EXCHANGE_PLOT_MAX)
 labels = [_exchange_xtick_label(model, rid) for rid in met_ids]
 wt_values = [_safe_exchange_flux(flux_wt, rid) for rid in met_ids]
 ko_values = [_safe_exchange_flux(flux_ko, rid) for rid in met_ids]
 _swap_h2o_acetate_in_place(met_ids, labels, wt_values, ko_values)
 if met_ids:
 print(
 f" Criteria: |WT| ≥ {METABOLITE_MIN_WT_ABS}, |WT−KO| ≥ {METABOLITE_MIN_DELTA_ABS} "
 f"(organic exchanges ranked first; H2O ↔ Acetate order swapped for layout)"
 )
 for rid, w, k in zip(met_ids, wt_values, ko_values):
 print(f" {rid}: WT={w:.4f}, KO={k:.4f}, Δ={w - k:.4f}")

 n = len(met_ids)
 bar_width = _V25_BAR * _V25_XSCALE
 half_step = _V25_STEP * _V25_XSCALE / 2.0
 group_pitch = 2.0 * _V25_STEP * _V25_XSCALE

 if n == 0:
 fig, ax = plt.subplots(figsize=(6.4, 4.0))
 ax.text(
 0.5,
 0.5,
 "No exchange met criteria:\n"
 f"|WT| ≥ {METABOLITE_MIN_WT_ABS} and |WT−KO| ≥ {METABOLITE_MIN_DELTA_ABS}\n"
 "(mmol/gDW/h)",
 ha="center",
 va="center",
 transform=ax.transAxes,
 fontsize=14,
 color=TEXT_COLOR,
 )
 ax.set_axis_off()
 plt.tight_layout()
 os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
 plt.savefig(output_path, dpi=DPI, bbox_inches="tight", pad_inches=0.15, facecolor="white")
 plt.close()
 print(f"✓ Metabolite exchange chart (no qualifying exchanges) saved to: {output_path}")
 return str(output_path)

 x = np.arange(n, dtype=float) * group_pitch

 if n <= 4:
 fig_w, fig_h = 6.4, 6.0
 else:
 fig_w, fig_h = max(6.4, 3.2 + n * 1.05), 6.2
 fig, ax = plt.subplots(figsize=(fig_w, fig_h))

 bars1 = ax.bar(
 x - half_step,
 wt_values,
 bar_width,
 label="Wild-type",
 color=METABOLITE_COLOR_WT,
 edgecolor="none",
 zorder=3,
 )
 bars2 = ax.bar(
 x + half_step,
 ko_values,
 bar_width,
 label="Pathway knockout",
 color=METABOLITE_COLOR_KO,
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

 all_values = wt_values + ko_values
 ymax_abs = max(abs(v) for v in all_values) if all_values else 1.0
 for bar, v in zip(bars1, wt_values):
 _label_bar(bar, v, ymax_abs)
 for bar, v in zip(bars2, ko_values):
 _label_bar(bar, v, ymax_abs)

 ax.set_ylabel("Exchange flux (mmol/gDW/h)", fontsize=17, color=TEXT_COLOR, labelpad=10)
 ax.set_title(
 f"Metabolite Exchange: Wild-type vs Pathway Knockout ({TARGET_PATHWAY})",
 fontsize=18,
 fontweight="bold",
 color=TEXT_COLOR,
 pad=14,
 )
 ax.set_xticks(x)
 ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=15, color=TEXT_COLOR)
 _pad = _x_outer_pad(bar_width, half_offset=half_step)
 ax.set_xlim(x.min() - _pad, x.max() + _pad)
 ax.tick_params(axis="y", labelsize=16, colors=TEXT_COLOR)

 legend_elements = [
 Patch(facecolor=METABOLITE_COLOR_WT, edgecolor="none", label="Wild-type"),
 Patch(facecolor=METABOLITE_COLOR_KO, edgecolor="none", label="Pathway knockout"),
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

 print(f"✓ Metabolite exchange chart saved to: {output_path}")
 return str(output_path)

def plot_flux_comparison_histogram(flux_wt: Dict[str, float],
 flux_ko: Dict[str, float],
 model: cobra.Model,
 output_path: Path,
 top_n: int = TOP_N_REACTIONS) -> str:
 """Plot grouped bar chart: top fluxes WT vs pathway KO (style = GeneKnockout top_flux_comparison)."""
 print(f"\nGenerating flux comparison histogram...")
 
 # Same ranking as before: top N by |flux| in WT (data unchanged)
 flux_abs_wt = {k: abs(v) for k, v in flux_wt.items()}
 top_reactions = sorted(flux_abs_wt.items(), key=lambda x: x[1], reverse=True)[:top_n]
 top_reaction_ids = [rxn_id for rxn_id, _ in top_reactions]

 wt_flux_values = [flux_wt.get(rxn_id, 0.0) for rxn_id in top_reaction_ids]
 ko_flux_values = [flux_ko.get(rxn_id, 0.0) for rxn_id in top_reaction_ids]

 n = len(top_reaction_ids)
 bar_width = _V25_BAR * _V25_XSCALE
 half_step = _V25_STEP * _V25_XSCALE / 2.0
 group_pitch = 2.0 * _V25_STEP * _V25_XSCALE
 x = np.arange(n, dtype=float) * group_pitch

 # Compact canvas for n<=4 (same footprint as GeneKnockout top_flux_comparison.png)
 if n <= 4:
 fig_w, fig_h = 6.4, 6.0
 else:
 fig_w, fig_h = max(6.4, 3.2 + n * 1.05), 6.2
 fig, ax = plt.subplots(figsize=(fig_w, fig_h))

 bars1 = ax.bar(
 x - half_step,
 wt_flux_values,
 bar_width,
 label="Wild-type",
 color=COLOR_WT,
 edgecolor="none",
 zorder=3,
 )
 bars2 = ax.bar(
 x + half_step,
 ko_flux_values,
 bar_width,
 label="Pathway knockout",
 color=COLOR_KO,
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

 all_values = wt_flux_values + ko_flux_values
 ymax_abs = max(abs(v) for v in all_values) if all_values else 1.0
 for bar, v in zip(bars1, wt_flux_values):
 _label_bar(bar, v, ymax_abs)
 for bar, v in zip(bars2, ko_flux_values):
 _label_bar(bar, v, ymax_abs)

 ax.set_ylabel("Flux Value (mmol/gDW/h)", fontsize=17, color=TEXT_COLOR, labelpad=10)
 ax.set_title(
 f"Top {top_n} Flux Comparison: Wild-type vs Pathway Knockout ({TARGET_PATHWAY})",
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
 Patch(facecolor=COLOR_WT, edgecolor="none", label="Wild-type"),
 Patch(facecolor=COLOR_KO, edgecolor="none", label="Pathway knockout"),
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

# =============================================================================
# MAIN WORKFLOW
# =============================================================================

def main():
 """Main workflow function."""
 print("=" * 70)
 print("FBA Pathway Knockout Visualization")
 print("=" * 70)
 print(f"Target pathway: {TARGET_PATHWAY}")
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
 
 # Step 3: Setup medium
 print("\n" + "=" * 70)
 print("Step 3: Setting up experimental conditions")
 print("=" * 70)
 setup_model_medium(model, conditions)
 
 # Step 4: Run Wild-type FBA
 print("\n" + "=" * 70)
 print("Step 4: Running Wild-type FBA")
 print("=" * 70)
 solution_wt = run_fba(model)
 flux_wt = solution_wt.fluxes.to_dict()
 growth_wt = solution_wt.objective_value
 
 # Get biomass flux
 biomass_reaction = None
 for rxn in model.reactions:
 if 'BIOMASS' in rxn.id.upper() or 'biomass' in (rxn.name or '').lower():
 biomass_reaction = rxn.id
 break
 
 biomass_wt = flux_wt.get(biomass_reaction, growth_wt) if biomass_reaction else growth_wt
 
 print(f" Growth rate: {growth_wt:.6f} h⁻¹")
 print(f" Biomass flux: {biomass_wt:.6f} mmol/gDW/h")
 
 # Step 5: Identify pathway reactions
 print("\n" + "=" * 70)
 print("Step 5: Identifying pathway reactions")
 print("=" * 70)
 pathway_reactions = identify_pathway_reactions(FBA_PATHWAY_CSV, TARGET_PATHWAY)
 
 if not pathway_reactions:
 print(f"⚠️ Warning: No reactions found for pathway '{TARGET_PATHWAY}'")
 print(" Available pathways in CSV:")
 if FBA_PATHWAY_CSV.exists():
 df = pd.read_csv(FBA_PATHWAY_CSV)
 print(f" {', '.join(df['Category'].unique())}")
 return
 
 # Step 6: Knock out pathway
 print("\n" + "=" * 70)
 print("Step 6: Knocking out pathway")
 print("=" * 70)
 knocked_out = knock_out_pathway(model, pathway_reactions)
 
 if knocked_out == 0:
 print("⚠️ Warning: No reactions were knocked out. Cannot proceed.")
 return
 
 # Step 7: Run Knockout FBA
 print("\n" + "=" * 70)
 print("Step 7: Running Knockout FBA")
 print("=" * 70)
 solution_ko = run_fba(model)
 flux_ko = solution_ko.fluxes.to_dict()
 growth_ko = solution_ko.objective_value
 
 # Get biomass flux
 biomass_ko = flux_ko.get(biomass_reaction, growth_ko) if biomass_reaction else growth_ko
 
 print(f" Growth rate: {growth_ko:.6f} h⁻¹")
 print(f" Biomass flux: {biomass_ko:.6f} mmol/gDW/h")
 print(f" Growth reduction: {(growth_wt - growth_ko) / growth_wt * 100:.2f}%")
 
 # Step 8: Generate visualizations
 print("\n" + "=" * 70)
 print("Step 8: Generating visualizations")
 print("=" * 70)
 
 visualization_files = []
 
 # 8a. Escher map: Initial FBA flux distribution
 if ESCHER_AVAILABLE:
 escher_map_wt_path = OUTPUT_DIR / "fba_pathway_knockout_wt_flux_map.html"
 generate_escher_map_html(
 flux_wt, model, escher_map_wt_path,
 escher_map_path=str(ESCHER_MAP_PATH) if ESCHER_MAP_PATH.exists() else None,
 map_name=ESCHER_MAP_NAME,
 title=f"Initial FBA Flux Distribution (Wild-type, {TARGET_PATHWAY} Active)"
 )
 visualization_files.append(str(escher_map_wt_path))
 else:
 print("⚠️ Skipping Escher maps (escher library not available)")
 
 # 8b. Escher map: Post-knockout flux distribution
 if ESCHER_AVAILABLE:
 escher_map_ko_path = OUTPUT_DIR / "fba_pathway_knockout_ko_flux_map.html"
 generate_escher_map_html(
 flux_ko, model, escher_map_ko_path,
 escher_map_path=str(ESCHER_MAP_PATH) if ESCHER_MAP_PATH.exists() else None,
 map_name=ESCHER_MAP_NAME,
 title=f"Post-Knockout Flux Distribution ({TARGET_PATHWAY} Knocked Out)"
 )
 visualization_files.append(str(escher_map_ko_path))
 
 # 8c. Metabolite exchange comparison (no growth/biomass panel)
 growth_impact_path = OUTPUT_DIR / "fba_pathway_knockout_growth_impact.png"
 plot_metabolite_exchange_comparison(flux_wt, flux_ko, model, growth_impact_path)
 visualization_files.append(str(growth_impact_path))
 
 # 8d. Histogram: Flux comparison
 flux_comparison_path = OUTPUT_DIR / "fba_pathway_knockout_flux_comparison.png"
 plot_flux_comparison_histogram(flux_wt, flux_ko, model, flux_comparison_path)
 visualization_files.append(str(flux_comparison_path))
 
 # Summary
 print("\n" + "=" * 70)
 print("Summary")
 print("=" * 70)
 print(f"Pathway knocked out: {TARGET_PATHWAY}")
 print(f"Reactions knocked out: {knocked_out}")
 print(f"Wild-type growth rate: {growth_wt:.6f} h⁻¹")
 print(f"Knockout growth rate: {growth_ko:.6f} h⁻¹")
 print(f"Growth reduction: {(growth_wt - growth_ko) / growth_wt * 100:.2f}%")
 print(f"\nGenerated {len(visualization_files)} visualization files:")
 for file_path in visualization_files:
 print(f" - {file_path}")
 
 print("\n✓ Analysis complete!")

if __name__ == "__main__":
 main()

