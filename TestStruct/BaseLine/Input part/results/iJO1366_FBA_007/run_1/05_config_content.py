"""
FBA Template Configuration
This file contains all configurable slots for the FBA analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all FBA template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.
"""

# =============================================================================
# CARBON SOURCE CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure the carbon source for FBA analysis

# SLOT: Carbon source exchange reaction ID
# Extracted from experimental plan: "Carbon source exchange (user-specified): EX_23camp(e)"
# Converted to model-style ID by replacing parentheses with _e
CARBON_SOURCE_EXCHANGE = "EX_23camp_e"  # user-specified sole carbon source (EX_23camp(e))

# Negative-control detection:
# - Carbon source was provided explicitly in the plan (EX_23camp(e)), and it does NOT
#   exactly match any confirmed negative-control exchange IDs. Therefore this is NOT
#   treated as a negative control and the carbon uptake is allowed.
# - Note: The plan suggested a recommended lower bound (-10 mmol/gDW/h) but marked it
#   as "recommended / pending confirmation". Per extraction rules, suggested/proposed
#   numeric values are NOT treated as confirmed; therefore a RAG/default-derived uptake
#   rate is used below instead of the suggested -10.

# SLOT: Carbon source uptake rate
# No confirmed numeric uptake rate in the plan (only a recommended -10 pending confirmation).
# Carbon source type is unknown in RAG terms; use safe default for unknown carbon sources.
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h (positive value; plan suggested -10 as lower bound but it was not confirmed)

# SLOT: Carbon source metabolite name
# Human-readable name extracted from "EX_23camp(e)" -> "23camp"
CARBON_SOURCE_METABOLITE = "23camp"

# SLOT: Whether to block other carbon sources
# Plan recommended closing other carbon sources ("Other carbon sources: set lower bound = 0 (closed)")
# Medium_type is minimal (M9-like) in plan -> block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Plan indicates aerobic conditions (recommended EX_o2(e) uptake for aerobic)
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# The plan provided a recommended value (-20 mmol/gDW/h) but it was marked as "recommended / pending confirmation".
# Per extraction rules, do not extract suggested/proposed numeric values. Use default for aerobic conditions.
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h (default for aerobic; plan recommended -20 but it was not confirmed)

# SLOT: Oxygen exchange reaction ID
# Use default exchange id; plan referenced EX_o2(e) which maps to EX_o2_e
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Plan recommends closing all other carbon sources (handled via BLOCK_OTHER_CARBON_SOURCES).
# No explicit reaction list provided in the plan, so leave empty.
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# No custom bounds explicitly confirmed in the plan (plan listed recommended bounds but marked pending).
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Plan: "GAM/NGAM: use model defaults unless user requests override." -> use None to keep model default
NGAM_VALUE = None

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Use model default / not overridden
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Plan: Minimal medium (M9-like) recommended in Section 3
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Plan: allow typical M9-like inorganic exchanges (EX_nh4, EX_pi, EX_so4, etc.)
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# No specific auxotrophic supplements requested in the plan
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
# Validate that EX_23camp_e exists in the loaded model (helps catch naming differences like EX_23camp(e) vs EX_23camp_e)
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence  
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
REPORT_EXCHANGE_FLUXES = False

# SLOT: Debug mode
DEBUG_MODE = False

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

FIGURE_SIZE = (18, 12)
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# SLOT: Glucose uptake rates to test (kept as default; sensitivity analyses can still be run)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (kept as default)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Default test gene set retained; user can override if they provide specific genes
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

KEY_REACTIONS = [
    'BIOMASS_Ec_iJO1366_core_53p95M',  # Biomass reaction specified in plan for iJO1366
    'EX_23camp_e',                     # Carbon source exchange (user-specified)
    'EX_o2_e',                         # Oxygen exchange - electron acceptor
    'EX_co2_e',                        # CO2 exchange - waste product
    'EX_h2o_e',                        # Water exchange - byproduct
    'ATPS4rpp',                        # ATP synthase - energy production
    'CYTBO3_4pp'                       # Cytochrome oxidase - respiration
]

# =============================================================================
# PATHWAY CATEGORIZATION SLOTS
# =============================================================================

PATHWAY_PATTERNS = {
    'Exchange': ['EX_'],
    'Transport': ['pp', 'ex', 't'],
    'Biomass': ['BIOMASS'],
    'Energy': ['ATPS', 'NADH', 'CYTBO'],
    'Glycolysis': ['PYK', 'PGI', 'FBP', 'GAPD', 'PGK', 'PGM', 'ENO'],
    'TCA_Cycle': ['PDH', 'CS', 'AKGDH', 'SUCOAS', 'FUM', 'MDH'],
    'Pentose_Phosphate': ['G6PDH2r', 'PGL', 'GND', 'RPE', 'RPI']
}

# =============================================================================
# VISUALIZATION SLOTS
# =============================================================================

COLOR_SCHEME = {
    'growth_curve': 'navy',
    'oxygen_curve': 'darkred',
    'flux_bars': 'steelblue',
    'uptake': 'lightcoral',
    'secretion': 'lightblue',
    'conditions': ['green', 'orange', 'red']
}

PLOT_LABELS = {
    'main_title': 'Metabolic Model - Flux Balance Analysis Results',
    'growth_vs_glucose': 'Growth Rate vs Glucose Uptake',
    'growth_vs_oxygen': 'Growth Rate vs Oxygen Availability',
    'pathway_distribution': 'Active Reactions by Pathway Category',
    'top_fluxes': 'Top 15 Reaction Fluxes',
    'exchange_fluxes': 'Total Uptake vs Secretion Fluxes',
    'condition_comparison': 'Growth Rate Under Different Conditions'
}

# =============================================================================
# VALIDATION SLOTS
# =============================================================================

REQUIRED_REACTIONS = [
    'EX_23camp_e',  # Carbon exchange required by this experiment (user-specified)
    'EX_o2_e'       # Oxygen exchange - required for aerobic simulation
]

# Baseline growth rate left as template default; user can recompute and set if desired
BASELINE_GROWTH_RATE = 0.876997

# =============================================================================
# ERROR HANDLING SLOTS
# =============================================================================

CONTINUE_ON_MISSING_REACTIONS = True
SHOW_MISSING_REACTION_WARNINGS = True

# =============================================================================
# BACKWARD COMPATIBILITY ALIASES (NEW)
# =============================================================================

if 'GAM' not in globals():
    GAM = GAM_VALUE

if 'NGAM' not in globals():
    NGAM = NGAM_VALUE

if 'NGAM_REACTION' not in globals():
    NGAM_REACTION = NGAM_REACTION_ID

# =============================================================================
# PERFORMANCE SLOTS
# =============================================================================

MAX_TOP_FLUXES = 15
MAX_EXCHANGE_REACTIONS = 10
SAVE_INTERMEDIATE_RESULTS = True

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    
    # Ensure essential lists are not empty
    if not GLUCOSE_UPTAKE_RATES:
        errors.append("GLUCOSE_UPTAKE_RATES cannot be empty")
    if not OXYGEN_AVAILABILITY_RATES:
        errors.append("OXYGEN_AVAILABILITY_RATES cannot be empty")
    if not KEY_REACTIONS:
        errors.append("KEY_REACTIONS cannot be empty")
    
    # Check if threshold is positive
    if SIGNIFICANT_FLUX_THRESHOLD <= 0:
        errors.append("SIGNIFICANT_FLUX_THRESHOLD must be positive")
    
    # Carbon source checks
    if VALIDATE_CARBON_SOURCE and (not CARBON_SOURCE_EXCHANGE or not isinstance(CARBON_SOURCE_EXCHANGE, str)):
        errors.append("CARBON_SOURCE_EXCHANGE must be a non-empty string when validation is enabled")
    if VALIDATE_OXYGEN_EXCHANGE and (not OXYGEN_EXCHANGE_ID or not isinstance(OXYGEN_EXCHANGE_ID, str)):
        errors.append("OXYGEN_EXCHANGE_ID must be a non-empty string when validation is enabled")
    
    # Ensure uptake rates are positive numbers
    if CARBON_UPTAKE_RATE is None or CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE must be a non-negative number (positive uptake rate expected). Set to 0.0 for blocked carbon sources.")
    if OXYGEN_AVAILABILITY == "aerobic" and (OXYGEN_UPTAKE_RATE is None or OXYGEN_UPTAKE_RATE < 0):
        errors.append("OXYGEN_UPTAKE_RATE must be a non-negative number for aerobic conditions (use 0.0 for anaerobic).")
    
    return errors

def get_config_summary():
    """Return a summary of the current configuration"""
    return {
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI
        },
        'analysis': {
            'carbon_source_exchange': CARBON_SOURCE_EXCHANGE,
            'carbon_uptake_rate': CARBON_UPTAKE_RATE,
            'carbon_metabolite': CARBON_SOURCE_METABOLITE,
            'block_other_c_sources': BLOCK_OTHER_CARBON_SOURCES,
            'oxygen_availability': OXYGEN_AVAILABILITY,
            'oxygen_rate': OXYGEN_UPTAKE_RATE,
            'glucose_rates': GLUCOSE_UPTAKE_RATES,
            'oxygen_rates': OXYGEN_AVAILABILITY_RATES,
            'flux_threshold': SIGNIFICANT_FLUX_THRESHOLD,
            'test_genes': TEST_GENES,
            'key_reactions': KEY_REACTIONS
        },
        'validation_errors': validate_config()
    }

if __name__ == "__main__":
    # Print configuration summary when run directly
    summary = get_config_summary()
    print("FBA Template Configuration Summary:")
    print("=" * 50)
    
    for section, config in summary.items():
        if section != 'validation_errors':
            print(f"\n{section.upper()}:")
            for key, value in config.items():
                print(f"  {key}: {value}")
    
    errors = summary['validation_errors']
    if errors:
        print(f"\nVALIDATION ERRORS:")
        for error in errors:
            print(f"  - {error}")
    else:
        print(f"\nConfiguration is valid!")