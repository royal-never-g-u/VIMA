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

# NOTE (NEGATIVE CONTROL): The experimental plan specifies carbon source "EX_tym(e)".
# This exact name matches a confirmed negative-control carbon source in the knowledge
# base (EX_tym(e)). Following the conservative negative-control detection rules,
# we must treat this as a negative control where no growth is expected.
# Therefore CARBON_UPTAKE_RATE is set to 0.0 to block uptake of this carbon source,
# while CARBON_SOURCE_EXCHANGE retains the specified exchange reaction ID.
CARBON_SOURCE_EXCHANGE = "EX_tym_e"  # Extracted from experimental plan: EX_tym(e)
CARBON_UPTAKE_RATE = 0.0  # Set to 0.0 because EX_tym(e) is a confirmed negative-control carbon source
CARBON_SOURCE_METABOLITE = "tym"  # Human-readable metabolite name extracted from EX_tym(e)

# SLOT: Whether to block other carbon sources
# Minimal medium specified in the plan -> block other organics to ensure single carbon source
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Extracted from experimental plan: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# No explicit numeric O2 uptake bound was confirmed by the user (only a suggested -20),
# so use the aerobic default per template guidance.
OXYGEN_UPTAKE_RATE = 18.5

OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================

FORCED_ZERO_FLUX_REACTIONS = []  # No forced zero-flux reactions specified in plan
CUSTOM_REACTION_BOUNDS = {}  # No custom reaction bounds specified

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================

# NGAM/GAM left as defaults (not explicitly specified in the confirmed plan)
NGAM_VALUE = None
NGAM_REACTION_ID = "ATPM"
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

MEDIUM_TYPE = "minimal"  # Extracted from experimental plan
ALLOW_INORGANIC_EXCHANGES = True  # Minimal medium should allow inorganic salts
REQUIRED_SUPPLEMENTS = []  # No additional supplements explicitly requested

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

VALIDATE_CARBON_SOURCE = True  # Ensure EX_tym_e exists in the model (will raise if absent)
VALIDATE_OXYGEN_EXCHANGE = True
REPORT_EXCHANGE_FLUXES = False
DEBUG_MODE = False

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

FIGURE_SIZE = (18, 12)
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# Retain template defaults for sensitivity analyses; carbon source is a negative control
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

# Updated key reactions to reference the iAF1260 biomass objective suggested in the plan.
# The user requested confirmation for biomass objective "Ec_biomass_iAF1260_core_59p81M".
# Keep that name here so downstream validation can check existence and fallback if needed.
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction requested for iAF1260 (verify existence)
    'EX_tym_e',                        # Carbon exchange specified in plan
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

# REQUIRED_REACTIONS updated to include the specified carbon source and oxygen exchange.
REQUIRED_REACTIONS = [
    CARBON_SOURCE_EXCHANGE,  # EX_tym_e (specified carbon source)
    OXYGEN_EXCHANGE_ID       # EX_o2_e (aerobic condition)
]

# Baseline growth rate left as template default (user did not confirm a baseline)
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
    
    # Ensure lists required for analysis are not empty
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
    
    # If carbon is a confirmed negative control, ensure uptake rate is zero
    # (This is an additional sanity check)
    confirmed_negative_controls = {
        "EX_tym_e", "EX_acser_e", "EX_cpgn_e", "EX_enlipa_e", "EX_feoxam_un_e",
        "EX_kdo2lipid4_e", "EX_nmn_e", "EX_his_L_e", "EX_hom_L_e", "EX_ile_L_e",
        "12ppd-R[e]", "15dap[e]", "4hoxpacd[e]", "acser[e]", "arbt[e]", "cbi[e]", "colipap[e]"
    }
    # Normalize check for the one we used explicitly
    if CARBON_SOURCE_EXCHANGE == "EX_tym_e" and CARBON_UPTAKE_RATE != 0.0:
        errors.append("CARBON_UPTAKE_RATE must be 0.0 for the confirmed negative control EX_tym(e)")
    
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