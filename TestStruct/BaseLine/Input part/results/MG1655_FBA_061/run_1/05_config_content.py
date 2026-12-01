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

# Carbon source exchange reaction ID
# Extracted from Experimental Plan: "Carbon source: EX_ile_L(e)"
# Converted to model-style ID by replacing parentheses and compartment suffix:
# "EX_ile_L_e"
CARBON_SOURCE_EXCHANGE = "EX_ile_L_e"

# Carbon source uptake rate (mmol/gDW/h)
# CRITICAL NEGATIVE CONTROL DECISION:
# The carbon source exactly matches a confirmed negative-control carbon source
# list (EX_ile_L(e)). Per conservative negative-control detection rules, this
# configuration is treated as a negative control (no growth expected), so the
# carbon uptake is blocked by setting the uptake rate to 0.0.
CARBON_UPTAKE_RATE = 0.0  # Set to 0.0 because EX_ile_L(e) is a confirmed negative control

# Carbon source metabolite name (human-readable)
# Extracted/normalized from Experimental Plan: L-isoleucine specified
CARBON_SOURCE_METABOLITE = "isoleucine"

# Whether to block other carbon sources
# Experimental Plan: medium_type = minimal -> block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Oxygen availability condition
# Extracted from Experimental Plan: "oxygen availability: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# Oxygen uptake rate (mmol/gDW/h)
# No explicit numeric oxygen rate provided in plan; use aerobic default
OXYGEN_UPTAKE_RATE = 18.5

# Oxygen exchange reaction ID
# Experimental Plan references EX_o2_e
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================

# Forced zero flux reactions
# No forced-zero reactions specified in the Experimental Plan
FORCED_ZERO_FLUX_REACTIONS = []

# Custom reaction bounds
# No custom reaction bounds were specified by the user
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================

# Non-Growth Associated Maintenance value (NGAM)
# Not specified in plan; use model default (None => leave model ATPM as-is)
NGAM_VALUE = None

# NGAM reaction ID
NGAM_REACTION_ID = "ATPM"

# Growth Associated Maintenance value (GAM)
# Not specified explicitly in plan; typically embedded in biomass reaction
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

# Medium type
# Extracted from Experimental Plan: "medium type: minimal"
MEDIUM_TYPE = "minimal"

# Allow inorganic exchanges (NH4, PO4, SO4, H2O, etc.)
# For minimal medium simulations, allow inorganic exchanges
ALLOW_INORGANIC_EXCHANGES = True

# Required supplements / minimal salts
# Experimental Plan suggested typical minimal salts to open for growth.
# Include common inorganic exchanges recommended in the plan.
REQUIRED_SUPPLEMENTS = [
    "EX_nh4_e",
    "EX_pi_e",
    "EX_so4_e",
    "EX_h2o_e",
    # Note: Cations can be added if required by the model/environment:
    "EX_k_e",
    "EX_na1_e",
    "EX_mg2_e",
    "EX_ca2_e"
]

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# Validate carbon source existence in model before running analysis
VALIDATE_CARBON_SOURCE = True

# Validate oxygen exchange existence in model before running analysis
VALIDATE_OXYGEN_EXCHANGE = True

# Report all exchange fluxes in results (verbose)
REPORT_EXCHANGE_FLUXES = False

# Debug mode (verbose constraint application output)
DEBUG_MODE = False

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

FIGURE_SIZE = (18, 12)
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# Glucose uptake rates to test (kept as template default; not used as primary C-source here)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates to test (template defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# Genes to test for knockout analysis (template defaults for E. coli)
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Key reactions to track in detailed analysis
# Updated to include the model's biomass reaction and the exchange reactions
# referenced in the Experimental Plan (isoleucine and oxygen).
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction specified in plan (objective)
    'EX_ile_L_e',                      # Isoleucine exchange - carbon source (plan)
    'EX_o2_e',                         # Oxygen exchange - electron acceptor (plan)
    'EX_co2_e',                        # CO2 exchange - waste product
    'EX_h2o_e',                        # Water exchange - byproduct
    'ATPM',                            # NGAM / ATP maintenance
    'CYTBO3_4pp'                       # Respiration (if present in model)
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

# Required reactions that must exist in the model
# Updated to require the carbon source exchange (EX_ile_L_e) and oxygen exchange
REQUIRED_REACTIONS = [
    'EX_ile_L_e',  # Carbon source specified in plan
    'EX_o2_e'      # Oxygen exchange - required for aerobic simulations
]

# Baseline growth rate for knockout analysis
# Not provided by the user for this specific experiment; keep template baseline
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
        errors.append('OXYGEN_AVAILABILITY must be exactly "aerobic" or "anaerobic"')
    
    # If oxygen is anaerobic, OXYGEN_UPTAKE_RATE should be 0.0
    if OXYGEN_AVAILABILITY == "anaerobic" and OXYGEN_UPTAKE_RATE != 0.0:
        errors.append("For anaerobic conditions, OXYGEN_UPTAKE_RATE should be 0.0")
    
    # Carbon uptake rate must be non-negative (we represent uptake magnitude as positive number)
    if CARBON_UPTAKE_RATE < 0.0:
        errors.append("CARBON_UPTAKE_RATE must be non-negative (use positive magnitude, block with 0.0)")
    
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
    else:
        print(f"\nConfiguration is valid!")