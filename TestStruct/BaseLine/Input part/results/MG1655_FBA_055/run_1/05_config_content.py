# Carbon source configuration (extracted from experimental plan)
# Source: Experimental Plan Section 3 ("Carbon source: EX_ser_L(e)")
# Decision on negative control:
# - Carbon source specified and NOT in confirmed negative-control list -> positive control
# - Therefore use normal uptake rate (RAG-guided for amino acids)
CARBON_SOURCE_EXCHANGE = "EX_ser_L_e"  # Parsed from "EX_ser_L(e)" in plan
CARBON_UPTAKE_RATE = 20.0  # Amino-acid carbon source (serine) -> use 18-22 mmol/gDW/h (chosen 20.0)
CARBON_SOURCE_METABOLITE = "serine"  # Human-readable name extracted from "EX_ser_L(e)"
BLOCK_OTHER_CARBON_SOURCES = True  # Medium specified as "minimal" in the plan

# =============================================================================
# OXYGEN configuration (extracted from experimental plan)
# Source: Experimental Plan Section 3 ("Oxygen availability: aerobic (EX_o2(e) import allowed)")
# =============================================================================
OXYGEN_AVAILABILITY = "aerobic"  # Extracted from plan
OXYGEN_UPTAKE_RATE = 18.5  # Default aerobic uptake rate (plan suggested -20 as proposed; using standard default)
OXYGEN_EXCHANGE_ID = "EX_o2_e"  # Parsed from "EX_o2(e)" in plan

# =============================================================================
# REACTION CONSTRAINTS
# =============================================================================
# No forced zero-flux reactions specified in plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds specified in plan; use empty dict to apply model defaults
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (from plan: use model defaults unless changed)
# =============================================================================
# Plan: "Maintenance (GAM/NGAM): use model defaults unless user requests change."
NGAM_VALUE = None  # Use model default
NGAM_REACTION_ID = "ATPM"  # Typical NGAM reaction for E. coli models
GAM_VALUE = None  # Use model default (GAM embedded in biomass)

# =============================================================================
# MEDIUM COMPOSITION (from plan)
# =============================================================================
MEDIUM_TYPE = "minimal"  # Plan specified minimal medium
ALLOW_INORGANIC_EXCHANGES = True  # Allow inorganic nutrients for minimal medium
REQUIRED_SUPPLEMENTS = []  # No additional supplements specified

# =============================================================================
# VALIDATION AND DEBUGGING
# =============================================================================
VALIDATE_CARBON_SOURCE = True  # Ensure EX_ser_L_e exists in the model
VALIDATE_OXYGEN_EXCHANGE = True  # Ensure EX_o2_e exists in the model
REPORT_EXCHANGE_FLUXES = False
DEBUG_MODE = False

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================
FIGURE_SIZE = (18, 12)
DPI = 300

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================
# GLUCOSE_UPTAKE_RATES kept as template defaults for sensitivity analysis.
# Note: primary carbon source is serine; these rates can still be used for glucose-specific analyses.
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# Oxygen availability rates for sensitivity analysis (template defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']  # Template defaults (user may modify)

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================
# Updated the biomass reaction to match the plan's specified objective:
# Plan Section 1: "User-specified Objective: maximize biomass (Ec_biomass_iAF1260_core_59p81M)"
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction indicated in experimental plan
    'EX_ser_L_e',                      # Serine exchange - specified carbon source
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
# Required reactions updated to include the specified carbon source (serine) and oxygen
REQUIRED_REACTIONS = [
    'EX_ser_L_e',  # Carbon source exchange provided in plan
    'EX_o2_e'      # Oxygen exchange - aerobic condition
]

# Baseline growth rate left as template default (user may update after running WT FBA)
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
    
    # Check oxygen availability string
    if OXYGEN_AVAILABILITY not in ("aerobic", "anaerobic"):
        errors.append('OXYGEN_AVAILABILITY must be "aerobic" or "anaerobic"')
    
    # Check that carbon uptake and oxygen uptake are non-negative numbers
    if CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE must be non-negative")
    if OXYGEN_UPTAKE_RATE < 0:
        errors.append("OXYGEN_UPTAKE_RATE must be non-negative")
    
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
        print(f"\nConfiguration is valid!")