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
# Extracted from Experimental Plan Section 3: "Carbon source: glucose"
# Use canonical exchange ID for D-glucose as stated in plan
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"  # Specified in plan (EX_glc bound set to -11.0)

# SLOT: Carbon source uptake rate
# Experimental plan explicitly set EX_glc lower bound = -11.0 mmol/gDW/hr
# Use positive uptake rate representation (mmol/gDW/h)
CARBON_UPTAKE_RATE = 11.0  # Extracted from plan (EX_glc lower_bound = -11.0)

# SLOT: Carbon source metabolite name
# Human-readable name extracted from plan
CARBON_SOURCE_METABOLITE = "glucose"  # Extracted from "Carbon source: glucose"

# SLOT: Whether to block other carbon sources
# Medium type in plan: minimal => block other organic carbon sources
BLOCK_OTHER_CARBON_SOURCES = True  # Minimal medium specified in plan

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Extracted from Experimental Plan Section 3: "Oxygen: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Experimental plan explicitly set EX_o2 lower bound = -18.2 mmol/gDW/hr
# Use positive uptake rate representation (mmol/gDW/h)
OXYGEN_UPTAKE_RATE = 18.2  # Extracted from plan (EX_o2 lower_bound = -18.2)

# SLOT: Oxygen exchange reaction ID
# Default exchange ID matches plan usage
OXYGEN_EXCHANGE_ID = "EX_o2_e"  # Matches plan

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Plan indicates 152 reactions to force zero but exact list was not provided.
# User must supply the exact reaction ID list; keep empty until provided.
FORCED_ZERO_FLUX_REACTIONS = []  # 152 reactions referenced in plan; list not provided

# SLOT: Custom reaction bounds
# Use explicit NGAM enforcement for ATP maintenance as provided in plan
# Plan: NGAM = 8.39 mmol ATP/gDW/hr -> set ATPM to fixed lower/upper bounds
CUSTOM_REACTION_BOUNDS = {
    "ATPM": (8.39, 8.39)  # Enforce NGAM as provided in plan
}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Extracted from plan: NGAM = 8.39 mmol ATP/gDW/hr
NGAM_VALUE = 8.39  # Will be applied to ATPM (also mirrored in CUSTOM_REACTION_BOUNDS)

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"  # Typical for iAF1260; matches plan instructions

# SLOT: Growth Associated Maintenance value
# Extracted from plan: GAM = 59.81 mmol ATP/gDW (to be implemented by modifying biomass)
GAM_VALUE = 59.81  # Documented GAM from plan (modify biomass stoichiometry if desired)

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Extracted from plan: minimal
MEDIUM_TYPE = "minimal"  # Minimal medium specified in plan

# SLOT: Allow inorganic exchanges
ALLOW_INORGANIC_EXCHANGES = True  # Required for minimal medium (NH4, PO4, SO4, etc.)

# SLOT: Required supplements
REQUIRED_SUPPLEMENTS = []  # No supplements specified in plan

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
VALIDATE_CARBON_SOURCE = True  # Ensure EX_glc__D_e exists in the model

# SLOT: Validate oxygen exchange existence  
VALIDATE_OXYGEN_EXCHANGE = True  # Ensure EX_o2_e exists in the model

# SLOT: Report all exchange fluxes
REPORT_EXCHANGE_FLUXES = False  # Default; set True for detailed exchange debug

# SLOT: Debug mode
DEBUG_MODE = False  # Set True to enable verbose debugging output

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
# Include the experimental value (11.0) in the sensitivity set
GLUCOSE_UPTAKE_RATES = [5, 10, 11, 15, 20]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
# Include the experimental value (18.2) in the sensitivity set
OXYGEN_AVAILABILITY_RATES = [10, 18.2, 20, 30, 40]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Default examples for E. coli; plan did not specify particular genes
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Updated biomass reaction to match iAF1260 GAM annotation from plan
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction specified in plan (objective)
    'EX_glc__D_e',                     # Glucose exchange - carbon source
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

REQUIRED_REACTIONS = [
    'EX_glc__D_e',  # Glucose exchange - primary carbon source
    'EX_o2_e'       # Oxygen exchange - electron acceptor for aerobic growth
]

# Baseline growth rate not provided in plan; keep template default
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
    
    # Check CARBON_SOURCE_EXCHANGE presence if validation requested
    if VALIDATE_CARBON_SOURCE and not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE is required but not set")
    
    # Oxygen validation
    if VALIDATE_OXYGEN_EXCHANGE and not OXYGEN_EXCHANGE_ID:
        errors.append("OXYGEN_EXCHANGE_ID is required but not set")
    
    # Ensure uptake rates are positive numbers
    try:
        if CARBON_UPTAKE_RATE < 0:
            errors.append("CARBON_UPTAKE_RATE must be non-negative")
    except Exception:
        errors.append("CARBON_UPTAKE_RATE must be a numeric value")
    
    try:
        if OXYGEN_UPTAKE_RATE < 0:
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
            'block_other_carbon_sources': BLOCK_OTHER_CARBON_SOURCES,
            'oxygen_availability': OXYGEN_AVAILABILITY,
            'oxygen_rate': OXYGEN_UPTAKE_RATE,
            'ngam': NGAM_VALUE,
            'gam': GAM_VALUE,
            'glucose_rates': GLUCOSE_UPTAKE_RATES,
            'oxygen_rates': OXYGEN_AVAILABILITY_RATES,
            'flux_threshold': SIGNIFICANT_FLUX_THRESHOLD,
            'test_genes': TEST_GENES,
            'key_reactions': KEY_REACTIONS,
            'forced_zero_count_reported': 152 if not FORCED_ZERO_FLUX_REACTIONS else len(FORCED_ZERO_FLUX_REACTIONS)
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