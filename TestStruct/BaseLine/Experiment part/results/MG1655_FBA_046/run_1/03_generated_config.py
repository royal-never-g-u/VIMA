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
# Extracted from experimental request: "Carbon source: EX_malttr(e)"
# Mapped to model exchange ID format by replacing parentheses and compartment suffix
CARBON_SOURCE_EXCHANGE = "EX_malttr_e"

# SLOT: Carbon source uptake rate
# No explicit uptake constraint provided in the request.
# Positive control detected (EX_malttr_e is not in the confirmed negative-control list),
# and malttr is an oligosaccharide (sugar). Use standard sugar uptake default.
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h (standard sugar uptake default)

# SLOT: Carbon source metabolite name
# Human-readable name extracted from "EX_malttr(e)" by removing prefix/suffix
CARBON_SOURCE_METABOLITE = "malttr"

# SLOT: Whether to block other carbon sources
# Medium type specified as minimal in the request -> block other organic carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Extracted from experimental request: "Oxygen availability: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# No explicit oxygen uptake constraint provided. Use aerobic default.
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h (standard aerobic default)

# SLOT: Oxygen exchange reaction ID
# Use default exchange ID for oxygen
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# No forced-zero reactions specified in the experimental request
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# No custom reaction bounds specified in the experimental request
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Not specified in the experimental request; leave as None to use model default
NGAM_VALUE = None

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Not specified in the experimental request; leave as None (informational)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Extracted from experimental request: "Medium type: minimal"
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# For minimal medium simulations, allow inorganic exchanges (NH4, PO4, SO4, etc.)
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# No additional supplements specified in the request
REQUIRED_SUPPLEMENTS = []

# NOTE: CLOSE_ALL_EXCHANGES parameter has been removed
# Reason: It causes infeasibility and is not needed for standard FBA
# Use BLOCK_OTHER_CARBON_SOURCES = True instead to ensure single carbon source

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
# Configuration for validation and debugging

# SLOT: Validate carbon source existence
# Enable validation to ensure EX_malttr_e exists in the iAF1260 model
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence  
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
# Keep False for concise output unless detailed debugging is requested
REPORT_EXCHANGE_FLUXES = False

# SLOT: Debug mode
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
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================
# Update key reactions to reflect iAF1260 objective and chosen carbon source
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction - objective specified in request
    'EX_malttr_e',                     # Maltotriose exchange - chosen carbon source
    'EX_o2_e',                         # Oxygen exchange - aerobic condition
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
# Update required reactions to include chosen carbon source and oxygen for validation
REQUIRED_REACTIONS = [
    'EX_malttr_e',  # Maltotriose exchange - primary carbon source specified by user
    'EX_o2_e'       # Oxygen exchange - electron acceptor for aerobic growth
]

# Baseline growth rate left as template default (can be updated post-run)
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
    
    # Ensure lists are not empty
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
    
    # Validate uptake rates are positive numbers
    if CARBON_UPTAKE_RATE is None or CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE must be a non-negative number")
    if OXYGEN_UPTAKE_RATE is None or OXYGEN_UPTAKE_RATE < 0:
        errors.append("OXYGEN_UPTAKE_RATE must be a non-negative number")
    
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
        # Add comment explaining negative-control decision: positive control in this request
        print(f"\nConfiguration is valid!")
        print("\nNotes:")
        print(" - Carbon source extracted from request: EX_malttr(e) -> EX_malttr_e")
        print(" - Positive control detected (not a confirmed negative-control carbon source).")
        print(" - CARBON_UPTAKE_RATE set to 10.0 mmol/gDW/h (standard sugar default).")
        print(" - Oxygen set to aerobic with default uptake 18.5 mmol/gDW/h.")