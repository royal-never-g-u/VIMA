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
# Extracted from Experimental Plan: "carbon source fumarate" with exchange given as "EX_fum(e)"
# Mapping rule applied: use canonical exchange ID format "EX_fum_e"
CARBON_SOURCE_EXCHANGE = "EX_fum_e"

# SLOT: Carbon source uptake rate
# Purpose: Defines the uptake rate for the specified carbon source
# Decision rationale:
# - Experimental plan proposed a suggested bound EX_fum_e = -10 mmol/gDW/h (labelled "suggested")
# - Per configuration rules, "suggested"/"proposed" values in the checklist are not treated as confirmed.
# - Therefore, use RAG knowledge for organic acids: recommended uptake 15-18 mmol/gDW/h.
# - Selected a conservative mid-range value for fumarate: 15.0 mmol/gDW/h
# Note: Positive number (mmol/gDW/h) per template conventions
CARBON_UPTAKE_RATE = 15.0  # using RAG-guided default for organic acid (fumarate)

# SLOT: Carbon source metabolite name
# Purpose: Human-readable name of the carbon source for documentation
# Extracted directly from Experimental Plan
CARBON_SOURCE_METABOLITE = "fumarate"

# SLOT: Whether to block other carbon sources
# Purpose: If True, sets all other organic exchange reactions to zero to ensure single carbon source
# Experimental Plan: Medium = minimal -> block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# Note on negative control detection:
# - Carbon source specified as fumarate (not in confirmed negative-control list) -> NOT a negative control.
# - Carbon source present and uptake is non-zero -> positive control (growth expected).

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Extracted from Experimental Plan: "Oxygen: aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Defines the oxygen uptake rate for aerobic conditions
# Decision rationale:
# - Experimental Plan proposed EX_o2_e = -20 (labelled "proposed/suggested")
# - Per rules, ignore suggested/proposed unless explicitly specified as confirmed numeric constraint.
# - Use template default for aerobic: 18.5 mmol/gDW/h
OXYGEN_UPTAKE_RATE = 18.5

# SLOT: Oxygen exchange reaction ID
# Purpose: Exchange reaction ID for oxygen
# Experimental Plan used EX_o2_e notation; use canonical template default
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================

# SLOT: Forced zero flux reactions
# Purpose: List of reactions that must have zero flux
# Experimental Plan: none specified
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Purpose: Custom bounds for specific reactions
# Experimental Plan: inorganic nutrients allowed (handled via MEDIUM settings), no explicit custom reaction bounds provided
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================

# SLOT: Non-Growth Associated Maintenance value
# Purpose: Sets the NGAM (ATP maintenance) requirement
# Experimental Plan: "GAM/NGAM: use model defaults unless you request modifications."
# Therefore use None to keep model defaults
NGAM_VALUE = None

# SLOT: NGAM reaction ID
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Experimental Plan: use model defaults -> None
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================

# SLOT: Medium type
# Extracted from Experimental Plan: "Medium: minimal"
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Experimental Plan: essential inorganic nutrients allowed with large negative bounds -> True
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# Experimental Plan: none additional specified for fumarate minimal medium
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# SLOT: Validate carbon source existence
# Purpose: Ensure carbon source reaction exists in model (recommended for production)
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

# SLOT: Glucose uptake rates to test (kept as template defaults)
# Note: Primary carbon source is fumarate; these rates are used if glucose sensitivity analysis is run.
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (kept as template defaults)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# Experimental Plan did not provide a gene list; keep template example E. coli genes
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Adjusted biomass reaction to the user-provided iAF1260 biomass id (user provided Ec_biomass_iAF1260_core_59p81M)
# Also replaced glucose exchange with fumarate exchange for relevance to this experiment
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction specified in Experimental Plan
    'EX_fum_e',                        # Fumarate exchange - carbon source used in this experiment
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
# Adjusted to require fumarate exchange (experiment) and oxygen exchange for aerobic growth
REQUIRED_REACTIONS = [
    'EX_fum_e',  # Fumarate exchange - primary carbon source for this experiment
    'EX_o2_e'    # Oxygen exchange - electron acceptor for aerobic growth
]

# SLOT: Baseline growth rate for knockout analysis
# No baseline provided in plan; keep template example value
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
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    
    # Validate CARBON_UPTAKE_RATE positive
    if CARBON_UPTAKE_RATE < 0:
        errors.append("CARBON_UPTAKE_RATE must be a positive number (mmol/gDW/h)")
    
    # Validate OXYGEN_UPTAKE_RATE non-negative
    if OXYGEN_UPTAKE_RATE < 0:
        errors.append("OXYGEN_UPTAKE_RATE must be a non-negative number (mmol/gDW/h)")
    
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