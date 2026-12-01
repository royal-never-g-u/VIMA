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
# Extracted from Experimental Plan: "Carbon source: glucose" -> exchange ID confirmed in plan
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"  # glucose exchange as specified in plan

# SLOT: Carbon source uptake rate
# Decision: Experimental plan did not provide a confirmed numeric uptake rate (listed as "pending / to confirm").
# Following extraction rules, use RAG knowledge / safe default for sugars.
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h (standard glucose uptake default chosen from RAG guidance)

# SLOT: Carbon source metabolite name
CARBON_SOURCE_METABOLITE = "glucose"  # human-readable name extracted from plan

# SLOT: Whether to block other carbon sources
# Derived from Experimental Plan: medium = minimal -> block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Extracted from Experimental Plan: "Oxygen availability: anaerobic"
OXYGEN_AVAILABILITY = "anaerobic"

# SLOT: Oxygen uptake rate
# Extracted from Experimental Plan: EX_o2_e lower_bound = 0 mmol/gDW/hr (explicit)
OXYGEN_UPTAKE_RATE = 0.0  # mmol/gDW/h (set to zero for anaerobic conditions)

# SLOT: Oxygen exchange reaction ID
# Confirmed in Experimental Plan (Section 2): EX_o2_e
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================

# SLOT: Forced zero flux reactions
# No forced zero-flux reactions specified in the Experimental Plan
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# No custom reaction bounds specified in the Experimental Plan; keep empty
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================

# SLOT: Non-Growth Associated Maintenance value
# Experimental Plan: "GAM / NGAM: keep model defaults" -> use None to keep model default
NGAM_VALUE = None

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"  # default NGAM reaction ID for E. coli models

# SLOT: Growth Associated Maintenance value
# Experimental Plan: keep model defaults -> None
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

# SLOT: Medium type
# Extracted from Experimental Plan: "Medium: minimal"
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# For minimal medium, typically allow inorganic exchanges (NH4, Pi, SO4, etc.)
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# None specified in plan
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
# Keep validation enabled to ensure EX_glc__D_e exists in the provided model
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence  
# Keep validation enabled to ensure EX_o2_e exists in the provided model
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
REPORT_EXCHANGE_FLUXES = False

# SLOT: Debug mode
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
# Keep defaults for sensitivity analysis; includes the chosen default CARBON_UPTAKE_RATE
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
# Adjusted to include 0 to represent anaerobic condition specified in the plan
OXYGEN_AVAILABILITY_RATES = [0, 10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Use template defaults suitable for E. coli; user did not specify specific genes
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Updated biomass reaction to match the model/objective specified in the Experimental Plan:
# Plan objective: 'Biomass_Ecoli_core'
KEY_REACTIONS = [
    'Biomass_Ecoli_core',  # Biomass reaction - growth objective (as specified in plan)
    'EX_glc__D_e',         # Glucose exchange - carbon source
    'EX_o2_e',             # Oxygen exchange - electron acceptor
    'EX_co2_e',            # CO2 exchange - waste product
    'EX_h2o_e',            # Water exchange - byproduct
    'ATPS4rpp',            # ATP synthase - energy production (may or may not exist in core model)
    'CYTBO3_4pp'           # Cytochrome oxidase - respiration (may be absent under strict anaerobic)
]

# =============================================================================
# PATHWAY CATEGORIZATION SLOTS
# =============================================================================

PATHWAY_PATTERNS = {
    'Exchange': ['EX_'],
    'Transport': ['pp', 'ex', 't'],
    'Biomass': ['BIOMASS', 'Biomass'],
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
    'EX_glc__D_e',  # Glucose exchange - primary carbon source (specified in plan)
    'EX_o2_e'       # Oxygen exchange - present in model; plan sets lower_bound = 0
]

# Baseline growth rate: template default retained (user did not provide WT growth)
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
    
    # Validate oxygen/anaerobic consistency
    if OXYGEN_AVAILABILITY == "anaerobic" and OXYGEN_UPTAKE_RATE != 0.0:
        errors.append("OXYGEN_UPTAKE_RATE should be 0.0 for anaerobic conditions")
    
    # Validate carbon uptake positive numeric
    if CARBON_UPTAKE_RATE <= 0:
        errors.append("CARBON_UPTAKE_RATE must be positive for positive-control simulations; set to 0.0 only for negative controls")
    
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