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
# Extracted from Experimental Plan: "Carbon source: EX_g6p(e)"
# Converted to model-style ID by removing parentheses and compartment suffix
CARBON_SOURCE_EXCHANGE = "EX_g6p_e"  # user-specified EX_g6p(e) in plan

# SLOT: Carbon source uptake rate
# Decision logic:
# - Experimental Plan provided a proposed default (-10 mmol/gDW/h) but labelled as "proposed".
# - Per extraction rules, do NOT accept "proposed"/"suggested" values as confirmed user input.
# - g6p (glucose-6-phosphate) is a sugar → use RAG guideline for sugars (10-12 mmol/gDW/h).
# - Use safe default of 10.0 mmol/gDW/h for positive control (carbon source present).
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h (positive value; uptake will be applied as negative LB in model)

# SLOT: Carbon source metabolite name
# Human-readable name derived from "EX_g6p(e)" -> "glucose-6-phosphate"
CARBON_SOURCE_METABOLITE = "glucose-6-phosphate"

# SLOT: Whether to block other carbon sources
# Experimental Plan: medium type = minimal -> block other organic carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Extracted from Experimental Plan: "oxygen availability: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Decision logic:
# - Experimental Plan suggested EX_o2(e) lower bound = -20 as a proposed default (not confirmed).
# - Per extraction rules, ignore proposed values; use template default for aerobic.
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h (template default for aerobic conditions)

# SLOT: Oxygen exchange reaction ID
# Use template default; plan used EX_o2(e) notation, mapped to EX_o2_e
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Experimental Plan: none specified
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Experimental Plan: none specified
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Experimental Plan did not explicitly confirm NGAM; leave as None to use model default
NGAM_VALUE = None

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Experimental Plan did not provide GAM; leave as None (informational)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Extracted from Experimental Plan: "medium type: minimal"
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# For minimal medium the plan requested inorganic nutrients remain at model defaults
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# None specified in plan
REQUIRED_SUPPLEMENTS = []

# NOTE: Use BLOCK_OTHER_CARBON_SOURCES = True to ensure single carbon source (EX_g6p_e)

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
# Keep validation enabled to ensure EX_g6p_e exists in the provided model before running
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
REPORT_EXCHANGE_FLUXES = False

# SLOT: Debug mode
# Keep False by default; can be enabled for verbose output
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
# Experimental Plan focused on EX_g6p; use default sensitivity set (sugar-like values)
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

# Update key reactions to reflect user's model and chosen carbon source / oxygen
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction from experimental plan
    CARBON_SOURCE_EXCHANGE,            # Carbon source exchange (EX_g6p_e)
    OXYGEN_EXCHANGE_ID,                # Oxygen exchange (EX_o2_e)
    'EX_co2_e',                        # CO2 exchange - common waste product
    'EX_h2o_e',                        # Water exchange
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
    CARBON_SOURCE_EXCHANGE,  # EX_g6p_e - user-specified carbon source
    OXYGEN_EXCHANGE_ID       # EX_o2_e - oxygen exchange for aerobic growth
]

# Baseline growth rate left as template default (user may update after obtaining WT growth)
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
    
    # Basic sanity checks for critical parameters
    if not isinstance(CARBON_SOURCE_EXCHANGE, str) or not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE must be a non-empty string")
    if CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE should be a positive number (uptake represented as negative LB in model)")
    if OXYGEN_AVAILABILITY not in ("aerobic", "anaerobic"):
        errors.append("OXYGEN_AVAILABILITY must be either 'aerobic' or 'anaerobic'")
    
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
        # Provide a short note about negative control decision
        print(f"\nConfiguration is valid!")
        print("\nNotes:")
        print(f" - Carbon source detected: {CARBON_SOURCE_EXCHANGE} (from Experimental Plan)")
        print(" - Negative control check: carbon source explicitly provided and is not a confirmed negative-control metabolite; using positive-control uptake rate.")
        print(" - User-proposed bounds (e.g., EX_g6p = -10, EX_o2 = -20) were present in the plan as 'proposed' defaults and were NOT taken as confirmed inputs per extraction rules.")
        print(" - If you confirm custom numeric uptake bounds, update CARBON_UPTAKE_RATE and OXYGEN_UPTAKE_RATE accordingly.")
