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

# NOTE: The experimental plan specified carbon source "12ppd-R[e]".
# According to the negative-control detection rules, "12ppd-R[e]" is a confirmed
# negative-control carbon source (exact match). Therefore, this configuration
# sets the carbon uptake rate to 0.0 to reflect a negative control (no growth expected).
# We still provide a best-effort exchange reaction ID derived from the provided
# metabolite name for use in model binding/validation.
CARBON_SOURCE_EXCHANGE = "EX_12ppd-R_e"  # Derived from user carbon source "12ppd-R[e]"

# Carbon uptake rate: set to 0.0 because "12ppd-R[e]" is a confirmed negative control
CARBON_UPTAKE_RATE = 0.0  # Negative control: carbon source uptake blocked (no growth expected)

# Human-readable metabolite name extracted from "12ppd-R[e]"
CARBON_SOURCE_METABOLITE = "12ppd-R"

# Block other carbon sources because medium_type is "minimal" in the experimental plan
BLOCK_OTHER_CARBON_SOURCES = True  # Minimal medium => only the specified carbon source allowed (here blocked)

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Oxygen availability extracted from the experimental plan: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# Use standard aerobic default uptake (user did not specify a numerical oxygen uptake)
OXYGEN_UPTAKE_RATE = 18.5

# Standard oxygen exchange reaction ID
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================

# No forced zero-flux reactions specified in the experimental plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds specified in the experimental plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================

# No NGAM specified in the experimental plan for iJO1366; use model default (None)
NGAM_VALUE = None

# NGAM reaction ID (standard for E. coli models)
NGAM_REACTION_ID = "ATPM"

# GAM not provided explicitly; leave as None (GAM is typically embedded in biomass)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

# Medium type from experimental plan: minimal
MEDIUM_TYPE = "minimal"

# Allow inorganic exchanges for minimal medium
ALLOW_INORGANIC_EXCHANGES = True

# No required supplements specified
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# Validate that the carbon source reaction exists in the model.
# Note: For negative-control carbon sources like "12ppd-R[e]" the reaction may not
# exist in iJO1366; validation is enabled but warnings/errors can be handled externally.
VALIDATE_CARBON_SOURCE = True

# Validate oxygen exchange existence
VALIDATE_OXYGEN_EXCHANGE = True

# Do not report all exchange fluxes by default (concise output)
REPORT_EXCHANGE_FLUXES = False

# Debug mode off by default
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

# Default glucose uptake rates for sensitivity analysis (unchanged)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates for sensitivity analysis (unchanged)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# Default test genes (no gene knockouts specified in the plan)
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Update key reactions to include the biomass reaction specified in the plan:
# The experimental plan specified objective "BIOMASS_Ec_iJO1366_core_53p95M"
KEY_REACTIONS = [
    'BIOMASS_Ec_iJO1366_core_53p95M',  # Biomass reaction specified by the user (objective)
    CARBON_SOURCE_EXCHANGE,            # Carbon source exchange (derived from plan)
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

# REQUIRED_REACTIONS updated to reflect the actual carbon source and oxygen usage
REQUIRED_REACTIONS = [
    CARBON_SOURCE_EXCHANGE,  # Derived carbon source exchange
    'EX_o2_e'                # Oxygen exchange - required for aerobic growth
]

# Baseline growth rate left as template default (can be updated after run)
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
    
    # Validate oxygen availability value
    if OXYGEN_AVAILABILITY not in ("aerobic", "anaerobic"):
        errors.append('OXYGEN_AVAILABILITY must be "aerobic" or "anaerobic"')
    
    # Warn if carbon uptake is zero (negative control) but validation is on
    if CARBON_UPTAKE_RATE == 0.0 and VALIDATE_CARBON_SOURCE:
        # This is expected for confirmed negative-control carbon sources; include as informational warning
        errors.append("INFO: CARBON_UPTAKE_RATE == 0.0 (negative control - no carbon uptake).")
    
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
        print(f"\nVALIDATION MESSAGES:")
        for error in errors:
            print(f"  - {error}")
    else:
        print(f"\nConfiguration is valid!")