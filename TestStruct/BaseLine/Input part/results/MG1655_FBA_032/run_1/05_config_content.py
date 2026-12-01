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
# Extracted from experimental plan: "Carbon source: EX_gal(e)" -> mapped to model exchange ID format
CARBON_SOURCE_EXCHANGE = "EX_gal_e"  # User specified galactose exchange (EX_gal(e))

# SLOT: Carbon source uptake rate
# Purpose: Defines the uptake rate for the specified carbon source
# Decision: User proposed -10 mmol/gDW/h as a suggested bound, but that was marked as "proposed".
# Per template rules, ignore "proposed" and use RAG knowledge for sugars (10-12 mmol/gDW/h).
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h (chosen for galactose as a sugar; uptake set positive here)

# SLOT: Carbon source metabolite name
# Purpose: Human-readable name of the carbon source for documentation
CARBON_SOURCE_METABOLITE = "galactose"  # extracted from EX_gal(e)

# SLOT: Whether to block other carbon sources
# Purpose: If True, sets all other organic exchange reactions to zero to ensure single carbon source
# Decision: Medium specified as "minimal" in experimental plan -> block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Purpose: Specifies whether the simulation is aerobic or anaerobic
# Extracted from experimental plan: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Defines the oxygen uptake rate for aerobic conditions
# Decision: User proposed EX_o2(e) lower_bound = -20 (proposed). Use default RAG value for aerobic (18.5).
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h

# SLOT: Oxygen exchange reaction ID
# Purpose: Specifies the exchange reaction ID for oxygen
OXYGEN_EXCHANGE_ID = "EX_o2_e"  # standard oxygen exchange ID (matches plan proposal EX_o2(e))

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Purpose: List of reactions that must have zero flux
# Extracted: none specified in plan
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Purpose: Dictionary of custom lower and upper bounds for specific reactions
# Extracted: none specified in plan; use model defaults
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Purpose: Sets the NGAM (ATP maintenance) requirement
# Decision: Use model defaults present in iAF1260 (user requested model defaults)
NGAM_VALUE = None  # use model default NGAM embedded in iAF1260

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"  # common NGAM reaction for E. coli; used if NGAM_VALUE provided

# SLOT: Growth Associated Maintenance value
# Purpose: Documents the GAM value (usually embedded in biomass reaction)
# Decision: Use model default / biomass-embedded GAM from iAF1260
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Extracted from experimental plan: "Minimal" (M9-like)
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
ALLOW_INORGANIC_EXCHANGES = True  # allow inorganic nutrients for minimal medium (e.g., NH4, PO4, SO4)

# SLOT: Required supplements
REQUIRED_SUPPLEMENTS = []  # none specified in plan

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
VALIDATE_CARBON_SOURCE = True  # ensure EX_gal_e exists in model

# SLOT: Validate oxygen exchange existence  
VALIDATE_OXYGEN_EXCHANGE = True  # ensure EX_o2_e exists in model

# SLOT: Report all exchange fluxes
REPORT_EXCHANGE_FLUXES = False  # keep concise by default

# SLOT: Debug mode
DEBUG_MODE = False  # verbose output disabled by default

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
# Note: Primary carbon source is galactose; keep sensitivity defaults for sugar-range testing
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Default list provided; user may override with specific genes of interest
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Adapted to use iAF1260 biomass reaction and galactose exchange
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction specified in experimental plan
    'EX_gal_e',                        # Galactose exchange - carbon source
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

# Required reactions adapted to use the specified carbon source (galactose) instead of default glucose
REQUIRED_REACTIONS = [
    'EX_gal_e',  # Galactose exchange - primary carbon source (from plan)
    'EX_o2_e'    # Oxygen exchange - electron acceptor for aerobic growth
]

# Baseline growth rate (left as template default; can be updated after wild-type run)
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
    
    # Validate carbon uptake rate sign and value
    if CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE must be a positive number (mmol/gDW/h)")
    
    # Additional checks: if minimal medium, BLOCK_OTHER_CARBON_SOURCES should be True
    if MEDIUM_TYPE == "minimal" and not BLOCK_OTHER_CARBON_SOURCES:
        errors.append("For minimal medium BLOCK_OTHER_CARBON_SOURCES should typically be True")
    
    return errors

def get_config_summary():
    """Return a summary of the current configuration"""
    return {
        'carbon': {
            'carbon_exchange': CARBON_SOURCE_EXCHANGE,
            'carbon_metabolite': CARBON_SOURCE_METABOLITE,
            'carbon_uptake_rate': CARBON_UPTAKE_RATE,
            'block_other_c_sources': BLOCK_OTHER_CARBON_SOURCES
        },
        'oxygen': {
            'availability': OXYGEN_AVAILABILITY,
            'oxygen_exchange_id': OXYGEN_EXCHANGE_ID,
            'oxygen_uptake_rate': OXYGEN_UPTAKE_RATE
        },
        'medium': {
            'type': MEDIUM_TYPE,
            'allow_inorganic': ALLOW_INORGANIC_EXCHANGES,
            'required_supplements': REQUIRED_SUPPLEMENTS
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