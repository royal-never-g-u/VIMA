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

# Extracted from experimental plan:
# - Carbon source specified as "EX_dha(e)" in Section 3 of the plan.
# - This is a positive-control configuration (carbon source provided),
#   not a negative control. Therefore carbon uptake is enabled.
# - The plan included a "proposed" lower bound (-10 mmol/gDW/hr),
#   but the template rules state to ignore "proposed/suggested" values.
# - Using RAG knowledge: dihydroxyacetone (DHA) is treated as a
#   complex compound; use a higher uptake rate in the 18-22 mmol/gDW/h range.
CARBON_SOURCE_EXCHANGE = "EX_dha_e"  # From plan "EX_dha(e)" -> normalized ID
CARBON_UPTAKE_RATE = 20.0  # Selected via RAG guidance for complex compound (DHA); positive control
CARBON_SOURCE_METABOLITE = "dihydroxyacetone"  # Human-readable metabolite name extracted from plan
BLOCK_OTHER_CARBON_SOURCES = True  # Medium type is "minimal" in the plan -> block other organics

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Extracted from experimental plan:
# - Oxygen availability specified as "aerobic".
# - The plan proposed EX_o2(e) LB = -20 (proposed); ignore "proposed" values per rules.
# - Use default aerobic oxygen uptake unless user confirms otherwise.
OXYGEN_AVAILABILITY = "aerobic"  # From plan
OXYGEN_UPTAKE_RATE = 18.5  # Default aerobic uptake (plan proposed -20 but that was a "proposed" value)
OXYGEN_EXCHANGE_ID = "EX_o2_e"  # Default exchange ID for oxygen

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No forced zero-flux reactions specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds specified in the plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# Plan indicates use of model defaults for GAM/NGAM unless user provides values
NGAM_VALUE = None  # Use model default (plan: "use model defaults unless user specifies")
NGAM_REACTION_ID = "ATPM"  # Standard NGAM reaction in many E. coli models
GAM_VALUE = None  # GAM documented as part of biomass; using model default

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# Extracted from plan: medium type is "minimal"
MEDIUM_TYPE = "minimal"
ALLOW_INORGANIC_EXCHANGES = True  # Plan: allow essential inorganic exchanges per iAF1260 defaults
REQUIRED_SUPPLEMENTS = []  # No additional supplements specified

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
VALIDATE_CARBON_SOURCE = True  # Ensure carbon source reaction exists in model
VALIDATE_OXYGEN_EXCHANGE = True  # Ensure oxygen exchange reaction exists in model
REPORT_EXCHANGE_FLUXES = False  # Default
DEBUG_MODE = False  # Default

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
# The glucose uptake rates list is kept as a general sensitivity set (unchanged)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates for sensitivity testing (kept as defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================
# No specific TEST_GENES provided in the plan; keep template defaults for E. coli
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================
# Adjust key reactions to reflect iAF1260 model selection where possible.
# The plan referenced iAF1260 and suggested the biomass reaction Ec_biomass_iAF1260_core_59p81M.
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction - growth objective (as suggested in plan)
    'EX_dha_e',                        # DHA exchange - carbon source extracted from plan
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
# Update required reactions to include user-specified carbon source (DHA) and oxygen
REQUIRED_REACTIONS = [
    'EX_dha_e',  # Carbon exchange specified in plan
    'EX_o2_e'    # Oxygen exchange required for aerobic simulation
]

# Baseline growth rate not provided in plan; keep template placeholder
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
    
    # Validate carbon uptake decision for negative control detection:
    # If the plan had no carbon source we would set CARBON_UPTAKE_RATE = 0.0.
    # Here the plan specified EX_dha(e), so uptake should be positive.
    if CARBON_UPTAKE_RATE is None:
        errors.append("CARBON_UPTAKE_RATE must be set (None detected)")
    elif CARBON_UPTAKE_RATE <= 0:
        errors.append("CARBON_UPTAKE_RATE must be positive for a positive-control carbon source")
    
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
        print(f"\nConfiguration is valid!")