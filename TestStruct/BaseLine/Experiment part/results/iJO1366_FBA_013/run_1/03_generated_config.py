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
# Extracted from user request: "carbon_source_exchange: EX_3hcinnm(e)"
# Converted to model-style ID: "EX_3hcinnm_e"
# Note: This carbon source is present in the experimental setup and is NOT a confirmed negative-control metabolite.
CARBON_SOURCE_EXCHANGE = "EX_3hcinnm_e"

# SLOT: Carbon source uptake rate
# No explicit numeric uptake rate provided in the uptake_constraints.
# Positive-control logic applied (carbon source specified and not a known negative-control).
# 3hcinnm is not a common sugar; type uncertain -> use safe default for unknown carbon sources: 10.0 mmol/gDW/h
CARBON_UPTAKE_RATE = 10.0

# SLOT: Carbon source metabolite name
# Human-readable form derived from "3hcinnm[e]" -> "3hcinnm"
CARBON_SOURCE_METABOLITE = "3hcinnm"

# SLOT: Whether to block other carbon sources
# Medium type specified as "minimal" in the experimental plan -> block other organics
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Extracted from experimental plan: "Oxygen availability: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# No explicit oxygen uptake constraint provided -> use aerobic default
OXYGEN_UPTAKE_RATE = 18.5

# SLOT: Oxygen exchange reaction ID
# Default/existing ID used for iJO1366
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# No forced-zero reactions specified in the experimental plan
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# No custom bounds specified in the experimental plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Not specified in the plan -> use model default (None)
NGAM_VALUE = None

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Not specified in the plan -> informational only (None)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Extracted from experimental plan: "Medium type: minimal"
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# For minimal medium, allow inorganic nutrients (NH4, PO4, SO4, etc.)
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# No additional supplements specified in the plan
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
# Configuration for validation and debugging

# SLOT: Validate carbon source existence
# True to ensure the chosen carbon source is present in the model
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence  
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
REPORT_EXCHANGE_FLUXES = False

# SLOT: Debug mode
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

# GLUCOSE_UPTAKE_RATES left as generic sensitivity set (not used for 3hcinnm but kept for template)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates for sensitivity analysis (kept default)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# Default test genes provided in template (no gene knockouts requested in plan)
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Update key reactions to reflect iJO1366 biomass objective and the specified carbon source
KEY_REACTIONS = [
    'BIOMASS_Ec_iJO1366_core_53p95M',  # Biomass reaction specified in the experimental plan (objective)
    'EX_3hcinnm_e',                    # User-specified carbon source exchange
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

# Required reactions updated to include the user-specified carbon source and oxygen
REQUIRED_REACTIONS = [
    'EX_3hcinnm_e',  # User-specified carbon source exchange
    'EX_o2_e'        # Oxygen exchange - electron acceptor for aerobic growth
]

# Baseline growth rate left as template value (can be updated after wild-type run)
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
# Notes on negative-control detection and choices made
# =============================================================================
# - The experimental plan specifies carbon source: EX_3hcinnm(e). This exact name is NOT in the
#   confirmed negative-control list; therefore the conservative negative-control detector
#   does NOT mark this as a negative control.
# - The carbon source field is present and not blocked, so this is treated as a positive control.
# - No explicit numeric uptake rate was provided in the uptake_constraints; per extraction rules,
#   explicit numeric rates are required to override defaults. Therefore a default uptake rate of
#   10.0 mmol/gDW/h was chosen (safe default for unknown/rare carbon sources).
# - Because MEDIUM_TYPE is "minimal", BLOCK_OTHER_CARBON_SOURCES is True to enforce sole carbon source use.
# - Oxygen availability is "aerobic" -> OXYGEN_UPTAKE_RATE set to aerobic default 18.5 mmol/gDW/h.

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    
    # Output directory check removed - directory will be handled externally
    
    # Model URL check removed - model parameters are handled externally
    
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
    
    return errors

def get_config_summary():
    """Return a summary of the current configuration"""
    return {
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI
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