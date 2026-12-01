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

# SLOT: Carbon source exchange reaction ID
# Source: User specified "Carbon source: glucose" in the experimental request.
# Mapping rule: glucose -> "EX_glc__D_e"
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"  # extracted from user request (glucose)

# SLOT: Carbon source uptake rate
# Decision: Positive control (glucose specified) -> use standard sugar uptake rate.
# Guideline applied: Sugars (glucose) use ~10-12 mmol/gDW/h. Using 10.0 as standard.
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h (selected per sugar guideline; user did not specify)

# SLOT: Carbon source metabolite name
CARBON_SOURCE_METABOLITE = "glucose"  # human-readable name from user request

# SLOT: Whether to block other carbon sources
# Decision: Medium type is "minimal" (user specified) -> block other organic carbons.
BLOCK_OTHER_CARBON_SOURCES = True  # minimal medium per user request

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Source: User specified "Oxygen availability: aerobic"
OXYGEN_AVAILABILITY = "aerobic"  # extracted from user request

# SLOT: Oxygen uptake rate
# Decision: Aerobic default used (user did not specify a numeric oxygen uptake).
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h (default for aerobic conditions)

# SLOT: Oxygen exchange reaction ID
OXYGEN_EXCHANGE_ID = "EX_o2_e"  # standard oxygen exchange id; validated by template

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================

# SLOT: Forced zero flux reactions
# No forced zero fluxes were specified in the experimental request.
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# No custom reaction bounds were provided in the experimental request.
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================

# SLOT: Non-Growth Associated Maintenance value
# Not specified in experimental request; use model defaults (None).
NGAM_VALUE = None  # use model default NGAM

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"  # default identifier; common in many models

# SLOT: Growth Associated Maintenance value
# Not specified in experimental request; informational only.
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

# SLOT: Medium type
# Source: User specified "Medium type: minimal"
MEDIUM_TYPE = "minimal"  # extracted from user request

# SLOT: Allow inorganic exchanges
# For minimal medium, allow inorganic exchanges (NH4, PO4, SO4, etc.)
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# No additional supplements specified for this aerobic minimal yeast setup.
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
VALIDATE_CARBON_SOURCE = True  # ensure EX_glc__D_e exists in the model

# SLOT: Validate oxygen exchange existence  
VALIDATE_OXYGEN_EXCHANGE = True  # ensure EX_o2_e exists in the model

# SLOT: Report all exchange fluxes
# User requested growth_rate output; detailed exchange reporting not requested.
REPORT_EXCHANGE_FLUXES = False

# SLOT: Debug mode
DEBUG_MODE = False

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

FIGURE_SIZE = (18, 12)  # default for detailed plots
DPI = 300  # high quality figures

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# SLOT: Glucose uptake rates to test (mmol/gDW/h)
# Default sensitivity set retained; includes CARBON_UPTAKE_RATE as one of the tested values.
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Not specified by user; keep template defaults (note: these are E. coli examples).
# If running on yeast model, users should replace with S. cerevisiae gene IDs as needed.
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Updated biomass reaction to match iND750 yeast model objective provided by user.
# Included glucose and oxygen exchange reactions and common energy reactions.
KEY_REACTIONS = [
    'BIOMASS_SC4_bal',                 # primary biomass reaction in iND750 (user objective)
    'BIOMASS_SC4_bal_reverse_bb385',   # reverse biomass term included in user's objective
    'EX_glc__D_e',                     # Glucose exchange - carbon source
    'EX_o2_e',                         # Oxygen exchange - electron acceptor
    'EX_co2_e',                        # CO2 exchange - waste product
    'EX_h2o_e',                        # Water exchange - byproduct
    'ATPS4rpp',                        # ATP synthase - energy production (common energy reaction)
    'CYTBO3_4pp'                       # Cytochrome oxidase - respiration (representative)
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

REQUIRED_REACTIONS = [
    'EX_glc__D_e',  # Glucose exchange - primary carbon source (user-specified)
    'EX_o2_e'       # Oxygen exchange - electron acceptor for aerobic growth (user-specified)
]

# Baseline growth rate: not provided by user. Keep template default; user can overwrite after WT run.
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
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic' (lowercase)")
    
    # Validate carbon uptake rate non-negative
    if CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE must be non-negative")
    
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
            'medium_type': MEDIUM_TYPE,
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