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
# Purpose: Specifies which exchange reaction to use as the sole carbon source
# Extracted: User specified carbon source: "glucose" -> mapped to standard exchange ID
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon source uptake rate
# Purpose: Defines the uptake rate for the specified carbon source
# Extraction reasoning: Carbon source is glucose (sugar) -> use standard sugar uptake rate
# No explicit numeric uptake provided in the experimental setup -> use RAG/default for sugars
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h (standard sugar uptake rate)

# SLOT: Carbon source metabolite name
# Purpose: Human-readable name of the carbon source for documentation
CARBON_SOURCE_METABOLITE = "glucose"

# SLOT: Whether to block other carbon sources
# Purpose: Medium type is "minimal" in the experimental request -> block other organics
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Purpose: User specified "anaerobic" in the experimental setup
OXYGEN_AVAILABILITY = "anaerobic"

# SLOT: Oxygen uptake rate
# Purpose: Experimental uptake constraint: EX_o2_e = 0 mmol/gDW/hr (anaerobic)
# Extraction reasoning: Oxygen explicitly set to 0 in uptake constraints -> set to 0.0
OXYGEN_UPTAKE_RATE = 0.0  # mmol/gDW/h (anaerobic / oxygen blocked)

# SLOT: Oxygen exchange reaction ID
# Purpose: Standard oxygen exchange ID used in user uptake constraint
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Purpose: No specific forced-zero reactions provided in experimental setup
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Purpose: No custom bounds specified in the experimental setup
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Purpose: Not specified in experimental setup -> use model default (None)
NGAM_VALUE = None

# SLOT: NGAM reaction ID
# Purpose: Default NGAM reaction ID retained
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Purpose: Not specified in experimental setup -> None (model default / embedded in biomass)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Purpose: User specified "minimal"
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Purpose: For minimal media allow inorganic nutrients (NH4, PO4, SO4, etc.)
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# Purpose: No supplements explicitly provided in the experimental plan.
# Note: Anaerobic yeast sometimes requires sterols/UFAs, but none were specified -> leave empty
REQUIRED_SUPPLEMENTS = []

# NOTE: CLOSE_ALL_EXCHANGES parameter has been removed
# Reason: It causes infeasibility and is not needed for standard FBA
# Use BLOCK_OTHER_CARBON_SOURCES = True instead to ensure single carbon source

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
# ANALYSIS PARAMETERS
# =============================================================================

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

# SLOT: Figure size for plots (width, height)
FIGURE_SIZE = (18, 12)

# SLOT: DPI for saved figures
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# SLOT: Glucose uptake rates to test (mmol/gDW/h)
# Purpose: Defaults used; include a sensible range for sensitivity analysis on glucose
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
# Purpose: Include 0 to represent anaerobic condition requested by the user
OXYGEN_AVAILABILITY_RATES = [0, 10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Purpose: No gene list provided in experimental plan -> use template defaults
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
    'Exchange': ['EX_'],                    # Exchange reactions with environment
    'Transport': ['pp', 'ex', 't'],         # Transport reactions across membranes
    'Biomass': ['BIOMASS'],                 # Biomass production reactions
    'Energy': ['ATPS', 'NADH', 'CYTBO'],    # Energy metabolism reactions
    'Glycolysis': ['PYK', 'PGI', 'FBP', 'GAPD', 'PGK', 'PGM', 'ENO'],  # Glycolysis pathway
    'TCA_Cycle': ['PDH', 'CS', 'AKGDH', 'SUCOAS', 'FUM', 'MDH'],        # TCA cycle
    'Pentose_Phosphate': ['G6PDH2r', 'PGL', 'GND', 'RPE', 'RPI']        # Pentose phosphate pathway
}

# =============================================================================
# VISUALIZATION SLOTS
# =============================================================================

COLOR_SCHEME = {
    'growth_curve': 'navy',              # Color for growth rate curves
    'oxygen_curve': 'darkred',           # Color for oxygen sensitivity curves
    'flux_bars': 'steelblue',            # Color for flux bar charts
    'uptake': 'lightcoral',              # Color for uptake reactions
    'secretion': 'lightblue',            # Color for secretion reactions
    'conditions': ['green', 'orange', 'red']  # Colors for different growth conditions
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
    'EX_o2_e'       # Oxygen exchange - electron acceptor for aerobic growth (present but blocked here)
]

# Baseline growth rate left as template default (not provided in experimental plan)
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
    
    # Output directory check removed - directory will be handled externally
    
    # Model URL check removed - model parameters are handled externally
    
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
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    
    # If anaerobic, oxygen uptake rate should be zero (consistency check)
    if OXYGEN_AVAILABILITY == "anaerobic" and OXYGEN_UPTAKE_RATE != 0.0:
        errors.append("OXYGEN_UPTAKE_RATE should be 0.0 for anaerobic conditions")
    
    # Validate carbon source mapping when enabled
    if VALIDATE_CARBON_SOURCE and not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE is required when VALIDATE_CARBON_SOURCE is True")
    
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