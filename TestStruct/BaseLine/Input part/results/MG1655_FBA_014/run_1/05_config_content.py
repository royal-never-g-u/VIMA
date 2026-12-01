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
# Extraction: From experimental plan: "Carbon source: EX_enlipa(e)"
# Note: This exact carbon source matches a confirmed negative-control entry (EX_enlipa(e))
# Impact: Reaction ID normalized to model-style "EX_<met>_e"
CARBON_SOURCE_EXCHANGE = "EX_enlipa_e"  # extracted from plan (EX_enlipa(e))

# SLOT: Carbon source uptake rate
# Purpose: Defines the uptake rate for the specified carbon source
# NEGATIVE CONTROL HANDLING: EX_enlipa(e) is a confirmed negative-control carbon source;
# therefore the carbon uptake is blocked to reflect expected no-growth condition.
CARBON_UPTAKE_RATE = 0.0  # Set to 0.0 because EX_enlipa(e) is a confirmed negative control

# SLOT: Carbon source metabolite name
# Purpose: Human-readable name of the carbon source for documentation
# Extraction: Derived from CARBON_SOURCE_EXCHANGE by removing exchange prefix and compartment
CARBON_SOURCE_METABOLITE = "enlipa"  # derived from EX_enlipa(e)

# SLOT: Whether to block other carbon sources
# Purpose: If True, sets all other organic exchange reactions to zero to ensure single carbon source
# Extraction: Medium type in plan is "Minimal" -> block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True  # minimal medium specified in plan

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Purpose: Specifies whether the simulation is aerobic or anaerobic
# Extraction: From experimental plan: "Oxygen availability: Aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Defines the oxygen uptake rate for aerobic conditions
# Extraction rules: plan gave a proposed value (-20) but marked as proposed/default;
# per template rules, do not extract "proposed" values. Use default for aerobic.
OXYGEN_UPTAKE_RATE = 18.5  # default aerobic value used (plan proposed -20 as suggestion)

# SLOT: Oxygen exchange reaction ID
# Purpose: Specifies the exchange reaction ID for oxygen
# Default/extracted: standard ID used in plan and template
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Purpose: List of reactions that must have zero flux
# Extraction: None specified in plan
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Purpose: Dictionary of custom lower and upper bounds for specific reactions
# Extraction: None specified in plan; use empty dict
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Purpose: Sets the NGAM (ATP maintenance) requirement
# Extraction: Plan specified "use model defaults for GAM/NGAM" -> leave as None to use model default
NGAM_VALUE = None

# SLOT: NGAM reaction ID
# Purpose: Specifies which reaction represents NGAM
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Purpose: Documents the GAM value (usually embedded in biomass reaction)
# Extraction: Plan uses model defaults -> None
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Extraction: From plan: "Medium type: Minimal"
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Purpose: If True, allows unlimited uptake of inorganic nutrients (NH4, PO4, SO4, etc.)
# Extraction: Minimal medium -> allow inorganic exchanges for growth
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# Purpose: List of additional exchange reactions that must be opened
# Extraction: No supplements specified in plan
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
# Purpose: If True, raises error if carbon source reaction not found
# Extraction: Plan requested confirmation that reaction exists -> keep validation enabled
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence  
# Purpose: If True, raises error if oxygen exchange reaction not found
# Extraction: Enable validation for oxygen exchange as plan assumes aerobic conditions
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
# Purpose: If True, reports all non-zero exchange fluxes in results
# Extraction: Plan's requested report focuses on growth and flux vector; keep default concise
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
# Purpose: Range used for sensitivity analysis (kept as template default)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Extraction: No specific genes requested beyond defaults; keep template default list
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Extraction: Update biomass reaction to user-specified iAF1260 core biomass and include carbon source
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction specified in plan
    'EX_enlipa_e',                     # Carbon source exchange (user-specified)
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
    'Biomass': ['BIOMASS', 'Ec_biomass'],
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
# Extraction: Replace glucose with user carbon source (enlipa); oxygen required for aerobic run
REQUIRED_REACTIONS = [
    'EX_enlipa_e',  # User-specified carbon source (required)
    'EX_o2_e'       # Oxygen exchange - required for aerobic simulation
]

# SLOT: Baseline growth rate for knockout analysis
# Extraction: No baseline provided in plan; keep template default reference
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
    
    # Validate oxygen availability value
    if OXYGEN_AVAILABILITY not in ("aerobic", "anaerobic"):
        errors.append('OXYGEN_AVAILABILITY must be "aerobic" or "anaerobic"')
    
    # If negative control detected (carbon uptake rate == 0) warn if BLOCK_OTHER_CARBON_SOURCES is False
    if CARBON_UPTAKE_RATE == 0.0 and not BLOCK_OTHER_CARBON_SOURCES:
        errors.append("CARBON_UPTAKE_RATE is 0.0 (negative control) but BLOCK_OTHER_CARBON_SOURCES is False; consider blocking other carbon sources")
    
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
            'block_other_carbon_sources': BLOCK_OTHER_CARBON_SOURCES,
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