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

# NOTE: Negative control detection:
# - Carbon source is explicitly provided in the experimental plan as "EX_mal_L(e)"
# - This does NOT exactly match any confirmed negative-control carbon source from the KB
# - Therefore this is treated as a positive control (normal growth expected)
# - If the user had provided "None" or left the carbon source empty, CARBON_UPTAKE_RATE
#   would have been set to 0.0 to indicate a negative control.

# SLOT: Carbon source exchange reaction ID
# Purpose: Specifies which exchange reaction to use as the sole carbon source
# Source: Extracted from experimental plan: "Carbon source: EX_mal_L(e)"
# Format: Use the reaction ID as provided in the user's plan (match model's IDs)
CARBON_SOURCE_EXCHANGE = "EX_mal_L(e)"  # Malate exchange as specified by user

# SLOT: Carbon source uptake rate
# Purpose: Defines the uptake rate for the specified carbon source (mmol/gDW/h)
# Extraction logic:
# - The plan provided a suggested value (-10 mmol/gDW/h) but marked it as a recommendation.
# - Per extraction rules, "suggested" values are NOT treated as explicit user-specified rates.
# - Malate is an organic acid; use RAG knowledge for organic acids (recommended 15-18).
# - Selected a conservative mid-range organic-acid uptake rate.
CARBON_UPTAKE_RATE = 15.0  # mmol/gDW/h chosen for malate (organic acid guideline)

# SLOT: Carbon source metabolite name
# Purpose: Human-readable name of the carbon source for documentation
# Source: From plan: "malate as sole carbon source"
CARBON_SOURCE_METABOLITE = "malate"

# SLOT: Whether to block other carbon sources
# Purpose: If True, sets all other organic exchange reactions to zero to ensure single carbon source
# Source: Plan indicated medium = minimal and recommended closing other organic EX_ reactions
BLOCK_OTHER_CARBON_SOURCES = True  # Minimal medium; ensure malate is sole carbon source

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Purpose: Specifies whether the simulation is aerobic or anaerobic
# Source: Extracted from experimental plan: "Oxygen: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Defines the oxygen uptake rate for aerobic conditions (mmol/gDW/h)
# Extraction logic:
# - No explicit uptake constraint was provided by the user (they stated "No specific uptake constraints specified").
# - The plan suggested -20 mmol/gDW/h for EX_o2(e) as a recommendation, but it is not an explicit user-specified value.
# - Use default aerobic oxygen uptake rate per template.
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h (default aerobic value)

# SLOT: Oxygen exchange reaction ID
# Purpose: Specifies the exchange reaction ID for oxygen
# Source: Plan uses "EX_o2(e)" in the example COBRApy script; use that exact ID to match the model.
OXYGEN_EXCHANGE_ID = "EX_o2(e)"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Purpose: List of reactions that must have zero flux
# Extraction: Plan requested closing other organic carbon EX_ reactions but did not enumerate them.
# Use empty list here; the simulation script will implement blocking of other carbon sources
# when BLOCK_OTHER_CARBON_SOURCES is True.
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Purpose: Dictionary of custom lower and upper bounds for specific reactions
# Extraction: Plan did not provide explicit custom bounds to be fixed; use empty dict.
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Purpose: Sets the NGAM (ATP maintenance) requirement
# Extraction: Plan requested to "use model defaults" for GAM/NGAM; therefore leave as None to use model defaults
NGAM_VALUE = None

# SLOT: NGAM reaction ID
# Purpose: Specifies which reaction represents NGAM
# Default: "ATPM" is standard for iAF1260; plan indicates model contains organism-specific maintenance parameters
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Purpose: Documents the GAM value (usually embedded in biomass reaction)
# Extraction: Plan requested to use model defaults; leave as None (informational)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Source: Extracted from experimental plan: "Medium: minimal"
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Purpose: If True, allows uptake of inorganic nutrients (NH4, PO4, SO4, etc.)
# Source: For minimal medium, inorganic exchanges should be allowed per plan
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# Purpose: List of additional exchange reactions that must be opened
# Extraction: None specified in plan (user did not list auxotroph supplements)
REQUIRED_SUPPLEMENTS = []

# NOTE: CLOSE_ALL_EXCHANGES parameter has been removed
# Reason: It causes infeasibility and is not needed for standard FBA
# Use BLOCK_OTHER_CARBON_SOURCES = True instead to ensure single carbon source

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
# Configuration for validation and debugging

# SLOT: Validate carbon source existence
# Purpose: If True, raises error if carbon source reaction not found
# Impact: Ensures correct carbon source is used
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence  
# Purpose: If True, raises error if oxygen exchange reaction not found
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
# Purpose: If True, reports all non-zero exchange fluxes in results
# Default: Keep False for concise output; can be toggled for debugging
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
# These slots control how results are saved

# SLOT: Figure size for plots (width, height)
FIGURE_SIZE = (18, 12)

# SLOT: DPI for saved figures
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# SLOT: Glucose uptake rates to test (mmol/gDW/h)
# Note: Template name retained; used for sensitivity analysis. The user did not request glucose-specific tests.
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Source: No specific genes were provided in the plan; use default example list
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Adjusted to reflect the user's chosen model (iAF1260) and carbon source (malate)
# NOTE: The biomass reaction ID below comes from the user's plan and should be confirmed
# in the actual model file: "Ec_biomass_iAF1260_core_59p81M"
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction - user supplied candidate ID; confirm exact model ID
    'EX_mal_L(e)',                     # Malate exchange - carbon source specified by user
    'EX_o2(e)',                        # Oxygen exchange - electron acceptor specified in plan
    'EX_co2_e',                        # CO2 exchange - common waste product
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
    'Biomass': ['BIOMASS', 'biomass', 'Ec_biomass'],  # Biomass production reactions (including iAF1260 naming)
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

# Required reactions updated to reflect malate carbon source and oxygen exchange IDs used in the plan
REQUIRED_REACTIONS = [
    'EX_mal_L(e)',  # Malate exchange - primary carbon source as specified by user
    'EX_o2(e)'      # Oxygen exchange - electron acceptor for aerobic growth
]

# Baseline growth rate - not specified in plan; keep template example (user may update after WT run)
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
    
    # Validate carbon/oxygen exchange strings when validation flags enabled
    if VALIDATE_CARBON_SOURCE and (not isinstance(CARBON_SOURCE_EXCHANGE, str) or not CARBON_SOURCE_EXCHANGE):
        errors.append("CARBON_SOURCE_EXCHANGE must be a non-empty string when VALIDATE_CARBON_SOURCE is True")
    if VALIDATE_OXYGEN_EXCHANGE and (not isinstance(OXYGEN_EXCHANGE_ID, str) or not OXYGEN_EXCHANGE_ID):
        errors.append("OXYGEN_EXCHANGE_ID must be a non-empty string when VALIDATE_OXYGEN_EXCHANGE is True")
    
    # Ensure uptake rates are positive numbers for positive-control configurations
    if CARBON_UPTAKE_RATE is None:
        errors.append("CARBON_UPTAKE_RATE must be set (None is not allowed for active carbon source)")
    else:
        try:
            if float(CARBON_UPTAKE_RATE) < 0:
                errors.append("CARBON_UPTAKE_RATE must be non-negative (use positive number representing uptake magnitude)")
        except Exception:
            errors.append("CARBON_UPTAKE_RATE must be a numeric value")
    
    if OXYGEN_AVAILABILITY == "aerobic":
        try:
            if float(OXYGEN_UPTAKE_RATE) < 0:
                errors.append("OXYGEN_UPTAKE_RATE must be non-negative for aerobic conditions")
        except Exception:
            errors.append("OXYGEN_UPTAKE_RATE must be a numeric value")
    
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
            'block_other_carbon_sources': BLOCK_OTHER_CARBON_SOURCES,
            'oxygen_availability': OXYGEN_AVAILABILITY,
            'oxygen_exchange': OXYGEN_EXCHANGE_ID,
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