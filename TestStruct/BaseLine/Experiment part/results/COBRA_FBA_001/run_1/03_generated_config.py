"""
FBA Template Configuration
This file contains all configurable slots for the FBA analysis template.
Agent system modified these values based on the provided experimental plan:
- Organism: Escherichia coli K-12 (e_coli_core)
- Carbon source: glucose (explicit)
- Medium type: minimal
- Oxygen availability: aerobic
- No explicit uptake constraints provided -> use standard RAG defaults for sugar/oxygen
"""

# =============================================================================
# CARBON SOURCE CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure the carbon source for FBA analysis

# Carbon source exchange reaction ID
# Extracted from user request: "Carbon source: glucose"
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"  # Glucose exchange reaction for E. coli core model

# Carbon source uptake rate (mmol/gDW/h)
# User did not specify an explicit numeric uptake rate.
# For sugars (glucose) use a standard RAG/default value of 10.0 mmol/gDW/h.
# This is a positive control (glucose provided) so uptake is non-zero.
CARBON_UPTAKE_RATE = 10.0

# Carbon source metabolite name
CARBON_SOURCE_METABOLITE = "glucose"  # Human-readable name from user request

# Whether to block other carbon sources
# User specified minimal medium -> block other organic carbon sources to ensure single carbon source.
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================

# Oxygen availability condition
# Extracted from user request: "Oxygen availability: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# Oxygen uptake rate (mmol/gDW/h)
# Not explicitly provided by user; default for aerobic conditions is 18.5 mmol/gDW/h.
OXYGEN_UPTAKE_RATE = 18.5

# Oxygen exchange reaction ID
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================

# Forced zero flux reactions
# No forced-zero reactions specified in the experimental plan.
FORCED_ZERO_FLUX_REACTIONS = []

# Custom reaction bounds
# No custom bounds specified in the experimental plan.
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================

# Non-Growth Associated Maintenance value (NGAM)
# Not specified in the experimental plan -> use model default (None)
NGAM_VALUE = None

# NGAM reaction ID
NGAM_REACTION_ID = "ATPM"

# Growth Associated Maintenance value (GAM)
# Not specified -> informational only (None)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

# Medium type
MEDIUM_TYPE = "minimal"  # Extracted from user request

# Allow inorganic exchanges (NH4, PO4, SO4, etc.)
ALLOW_INORGANIC_EXCHANGES = True  # Minimal medium requires inorganic nutrients

# Required supplements
REQUIRED_SUPPLEMENTS = []  # No special supplements specified

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# Validate carbon source existence in model
VALIDATE_CARBON_SOURCE = True

# Validate oxygen exchange existence in model
VALIDATE_OXYGEN_EXCHANGE = True

# Report all exchange fluxes in results (verbosity)
REPORT_EXCHANGE_FLUXES = False

# Debug mode (verbose)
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

# Glucose uptake rates to test (sensitivity analysis)
# Use defaults appropriate for glucose-based analysis
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates to test
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# Genes to test for knockout analysis (defaults provided)
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Key reactions to track in detailed analysis
# Updated to include the biomass reaction specified in the user's objective:
# Objective function: Biomass_Ecoli_core
KEY_REACTIONS = [
    'Biomass_Ecoli_core',  # Biomass reaction specified by the user
    'EX_glc__D_e',         # Glucose exchange - carbon source
    'EX_o2_e',             # Oxygen exchange - electron acceptor
    'EX_co2_e',            # CO2 exchange - waste product
    'EX_h2o_e',            # Water exchange - byproduct
    'ATPS4rpp',            # ATP synthase - energy production
    'CYTBO3_4pp'           # Cytochrome oxidase - respiration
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
    'EX_glc__D_e',  # Glucose exchange - primary carbon source
    'EX_o2_e'       # Oxygen exchange - electron acceptor for aerobic growth
]

# Baseline growth rate (reference) - left as provided default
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
        errors.append('OXYGEN_AVAILABILITY must be "aerobic" or "anaerobic"')
    
    # If validation of exchanges requested, ensure required reaction IDs exist
    if VALIDATE_CARBON_SOURCE and not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE must be set when VALIDATE_CARBON_SOURCE is True")
    if VALIDATE_OXYGEN_EXCHANGE and not OXYGEN_EXCHANGE_ID:
        errors.append("OXYGEN_EXCHANGE_ID must be set when VALIDATE_OXYGEN_EXCHANGE is True")
    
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
        # Additional brief note about negative control analysis:
        # The experimental plan specifies glucose as carbon source, so this is treated as a positive control.
        # CARBON_UPTAKE_RATE set to 10.0 mmol/gDW/h (standard sugar default).
        print(f"\nConfiguration is valid!")
        print("Note: Carbon source 'glucose' detected -> positive control; CARBON_UPTAKE_RATE = 10.0")
        print("Oxygen availability: aerobic -> OXYGEN_UPTAKE_RATE = 18.5")