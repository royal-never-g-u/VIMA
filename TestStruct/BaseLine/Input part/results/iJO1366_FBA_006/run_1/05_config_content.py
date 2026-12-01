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

# NOTE on negative control detection:
# - Carbon source found in experimental plan: "EX_14glucan(e)" (explicit)
# - This is NOT an exact match to any confirmed negative-control carbon source.
# - Carbon source is present and therefore this is treated as a positive-control setup.
# - The user provided an ambiguous string "23camp[e]" for uptake which is NOT a
#   confirmed numeric uptake value. Per extraction rules, ambiguous/suggested
#   values are ignored. An uptake rate was chosen using RAG guidance for a
#   complex carbohydrate (treated as a complex compound).
CARBON_SOURCE_EXCHANGE = "EX_14glucan_e"  # Extracted from plan "EX_14glucan(e)"

# Chosen uptake rate:
# - No explicit numeric uptake rate was confirmed in the plan (the "23camp[e]" entry
#   was ambiguous), so RAG guidance was used.
# - 14glucan is a complex carbohydrate -> use a complex-compound uptake guideline (18-22).
# - Selected value: 20.0 mmol/gDW/h (positive number; code will set model lower bound to -20.0).
CARBON_UPTAKE_RATE = 20.0

# Human-readable carbon metabolite name (for logs/reports)
CARBON_SOURCE_METABOLITE = "14glucan"  # Derived from EX_14glucan(e)

# Whether to block other organic carbon sources (minimal medium specified in plan)
BLOCK_OTHER_CARBON_SOURCES = True  # Experimental plan states "minimal" medium, close others

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Oxygen availability extracted from plan (explicit)
OXYGEN_AVAILABILITY = "aerobic"

# Oxygen uptake rate:
# - Plan suggested a typical bound of -20 mmol/gDW/h but did not provide a confirmed
#   explicit numeric uptake. Use template default for aerobic conditions.
# - Template default: 18.5 mmol/gDW/h (positive number used by code; model lower bound will be -18.5).
OXYGEN_UPTAKE_RATE = 18.5

# Oxygen exchange reaction ID (default)
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# Forced zero flux reactions
# - Plan recommends closing all other organic carbon sources; specific reactions not listed,
#   so leave explicit forced list empty and rely on BLOCK_OTHER_CARBON_SOURCES logic.
FORCED_ZERO_FLUX_REACTIONS = []

# Custom reaction bounds (none specified in plan)
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# NGAM/GAM: Plan indicates use of model defaults (no explicit values provided)
NGAM_VALUE = None
NGAM_REACTION_ID = "ATPM"
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# Medium type extracted from plan ("minimal")
MEDIUM_TYPE = "minimal"

# Allow inorganic exchanges (plan: typical M9-like minimal medium)
ALLOW_INORGANIC_EXCHANGES = True

# Required supplements (none specified)
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
VALIDATE_CARBON_SOURCE = True  # Ensure EX_14glucan_e exists in the model
VALIDATE_OXYGEN_EXCHANGE = True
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
# GLUCOSE rates are kept as template defaults for sensitivity analyses;
# even though carbon source is 14glucan, GLUCOSE_UPTAKE_RATES is used for typical tests.
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates (kept as defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Threshold for considering a flux significant
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================
# Update key reactions to reference iJO1366 biomass and the chosen carbon source
KEY_REACTIONS = [
    'BIOMASS_Ec_iJO1366_core_53p95M',  # Biomass reaction intended in plan (verify exists)
    'EX_14glucan_e',                   # Sole carbon source exchange from plan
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
REQUIRED_REACTIONS = [
    'EX_14glucan_e',  # Sole carbon source specified in plan
    'EX_o2_e'         # Oxygen exchange for aerobic condition
]

# Baseline growth rate left as template default (can be updated after wild-type run)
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
    
    # Ensure carbon uptake rate is non-negative (configuration uses positive magnitude)
    if CARBON_UPTAKE_RATE is None:
        errors.append("CARBON_UPTAKE_RATE must be set (None found)")
    else:
        try:
            if CARBON_UPTAKE_RATE < 0:
                errors.append("CARBON_UPTAKE_RATE must be non-negative (provide positive magnitude)")
        except Exception:
            errors.append("CARBON_UPTAKE_RATE must be a numeric value")
    
    # Oxygen uptake rate check for aerobic/anaerobic consistency
    if OXYGEN_AVAILABILITY == "anaerobic":
        if OXYGEN_UPTAKE_RATE != 0 and OXYGEN_UPTAKE_RATE is not None:
            errors.append("For anaerobic conditions OXYGEN_UPTAKE_RATE should be 0")
    else:
        if OXYGEN_UPTAKE_RATE is None:
            errors.append("OXYGEN_UPTAKE_RATE must be set for aerobic conditions")
    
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