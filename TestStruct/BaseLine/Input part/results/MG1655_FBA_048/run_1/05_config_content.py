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

# NOTE (Negative control detection):
# - Experimental plan specifies a carbon source: "EX_melib(e)" -> interpreted as EX_melib_e.
# - This is NOT in the confirmed negative-control list. Carbon source is present and not blocked.
# - Therefore this is NOT a negative control. We use a normal (positive control) uptake rate.
# - The user did not provide an explicit numeric uptake constraint (they provided a recommendation),
#   and the template rules say to ignore "suggested"/"proposed" values. We therefore use RAG defaults
#   for sugars (standard value = 10.0 mmol/gDW/h).

# SLOT: Carbon source exchange reaction ID
# Extracted from experimental plan: "EX_melib(e)" -> "EX_melib_e"
CARBON_SOURCE_EXCHANGE = "EX_melib_e"

# SLOT: Carbon source uptake rate
# Reasoning: User did not provide an explicit confirmed numeric uptake rate.
# Melibiose is a sugar (disaccharide) -> use standard sugar uptake default per RAG guidelines.
# Chosen value: 10.0 mmol/gDW/h
CARBON_UPTAKE_RATE = 10.0

# SLOT: Carbon source metabolite name
# Human-readable name extracted from experimental plan carbon_source field
CARBON_SOURCE_METABOLITE = "melibiose"

# SLOT: Whether to block other carbon sources
# Experimental plan medium: minimal -> block other organic carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Extracted from experimental plan: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Reasoning: User did not specify a confirmed numeric oxygen uptake constraint (only a recommendation).
# Per extraction rules, ignore "suggested"/"proposed" values and use default for aerobic.
# Default chosen: 18.5 mmol/gDW/h
OXYGEN_UPTAKE_RATE = 18.5

# SLOT: Oxygen exchange reaction ID
# Default exchange ID; matches plan recommendation
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# No forced zero-flux reactions provided in the experimental plan
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# No custom reaction bounds specified in the experimental plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Experimental plan did not specify NGAM explicitly; keep model default (None)
NGAM_VALUE = None

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Experimental plan did not specify GAM explicitly; keep as None (informational)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Extracted from experimental plan: minimal
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# For minimal medium, allow inorganic nutrients (user recommended permissive inorganic uptake)
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# None specified in experimental plan
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
# Keep validation on to ensure EX_melib_e exists in the provided iAF1260 model
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence  
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
# Default: False (detailed exchange reporting not requested)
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

# SLOT: Glucose uptake rates to test (mmol/gDW/h)
# Default sensitivity set retained. Note: carbon source is melibiose, these rates
# are used when scanning typical sugar uptake ranges in sensitivity analyses.
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Updated key reactions to match iAF1260 usage and experimental plan objective
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction - objective specified in plan
    'EX_melib_e',                      # Melibiose exchange - carbon source from plan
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
    'Biomass': ['BIOMASS', 'Ec_biomass', 'bio'],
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

# Required reactions updated to reflect melibiose carbon source
REQUIRED_REACTIONS = [
    'EX_melib_e',  # Melibiose exchange - primary carbon source specified in plan
    'EX_o2_e'      # Oxygen exchange - electron acceptor for aerobic growth
]

# Baseline growth rate left as template default (user can update after running WT simulation)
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
    
    # Check carbon source string
    if not isinstance(CARBON_SOURCE_EXCHANGE, str) or not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE must be a non-empty string")
    
    # Check oxygen availability
    if OXYGEN_AVAILABILITY not in ("aerobic", "anaerobic"):
        errors.append('OXYGEN_AVAILABILITY must be "aerobic" or "anaerobic"')
    
    # Ensure uptake rates are positive numbers
    if CARBON_UPTAKE_RATE is None or CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE must be a non-negative number")
    if OXYGEN_AVAILABILITY == "aerobic" and (OXYGEN_UPTAKE_RATE is None or OXYGEN_UPTAKE_RATE < 0):
        errors.append("OXYGEN_UPTAKE_RATE must be a non-negative number for aerobic conditions")
    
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