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
# Extraction: From Experimental Plan -> "EX_kdo2lipid4(e)".
# Converted to model-style ID by replacing parentheses and compartment with "_e".
# Note: This carbon source EXACTLY matches a confirmed negative-control carbon
# source in the knowledge base (EX_kdo2lipid4(e)). Per conservative negative-control
# rules, uptake will be set to 0.0 to block growth.
CARBON_SOURCE_EXCHANGE = "EX_kdo2lipid4_e"

# SLOT: Carbon source uptake rate
# Purpose: Defines the uptake rate for the specified carbon source
# Decision: Experimental plan carbon source is a confirmed negative control.
# Therefore CARBON_UPTAKE_RATE is set to 0.0 to block uptake (negative control).
CARBON_UPTAKE_RATE = 0.0

# SLOT: Carbon source metabolite name
# Purpose: Human-readable name of the carbon source for documentation
# Extraction: From Experimental Plan carbon source field "EX_kdo2lipid4(e)"
CARBON_SOURCE_METABOLITE = "kdo2lipid4"

# SLOT: Whether to block other carbon sources
# Purpose: If True, sets all other organic exchange reactions to zero to ensure single carbon source
# Decision: Medium is "minimal" in the plan -> block other carbon sources for strict minimal medium
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Purpose: Specifies whether the simulation is aerobic or anaerobic
# Extraction: Experimental Plan specifies "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Defines the oxygen uptake rate for aerobic conditions
# Decision: No explicit numeric uptake provided in the plan. Use standard aerobic default.
OXYGEN_UPTAKE_RATE = 18.5

# SLOT: Oxygen exchange reaction ID
# Purpose: Specifies the exchange reaction ID for oxygen
# Extraction: Plan refers to EX_o2(e); normalized to "EX_o2_e"
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Purpose: List of reactions that must have zero flux
# Extraction: None specified in plan -> keep empty list
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Purpose: Dictionary of custom lower and upper bounds for specific reactions
# Extraction: None specified in plan -> keep empty dict
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Purpose: Sets the NGAM (ATP maintenance) requirement
# Extraction: NGAM not explicitly provided in the plan -> use None to keep model default
NGAM_VALUE = None

# SLOT: NGAM reaction ID
# Purpose: Specifies which reaction represents NGAM
# Extraction: Use common default for E. coli models
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Purpose: Documents the GAM value (usually embedded in biomass reaction)
# Extraction: Not explicitly provided in plan -> None (informational only)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Extraction: Experimental Plan specifies "minimal" (strict minimal/M9-like recommended)
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Purpose: If True, allows unlimited uptake of inorganic nutrients (NH4, PO4, SO4, etc.)
# Decision: For minimal (M9-like) medium, allow inorganic exchanges
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# Purpose: List of additional exchange reactions that must be opened
# Extraction: From plan's strict minimal / M9-like example -> open common inorganic essentials.
# IDs normalized to model-style (replace parentheses with _e)
REQUIRED_SUPPLEMENTS = [
    'EX_nh4_e',
    'EX_pi_e',
    'EX_so4_e',
    'EX_k_e',
    'EX_na1_e',
    'EX_h2o_e',
    'EX_h_e',
    'EX_mg2_e',
    'EX_cl_e'
]

# NOTE: CLOSE_ALL_EXCHANGES parameter has been removed
# Reason: It causes infeasibility and is not needed for standard FBA
# Use BLOCK_OTHER_CARBON_SOURCES = True instead to ensure single carbon source

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
# Configuration for validation and debugging

# SLOT: Validate carbon source existence
# Purpose: If True, raises error if carbon source reaction not found
# Decision: Set True to ensure script notifies user if EX_kdo2lipid4_e missing
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence  
# Purpose: If True, raises error if oxygen exchange reaction not found
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
# Purpose: If True, reports all non-zero exchange fluxes in results
# Decision: Keep False by default (can be enabled for debugging)
REPORT_EXCHANGE_FLUXES = False

# SLOT: Debug mode
# Purpose: If True, enables verbose debugging output
# Decision: Keep False by default
DEBUG_MODE = False

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================
# These slots define the analysis parameters and conditions

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================
# These slots control how results are saved
# - FIGURE_SIZE: Dimensions for generated plots
# - DPI: Resolution for saved figures

# SLOT: Figure size for plots (width, height)
FIGURE_SIZE = (18, 12)

# SLOT: DPI for saved figures
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# SLOT: Glucose uptake rates to test (mmol/gDW/h)
# Note: GLUCOSE_UPTAKE_RATES retained as default for sensitivity analyses;
# the main carbon source in this experiment is EX_kdo2lipid4_e (negative control).
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Decision: Use default test gene list (user can override)
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Extraction: Update biomass and carbon exchange to match experimental plan
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction specified in plan (objective)
    'EX_kdo2lipid4_e',                 # Carbon source exchange from plan (negative control)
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

# SLOT: Required reactions that must exist in the model
# Extraction: Replace default glucose with the experiment's carbon exchange
REQUIRED_REACTIONS = [
    'EX_kdo2lipid4_e',  # Carbon exchange specified in plan (negative control)
    'EX_o2_e'           # Oxygen exchange - required for aerobic simulation
]

# SLOT: Baseline growth rate for knockout analysis
# Decision: Not provided in plan -> keep template default (may be updated after running FBA)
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
    
    # Ensure CARBON_UPTAKE_RATE is non-negative numeric (0 allowed for negative control)
    if CARBON_UPTAKE_RATE is None:
        errors.append("CARBON_UPTAKE_RATE must be set (use 0.0 for negative control)")
    else:
        try:
            _ = float(CARBON_UPTAKE_RATE)
        except Exception:
            errors.append("CARBON_UPTAKE_RATE must be a number")
    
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
            for key, value in config.items():
                print(f"  {key}: {value}")
    
    errors = summary['validation_errors']
    if errors:
        print(f"\nVALIDATION ERRORS:")
        for error in errors:
            print(f"  - {error}")
        # If carbon source validation is enabled and it's a known negative control,
        # provide explicit note in validation output.
        if CARBON_UPTAKE_RATE == 0.0:
            print("\nNOTE: CARBON_UPTAKE_RATE == 0.0 (negative control) because "
                  "CARBON_SOURCE_EXCHANGE matches a confirmed negative-control carbon source "
                  "EX_kdo2lipid4(e).")
    else:
        print(f"\nConfiguration is valid!")