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

# NOTE: Experimental plan specifies "Carbon source exchange reaction: EX_acser(e)"
# The provided carbon source exactly matches a confirmed negative-control entry:
#   "EX_acser(e)"
# Per conservative negative-control detection rules, we treat this as a negative
# control where no growth is expected. Therefore CARBON_UPTAKE_RATE is set to 0.0
# to block uptake. CARBON_SOURCE_EXCHANGE is normalized to model-style ID.
CARBON_SOURCE_EXCHANGE = "EX_acser_e"  # Mapped from plan "EX_acser(e)"

# CARBON_UPTAKE_RATE set to 0.0 because EX_acser(e) is a confirmed negative control
CARBON_UPTAKE_RATE = 0.0  # Negative control: carbon uptake blocked (no growth expected)

# Human-readable metabolite name extracted from "EX_acser(e)" -> "acser"
CARBON_SOURCE_METABOLITE = "acser"

# Medium type in plan is "minimal" -> block other carbon sources to ensure single carbon source
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Plan specifies "oxygen availability: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# No explicit numeric oxygen uptake provided by user (only a suggested default).
# Use template default for aerobic conditions.
OXYGEN_UPTAKE_RATE = 18.5

# Default oxygen exchange ID (matches plan suggestion EX_o2_e)
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No forced-zero reactions specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds specified in the plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# No NGAM provided in experimental plan; leave as None to use model default
NGAM_VALUE = None

# NGAM reaction ID default for E. coli models
NGAM_REACTION_ID = "ATPM"

# No GAM override provided in plan; leave as None (informational)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# Plan specifies minimal medium
MEDIUM_TYPE = "minimal"

# Allow inorganic exchanges per plan suggestion (permissive inorganic uptake)
ALLOW_INORGANIC_EXCHANGES = True

# No additional required supplements specified
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
# These slots configure validation and debugging

# Validate that the carbon source reaction exists in the model (raise if missing)
# Note: validation may fail if EX_acser_e is not present in model; this is intentional
VALIDATE_CARBON_SOURCE = True

# Validate oxygen exchange existence
VALIDATE_OXYGEN_EXCHANGE = True

# Report all exchange fluxes - default False (plan did not request detailed exchange report)
REPORT_EXCHANGE_FLUXES = False

# Debug mode off by default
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

# Use template defaults for glucose sensitivity analysis (plan did not override)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates to test (template defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# Flux significance threshold
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# Default test genes provided in template (plan did not specify genes)
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

KEY_REACTIONS = [
    'BIOMASS_Ec_iML1515_core_75p37M',  # Biomass reaction - growth objective (template default)
    'EX_glc__D_e',                     # Glucose exchange - carbon source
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

# Required reactions (template defaults). Note: carbon source here is acser (negative control)
# but required reactions keep glucose and oxygen defaults for general validation purposes.
REQUIRED_REACTIONS = [
    'EX_glc__D_e',
    'EX_o2_e'
]

# Baseline growth rate left as template default (used if user supplies no measured WT growth)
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
