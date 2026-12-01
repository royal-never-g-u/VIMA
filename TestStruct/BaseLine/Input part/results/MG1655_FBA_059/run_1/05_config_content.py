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
# Extracted from Experimental Plan: "EX_his_L(e)" -> normalized to model reaction ID format
CARBON_SOURCE_EXCHANGE = "EX_his_L_e"  # Using L-histidine as sole carbon source (from plan)

# SLOT: Carbon source uptake rate
# Purpose: Defines the uptake rate for the specified carbon source (mmol/gDW/h)
# Extraction logic:
# - Experimental plan listed EX_his_L(e) but left uptake bound pending.
# - Histidine is an amino acid -> use RAG guideline for amino acids (18-22 mmol/gDW/h).
# - Selected value: 20.0 mmol/gDW/h (within recommended 18-22 range).
# Note: Positive number denotes magnitude; when applied to COBRApy set lower_bound = -CARBON_UPTAKE_RATE
CARBON_UPTAKE_RATE = 20.0  # Selected based on amino-acid carbon source guideline from plan

# SLOT: Carbon source metabolite name
# Purpose: Human-readable name of the carbon source for documentation
# Extracted from Experimental Plan: L-histidine
CARBON_SOURCE_METABOLITE = "histidine"

# SLOT: Whether to block other carbon sources
# Purpose: If True, sets all other organic exchange reactions to zero to ensure single carbon source
# Extraction logic: Plan proposes minimal medium and explicitly proposes closing other organic carbon exchanges
BLOCK_OTHER_CARBON_SOURCES = True  # Plan indicates histidine should be sole carbon source (minimal medium)

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Purpose: Specifies whether the simulation is aerobic or anaerobic
# Extracted from Experimental Plan: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Defines the oxygen uptake rate for aerobic conditions (mmol/gDW/h)
# Extraction logic:
# - Plan provided options (-1000 unconstrained or -20 physiological) but did not select.
# - Use standard default for aerobic conditions (18.5 mmol/gDW/h) per template guidance.
# Note: When applied to COBRApy set lower_bound = -OXYGEN_UPTAKE_RATE (unless using unlimited -1000)
OXYGEN_UPTAKE_RATE = 18.5

# SLOT: Oxygen exchange reaction ID
# Purpose: Specifies the exchange reaction ID for oxygen
# Default/extracted usage: EX_o2_e (plan used EX_o2(e))
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Purpose: List of reactions that must have zero flux
# Extraction logic: No forced zero-flux reactions specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Purpose: Dictionary of custom lower and upper bounds for specific reactions
# Extraction logic: Plan indicates using model defaults for maintenance; no custom bounds provided
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Purpose: Sets the NGAM (ATP maintenance) requirement
# Extraction logic: Plan recommends using model-provided values unless user specifies otherwise
NGAM_VALUE = None  # Use model default NGAM (iAF1260 default will be used unless overridden)

# SLOT: NGAM reaction ID
# Purpose: Specifies which reaction represents NGAM
NGAM_REACTION_ID = "ATPM"  # Standard for E. coli models (as noted in plan)

# SLOT: Growth Associated Maintenance value
# Purpose: Documents the GAM value (usually embedded in biomass reaction)
# Extraction logic: Plan: use model-provided GAM (no override)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Extraction logic: Plan proposes M9-like minimal medium
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Purpose: If True, allows unlimited uptake of inorganic nutrients (NH4, PO4, SO4, etc.)
ALLOW_INORGANIC_EXCHANGES = True  # Plan recommends allowing inorganic ions for minimal medium

# SLOT: Required supplements
# Purpose: List of additional exchange reactions that must be opened
# Extraction logic: No special supplements specified in plan (empty list)
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
# Configuration for validation and debugging

# SLOT: Validate carbon source existence
# Purpose: If True, raises error if carbon source reaction not found
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence  
# Purpose: If True, raises error if oxygen exchange reaction not found
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
# Purpose: If True, reports all non-zero exchange fluxes in results
REPORT_EXCHANGE_FLUXES = False

# SLOT: Debug mode
# Purpose: If True, enables verbose debugging output
DEBUG_MODE = False

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================
# These slots define the analysis parameters and conditions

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
# Purpose: Range used in sensitivity analysis; remains default as this is a general analysis parameter
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Purpose: Default list used unless user supplies a specific gene list
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Purpose: Updated to reflect the chosen model (iAF1260) and histidine carbon source
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction - growth objective (from plan)
    'EX_his_L_e',                      # Histidine exchange - chosen carbon source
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
# Purpose: Updated to require histidine exchange and oxygen exchange (model must contain these)
REQUIRED_REACTIONS = [
    'EX_his_L_e',  # Histidine exchange - primary carbon source from plan
    'EX_o2_e'      # Oxygen exchange - electron acceptor for aerobic growth
]

# SLOT: Baseline growth rate for knockout analysis
BASELINE_GROWTH_RATE = 0.876997  # Default placeholder; user may update after baseline run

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
# NEGATIVE CONTROL NOTE (CONSERVATIVE ANALYSIS)
# =============================================================================
# Negative control detection (conservative):
# - Carbon source provided in plan: "EX_his_L(e)" -> mapped to EX_his_L_e
# - EX_his_L_e is NOT in the confirmed negative-control list
# - Carbon source is present (not missing or explicitly blocked)
# => NOT a negative control. CARBON_UPTAKE_RATE set to 20.0 (positive control).
# If the user intended a negative control, set CARBON_UPTAKE_RATE = 0.0 and CARBON_SOURCE_EXCHANGE
# to the appropriate exchange ID (or leave it as default) and rerun config generation.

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
    
    # Validate required reactions presence when validation flags are set (syntactic checks only)
    if VALIDATE_CARBON_SOURCE and not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE is empty")
    if VALIDATE_OXYGEN_EXCHANGE and not OXYGEN_EXCHANGE_ID:
        errors.append("OXYGEN_EXCHANGE_ID is empty")
    
    # CARBON_UPTAKE_RATE must be non-negative numeric
    try:
        if CARBON_UPTAKE_RATE is None or CARBON_UPTAKE_RATE < 0:
            errors.append("CARBON_UPTAKE_RATE must be a non-negative number")
    except Exception:
        errors.append("CARBON_UPTAKE_RATE is not a valid number")
    
    # OXYGEN_UPTAKE_RATE must be non-negative numeric
    try:
        if OXYGEN_UPTAKE_RATE is None or OXYGEN_UPTAKE_RATE < 0:
            errors.append("OXYGEN_UPTAKE_RATE must be a non-negative number")
    except Exception:
        errors.append("OXYGEN_UPTAKE_RATE is not a valid number")
    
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
            'carbon_source_metabolite': CARBON_SOURCE_METABOLITE,
            'carbon_uptake_rate': CARBON_UPTAKE_RATE,
            'block_other_c_sources': BLOCK_OTHER_CARBON_SOURCES,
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