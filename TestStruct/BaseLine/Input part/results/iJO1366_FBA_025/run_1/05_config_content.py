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

# NOTE: The experimental plan did not confirm an exact carbon exchange reaction ID.
# The plan contained "TODO" and ambiguous entries ("colipap[e]" and "fru[e]").
# Per the conservative negative-control detection rules, a missing/uncertain carbon
# source is treated as a negative control (no carbon available). Therefore the
# carbon uptake rate is set to 0.0 to block carbon uptake while the exchange ID
# uses the default glucose exchange ID for compatibility.
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"  # Default used because carbon source not confirmed in plan

# CARBON_UPTAKE_RATE: Because the plan did not specify a confirmed carbon source
# and left the field TODO/ambiguous, treat this configuration as a negative control:
# no carbon uptake allowed (0.0 mmol/gDW/h). See comment above for rationale.
CARBON_UPTAKE_RATE = 0.0  # Negative control detected (carbon source missing/ambiguous in plan)

# Human-readable metabolite name (default)
CARBON_SOURCE_METABOLITE = "glucose"  # Default/metainformation (carbon source not confirmed)

# Block other carbon sources (plan indicates minimal medium / M9)
BLOCK_OTHER_CARBON_SOURCES = True  # Minimal medium assumed (M9 suggested in plan)

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Plan suggests aerobic conditions for standard E. coli growth
OXYGEN_AVAILABILITY = "aerobic"

# The experimental plan suggested an oxygen lower bound of -20 mmol/gDW/h for aerobic.
# Use positive numeric uptake convention here (20.0 mmol/gDW/h).
# If a different solver sign-convention is needed, the calling code should apply the sign.
OXYGEN_UPTAKE_RATE = 20.0  # Derived from plan suggestion: EX_o2_e lower bound = -20 mmol/gDW/h

# Oxygen exchange reaction ID (standard)
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No forced-zero flux reactions specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds provided in the plan; use model defaults
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# Plan recommends using model defaults embedded in iJO1366 (do not change)
NGAM_VALUE = None  # Use model default NGAM as per plan

# NGAM reaction ID (default for many E. coli models)
NGAM_REACTION_ID = "ATPM"

# GAM (documentational only) - use model default / not specified
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# Plan suggests minimal medium (e.g., M9); set accordingly
MEDIUM_TYPE = "minimal"

# Allow inorganic exchanges (NH4, PO4, SO4, etc.) for minimal salts medium
ALLOW_INORGANIC_EXCHANGES = True

# No additional required supplements specified in the plan
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
# Configuration for validation and debugging

# Validate that the carbon source reaction exists in the model.
# Note: CARBON_UPTAKE_RATE = 0.0 blocks uptake even if the reaction is missing,
# but validation is left enabled to surface configuration issues if desired.
VALIDATE_CARBON_SOURCE = True

# Validate oxygen exchange existence
VALIDATE_OXYGEN_EXCHANGE = True

# Report exchange fluxes -- keep default (detailed reporting disabled)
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

# Range of glucose uptake rates to test (kept as defaults for sensitivity analyses)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates to test (kept defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# Default test genes provided in template (E. coli-style gene IDs); plan did not specify
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Update biomass reaction to the one referenced in the plan (iJO1366)
KEY_REACTIONS = [
    'BIOMASS_Ec_iJO1366_core_53p95M',  # Biomass reaction referenced in experimental plan
    'EX_glc__D_e',                     # Glucose exchange - carbon source (default)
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
    'EX_glc__D_e',  # Glucose exchange - primary carbon source (default fallback)
    'EX_o2_e'       # Oxygen exchange - electron acceptor for aerobic growth
]

# Baseline growth rate left as template default (no wild-type run in the plan to derive it)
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
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    
    # Validate numeric uptake rates
    if CARBON_UPTAKE_RATE is None:
        errors.append("CARBON_UPTAKE_RATE must be numeric (use 0.0 to block uptake)")
    else:
        try:
            float(CARBON_UPTAKE_RATE)
        except Exception:
            errors.append("CARBON_UPTAKE_RATE must be a number")
    
    if OXYGEN_UPTAKE_RATE is None:
        errors.append("OXYGEN_UPTAKE_RATE must be numeric (use 0.0 for anaerobic)")
    else:
        try:
            float(OXYGEN_UPTAKE_RATE)
        except Exception:
            errors.append("OXYGEN_UPTAKE_RATE must be a number")
    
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