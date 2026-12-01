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

# NOTE: Experimental plan specifies carbon source: EX_asp_L(e)
#       This is not in the confirmed negative-control list, so this is treated
#       as a positive control (normal growth expected). Therefore carbon uptake
#       is opened with an appropriate rate for an amino-acid carbon source.
CARBON_SOURCE_EXCHANGE = "EX_asp_L_e"  # From user input "EX_asp_L(e)" -> normalized ID

# Chosen uptake rate for L-aspartate.
# Reasoning: No explicit numeric uptake constraint provided. L-aspartate is an amino acid;
# RAG guidance: amino acids typically require higher uptake (18-22 mmol/gDW/h).
# Selected conservative middle value: 20.0 mmol/gDW/h
CARBON_UPTAKE_RATE = 20.0

# Human-readable metabolite name (extracted from carbon source)
CARBON_SOURCE_METABOLITE = "asp_L"  # L-aspartate (from EX_asp_L(e) in the experimental plan)

# Minimal medium requested in the plan -> block other organic carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Extracted from experimental plan: "Oxygen availability: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# No explicit oxygen uptake constraint provided -> use aerobic default
OXYGEN_UPTAKE_RATE = 18.5

# Default oxygen exchange ID (validate flag will ensure it exists in model)
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No forced-zero flux reactions specified in the experimental plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds specified in the experimental plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# NGAM not specified in the plan -> use model default (None)
NGAM_VALUE = None

# NGAM reaction ID (typical for E. coli models)
NGAM_REACTION_ID = "ATPM"

# GAM not specified in the plan (usually embedded in biomass) -> None (use model)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# Explicitly specified in experimental plan
MEDIUM_TYPE = "minimal"

# Allow inorganic nutrients (NH4, PO4, SO4, etc.) for minimal medium
ALLOW_INORGANIC_EXCHANGES = True

# No additional required supplements specified
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# Require that the specified carbon source exists in the model
VALIDATE_CARBON_SOURCE = True

# Require that the oxygen exchange exists in the model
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

# Default glucose uptake rates for sensitivity analysis (kept as template defaults)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates (kept as template defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Threshold for significance in flux analysis (template default)
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# Default set of test genes (template)
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Key reactions updated to include the biomass specified in the experimental plan:
# Experimental plan objective: Ec_biomass_iAF1260_core_59p81M
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction - experiment objective
    'EX_asp_L_e',                      # L-aspartate exchange - carbon source used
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

# Required reactions updated to include L-aspartate exchange and oxygen exchange
REQUIRED_REACTIONS = [
    'EX_asp_L_e',  # L-aspartate exchange - carbon source specified in experimental plan
    'EX_o2_e'      # Oxygen exchange - required for aerobic growth
]

# Baseline growth rate left as template default (will be updated after model run if needed)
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
    
    # Output directory check removed - directory will be handled externally
    
    # Model URL check removed - model parameters are handled externally
    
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
    
    # Validate carbon and oxygen exchange IDs if requested
    if VALIDATE_CARBON_SOURCE and (not isinstance(CARBON_SOURCE_EXCHANGE, str) or not CARBON_SOURCE_EXCHANGE):
        errors.append("CARBON_SOURCE_EXCHANGE must be a non-empty string")
    if VALIDATE_OXYGEN_EXCHANGE and (not isinstance(OXYGEN_EXCHANGE_ID, str) or not OXYGEN_EXCHANGE_ID):
        errors.append("OXYGEN_EXCHANGE_ID must be a non-empty string")
    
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
            'medium_type': MEDIUM_TYPE,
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