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

# NOTE: Experimental plan specifies "Carbon_source_exchange: EX_arbt(e)".
# Mapping: normalize parentheses notation to model-style ID by replacing "(e)" -> "_e".
# Decision on negative control:
# - Confirmed negative control list included "arbt[e]" (bracket notation) but the plan
#   provides "EX_arbt(e)". PRIMARY-method requires exact character match; this is NOT
#   an exact match. Carbon source is present in configuration, so we treat this as a
#   positive control (growth expected) and set a normal uptake rate.
CARBON_SOURCE_EXCHANGE = "EX_arbt_e"  # Mapped from plan's "EX_arbt(e)"; user to confirm exact model ID

# SLOT: Carbon source uptake rate
# Decision: Plan proposed -10 mmol/gDW/h but marked "proposed defaults" (do NOT extract proposed values).
# Carbon "arbt" inferred as arabitol (a sugar / sugar-alcohol) -> use standard sugar uptake rate.
# Use conservative default for sugars: 10.0 mmol/gDW/h
CARBON_UPTAKE_RATE = 10.0  # Selected based on sugar category (arabitol); plan did not provide confirmed numeric value

# SLOT: Carbon source metabolite name
# Purpose: Human-readable name of the carbon source for documentation
# Extracted from carbon source ID (normalized) -> use common name "arabitol"
CARBON_SOURCE_METABOLITE = "arabitol"

# SLOT: Whether to block other carbon sources
# Plan specified medium_type: Minimal -> block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Plan included a proposed oxygen uptake constraint (EX_o2(e) lower bound = -20) and
# described aerobic conditions. Treat as aerobic (positive control).
OXYGEN_AVAILABILITY = "aerobic"  # Extracted intent from plan (proposed EX_o2 lower bound and explicit "aerobic" context)

# SLOT: Oxygen uptake rate
# Plan's oxygen uptake numeric value was proposed/default and not confirmed by user -> use standard default for aerobic
OXYGEN_UPTAKE_RATE = 18.5  # Default aerobic oxygen uptake (mmol/gDW/h)

# SLOT: Oxygen exchange reaction ID
# Normalize plan notation "EX_o2(e)" -> "EX_o2_e"
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================

# SLOT: Forced zero flux reactions
# Plan intent: "All other carbon source exchanges: set to 0 to enforce sole carbon source"
# This behavior is controlled via BLOCK_OTHER_CARBON_SOURCES = True, so keep explicit list empty.
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Plan provided proposed bounds but marked as awaiting confirmation; none are confirmed.
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================

# Plan did not specify NGAM or GAM explicitly -> leave as None to use model defaults
NGAM_VALUE = None
NGAM_REACTION_ID = "ATPM"
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

MEDIUM_TYPE = "minimal"  # Extracted from experimental plan
ALLOW_INORGANIC_EXCHANGES = True  # Plan allowed inorganic ions (non-limiting)
REQUIRED_SUPPLEMENTS = []  # No specific supplements confirmed in plan

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

VALIDATE_CARBON_SOURCE = True  # Ensure EX_arbt_e exists in the model (user to confirm exact ID)
VALIDATE_OXYGEN_EXCHANGE = True
REPORT_EXCHANGE_FLUXES = False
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

# Use default glucose uptake rates for sensitivity analysis (plan did not request
# a custom sensitivity list for arabitol explicitly). These can be adjusted later.
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates for sensitivity analysis (default)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Update key reactions to point to iJO1366 biomass (plan requested iJO1366);
# user should confirm exact biomass reaction ID in the model. Kept common respiratory
# and exchange reactions; reference carbon source uses the normalized ID above.
KEY_REACTIONS = [
    'BIOMASS_Ec_iJO1366_core_53p95M',  # Suggested biomass reaction from plan (user to confirm exact ID)
    CARBON_SOURCE_EXCHANGE,            # Primary carbon source exchange (normalized from plan)
    OXYGEN_EXCHANGE_ID,                # Oxygen exchange - electron acceptor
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

# Required reactions: use the normalized carbon source exchange and oxygen exchange.
# This ensures the model contains the primary environmental interfaces needed.
REQUIRED_REACTIONS = [
    CARBON_SOURCE_EXCHANGE,
    OXYGEN_EXCHANGE_ID
]

# Baseline growth rate left as template default (user can update after WT run)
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
    
    # Check if lists are not empty
    if not GLUCOSE_UPTAKE_RATES:
        errors.append("GLUCOSE_UPTAKE_RATES cannot be empty")
    if not OXYGEN_AVAILABILITY_RATES:
        errors.append("OXYGEN_AVAILABILITY_RATES cannot be empty")
    if not KEY_REACTIONS:
        errors.append("KEY_REACTIONS cannot be empty")
    
    # Check if threshold is positive
    if SIGNIFICANT_FLUX_THRESHOLD <= 0:
        errors.append("SIGNIFICANT_FLUX_THRESHOLD must be positive")
    
    # Validate oxygen availability string
    if OXYGEN_AVAILABILITY not in ("aerobic", "anaerobic"):
        errors.append('OXYGEN_AVAILABILITY must be "aerobic" or "anaerobic"')
    
    # Validate uptake rates are positive numbers
    if CARBON_UPTAKE_RATE is None or CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE must be a non-negative number")
    if OXYGEN_UPTAKE_RATE is None or OXYGEN_UPTAKE_RATE < 0:
        errors.append("OXYGEN_UPTAKE_RATE must be a non-negative number")
    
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