"""
FBA Template Configuration
This file contains all configurable slots for the FBA analysis template.
Agent-filled values are based on the provided Experimental Plan for:
 - Organism: Saccharomyces cerevisiae CEN.PK
 - Requested (unsupported) model: Yeast5 (substitute model to be confirmed: e.g., iMM904 or iND750)
 - Carbon source: glucose (aerobic minimal medium)
 - Objective: BIOMASS_SC5_notrace requested (may need mapping to substitute model biomass)
 - Growth check range: 0.09 - 0.17 1/hr

Comments below indicate which values were extracted from the plan and any conservative decisions.
"""

# =============================================================================
# CARBON SOURCE CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# Extracted from Experimental Plan:
# - "Carbon source: glucose" was provided in Section 3 -> use glucose exchange mapping.
# - No explicit numeric glucose uptake bound was provided -> use RAG guidance for sugars.
# - Medium type is "minimal" -> block other carbon sources.

# SLOT: Carbon source exchange reaction ID
# Purpose: Specifies which exchange reaction to use as the sole carbon source
# Extraction: Plan specified "glucose" -> mapped to common exchange ID
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"  # extracted from plan ("glucose")

# SLOT: Carbon source uptake rate
# Purpose: Defines the uptake rate for the specified carbon source
# Extraction decision:
# - Plan did NOT provide an explicit numeric glucose uptake bound.
# - Glucose is a sugar; use RAG guidance for sugars (10-12 mmol/gDW/h).
# - Use conservative standard value: 10.0 mmol/gDW/h.
# NOTE: This is a positive number (mmol/gDW/h). Not a negative lower bound used in COBRA.
CARBON_UPTAKE_RATE = 10.0  # glucose (no explicit bound provided in plan; chosen per RAG guidance)

# SLOT: Carbon source metabolite name
# Purpose: Human-readable name of the carbon source for documentation
# Extraction: from plan
CARBON_SOURCE_METABOLITE = "glucose"  # extracted from plan

# SLOT: Whether to block other carbon sources
# Purpose: If True, sets all other organic exchange reactions to zero to ensure single carbon source
# Extraction: Plan specified "medium type: minimal" -> block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True  # minimal medium specified in plan

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# Extracted from Experimental Plan:
# - "oxygen availability: aerobic" provided
# - No numeric oxygen uptake bound provided -> use aerobic default

# SLOT: Oxygen availability condition
# Purpose: Specifies whether the simulation is aerobic or anaerobic
# Extraction: from plan
OXYGEN_AVAILABILITY = "aerobic"  # extracted from plan

# SLOT: Oxygen uptake rate
# Purpose: Defines the oxygen uptake rate for aerobic conditions
# Extraction decision:
# - Plan did NOT provide explicit numeric oxygen uptake bound.
# - Use template default for aerobic conditions (standard): 18.5 mmol/gDW/h
OXYGEN_UPTAKE_RATE = 18.5  # default aerobic value (no explicit value provided in plan)

# SLOT: Oxygen exchange reaction ID
# Purpose: Specifies the exchange reaction ID for oxygen
# Default/extracted: use common oxygen exchange ID
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints
# Plan did not specify forced zero flux reactions or custom bounds.

# SLOT: Forced zero flux reactions
FORCED_ZERO_FLUX_REACTIONS = []  # none specified in plan

# SLOT: Custom reaction bounds
CUSTOM_REACTION_BOUNDS = {}  # none specified in plan

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# Plan did not provide GAM/NGAM values -> use model defaults (None)

# SLOT: Non-Growth Associated Maintenance value
NGAM_VALUE = None  # not provided in plan; use model default

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"  # common NGAM reaction ID; model-specific mapping may be required

# SLOT: Growth Associated Maintenance value
GAM_VALUE = None  # not provided in plan; typically embedded in biomass reaction

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Extracted from Plan:
# - medium type: minimal
# - inorganic nutrients unspecified -> allow inorganic exchanges (canonical minimal medium)

MEDIUM_TYPE = "minimal"  # extracted from plan
ALLOW_INORGANIC_EXCHANGES = True  # allow NH4, PO4, SO4 etc. for minimal medium
REQUIRED_SUPPLEMENTS = []  # none specified; note: yeast anaerobic may require ergosterol, not requested here

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
VALIDATE_CARBON_SOURCE = True  # ensure EX_glc__D_e exists in chosen model
VALIDATE_OXYGEN_EXCHANGE = True  # ensure EX_o2_e exists in chosen model
REPORT_EXCHANGE_FLUXES = False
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
# Glucose uptake rates: plan uses glucose; provide standard sensitivity set (defaults)
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]  # default sensitivity set; includes chosen CARBON_UPTAKE_RATE

# Oxygen availability rates: plan indicated aerobic; keep default sensitivity set
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]  # default set for aerobic sensitivity analysis

SIGNIFICANT_FLUX_THRESHOLD = 0.001  # template default

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================
# No specific TEST_GENES provided for S. cerevisiae in plan -> use template default list
# Note: these gene IDs are E. coli examples; user should provide yeast gene IDs if gene knockout analysis is required.
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================
# KEY_REACTIONS: include requested biomass id (may require mapping) and common exchanges
# - User requested BIOMASS_SC5_notrace (may not exist in substitute model). We include it here for validation/mapping.
KEY_REACTIONS = [
    'BIOMASS_SC5_notrace',  # requested by user; may need mapping to substitute model's biomass reaction
    'EX_glc__D_e',          # glucose exchange - carbon source (extracted from plan)
    'EX_o2_e',              # oxygen exchange - electron acceptor
    'EX_co2_e',             # CO2 exchange - waste product
    'EX_h2o_e',             # water exchange - byproduct
    'ATPS4rpp',             # ATP synthase - energy production (model-specific)
    'CYTBO3_4pp'            # cytochrome oxidase - respiration (model-specific)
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
# REQUIRED_REACTIONS: ensure primary exchanges required by this plan are present
REQUIRED_REACTIONS = [
    'EX_glc__D_e',  # glucose exchange - primary carbon source (extracted from plan)
    'EX_o2_e'       # oxygen exchange - electron acceptor (extracted from plan)
]

# BASELINE_GROWTH_RATE: Plan provided growth check range 0.09 - 0.17 1/hr.
# Use midpoint as a reference baseline for reporting purposes (0.13 1/hr).
BASELINE_GROWTH_RATE = 0.13  # midpoint of user-provided growth check range (0.09-0.17)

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
    
    # Carbon source negative-control detection (conservative)
    # - If carbon source is missing/None -> indicates negative control (blocked)
    # - Here, CARBON_SOURCE_METABOLITE is provided ("glucose") so not a negative control
    if not CARBON_SOURCE_METABOLITE:
        errors.append("CARBON_SOURCE_METABOLITE is empty; this may indicate a negative control.")
    
    # Ensure CARBON_UPTAKE_RATE is non-negative numeric
    try:
        if CARBON_UPTAKE_RATE is None or CARBON_UPTAKE_RATE < 0:
            errors.append("CARBON_UPTAKE_RATE must be a non-negative number")
    except Exception:
        errors.append("CARBON_UPTAKE_RATE is not a valid number")
    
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
            for key, value in config.items():
                print(f"  {key}: {value}")
    
    errors = summary['validation_errors']
    if errors:
        print(f"\nVALIDATION ERRORS:")
        for error in errors:
            print(f"  - {error}")
    else:
        print(f"\nConfiguration is valid!")