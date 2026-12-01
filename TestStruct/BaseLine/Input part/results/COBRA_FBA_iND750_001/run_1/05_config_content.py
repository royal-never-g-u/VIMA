"""
FBA Template Configuration
This file contains all configurable slots for the FBA analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all FBA template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.
"""

# Inferred context from the experimental plan
USER_RESEARCH_FOCUS = "Flux Balance Analysis (maximize biomass)"  # Inferred from Section 1
USER_ORGANISM = "Saccharomyces cerevisiae S288C (iND750)"         # Inferred from Section 2
USER_PRECISION_LEVEL = "standard"                                 # Inferred (preliminary analysis)

# =============================================================================
# CARBON SOURCE CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure the carbon source for FBA analysis

# SLOT: Carbon source exchange reaction ID
# Extracted: Section 3 specifies "Carbon source: glucose" -> map to EX_glc__D_e
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon source uptake rate
# Decision: User suggested default uptake bound of -10 mmol/gDW/hr for glucose in Section 3.
# This is a positive rate representation (mmol/gDW/h).
# Not a negative-control experiment (glucose explicitly provided), so use uptake rate 10.0.
CARBON_UPTAKE_RATE = 10.0

# SLOT: Carbon source metabolite name
# Extracted directly from Section 3: "glucose"
CARBON_SOURCE_METABOLITE = "glucose"

# SLOT: Whether to block other carbon sources
# Decision: Medium type is "minimal" (Section 3) -> block other organic carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Extracted from Section 3: "Oxygen availability: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Decision: Section 3 suggested an oxygen lower bound of -20 mmol/gDW/hr for aerobic.
# Use positive representation 20.0 mmol/gDW/h.
OXYGEN_UPTAKE_RATE = 20.0

# SLOT: Oxygen exchange reaction ID
# Use the model-standard oxygen exchange ID referenced in the plan
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# No forced-zero reactions specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# No custom reaction bounds provided in the plan; use empty dict to indicate model defaults
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Plan indicates "Use model defaults" -> leave as None to preserve model NGAM
NGAM_VALUE = None

# SLOT: NGAM reaction ID
# Default reaction ID (common) left unchanged; iND750 may use a different ID but validation can catch it
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Plan: Use model defaults (embedded in biomass) -> None
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Extracted from Section 3: "minimal"
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Minimal medium should allow inorganic nutrients (NH4, PO4, SO4, etc.)
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# No special supplements specified for iND750 in the plan
REQUIRED_SUPPLEMENTS = []

# NOTE: CLOSE_ALL_EXCHANGES parameter has been removed
# Reason: It causes infeasibility and is not needed for standard FBA
# Use BLOCK_OTHER_CARBON_SOURCES = True instead to ensure single carbon source

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
# Enable validation to ensure EX_glc__D_e exists in the iND750 model
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence  
# Enable validation to ensure EX_o2_e exists in the iND750 model
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
# The experimental report requests a list of active exchange fluxes, so enable reporting
REPORT_EXCHANGE_FLUXES = True

# SLOT: Debug mode
# Keep verbose debugging off by default; user can enable later if needed
DEBUG_MODE = False

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================
# These slots define the analysis parameters and conditions

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

FIGURE_SIZE = (18, 12)
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# SLOT: Glucose uptake rates to test (mmol/gDW/h)
# Default sensitivity range retained; includes the chosen primary rate (10.0)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
# Default sensitivity range retained; includes the chosen primary aerobic rate (20.0)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Plan did not specify test genes; retain template default list (user may override with yeast genes)
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Updated biomass reaction to match user-specified biomass IDs for iND750 (per Section 1/3)
KEY_REACTIONS = [
    'BIOMASS_SC4_bal',   # Primary biomass reaction indicated by the user (verify exists in model)
    'EX_glc__D_e',       # Glucose exchange - carbon source
    'EX_o2_e',           # Oxygen exchange - electron acceptor
    'EX_co2_e',          # CO2 exchange - waste product
    'EX_h2o_e',          # Water exchange - byproduct
    'ATPS4rpp',          # ATP synthase - energy production
    'CYTBO3_4pp'         # Cytochrome oxidase - respiration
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
    'EX_glc__D_e',  # Glucose exchange - primary carbon source
    'EX_o2_e'       # Oxygen exchange - electron acceptor for aerobic growth
]

# SLOT: Baseline growth rate for knockout analysis
# The plan provided an example expected growth rate of ~0.387 h^-1 for reporting examples.
# Use this as a provisional baseline for downstream knockout percent-change calculations.
# Users should update this to the actual wild-type growth rate obtained from the model run.
BASELINE_GROWTH_RATE = 0.387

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
    
    # Negative control detection (conservative)
    # If carbon source missing or explicitly blocked -> warn (but in this plan glucose is provided)
    if not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE is empty; a carbon source must be specified or explicitly set to default")
    # If minimal medium but BLOCK_OTHER_CARBON_SOURCES is False, warn
    if MEDIUM_TYPE == "minimal" and not BLOCK_OTHER_CARBON_SOURCES:
        errors.append("MEDIUM_TYPE is 'minimal' but BLOCK_OTHER_CARBON_SOURCES is False; this may allow multiple carbon sources")
    
    return errors

def get_config_summary():
    """Return a summary of the current configuration"""
    return {
        'context': {
            'user_research_focus': USER_RESEARCH_FOCUS,
            'user_organism': USER_ORGANISM,
            'user_precision_level': USER_PRECISION_LEVEL
        },
        'carbon': {
            'exchange': CARBON_SOURCE_EXCHANGE,
            'metabolite': CARBON_SOURCE_METABOLITE,
            'uptake_rate': CARBON_UPTAKE_RATE,
            'blocked_others': BLOCK_OTHER_CARBON_SOURCES
        },
        'oxygen': {
            'availability': OXYGEN_AVAILABILITY,
            'exchange_id': OXYGEN_EXCHANGE_ID,
            'uptake_rate': OXYGEN_UPTAKE_RATE
        },
        'analysis': {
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
    
    # Print context and key configuration sections
    for section_name in ('context', 'carbon', 'oxygen', 'analysis'):
        print(f"\n{section_name.upper()}:")
        for k, v in summary[section_name].items():
            print(f"  {k}: {v}")
    
    errors = summary['validation_errors']
    if errors:
        print(f"\nVALIDATION ERRORS:")
        for error in errors:
            print(f"  - {error}")
    else:
        print(f"\nConfiguration is valid!")