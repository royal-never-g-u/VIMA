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

# CARBON_SOURCE_EXCHANGE:
# Extracted from Experimental Plan: user specified "EX_ptrc(e)".
# Converted to model-style reaction ID format expected by COBRA models: "EX_ptrc_e".
# Note: User asked to confirm exact ID; this is the best-match conversion.
CARBON_SOURCE_EXCHANGE = "EX_ptrc_e"

# CARBON_UPTAKE_RATE:
# Experimental Plan recommended realistic uptake bound for EX_ptrc(e): lower bound = -10 mmol/gDW/h.
# This configuration uses the positive numeric representation (10.0) as required by the template.
# Negative-control detection: a carbon source was explicitly provided, so this is NOT a negative control.
CARBON_UPTAKE_RATE = 10.0

# CARBON_SOURCE_METABOLITE:
# Human-readable metabolite name extracted from the carbon source token "ptrc".
CARBON_SOURCE_METABOLITE = "ptrc"

# BLOCK_OTHER_CARBON_SOURCES:
# Experimental Plan: medium_type = "minimal" -> block other organic carbon sources to enforce single carbon source usage.
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# OXYGEN_AVAILABILITY:
# Extracted from Experimental Plan: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# OXYGEN_UPTAKE_RATE:
# Experimental Plan recommended oxygen uptake lower bound = -20 mmol/gDW/h for aerobic conditions.
# Use positive numeric representation for configuration (18.5 is default; using 20.0 as recommended).
OXYGEN_UPTAKE_RATE = 20.0

# OXYGEN_EXCHANGE_ID:
# Default exchange ID for oxygen; aligned with plan recommendation EX_o2(e) -> "EX_o2_e"
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================

# FORCED_ZERO_FLUX_REACTIONS:
# No forced zero-flux reactions were specified in the Experimental Plan.
FORCED_ZERO_FLUX_REACTIONS = []

# CUSTOM_REACTION_BOUNDS:
# No custom reaction bounds specified in the Experimental Plan.
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================

# NGAM_VALUE:
# Not specified in the Experimental Plan for iAF1260. Leave as None to use model default.
NGAM_VALUE = None

# NGAM_REACTION_ID:
# Typical NGAM reaction ID for E. coli models; left as default.
NGAM_REACTION_ID = "ATPM"

# GAM_VALUE:
# Growth-associated maintenance not provided (usually embedded in biomass reaction). Keep None.
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

# MEDIUM_TYPE:
# Extracted from Experimental Plan: "minimal"
MEDIUM_TYPE = "minimal"

# ALLOW_INORGANIC_EXCHANGES:
# For minimal medium, allow inorganic exchanges (NH4, PO4, SO4, etc.)
ALLOW_INORGANIC_EXCHANGES = True

# REQUIRED_SUPPLEMENTS:
# None specified in the plan.
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# VALIDATE_CARBON_SOURCE:
# Enabled to ensure the specified carbon source exists in the model (user was asked to confirm exact ID).
VALIDATE_CARBON_SOURCE = True

# VALIDATE_OXYGEN_EXCHANGE:
# Enabled to ensure oxygen exchange exists in the model.
VALIDATE_OXYGEN_EXCHANGE = True

# REPORT_EXCHANGE_FLUXES:
# Default per template; detailed exchange reporting not requested.
REPORT_EXCHANGE_FLUXES = False

# DEBUG_MODE:
# Keep verbose debugging disabled by default.
DEBUG_MODE = False

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

FIGURE_SIZE = (18, 12)
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# GLUCOSE_UPTAKE_RATES:
# Default sensitivity analysis rates retained from template (even though carbon source is ptrc).
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# OXYGEN_AVAILABILITY_RATES:
# Default oxygen sensitivity rates retained from template.
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SIGNIFICANT_FLUX_THRESHOLD:
# Default threshold for significance.
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# KEY_REACTIONS:
# Updated biomass reaction to user-specified iAF1260 objective (user requested confirmation of existence).
# Included carbon source exchange (EX_ptrc_e) instead of glucose, per Experimental Plan.
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction - user-specified objective for iAF1260
    'EX_ptrc_e',                       # Carbon source exchange specified in experimental plan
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

# REQUIRED_REACTIONS:
# Updated to require the specified carbon source exchange and oxygen exchange.
REQUIRED_REACTIONS = [
    CARBON_SOURCE_EXCHANGE,  # Carbon source exchange - specified by user (EX_ptrc_e)
    'EX_o2_e'                # Oxygen exchange - required for aerobic growth
]

# BASELINE_GROWTH_RATE:
# No baseline growth rate provided in plan. Keep template default (user can update after running WT).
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
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    
    # Validate that carbon uptake rate is non-negative numeric
    try:
        if CARBON_UPTAKE_RATE < 0:
            errors.append("CARBON_UPTAKE_RATE must be non-negative")
    except Exception:
        errors.append("CARBON_UPTAKE_RATE must be a numeric value")
    
    # Validate oxygen uptake rate numeric
    try:
        if OXYGEN_UPTAKE_RATE < 0 and OXYGEN_AVAILABILITY == "aerobic":
            # Stored as positive configuration value; negative control would set to 0.0
            errors.append("OXYGEN_UPTAKE_RATE must be non-negative")
    except Exception:
        errors.append("OXYGEN_UPTAKE_RATE must be a numeric value")
    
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