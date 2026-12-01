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
# Extracted from experimental plan: "Carbon source: glucose (EX_glc__D_e)"
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon source uptake rate
# Decision:
# - The plan lists a recommended glucose lower bound of -10 mmol/gDW/hr but marks it as pending confirmation.
# - Per extraction rules: do NOT adopt "recommended/suggested" values unless explicitly confirmed.
# - Use RAG knowledge for sugars (default 10.0 mmol/gDW/h).
# Represented as positive scalar (mmol/gDW/h)
CARBON_UPTAKE_RATE = 10.0

# SLOT: Carbon source metabolite name
# Human-readable name extracted from plan
CARBON_SOURCE_METABOLITE = "glucose"

# SLOT: Whether to block other carbon sources
# Plan specifies "Minimal medium (glucose as sole carbon source)" → block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Extracted from plan: "EX_o2_e lower bound = 0 mmol/gDW/hr (user-specified; blocks oxygen uptake => anaerobic)"
OXYGEN_AVAILABILITY = "anaerobic"

# SLOT: Oxygen uptake rate
# For anaerobic conditions the uptake rate is set to 0.0 (user explicitly set EX_o2_e lower bound = 0)
OXYGEN_UPTAKE_RATE = 0.0

# SLOT: Oxygen exchange reaction ID
# Extracted from plan
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================

# SLOT: Forced zero flux reactions
# No forced zero-flux reactions specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# No custom bounds specified in the plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================

# SLOT: Non-Growth Associated Maintenance value
# Plan: "GAM / NGAM: leave model defaults unless user requests modifications"
NGAM_VALUE = None

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Plan specifies to leave GAM as model default
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

# SLOT: Medium type
# Extracted from plan: "Minimal medium (glucose as sole carbon source)"
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# For minimal media, inorganic exchanges should be allowed
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# None specified in plan
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
REPORT_EXCHANGE_FLUXES = False

# SLOT: Debug mode
DEBUG_MODE = False

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

FIGURE_SIZE = (18, 12)
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# SLOT: Glucose uptake rates to test (mmol/gDW/h)
# Default sensitivity range retained; includes the chosen default 10.0
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
# Plan explicitly sets anaerobic (EX_o2_e lower bound = 0). Use [0] to match the main experiment.
OXYGEN_AVAILABILITY_RATES = [0]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Default test genes retained (user did not specify gene list)
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Adjusted biomass reaction to match iJO1366 from the experimental plan.
KEY_REACTIONS = [
    'BIOMASS_Ec_iJO1366_core_53p95M',  # Biomass reaction - iJO1366 biomass specified in plan
    'EX_glc__D_e',                     # Glucose exchange - carbon source
    'EX_o2_e',                         # Oxygen exchange - electron acceptor
    'EX_co2_e',                        # CO2 exchange - waste product
    'EX_h2o_e',                        # Water exchange - byproduct
    'ATPS4rpp',                        # ATP synthase - energy production
    'CYTBO3_4pp'                       # Cytochrome oxidase - respiration (may be inactive anaerobically)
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

REQUIRED_REACTIONS = [
    'EX_glc__D_e',  # Glucose exchange - primary carbon source (specified in plan)
    'EX_o2_e'       # Oxygen exchange - specified in plan (present but blocked for anaerobic)
]

# Baseline growth rate left as default (not provided in plan)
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
        errors.append('OXYGEN_AVAILABILITY must be either "aerobic" or "anaerobic"')
    
    # If anaerobic, ensure oxygen uptake rate is 0.0 (consistency check)
    if OXYGEN_AVAILABILITY == "anaerobic" and OXYGEN_UPTAKE_RATE != 0.0:
        errors.append("OXYGEN_UPTAKE_RATE should be 0.0 for anaerobic conditions")
    
    # Validate carbon source existence flag usage: (cannot check model here)
    if VALIDATE_CARBON_SOURCE and not CARBON_SOURCE_EXCHANGE:
        errors.append("VALIDATE_CARBON_SOURCE is True but CARBON_SOURCE_EXCHANGE is empty")
    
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
        # Also print key extracted decisions for clarity
        print(f"\nConfiguration is valid!")
        print("\nKey extracted settings:")
        print(f"  CARBON_SOURCE_EXCHANGE = {CARBON_SOURCE_EXCHANGE}  # from plan: glucose")
        print(f"  CARBON_UPTAKE_RATE = {CARBON_UPTAKE_RATE} mmol/gDW/h  # RAG default for sugars (user did not confirm -10)")
        print(f"  OXYGEN_AVAILABILITY = \"{OXYGEN_AVAILABILITY}\"  # user-specified anaerobic (EX_o2_e lower bound = 0)")
        print(f"  OXYGEN_UPTAKE_RATE = {OXYGEN_UPTAKE_RATE} mmol/gDW/h  # oxygen blocked per plan")