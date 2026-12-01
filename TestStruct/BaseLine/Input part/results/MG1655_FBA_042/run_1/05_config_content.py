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

# Extracted from Experimental Plan:
# - Carbon source specified as "EX_lcts(e)" (lactose exchange)
# - This is a positive control (carbon source provided), not a negative control
# - Suggested uptake was -10 mmol/gDW/h (pending) but marked as suggestion;
#   following extraction rules we use RAG knowledge for sugar uptake rates.
CARBON_SOURCE_EXCHANGE = "EX_lcts_e"  # Lactose exchange reaction from plan ("EX_lcts(e)")

# CARBON_UPTAKE_RATE: use RAG guidance for sugars (default 10.0 mmol/gDW/h)
# Reasoning: Plan specified lactose (a sugar). For sugars use ~10-12 mmol/gDW/h;
# using safe default 10.0 since suggested value in plan was not a confirmed explicit constraint.
CARBON_UPTAKE_RATE = 10.0

# Human-readable metabolite name extracted from "EX_lcts(e)"
CARBON_SOURCE_METABOLITE = "lactose"

# Medium type is "minimal" in the plan -> block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Extracted from Experimental Plan: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# Oxygen uptake: plan suggested -20 mmol/gDW/h (pending confirmation).
# No explicit confirmed numeric bound given, so use default aerobic value per rules.
OXYGEN_UPTAKE_RATE = 18.5

# Use default oxygen exchange ID; plan references EX_o2(e) - standard mapping
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No forced zero-flux reactions were specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds specified; use model defaults
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# Plan: "will use model defaults from iAF1260 unless user requests explicit values"
NGAM_VALUE = None

# NGAM reaction ID default (typical for E. coli models)
NGAM_REACTION_ID = "ATPM"

# GAM left as None to indicate use of model-embedded GAM (per plan)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# Extracted from plan: minimal medium
MEDIUM_TYPE = "minimal"

# Allow inorganic exchanges for minimal medium (plan indicates essential salts permitted)
ALLOW_INORGANIC_EXCHANGES = True

# No additional required supplements were specified in the plan
REQUIRED_SUPPLEMENTS = []

# NOTE: BLOCK_OTHER_CARBON_SOURCES = True will be used to restrict organics to lactose

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# Validate that the carbon source reaction exists in the model (recommended)
VALIDATE_CARBON_SOURCE = True

# Validate that the oxygen exchange exists in the model
VALIDATE_OXYGEN_EXCHANGE = True

# Do not report all exchange fluxes by default (concise output)
REPORT_EXCHANGE_FLUXES = False

# Debug mode off by default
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

# GLUCOSE_UPTAKE_RATES left as template defaults for sensitivity analyses
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates for sensitivity analysis (template defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Threshold for significant flux values (template default)
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# Default test genes retained from template (can be adjusted by user)
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Update key reactions to reflect iAF1260 model where possible.
# Biomass reaction set to the iAF1260 core biomass name indicated in the plan.
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction indicated in plan for iAF1260
    'EX_lcts_e',                       # Lactose exchange - carbon source from plan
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

# Required reactions updated to include lactose exchange (plan specified lactose)
REQUIRED_REACTIONS = [
    'EX_lcts_e',  # Lactose exchange - primary carbon source per plan
    'EX_o2_e'     # Oxygen exchange - electron acceptor for aerobic growth
]

# Baseline growth rate left as template default; user can update after WT run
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
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    
    # Validate carbon uptake rate non-negative and numeric
    try:
        if CARBON_UPTAKE_RATE < 0:
            # CARBON_UPTAKE_RATE is defined as positive number representing uptake magnitude
            # If a negative flux bound is required by downstream code, magnitude will be used.
            errors.append("CARBON_UPTAKE_RATE must be non-negative (use positive magnitude)")
    except Exception:
        errors.append("CARBON_UPTAKE_RATE must be a numeric value")
    
    # Validate oxygen uptake rate numeric
    try:
        if OXYGEN_UPTAKE_RATE < 0:
            errors.append("OXYGEN_UPTAKE_RATE must be non-negative (use positive magnitude)")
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
            for key, value in config.items():
                print(f"  {key}: {value}")
    
    errors = summary['validation_errors']
    if errors:
        print(f"\nVALIDATION ERRORS:")
        for error in errors:
            print(f"  - {error}")
    else:
        print(f"\nConfiguration is valid!")