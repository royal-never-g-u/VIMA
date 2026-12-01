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
# Extracted from experimental plan: user provided "EX_ins(e)".
# Converted to BiGG-style ID: "EX_ins_e"
# NOTE: User was asked to confirm the exact ID in the model; validation is enabled.
CARBON_SOURCE_EXCHANGE = "EX_ins_e"

# SLOT: Carbon source uptake rate
# Decision logic:
# - Experimental plan proposed EX_ins lower bound = -10 (proposed, awaiting confirmation).
# - Per extraction rules, "proposed"/"suggested" values are NOT taken as confirmed.
# - Carbon source is present and not a confirmed negative-control compound → positive control.
# - Use RAG/default for unknown carbon type -> default uptake rate = 10.0 mmol/gDW/h.
CARBON_UPTAKE_RATE = 10.0

# SLOT: Carbon source metabolite name
# Human-readable name derived from "EX_ins(e)" -> "ins"
CARBON_SOURCE_METABOLITE = "ins"

# SLOT: Whether to block other carbon sources
# Experimental plan: medium_type = "minimal" and user requested closing other organic carbon exchanges.
# Set to True to enforce single carbon source behavior.
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Extracted from experimental plan: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Experimental plan proposed EX_o2 lower bound = -20 (proposed, awaiting confirmation).
# Not taken as confirmed per extraction rules. Use aerobic default.
OXYGEN_UPTAKE_RATE = 18.5

# SLOT: Oxygen exchange reaction ID
# Default exchange reaction ID (validated by VALIDATE_OXYGEN_EXCHANGE if enabled)
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Experimental plan: "Close other organic carbon exchange uptake (set lower bounds to 0)"
# No explicit reaction IDs were provided in the plan, so leave as empty list.
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# No custom bounds were specified in the plan; use empty dict.
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Experimental plan: "GAM/NGAM: use model defaults unless user specifies values"
# Therefore leave as None to use model default.
NGAM_VALUE = None

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Leave as None (use biomass reaction embedded GAM)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Extracted from experimental plan: minimal
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Experimental plan: Keep inorganic ions at typical open bounds -> allow inorganic exchanges
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# No supplements specified for E. coli in the plan
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
# Enabled to ensure "EX_ins_e" exists in the loaded model (user was asked to confirm)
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

FIGURE_SIZE = (18, 12)
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# SLOT: Glucose uptake rates to test (mmol/gDW/h)
# Default retained; carbon source is not glucose but these remain useful for sensitivity analysis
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

KEY_REACTIONS = [
    # Updated biomass reaction to iAF1260 candidate from experimental plan.
    # User was asked to confirm "Ec_biomass_iAF1260_core_59p81M" exists in the model.
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction - growth objective for iAF1260
    # Carbon source exchange - replaced glucose with provided carbon source EX_ins_e
    'EX_ins_e',                         # User-specified carbon source exchange
    'EX_o2_e',                          # Oxygen exchange - electron acceptor
    'EX_co2_e',                         # CO2 exchange - waste product
    'EX_h2o_e',                         # Water exchange - byproduct
    'ATPS4rpp',                         # ATP synthase - energy production
    'CYTBO3_4pp'                        # Cytochrome oxidase - respiration
]

# =============================================================================
# PATHWAY CATEGORIZATION SLOTS
# =============================================================================

PATHWAY_PATTERNS = {
    'Exchange': ['EX_'],
    'Transport': ['pp', 'ex', 't'],
    'Biomass': ['BIOMASS', 'biomass', 'Ec_biomass', 'BIOMASS_Ec'],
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

# Required reactions updated to reflect user-specified carbon source
REQUIRED_REACTIONS = [
    'EX_ins_e',  # User-specified carbon source exchange
    'EX_o2_e'    # Oxygen exchange
]

# Baseline growth rate left as template default (user can update after running wild-type sim)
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
    
    # Carbon source existence validation note (actual check happens at runtime against the model)
    if VALIDATE_CARBON_SOURCE and not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE is empty while VALIDATE_CARBON_SOURCE is True")
    
    # Oxygen availability and uptake consistency
    if OXYGEN_AVAILABILITY not in ("aerobic", "anaerobic"):
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    if OXYGEN_AVAILABILITY == "anaerobic" and OXYGEN_UPTAKE_RATE != 0:
        # Not an error by itself, but warn user; include as error for strict validation
        errors.append("OXYGEN_AVAILABILITY is 'anaerobic' but OXYGEN_UPTAKE_RATE is non-zero")
    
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