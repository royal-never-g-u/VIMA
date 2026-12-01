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

# NOTE: Experimental plan provided carbon source as "14glucan[e]" (flagged for confirmation).
# Mapping decision (agent): "14glucan[e]" is not an exact BiGG exchange ID and the user
# suggested mapping to D-glucose. Using conservative/default mapping to EX_glc__D_e.
# This is NOT classified as a negative control because a carbon source is specified.
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"  # Mapped from user-provided "14glucan[e]" -> EX_glc__D_e

# Carbon source uptake rate (positive number, mmol/gDW/h)
# Decision: No explicit uptake constraint provided in plan; recommended default for glucose
# in plan was lower bound = -10 mmol/gDW/hr -> set CARBON_UPTAKE_RATE = 10.0 (positive)
# This reflects a positive-control configuration (carbon source available).
CARBON_UPTAKE_RATE = 10.0

# Human-readable carbon source name
CARBON_SOURCE_METABOLITE = "glucose"  # Mapped from provided identifier "14glucan[e]" -> glucose

# Whether to block other carbon sources (True because medium_type is "minimal")
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Oxygen availability extracted from the plan: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# Oxygen uptake rate (mmol/gDW/h).
# Plan recommended default lower bound = -20 mmol/gDW/hr for oxygen -> use 20.0 here.
# Only used when OXYGEN_AVAILABILITY == "aerobic".
OXYGEN_UPTAKE_RATE = 20.0

# Oxygen exchange reaction ID (default)
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No forced zero-flux reactions specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds provided in the plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# Use model defaults as requested in the plan (no explicit NGAM provided)
NGAM_VALUE = None

# NGAM reaction ID (typical for E. coli models)
NGAM_REACTION_ID = "ATPM"

# GAM value: use model defaults / embedded GAM (not specified in plan)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# Medium type extracted from plan: minimal
MEDIUM_TYPE = "minimal"

# Allow inorganic exchanges (True for minimal medium)
ALLOW_INORGANIC_EXCHANGES = True

# No additional required supplements specified
REQUIRED_SUPPLEMENTS = []

# Validation flags
VALIDATE_CARBON_SOURCE = True
VALIDATE_OXYGEN_EXCHANGE = True

# Report and debug flags (defaults)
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

# Glucose uptake rates for sensitivity analysis (defaults retained)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates for sensitivity analysis (defaults retained)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Threshold for significant flux values (default retained)
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================
# Update biomass reaction to the one specified in the experimental plan (iJO1366)
KEY_REACTIONS = [
    'BIOMASS_Ec_iJO1366_core_53p95M',  # Biomass reaction specified in plan/objective
    'EX_glc__D_e',                     # Glucose exchange - carbon source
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
    'EX_glc__D_e',  # Glucose exchange - primary carbon source (mapped from plan)
    'EX_o2_e'       # Oxygen exchange - electron acceptor for aerobic growth
]

# Baseline growth rate left as default (no wild-type reported in plan)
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
        errors.append('OXYGEN_AVAILABILITY must be exactly "aerobic" or "anaerobic"')
    
    # Validate carbon source entry existence if requested
    if VALIDATE_CARBON_SOURCE and (not CARBON_SOURCE_EXCHANGE or not isinstance(CARBON_SOURCE_EXCHANGE, str)):
        errors.append("CARBON_SOURCE_EXCHANGE must be a non-empty string when VALIDATE_CARBON_SOURCE is True")
    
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
            if isinstance(config, dict):
                for key, value in config.items():
                    print(f"  {key}: {value}")
            else:
                print(f"  {config}")
    
    errors = summary['validation_errors']
    if errors:
        print(f"\nVALIDATION ERRORS:")
        for error in errors:
            print(f"  - {error}")
    else:
        print(f"\nConfiguration is valid!")