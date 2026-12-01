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

# NOTE on negative control detection:
# - Experimental plan specified carbon source: EX_glyclt(e)
# - This exact name is NOT in the confirmed negative-control list.
# - Carbon source is provided and therefore this is treated as a positive control.
# - CARBON_SOURCE_EXCHANGE is set by converting "EX_glyclt(e)" -> "EX_glyclt_e"
CARBON_SOURCE_EXCHANGE = "EX_glyclt_e"  # Converted from user-specified "EX_glyclt(e)"

# Carbon source uptake rate:
# - No explicit uptake rate provided in the experimental plan.
# - "glyclt" (glycolate-like organic acid) classified as an organic acid.
# - Per guidelines for organic acids, use 15.0 mmol/gDW/h (within 15-18 recommended).
CARBON_UPTAKE_RATE = 15.0  # mmol/gDW/h (inferred from carbon source type: organic acid)

# Human-readable metabolite name extracted from provided carbon source
CARBON_SOURCE_METABOLITE = "glyclt"  # Extracted from "EX_glyclt(e)" (exchange id stripped)

# Block other carbon sources because medium_type is "minimal"
BLOCK_OTHER_CARBON_SOURCES = True  # Minimal medium specified in experimental plan

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Oxygen availability extracted from experimental plan: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# No explicit O2 uptake constraint in plan -> use aerobic default
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h (default for aerobic conditions)

# Standard oxygen exchange reaction ID
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No forced zero-flux reactions specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds specified in the plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# No NGAM provided in the experimental plan -> use model default (None)
NGAM_VALUE = None

# Common NGAM reaction ID for E. coli models
NGAM_REACTION_ID = "ATPM"

# No GAM override provided in the plan -> use model-embedded GAM (None)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

MEDIUM_TYPE = "minimal"  # Extracted from experimental plan

# Allow inorganic exchanges for minimal medium
ALLOW_INORGANIC_EXCHANGES = True

# No required supplements specified
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# Ensure carbon source reaction exists in model (recommended for production)
VALIDATE_CARBON_SOURCE = True

# Ensure oxygen exchange exists in model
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

# Default glucose uptake rates for sensitivity analysis (left as template defaults)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates for sensitivity analysis (template defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Threshold for significant fluxes
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# KEY_REACTIONS updated to use the user-specified objective for iAF1260
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction specified in experimental plan
    'EX_glyclt_e',                     # User-specified carbon source exchange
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
    'Exchange': ['EX_'],                    # Exchange reactions with environment
    'Transport': ['pp', 'ex', 't'],         # Transport reactions across membranes
    'Biomass': ['BIOMASS'],                 # Biomass production reactions
    'Energy': ['ATPS', 'NADH', 'CYTBO'],    # Energy metabolism reactions
    'Glycolysis': ['PYK', 'PGI', 'FBP', 'GAPD', 'PGK', 'PGM', 'ENO'],  # Glycolysis pathway
    'TCA_Cycle': ['PDH', 'CS', 'AKGDH', 'SUCOAS', 'FUM', 'MDH'],        # TCA cycle
    'Pentose_Phosphate': ['G6PDH2r', 'PGL', 'GND', 'RPE', 'RPI']        # Pentose phosphate pathway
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

# REQUIRED_REACTIONS updated to reflect chosen carbon source and oxygen usage
REQUIRED_REACTIONS = [
    CARBON_SOURCE_EXCHANGE,  # User-specified carbon source exchange (must exist)
    'EX_o2_e'                # Oxygen exchange - required for aerobic simulation
]

# Baseline growth rate left as template default; can be updated after a wild-type run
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
    
    # Validate presence of required reactions if validation enabled
    if VALIDATE_CARBON_SOURCE:
        # Basic string check; detailed existence check performed at runtime against the model
        if not CARBON_SOURCE_EXCHANGE or not isinstance(CARBON_SOURCE_EXCHANGE, str):
            errors.append("CARBON_SOURCE_EXCHANGE must be a non-empty string")
    if VALIDATE_OXYGEN_EXCHANGE:
        if not OXYGEN_EXCHANGE_ID or not isinstance(OXYGEN_EXCHANGE_ID, str):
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
        # Provide a short explanatory note about the carbon source decision
        print(f"\nConfiguration is valid!")
        print("\nNotes:")
        print(f" - Carbon source set to {CARBON_SOURCE_EXCHANGE} (metabolite: {CARBON_SOURCE_METABOLITE}).")
        print(" - CARBON_UPTAKE_RATE = 15.0 mmol/gDW/h (inferred for organic-acid type carbon source).")
        print(" - BLOCK_OTHER_CARBON_SOURCES = True because MEDIUM_TYPE = 'minimal'.")
        print(" - Oxygen availability = 'aerobic' with OXYGEN_UPTAKE_RATE = 18.5 mmol/gDW/h.")