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

# NOTE: Experimental plan specifies EX_sbt_D(e) as the carbon source (proposed).
# The plan marks the numeric uptake rate as "proposed". Per extraction rules,
# "proposed"/"suggested" values are NOT taken as confirmed numeric specifications.
# Therefore we set the exchange ID from the plan but use a standard sugar uptake
# default (RAG knowledge) for the uptake rate.
#
# Negative control detection: carbon source is specified (EX_sbt_D(e)) so this is
# NOT a negative control. CARBON_UPTAKE_RATE is non-zero.

# SLOT: Carbon source exchange reaction ID
CARBON_SOURCE_EXCHANGE = "EX_sbt_D_e"  # Extracted from plan: EX_sbt_D(e) -> normalized to EX_sbt_D_e

# SLOT: Carbon source uptake rate
# Rationale: Plan proposed -10 mmol/gDW/h but labeled as "proposed" (not confirmed).
# Per rules, ignore proposed values and use RAG knowledge for sugar-like carbon sources.
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h (RAG-default for sugar-like carbon sources)

# SLOT: Carbon source metabolite name
CARBON_SOURCE_METABOLITE = "sbt_D"  # Human-readable metabolite name derived from EX_sbt_D_e

# SLOT: Whether to block other carbon sources
# Plan indicates minimal medium policy: Yes (close other carbon sources)
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Plan indicates aerobic conditions (EX_o2(e) provided, proposed -20)
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Rationale: Plan proposed -20 mmol/gDW/h but labeled "proposed". Use default per rules.
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h (default for aerobic conditions)

# SLOT: Oxygen exchange reaction ID
OXYGEN_EXCHANGE_ID = "EX_o2_e"  # Standard oxygen exchange ID

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Plan indicates "All other organic/carbon exchange reactions set to 0 (closed)".
# Use BLOCK_OTHER_CARBON_SOURCES = True to enforce this behavior; leave explicit
# forced list empty unless specific reactions are provided.
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Plan: "Use GAM/NGAM as encoded in the model (model-specific values)"
NGAM_VALUE = None  # Use model default

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"  # Typical NGAM reaction for E. coli iAF1260

# SLOT: Growth Associated Maintenance value
GAM_VALUE = None  # Use model-embedded GAM (do not override)

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
MEDIUM_TYPE = "minimal"  # Extracted from plan: minimal medium policy = Yes

# SLOT: Allow inorganic exchanges
ALLOW_INORGANIC_EXCHANGES = True  # Plan allows inorganic nutrients (set to -1000)

# SLOT: Required supplements
REQUIRED_SUPPLEMENTS = []  # No additional supplements specified in plan

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

VALIDATE_CARBON_SOURCE = True  # Ensure EX_sbt_D_e exists in the model
VALIDATE_OXYGEN_EXCHANGE = True  # Ensure EX_o2_e exists in the model
REPORT_EXCHANGE_FLUXES = False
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
# Note: This is a generic sensitivity parameter; left as default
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

KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction - model-specified core biomass (iAF1260)
    'EX_sbt_D_e',                      # Carbon source exchange from plan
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
    'EX_sbt_D_e',  # Carbon exchange specified in plan
    'EX_o2_e'      # Oxygen exchange specified in plan (aerobic)
]

# Baseline growth rate left as template default (user did not supply a measured baseline)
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
        errors.append('OXYGEN_AVAILABILITY must be "aerobic" or "anaerobic"')
    
    # Validate carbon uptake rate non-negative
    if CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE must be non-negative (positive number in config semantics)")
    
    # If minimal medium, ensure BLOCK_OTHER_CARBON_SOURCES is True (consistency check)
    if MEDIUM_TYPE == "minimal" and not BLOCK_OTHER_CARBON_SOURCES:
        errors.append("MEDIUM_TYPE is 'minimal' but BLOCK_OTHER_CARBON_SOURCES is False; set to True for minimal medium")
    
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