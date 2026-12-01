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

# NOTE: Experimental plan specified the intended carbon source as "EX_akg(e)"
#       but flagged an ambiguity (akg vs asp-L). The plan did not provide a
#       confirmed numeric uptake bound (only a suggested default).
#       Following the extraction rules: accept the exchange ID provided and
#       choose an uptake rate based on RAG knowledge for organic acids.
CARBON_SOURCE_EXCHANGE = "EX_akg_e"  # From plan: intended "EX_akg(e)" (user to confirm)

# Carbon uptake magnitude in mmol/gDW/h (positive number expected by this template)
# Decision: Plan suggested -10 (as a suggestion) but not confirmed. Using RAG guideline
# for organic acids (alpha-ketoglutarate = akg) -> use a value in 15-18 mmol/gDW/h.
# Chosen conservative value: 16.0 mmol/gDW/h
CARBON_UPTAKE_RATE = 16.0  # Selected from RAG guidelines for organic acids (user can override)

# Human-readable metabolite name extracted from "EX_akg(e)"
CARBON_SOURCE_METABOLITE = "alpha-ketoglutarate"  # extracted from EX_akg(e)

# For minimal medium (as specified in the plan), block other organic carbon sources
BLOCK_OTHER_CARBON_SOURCES = True  # Plan: medium type = minimal

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Plan specified aerobic conditions
OXYGEN_AVAILABILITY = "aerobic"

# Plan suggested EX_o2(e) uptake = -20 as a suggested default (not confirmed).
# Template default is 18.5 mmol/gDW/h for aerobic conditions; use that standard
# value unless the user confirms a different numeric bound.
OXYGEN_UPTAKE_RATE = 18.5

# Standard oxygen exchange ID used in iJO1366 and most COBRA models
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No forced-zero reactions specified in the experimental plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds provided in the experimental plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# NGAM/GAM were not provided in the plan; use model defaults (None -> use model)
NGAM_VALUE = None
NGAM_REACTION_ID = "ATPM"
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

# Medium type specified in the plan
MEDIUM_TYPE = "minimal"

# Allow inorganic exchanges for minimal medium (plan implied standard minimal)
ALLOW_INORGANIC_EXCHANGES = True

# No additional required supplements specified in the plan
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# Validate that the carbon source reaction exists in the loaded model
VALIDATE_CARBON_SOURCE = True

# Validate that the oxygen exchange exists in the loaded model
VALIDATE_OXYGEN_EXCHANGE = True

# Reporting / debugging defaults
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

# GLUCOSE_UPTAKE_RATES left as template default (sensitivity analysis for glucose).
# The experiment concerns akg as sole carbon source; these rates remain available
# for any glucose-related sensitivity if desired.
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates to test for sensitivity analyses
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

KEY_REACTIONS = [
    'BIOMASS_Ec_iJO1366_core_53p95M',  # Biomass reaction - user-specified objective (check existence)
    'EX_akg_e',                        # AKG exchange - carbon source specified in plan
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

# Update required reactions to include the specified carbon source
REQUIRED_REACTIONS = [
    CARBON_SOURCE_EXCHANGE,  # e.g., EX_akg_e (from plan)
    'EX_o2_e'                # oxygen exchange required for aerobic simulation
]

# Baseline growth rate not provided in plan; keep template placeholder.
# User should update with measured wild-type growth rate under the same conditions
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
        errors.append('OXYGEN_AVAILABILITY must be either "aerobic" or "anaerobic"')
    
    # Validate uptake rates are positive numbers
    if CARBON_UPTAKE_RATE is None or CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE must be a positive number (mmol/gDW/h)")
    if OXYGEN_UPTAKE_RATE is None or OXYGEN_UPTAKE_RATE < 0:
        errors.append("OXYGEN_UPTAKE_RATE must be a positive number (mmol/gDW/h)")
    
    # Validate required reactions list
    if not REQUIRED_REACTIONS:
        errors.append("REQUIRED_REACTIONS cannot be empty")
    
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
            'carbon_source_metabolite': CARBON_SOURCE_METABOLITE,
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
            if isinstance(config, dict):
                for key, value in config.items():
                    print(f"  {key}: {value}")
            else:
                print(f"  {config}")
    
    errors = summary['validation_errors']
    if errors:
        print(f"\nVALIDATION ERRORS:")
        for error in errors:
            print(f"  - {error}")
        print("\nNotes:")
        print(" - Carbon source was set to EX_akg_e based on the plan (ambiguous akg vs asp-L).")
        print(" - CARBON_UPTAKE_RATE chosen as 16.0 mmol/gDW/h using RAG guidelines for organic acids")
        print("   because the plan provided only suggested (not confirmed) numeric bounds.")
        print(" - Confirm carbon source and uptake bounds before running the analysis to ensure")
        print("   the simulation matches the user's intended experimental conditions.")
    else:
        print(f"\nConfiguration is valid!")