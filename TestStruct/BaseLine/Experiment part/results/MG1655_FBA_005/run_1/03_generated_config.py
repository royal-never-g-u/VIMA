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

# Extracted from user request:
# - Carbon source: EX_ins(e)
# Converted to model reaction ID format by replacing parentheses and compartment suffix.
CARBON_SOURCE_EXCHANGE = "EX_ins_e"  # User specified carbon source EX_ins(e)

# Positive control detected (carbon source specified and not a confirmed negative control).
# No explicit uptake rate provided in the experimental setup, so use default safe value.
# Carbon source type is unknown/ambiguous ("ins"), so default CARBON_UPTAKE_RATE = 10.0 mmol/gDW/h
CARBON_UPTAKE_RATE = 10.0  # Default uptake rate chosen due to unspecified uptake constraints

# Human-readable metabolite name extracted from "EX_ins(e)" -> "ins"
CARBON_SOURCE_METABOLITE = "ins"

# Medium type is minimal (specified in the experimental plan) -> block other organic carbons
BLOCK_OTHER_CARBON_SOURCES = True  # Minimal medium: prevent use of alternative organic C sources

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Extracted from user request: Oxygen availability: aerobic
OXYGEN_AVAILABILITY = "aerobic"

# No explicit oxygen uptake constraint provided -> use aerobic default 18.5 mmol/gDW/h
OXYGEN_UPTAKE_RATE = 18.5

# Default oxygen exchange ID (template default is appropriate)
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================

# No forced zero-flux reactions specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds specified in the plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================

# NGAM and GAM not specified in the experimental plan -> use model defaults (None)
NGAM_VALUE = None
NGAM_REACTION_ID = "ATPM"
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

# Extracted from user request: Medium type: minimal
MEDIUM_TYPE = "minimal"

# Allow inorganic exchanges for minimal medium (NH4, PO4, SO4, etc.)
ALLOW_INORGANIC_EXCHANGES = True

# No additional supplements specified
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# Validate that the specified carbon source exists in the model
VALIDATE_CARBON_SOURCE = True

# Validate that oxygen exchange exists in the model
VALIDATE_OXYGEN_EXCHANGE = True

# Reporting/debug settings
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

# Default glucose uptake rates for sensitivity analysis (kept from template)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates for sensitivity analysis (template defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# Default test genes (not specified in plan) retained from template
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Update key reactions to include the biomass reaction specified in the plan:
# User-specified objective: Ec_biomass_iAF1260_core_59p81M
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction specified in the experimental setup
    'EX_ins_e',                        # Carbon source exchange (user specified)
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
    'Biomass': ['BIOMASS', 'biomass', 'Ec_biomass'],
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

# Required reactions updated to include the specified carbon source and oxygen
REQUIRED_REACTIONS = [
    'EX_ins_e',  # Carbon source specified in the experimental plan
    'EX_o2_e'    # Oxygen exchange required for aerobic growth
]

# Baseline growth rate left as template default (can be updated after optimization)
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
    
    # Validate carbon source and oxygen IDs if requested
    # Note: Actual presence checks against the model are performed elsewhere when model is loaded.
    if VALIDATE_CARBON_SOURCE and (not isinstance(CARBON_SOURCE_EXCHANGE, str) or CARBON_SOURCE_EXCHANGE.strip() == ""):
        errors.append("CARBON_SOURCE_EXCHANGE must be a non-empty string when validation is enabled")
    if VALIDATE_OXYGEN_EXCHANGE and (not isinstance(OXYGEN_EXCHANGE_ID, str) or OXYGEN_EXCHANGE_ID.strip() == ""):
        errors.append("OXYGEN_EXCHANGE_ID must be a non-empty string when validation is enabled")
    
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
        print(f"\nVALIDATION ERRORS:")
        for error in errors:
            print(f"  - {error}")
    else:
        print(f"\nConfiguration is valid!")