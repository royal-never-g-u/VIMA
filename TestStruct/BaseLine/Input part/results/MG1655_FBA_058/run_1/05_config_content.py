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

# NOTE: Negative-control detection:
# - Experimental plan specifies "Carbon source: EX_uri(e)" (user-provided).
# - EX_uri(e) does NOT exactly match any confirmed negative-control exchange names.
# - Carbon source is present in configuration -> treat as positive control.
# - The assistant suggested EX_uri LB = -10 but this was a recommendation (not a confirmed user value),
#   so per extraction rules we use RAG knowledge to pick an uptake rate based on metabolite type.
CARBON_SOURCE_EXCHANGE = "EX_uri_e"  # Extracted from experimental plan: "EX_uri(e)" (interpreted as uridine exchange)

# Chosen uptake rate rationale:
# - Uridine is a nucleoside (complex carbon source). Using RAG guidance for complex compounds -> use 18-22 mmol/gDW/h.
# - No explicit numeric uptake rate was confirmed in the plan, so we select a representative RAG value.
CARBON_UPTAKE_RATE = 20.0  # mmol/gDW/h (positive number; model lower bound should be set to -20.0 for uptake)

# Human-readable metabolite name extracted from plan
CARBON_SOURCE_METABOLITE = "uridine"  # Interpreted from EX_uri(e) in plan

# Block other carbon sources because medium is specified as minimal in the plan
BLOCK_OTHER_CARBON_SOURCES = True  # Minimal medium (M9-like) per experimental plan

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

OXYGEN_AVAILABILITY = "aerobic"  # Extracted from experimental plan

# No explicit oxygen uptake bound was confirmed by the user; use default for aerobic conditions
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h (default aerobic value)

OXYGEN_EXCHANGE_ID = "EX_o2_e"  # Default oxygen exchange reaction ID

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No forced-zero flux reactions were specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds were specified in the plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# NGAM/GAM not explicitly provided in the experimental plan -> use model defaults (None)
NGAM_VALUE = None
NGAM_REACTION_ID = "ATPM"  # Typical NGAM reaction for E. coli models; left as default

GAM_VALUE = None  # GAM embedded in biomass reaction; not overridden here

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

MEDIUM_TYPE = "minimal"  # Extracted from experimental plan (interpreted as M9-like minimal medium)

ALLOW_INORGANIC_EXCHANGES = True  # Allow typical inorganic nutrients (NH4, Pi, SO4, etc.) for minimal medium

REQUIRED_SUPPLEMENTS = []  # No additional supplements specified

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
# Configuration for validation and debugging

VALIDATE_CARBON_SOURCE = True  # Ensure configured carbon source exists in model (recommended)
VALIDATE_OXYGEN_EXCHANGE = True  # Ensure oxygen exchange exists in model

# The user did not request reporting of all exchanges by default
REPORT_EXCHANGE_FLUXES = False

# Keep debug mode off by default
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

# Default glucose uptake rates retained for sensitivity analyses (unchanged)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Default oxygen availability rates retained
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Update key reactions to reflect user-selected model and carbon source where appropriate.
# Biomass reaction provided in experimental plan: Ec_biomass_iAF1260_core_59p81M (user-specified; may need confirmation)
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction specified in experimental plan (user to confirm exists)
    'EX_uri_e',                        # Uridine exchange - carbon source from plan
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

# Update required reactions to include the user-specified carbon source
REQUIRED_REACTIONS = [
    'EX_uri_e',  # Carbon source provided in the experimental plan
    'EX_o2_e'    # Oxygen exchange required for aerobic simulations
]

# Baseline growth rate not provided in plan -> keep template default (may be updated after WT simulation)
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
    
    # Validate critical string fields
    if OXYGEN_AVAILABILITY not in ("aerobic", "anaerobic"):
        errors.append('OXYGEN_AVAILABILITY must be "aerobic" or "anaerobic"')
    
    # Validate numeric uptake rates
    if CARBON_UPTAKE_RATE is None or CARBON_UPTAKE_RATE < 0:
        # CARBON_UPTAKE_RATE is expected as positive magnitude (model LB = -CARBON_UPTAKE_RATE)
        errors.append("CARBON_UPTAKE_RATE must be a positive number (mmol/gDW/h)")
    if OXYGEN_UPTAKE_RATE is None or OXYGEN_UPTAKE_RATE < 0:
        errors.append("OXYGEN_UPTAKE_RATE must be a non-negative number (mmol/gDW/h)")
    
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
            'block_other_carbons': BLOCK_OTHER_CARBON_SOURCES,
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