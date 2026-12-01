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
# Extracted from experimental plan: "Carbon source exchange: EX_glcn(e)".
# Converted to model-style ID: "EX_glcn_e"
# Decision: This is a positive-control carbon source (not a negative control).
CARBON_SOURCE_EXCHANGE = "EX_glcn_e"  # User specified EX_glcn(e) in plan

# SLOT: Carbon source uptake rate
# Purpose: Defines the uptake rate for the specified carbon source
# Extracted/supported value: Plan recommended EX_glcn(e) bound = -10 mmol/gDW/h.
# Use positive numeric representation here.
CARBON_UPTAKE_RATE = 10.0  # Using recommended default uptake rate from plan

# SLOT: Carbon source metabolite name
# Purpose: Human-readable name of the carbon source for documentation
# Extracted from carbon source ID: "glcn"
CARBON_SOURCE_METABOLITE = "glcn"

# SLOT: Whether to block other carbon sources
# Purpose: If True, sets all other organic exchange reactions to zero to ensure single carbon source
# Extracted: Medium type is "minimal" in plan -> block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True  # Minimal medium specified in the experimental plan

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Purpose: Specifies whether the simulation is aerobic or anaerobic
# Extracted from plan: "Oxygen availability: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Defines the oxygen uptake rate for aerobic conditions
# Extracted/suggested in plan: EX_o2_e uptake = -20 mmol/gDW/h (recommended)
# Use positive numeric representation here.
OXYGEN_UPTAKE_RATE = 20.0  # Using recommended oxygen uptake from plan

# SLOT: Oxygen exchange reaction ID
# Purpose: Specifies the exchange reaction ID for oxygen
# Default/plan-compatible ID
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Purpose: List of reactions that must have zero flux
# Extracted: Plan requests closing all other organic carbon source exchangers,
# but no explicit list provided. Keep empty list; the template logic should
# block other organics when BLOCK_OTHER_CARBON_SOURCES = True.
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Purpose: Dictionary of custom lower and upper bounds for specific reactions
# Extracted: No custom reaction bounds provided in plan -> keep empty
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Purpose: Sets the NGAM (ATP maintenance) requirement
# Extracted: Plan requests "Use model defaults (no change)" -> use None to keep model default
NGAM_VALUE = None

# SLOT: NGAM reaction ID
# Purpose: Specifies which reaction represents NGAM
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Purpose: Documents the GAM value (usually embedded in biomass reaction)
# Extracted: Use model defaults per plan -> None
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Extracted from plan: minimal (user specified)
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Purpose: If True, allows unlimited uptake of inorganic nutrients (NH4, PO4, SO4, etc.)
# Extracted: Plan suggests opening inorganic ions for minimal medium -> True
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# Purpose: List of additional exchange reactions that must be opened
# Extracted: None specified in plan
REQUIRED_SUPPLEMENTS = []

# NOTE: CLOSE_ALL_EXCHANGES parameter has been removed
# Reason: It causes infeasibility and is not needed for standard FBA
# Use BLOCK_OTHER_CARBON_SOURCES = True instead to ensure single carbon source

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
# Configuration for validation and debugging

# SLOT: Validate carbon source existence
# Purpose: If True, raises error if carbon source reaction not found
# Extracted: Keep validation enabled (recommended)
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
# Purpose: Defines the range of glucose uptake rates for sensitivity analysis
# Extracted: No glucose-specific sensitivity requested; keep template defaults
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
# Purpose: Defines the range of oxygen availability rates for sensitivity analysis
# Extracted: Use template defaults; plan suggested aerobic default used above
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

KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction for iAF1260 (from plan)
    'EX_glcn_e',                       # Carbon source exchange specified by user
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

# Update REQUIRED_REACTIONS to include the user-specified carbon source
REQUIRED_REACTIONS = [
    'EX_glcn_e',  # Carbon source specified in plan
    'EX_o2_e'     # Oxygen exchange - required for aerobic simulation
]

# Baseline growth rate left as template default (can be overwritten after model run)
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
    
    # Validate carbon source and oxygen exchange presence when requested
    if VALIDATE_CARBON_SOURCE:
        if not isinstance(CARBON_SOURCE_EXCHANGE, str) or not CARBON_SOURCE_EXCHANGE:
            errors.append("CARBON_SOURCE_EXCHANGE must be a non-empty string")
    if VALIDATE_OXYGEN_EXCHANGE:
        if not isinstance(OXYGEN_EXCHANGE_ID, str) or not OXYGEN_EXCHANGE_ID:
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
            'carbon_source': CARBON_SOURCE_EXCHANGE,
            'carbon_rate': CARBON_UPTAKE_RATE,
            'glucose_rates': GLUCOSE_UPTAKE_RATES,
            'oxygen_rates': OXYGEN_AVAILABILITY_RATES,
            'oxygen_availability': OXYGEN_AVAILABILITY,
            'oxygen_rate': OXYGEN_UPTAKE_RATE,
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