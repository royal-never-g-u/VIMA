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

# Extracted from Experimental Plan Section 3:
# User specified carbon source exchange reaction as "EX_3hcinnm(e)" (needs clarification).
# Mapped to model-style ID "EX_3hcinnm_e".
# Negative-control detection: carbon source is specified and does NOT exactly match
# any confirmed negative-control exchange IDs, therefore treated as a positive control.
CARBON_SOURCE_EXCHANGE = "EX_3hcinnm_e"  # From plan: EX_3hcinnm(e) -> EX_3hcinnm_e

# Carbon uptake rate selection:
# The plan suggested an example lower_bound = -5 but this was flagged as needing clarification.
# Per extraction rules, ignore unconfirmed "suggested" values and use RAG knowledge.
# "3hcinnm" appears to be a complex/phenylpropanoid-type compound -> use uptake typical for
# complex compounds (18-22 mmol/gDW/h). We choose 20.0 mmol/gDW/h as a conservative RAG-based value.
CARBON_UPTAKE_RATE = 20.0  # mmol/gDW/h - chosen based on compound category (complex compound)

# Human-readable metabolite name extracted from the exchange ID in the plan
CARBON_SOURCE_METABOLITE = "3hcinnm"  # Human-readable from "EX_3hcinnm(e)" in plan

# Block other carbon sources: plan specified minimal medium and "close other carbon sources"
BLOCK_OTHER_CARBON_SOURCES = True  # Minimal medium per plan -> block other organics

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Plan indicates aerobic conditions as default/recommended
OXYGEN_AVAILABILITY = "aerobic"  # Extracted from plan (oxygen: aerobic)

# Oxygen uptake rate:
# Plan suggested EX_o2_e.lower_bound = -20 as recommended but not confirmed by user.
# Use default aerobic value (18.5 mmol/gDW/h) per template when no explicit confirmed numeric value given.
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h - default aerobic rate (plan suggested -20 but unconfirmed)

# Oxygen exchange reaction ID (default)
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No explicit forced-zero reactions were provided in the plan; plan recommends closing
# other carbon exchanges generically (handled by BLOCK_OTHER_CARBON_SOURCES).
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds provided in the plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# Plan: keep model defaults for GAM/NGAM unless user provides experimental values.
NGAM_VALUE = None  # Use model default (plan requested to keep model defaults)
NGAM_REACTION_ID = "ATPM"  # Typical NGAM reaction for E. coli models

# GAM informational only (embedded in biomass); plan: use model defaults
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# Plan specified minimal medium as default
MEDIUM_TYPE = "minimal"  # From plan: minimal medium

# Allow inorganic exchanges as plan states to open inorganic/ion exchanges
ALLOW_INORGANIC_EXCHANGES = True

# No required supplements specified in the plan
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
VALIDATE_CARBON_SOURCE = True  # Ensure carbon source exists in model (recommended)
VALIDATE_OXYGEN_EXCHANGE = True  # Ensure oxygen exchange exists in model
REPORT_EXCHANGE_FLUXES = False  # Detailed exchange reporting not requested
DEBUG_MODE = False  # Verbose debugging not requested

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
# GLUCOSE_UPTAKE_RATES left as template defaults for sensitivity analysis.
# Although the chosen carbon source is not glucose, these rates are kept for generic testing.
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates for sensitivity analysis (template defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']  # Default test gene list (no genes provided)

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================
# Updated KEY_REACTIONS to include user's specified biomass for iJO1366 and the chosen carbon exchange
KEY_REACTIONS = [
    'BIOMASS_Ec_iJO1366_core_53p95M',  # Biomass reaction specified in plan (objective)
    'EX_3hcinnm_e',                    # Carbon source exchange (from plan)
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
# REQUIRED_REACTIONS updated to include the specified carbon exchange and oxygen
REQUIRED_REACTIONS = [
    'EX_3hcinnm_e',  # Carbon exchange specified in the experimental plan
    'EX_o2_e'        # Oxygen exchange required for aerobic growth
]

# Baseline growth rate left as the template default (no wild-type growth provided in the plan)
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
    
    # Ensure CARBON_UPTAKE_RATE is non-negative (positive numeric expected)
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
            'carbon_metabolite': CARBON_SOURCE_METABOLITE,
            'block_other_carbons': BLOCK_OTHER_CARBON_SOURCES,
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