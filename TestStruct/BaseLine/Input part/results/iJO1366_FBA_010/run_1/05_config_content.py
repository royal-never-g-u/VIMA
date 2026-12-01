"""
FBA Template Configuration
This file contains all configurable slots for the FBA analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all FBA template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.
"""

# Context inferred from experimental plan
# USER_RESEARCH_FOCUS: Predict growth rate and flux distribution of E. coli iJO1366
# USER_ORGANISM: Escherichia coli K-12 MG1655 (iJO1366)
# USER_PRECISION_LEVEL: standard (typical FBA precision)
USER_RESEARCH_FOCUS = "Predict growth rate and flux distribution on a single carbon source under aerobic minimal conditions"
USER_ORGANISM = "Escherichia coli K-12 MG1655 (iJO1366)"
USER_PRECISION_LEVEL = "standard"

# =============================================================================
# CARBON SOURCE CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure the carbon source for FBA analysis

# NOTE: Negative control detection (conservative): The experimental plan specifies
# a carbon source "EX_23dappa(e)". This is NOT in the confirmed negative-control list
# and a carbon source is provided, so this is treated as a positive control (growth
# expected). Therefore CARBON_UPTAKE_RATE is set using the safe default for unknown
# carbon types (10.0 mmol/gDW/h) because the plan did not provide an explicit,
# confirmed numeric uptake rate.
#
# Original plan text: "Carbon source exchange provided: EX_23dappa(e)"
# Ambiguity: uptake rate was proposed as 3 by the user only as a possible option;
# that numeric value was not confirmed explicitly. Per extraction rules, suggested
# values are ignored unless explicitly confirmed. Hence use RAG/default.

# SLOT: Carbon source exchange reaction ID
# Extracted from plan "EX_23dappa(e)" -> normalized to underscore convention
CARBON_SOURCE_EXCHANGE = "EX_23dappa_e"  # extracted from "EX_23dappa(e)"

# SLOT: Carbon source uptake rate
# No explicit confirmed numeric uptake rate found in plan; using default for unknown
# carbon source type per extraction rules: 10.0 mmol/gDW/h
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h; chosen default because user did not confirm numeric rate

# SLOT: Carbon source metabolite name
# Human-readable name derived from exchange ID
CARBON_SOURCE_METABOLITE = "23dappa"  # derived from EX_23dappa(e)

# SLOT: Whether to block other carbon sources
# Plan specifies minimal medium -> block other organic carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Extracted from plan: "Oxygen availability: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# No explicit confirmed oxygen uptake numeric bound provided (plan suggested -20 as a
# suggested default but did not confirm it). Use the template default for aerobic:
# 18.5 mmol/gDW/h (per extraction rules, default is 18.5 when not specified).
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h

# Oxygen exchange reaction ID (default)
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No forced zero-flux reactions specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds provided in the plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# Plan does not specify NGAM or GAM; use model defaults (None)
NGAM_VALUE = None
NGAM_REACTION_ID = "ATPM"
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# Extracted from plan: "Medium type: minimal"
MEDIUM_TYPE = "minimal"

# Allow inorganic exchanges for minimal medium (plan indicates standard minimal)
ALLOW_INORGANIC_EXCHANGES = True

# No additional supplements were specified in the plan
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# Validate carbon source existence in the model (recommended)
VALIDATE_CARBON_SOURCE = True

# Validate oxygen exchange existence in the model (recommended)
VALIDATE_OXYGEN_EXCHANGE = True

# Do not report all exchange fluxes by default (plan requested growth_rate and flux distribution)
REPORT_EXCHANGE_FLUXES = False

# Debug mode off by default
DEBUG_MODE = False

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================
FIGURE_SIZE = (18, 12)
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# Use defaults for glucose sensitivity analysis list (not directly used for this non-glucose carbon)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates to test (defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Significant flux threshold (default)
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# Default test genes provided in template; user did not supply specific genes
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Key reactions updated to include the specified carbon source exchange instead of glucose
KEY_REACTIONS = [
    # Biomass reaction kept as template example (may be adjusted after model inspection)
    'BIOMASS_Ec_iML1515_core_75p37M',
    CARBON_SOURCE_EXCHANGE,             # specified carbon source exchange
    'EX_o2_e',                          # Oxygen exchange - electron acceptor
    'EX_co2_e',                         # CO2 exchange - waste product
    'EX_h2o_e',                         # Water exchange - byproduct
    'ATPS4rpp',                         # ATP synthase - energy production
    'CYTBO3_4pp'                        # Cytochrome oxidase - respiration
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

# Required reactions: include the specified carbon exchange and oxygen exchange
REQUIRED_REACTIONS = [
    CARBON_SOURCE_EXCHANGE,  # specified carbon source exchange - must exist
    'EX_o2_e'                # oxygen exchange - must exist for aerobic simulations
]

# Baseline growth rate left as template default (user may update after running WT)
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
    
    # Check that carbon uptake rate is non-negative number
    if CARBON_UPTAKE_RATE is None:
        errors.append("CARBON_UPTAKE_RATE must be set (None found)")
    else:
        try:
            if float(CARBON_UPTAKE_RATE) < 0:
                errors.append("CARBON_UPTAKE_RATE must be non-negative")
        except Exception:
            errors.append("CARBON_UPTAKE_RATE must be numeric")
    
    # Check oxygen uptake rate for aerobic/anaerobic consistency
    if OXYGEN_AVAILABILITY == "anaerobic":
        if OXYGEN_UPTAKE_RATE != 0 and OXYGEN_UPTAKE_RATE is not None:
            errors.append("For anaerobic conditions OXYGEN_UPTAKE_RATE should be 0")
    else:
        # aerobic: ensure positive or zero
        try:
            if float(OXYGEN_UPTAKE_RATE) < 0:
                # uptake rates are positive numbers in this config (but applied as negative LB in model)
                errors.append("OXYGEN_UPTAKE_RATE must be non-negative in configuration")
        except Exception:
            errors.append("OXYGEN_UPTAKE_RATE must be numeric")
    
    return errors

def get_config_summary():
    """Return a summary of the current configuration"""
    return {
        'meta': {
            'user_focus': USER_RESEARCH_FOCUS,
            'organism': USER_ORGANISM,
            'precision': USER_PRECISION_LEVEL
        },
        'environment': {
            'carbon_exchange': CARBON_SOURCE_EXCHANGE,
            'carbon_uptake_rate': CARBON_UPTAKE_RATE,
            'carbon_metabolite': CARBON_SOURCE_METABOLITE,
            'block_other_carbons': BLOCK_OTHER_CARBON_SOURCES,
            'oxygen_availability': OXYGEN_AVAILABILITY,
            'oxygen_uptake_rate': OXYGEN_UPTAKE_RATE,
            'oxygen_exchange_id': OXYGEN_EXCHANGE_ID,
            'medium_type': MEDIUM_TYPE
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
    
    # Meta
    print("\nMETA:")
    for k, v in summary['meta'].items():
        print(f"  {k}: {v}")
    
    # Environment
    print("\nENVIRONMENT:")
    for k, v in summary['environment'].items():
        print(f"  {k}: {v}")
    
    # Analysis
    print("\nANALYSIS:")
    for k, v in summary['analysis'].items():
        print(f"  {k}: {v}")
    
    errors = summary['validation_errors']
    if errors:
        print(f"\nVALIDATION ERRORS:")
        for error in errors:
            print(f"  - {error}")
    else:
        print(f"\nConfiguration is valid!")