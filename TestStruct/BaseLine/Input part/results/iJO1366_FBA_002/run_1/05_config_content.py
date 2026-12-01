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

# NOTE: Negative control detection (conservative): carbon source explicitly provided
# in experimental plan ("12ppd-S[e]") and does NOT exactly match any confirmed
# negative-control exchange IDs (e.g., "12ppd-R[e]"), therefore this is treated
# as a positive-control (growth expected) condition.
# Carbon exchange ID was not explicitly confirmed by the user; derive a plausible
# exchange ID from the provided metabolite name following the EX_<met>_e pattern.
CARBON_SOURCE_EXCHANGE = "EX_12ppd_S_e"  # Derived from "12ppd-S[e]" (exchange ID not confirmed)

# Carbon uptake rate selection:
# The plan proposed "-10 mmol/gDW/h" (lower bound) for uptake, but that proposal is
# marked as "proposed" in the plan. Per extraction rules, ignore "proposed/suggested"
# values and use RAG knowledge. "12ppd-S" is an uncommon/complex compound (non-sugar),
# so use a moderate non-sugar uptake rate in the 15-20 mmol/gDW/h recommended range.
CARBON_UPTAKE_RATE = 15.0  # mmol/gDW/h (RAG-based choice for an unknown/non-sugar carbon source)

# Human-readable metabolite name extracted from the plan
CARBON_SOURCE_METABOLITE = "12ppd-S"

# Block all other organic carbon sources because medium type is "minimal"
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Oxygen availability extracted from the plan
OXYGEN_AVAILABILITY = "aerobic"

# The plan proposed O2 lower bound = -20 mmol/gDW/h; because it was presented as a
# proposed value, use the template default for aerobic conditions (18.5 mmol/gDW/h).
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h (template default for aerobic conditions)

# Oxygen exchange reaction ID (template default)
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No explicit forced-zero reactions listed in the plan (other carbon exchanges are
# to be blocked generically via BLOCK_OTHER_CARBON_SOURCES), so keep empty list.
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds provided in the plan; use empty dict.
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# User indicated: "use model defaults unless explicit changes requested"
NGAM_VALUE = None  # Use model default NGAM

# NGAM reaction ID default for E. coli models
NGAM_REACTION_ID = "ATPM"

# GAM left as None (GAM is usually embedded in the biomass reaction)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

# Medium type explicitly provided in the plan
MEDIUM_TYPE = "minimal"

# Allow typical inorganic exchanges (M9-like minimal medium)
ALLOW_INORGANIC_EXCHANGES = True

# No additional required supplements specified
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# Validate that the derived carbon exchange exists in the model (recommended)
VALIDATE_CARBON_SOURCE = True

# Validate that oxygen exchange exists in the model
VALIDATE_OXYGEN_EXCHANGE = True

# Report exchange fluxes in results? Plan did not request verbose exchange reporting.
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

# Use default glucose-rate sweep (plan does not override these sensitivity values)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates sweep (plan specified aerobic conditions; keep defaults)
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
    'BIOMASS_Ec_iJO1366_core_53p95M',  # User-provided biomass objective for iJO1366 (awaiting confirmation)
    CARBON_SOURCE_EXCHANGE,            # Primary carbon source exchange (derived)
    OXYGEN_EXCHANGE_ID,                # Oxygen exchange - electron acceptor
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

# Required reactions updated to include the chosen carbon exchange and oxygen exchange.
# These are validated if VALIDATE_* flags are True.
REQUIRED_REACTIONS = [
    CARBON_SOURCE_EXCHANGE,  # Primary carbon exchange derived from plan
    OXYGEN_EXCHANGE_ID       # Oxygen exchange
]

# Baseline growth rate not provided in the plan; set to None so caller can compute
# and populate baseline after the wild-type FBA run if needed.
BASELINE_GROWTH_RATE = None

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
    
    # Carbon uptake rate must be non-negative numeric
    if CARBON_UPTAKE_RATE is None:
        errors.append("CARBON_UPTAKE_RATE must be set (None is not allowed)")
    else:
        try:
            float(CARBON_UPTAKE_RATE)
        except Exception:
            errors.append("CARBON_UPTAKE_RATE must be a number")
    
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
            'block_other_carbons': BLOCK_OTHER_CARBON_SOURCES,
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