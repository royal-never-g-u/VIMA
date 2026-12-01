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

# Carbon source exchange reaction ID
# Extracted from experimental plan: user-provided "Carbon source: succinate"
# and explicit uptake constraint "EX_succ_e = -10.0 mmol/gDW/hr"
CARBON_SOURCE_EXCHANGE = "EX_succ_e"

# Carbon source uptake rate (positive number, mmol/gDW/h)
# Extracted from uptake constraint EX_succ_e = -10.0 (negative LB convention),
# so uptake rate = 10.0 mmol/gDW/h
CARBON_UPTAKE_RATE = 10.0

# Carbon source metabolite name (human-readable)
CARBON_SOURCE_METABOLITE = "succinate"

# Whether to block other carbon sources
# Set to True because medium_type is "minimal" (user-provided)
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Oxygen availability condition (user-provided)
OXYGEN_AVAILABILITY = "aerobic"

# Oxygen uptake rate (mmol/gDW/h)
# Oxygen uptake bound was not explicitly provided by the user; use recommended/default
# for aerobic conditions (template default = 18.5 mmol/gDW/h)
OXYGEN_UPTAKE_RATE = 18.5

# Oxygen exchange reaction ID (default)
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# Forced zero flux reactions
# None specified in the experimental plan
FORCED_ZERO_FLUX_REACTIONS = []

# Custom reaction bounds
# None specified in the experimental plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# Non-Growth Associated Maintenance value
# Not specified in experimental plan; use model default (None)
NGAM_VALUE = None

# NGAM reaction ID (default for E. coli models)
NGAM_REACTION_ID = "ATPM"

# Growth Associated Maintenance value
# Not specified in experimental plan; informational only
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# Medium type (user-provided)
MEDIUM_TYPE = "minimal"

# Allow inorganic exchanges (recommended True for minimal medium)
ALLOW_INORGANIC_EXCHANGES = True

# Required supplements (none specified)
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# Validate carbon source existence in model (recommended True)
VALIDATE_CARBON_SOURCE = True

# Validate oxygen exchange existence in model (recommended True)
VALIDATE_OXYGEN_EXCHANGE = True

# Report all exchange fluxes in results (False by default)
REPORT_EXCHANGE_FLUXES = False

# Debug mode (verbose output) - False by default
DEBUG_MODE = False

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

# Figure size for plots (width, height)
FIGURE_SIZE = (18, 12)

# DPI for saved figures
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# Glucose uptake rates to test (kept as template default; sensitivity analysis)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates to test (kept as template default)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# Genes to test for knockout analysis (template defaults; user can override)
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Key reactions to track in detailed analysis
# Updated to reflect succinate carbon source and user-specified biomass objective
KEY_REACTIONS = [
    'Biomass_Ecoli_core',  # User-specified biomass objective name (to be verified)
    'EX_succ_e',           # Succinate exchange - carbon source provided by user
    'EX_o2_e',             # Oxygen exchange - electron acceptor
    'EX_co2_e',            # CO2 exchange - waste product
    'EX_h2o_e',            # Water exchange - byproduct
    'ATPS4rpp',            # ATP synthase - energy production
    'CYTBO3_4pp'           # Cytochrome oxidase - respiration
]

# =============================================================================
# PATHWAY CATEGORIZATION SLOTS
# =============================================================================

PATHWAY_PATTERNS = {
    'Exchange': ['EX_'],
    'Transport': ['pp', 'ex', 't'],
    'Biomass': ['BIOMASS', 'Biomass'],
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

# Required reactions that must exist in the model
# Adjusted to require succinate exchange (user-provided) and oxygen exchange
REQUIRED_REACTIONS = [
    'EX_succ_e',  # Succinate exchange - provided by user
    'EX_o2_e'     # Oxygen exchange - required for aerobic growth
]

# Baseline growth rate for knockout analysis
# Not provided by user; keep template default (can be updated after model run)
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
    
    # Check carbon source and uptake consistency
    if not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE must be specified")
    if CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE must be non-negative")
    
    # Oxygen availability consistency
    if OXYGEN_AVAILABILITY not in ("aerobic", "anaerobic"):
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    if OXYGEN_AVAILABILITY == "anaerobic" and OXYGEN_UPTAKE_RATE != 0:
        errors.append("For anaerobic conditions, OXYGEN_UPTAKE_RATE should be 0")
    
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
            'oxygen_uptake_rate': OXYGEN_UPTAKE_RATE,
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