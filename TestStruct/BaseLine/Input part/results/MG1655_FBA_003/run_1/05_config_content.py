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
# Purpose: Specifies which exchange reaction to use as the sole carbon source
# Extracted from experimental plan: user-specified "EX_ala_D(e)"
# Converted to model-style ID by replacing parentheses/compartment suffix with "_e"
CARBON_SOURCE_EXCHANGE = "EX_ala_D_e"

# SLOT: Carbon source uptake rate
# Purpose: Defines the uptake rate for the specified carbon source (mmol/gDW/h)
# Decision logic:
# - Experimental plan specified EX_ala_D(e) (D-alanine). This is an amino acid.
# - Per RAG guidance, amino acids typically require higher uptake (≈18-22 mmol/gDW/h).
# - The plan proposed -10 mmol/gDW/h as a suggested default, but "suggested" values are not
#   treated as authoritative. Using RAG guideline instead.
# Chosen value: 20.0 mmol/gDW/h (positive number; uptake applied as negative bound in model)
CARBON_UPTAKE_RATE = 20.0

# SLOT: Carbon source metabolite name
# Purpose: Human-readable name of the carbon source for documentation
# Extracted from exchange ID "EX_ala_D(e)" -> "D-alanine"
CARBON_SOURCE_METABOLITE = "D-alanine"

# SLOT: Whether to block other carbon sources
# Purpose: If True, sets all other organic exchange reactions to zero to ensure single carbon source
# Extracted from experimental plan: medium type is "minimal" -> block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Purpose: Specifies whether the simulation is aerobic or anaerobic
# Extracted from experimental plan: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Defines the oxygen uptake rate for aerobic conditions (mmol/gDW/h)
# Decision logic:
# - Experimental plan suggested EX_o2(e) = -20 mmol/gDW/h as a suggested bound.
# - Template default and RAG default for aerobic is 18.5 mmol/gDW/h.
# - Using the standard aerobic default 18.5 mmol/gDW/h to remain consistent with RAG/template.
OXYGEN_UPTAKE_RATE = 18.5

# SLOT: Oxygen exchange reaction ID
# Purpose: Specifies the exchange reaction ID for oxygen
# Default used unless the model uses a different identifier
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Purpose: List of reactions that must have zero flux
# No forced-zero reactions specified in the experimental plan
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Purpose: Dictionary of custom lower and upper bounds for specific reactions
# No custom bounds provided in the plan (user asked to confirm bounds)
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Purpose: Sets the NGAM (ATP maintenance) requirement
# Not specified in the experimental plan -> use model default (None)
NGAM_VALUE = None

# SLOT: NGAM reaction ID
# Purpose: Specifies which reaction represents NGAM
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Purpose: Documents the GAM value (usually embedded in biomass reaction)
# Not specified in the plan -> leave as None (informational)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Extracted from experimental plan: "minimal"
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Purpose: If True, allows unlimited uptake of inorganic nutrients (NH4, PO4, SO4, etc.)
# For minimal medium experiments we allow inorganic exchanges
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# Purpose: List of additional exchange reactions that must be opened
# No special supplements specified in the plan
REQUIRED_SUPPLEMENTS = []

# NOTE: CLOSE_ALL_EXCHANGES parameter has been removed
# Use BLOCK_OTHER_CARBON_SOURCES = True to ensure single carbon source

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
# Purpose: If True, raises error if carbon source reaction not found
# Keep validation on to ensure EX_ala_D_e exists in model
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence  
# Purpose: If True, raises error if oxygen exchange reaction not found
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
# Purpose: If True, reports all non-zero exchange fluxes in results
REPORT_EXCHANGE_FLUXES = False

# SLOT: Debug mode
# Purpose: If True, enables verbose debugging output
DEBUG_MODE = False

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

# SLOT: Figure size for plots (width, height)
FIGURE_SIZE = (18, 12)

# SLOT: DPI for saved figures
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# SLOT: Glucose uptake rates to test (mmol/gDW/h)
# Purpose: Defines the range of glucose uptake rates for sensitivity analysis
# Kept at template defaults; although the carbon source here is D-alanine, these
# ranges can still be used for glucose-specific sensitivity analyses if needed.
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Default test gene list retained (example E. coli genes). User can override later.
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Updated to include the biomass reaction indicated in the experimental plan
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction specified in the plan
    'EX_ala_D_e',                      # D-alanine exchange - carbon source in plan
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

# SLOT: Required reactions that must exist in the model
# Updated to reflect D-alanine as carbon source and oxygen for aerobic growth
REQUIRED_REACTIONS = [
    'EX_ala_D_e',  # D-alanine exchange - primary carbon source from plan
    'EX_o2_e'      # Oxygen exchange - electron acceptor for aerobic growth
]

# SLOT: Baseline growth rate for knockout analysis
# Not provided in plan; set to None to indicate unknown baseline (to be computed)
BASELINE_GROWTH_RATE = None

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
    
    # Basic semantic checks for critical slots
    if not isinstance(CARBON_SOURCE_EXCHANGE, str) or not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE must be a non-empty string")
    if CARBON_UPTAKE_RATE is None or CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE must be a non-negative number (positive for uptake rate)")
    if OXYGEN_AVAILABILITY not in ("aerobic", "anaerobic"):
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    if OXYGEN_AVAILABILITY == "aerobic" and (OXYGEN_UPTAKE_RATE is None or OXYGEN_UPTAKE_RATE < 0):
        errors.append("For aerobic conditions, OXYGEN_UPTAKE_RATE must be a non-negative number")
    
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
            'carbon_source_metabolite': CARBON_SOURCE_METABOLITE,
            'carbon_uptake_rate': CARBON_UPTAKE_RATE,
            'block_other_carbon_sources': BLOCK_OTHER_CARBON_SOURCES,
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