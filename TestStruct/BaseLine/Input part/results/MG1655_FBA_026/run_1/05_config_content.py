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
# Extracted from Experimental Plan: "Carbon source: EX_dad_2(e)"
# Converted to model-style ID by removing parentheses and compartment suffix
CARBON_SOURCE_EXCHANGE = "EX_dad_2_e"  # From plan: EX_dad_2(e)

# SLOT: Carbon source uptake rate
# Decision: Experimental plan provided a "proposed default" of -10 mmol/gDW/hr but it
# was presented as a suggestion requiring user confirmation. Per extraction rules,
# do NOT use proposed/suggested values unless explicitly confirmed.
# The carbon source identity is uncommon/uncertain (dad_2), so we use the safe default
# uptake rate for unknown carbon sources: 10.0 mmol/gDW/h
CARBON_UPTAKE_RATE = 10.0  # Default chosen because explicit confirmed uptake rate was not provided

# SLOT: Carbon source metabolite name
# Human-readable name derived from the exchange ID by removing "EX_" prefix and "_e" suffix
CARBON_SOURCE_METABOLITE = "dad_2"  # Derived from EX_dad_2(e) in the plan

# SLOT: Whether to block other carbon sources
# Experimental Plan: "Medium type: minimal" and instructions to set all other organics to 0
BLOCK_OTHER_CARBON_SOURCES = True  # Minimal medium: only EX_dad_2_e allowed

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Extracted from Experimental Plan: "Oxygen availability: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Experimental plan suggested -20 mmol/gDW/hr as an option but left as suggestion.
# Use the template/default aerobic value when no explicit confirmed rate was provided.
OXYGEN_UPTAKE_RATE = 18.5  # Default aerobic oxygen uptake rate (mmol/gDW/h)

# SLOT: Oxygen exchange reaction ID
# Use template default; plan references EX_o2_e
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Plan indicates "All other organic carbon uptake reactions: set to 0 (closed), except EX_dad_2(e)".
# Listing every other organic exchange is not feasible here; the analysis code should
# implement blocking of all organic exchanges except CARBON_SOURCE_EXCHANGE when
# BLOCK_OTHER_CARBON_SOURCES is True.
FORCED_ZERO_FLUX_REACTIONS = []  # Handled programmatically via BLOCK_OTHER_CARBON_SOURCES

# SLOT: Custom reaction bounds
# No explicit custom numeric bounds were confirmed in the plan (proposed values were not confirmed)
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# No confirmed NGAM value provided in the experimental plan; keep model default (None)
NGAM_VALUE = None

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# No confirmed GAM value provided in the experimental plan
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Extracted from Experimental Plan: "Medium type: minimal"
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Plan proposed allowing inorganic ions (M9-like); enable inorganic exchanges
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# None specifically required in the plan (plan suggested standard inorganic nutrients)
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
# Configuration for validation and debugging

# SLOT: Validate carbon source existence
# Keep strict validation to ensure EX_dad_2_e exists in the loaded model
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
# These slots define the analysis parameters and conditions

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

FIGURE_SIZE = (18, 12)
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# SLOT: Glucose uptake rates to test (mmol/gDW/h)
# The carbon source is not glucose, but keep this sensitivity set as default for analyses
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
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction proposed in plan for iAF1260 core
    'EX_dad_2_e',                      # Carbon source exchange from plan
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
    'Biomass': ['BIOMASS', 'Ec_biomass'],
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

# Required reactions adjusted to reflect the carbon source extracted from the plan
REQUIRED_REACTIONS = [
    'EX_dad_2_e',  # Carbon source specified in the experimental plan
    'EX_o2_e'      # Oxygen exchange - required for aerobic growth
]

# Baseline growth rate left as template default (no wild-type growth explicitly provided)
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
        errors.append('OXYGEN_AVAILABILITY must be either "aerobic" or "anaerobic"')
    
    # Check carbon uptake rate non-negative
    if CARBON_UPTAKE_RATE < 0:
        # CARBON_UPTAKE_RATE is stored as positive magnitude (mmol/gDW/h)
        errors.append("CARBON_UPTAKE_RATE must be non-negative (positive number)")
    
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
        # Add contextual comments about choices made (concise)
        print(f"\nConfiguration is valid!")
        print("\nNotes:")
        print(" - Carbon source set to EX_dad_2_e as specified in the experimental plan.")
        print(" - CARBON_UPTAKE_RATE set to 10.0 mmol/gDW/h (default for unknown carbon type);")
        print("   the plan's proposed -10 mmol/gDW/h was a suggestion and not treated as a confirmed value.")
        print(" - BLOCK_OTHER_CARBON_SOURCES=True due to minimal medium in the plan.")
        print(" - Oxygen set to aerobic with default uptake 18.5 mmol/gDW/h (no confirmed numeric value provided).")