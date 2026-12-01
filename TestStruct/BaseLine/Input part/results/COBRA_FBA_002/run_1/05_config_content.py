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
# Extracted from Experimental Plan: "Carbon source: glucose (set exchange reaction EX_glc__D_e lower bound = -10 mmol/gDW/hr)"
# Purpose: Specifies which exchange reaction to use as the sole carbon source
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon source uptake rate
# Extracted from Experimental Plan: recommended lower bound -10 -> uptake rate 10.0 mmol/gDW/h
# Purpose: Defines the uptake rate for the specified carbon source
CARBON_UPTAKE_RATE = 10.0

# SLOT: Carbon source metabolite name
# Extracted from Experimental Plan: "glucose"
# Purpose: Human-readable name of the carbon source for documentation
CARBON_SOURCE_METABOLITE = "glucose"

# SLOT: Whether to block other carbon sources
# Extracted from Experimental Plan: "Minimal medium: only standard minimal ions and components left as in model default (no additional carbon sources)."
# Purpose: If True, sets all other organic exchange reactions to zero to ensure single carbon source
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Extracted from Experimental Plan: "Oxygen: aerobic (set exchange reaction EX_o2_e lower bound = -20 mmol/gDW/hr)"
# Purpose: Specifies whether the simulation is aerobic or anaerobic
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Extracted from Experimental Plan: recommended lower bound -20 -> uptake rate 20.0 mmol/gDW/h
# Purpose: Defines the oxygen uptake rate for aerobic conditions
OXYGEN_UPTAKE_RATE = 20.0

# SLOT: Oxygen exchange reaction ID
# Extracted from Experimental Plan: "EX_o2_e"
# Purpose: Specifies the exchange reaction ID for oxygen
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Purpose: List of reactions that must have zero flux
# No forced-zero reactions specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Purpose: Dictionary of custom lower and upper bounds for specific reactions
# No custom reaction bounds specified in the plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Extracted from Experimental Plan: "use model default GAM/NGAM unless user requests override."
# Purpose: Sets the NGAM (ATP maintenance) requirement
NGAM_VALUE = None

# SLOT: NGAM reaction ID
# Purpose: Specifies which reaction represents NGAM
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Extracted from Experimental Plan: use model default (GAM embedded in biomass) unless overridden
# Purpose: Documents the GAM value (usually embedded in biomass reaction)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Extracted from Experimental Plan: "Minimal medium"
# Purpose: Specifies the type of growth medium
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Extracted from Experimental Plan: minimal medium should allow inorganic nutrients
# Purpose: If True, allows unlimited uptake of inorganic nutrients (NH4, PO4, SO4, etc.)
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# Extracted from Experimental Plan: none specified
# Purpose: List of additional exchange reactions that must be opened
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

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
# Extracted/Confirmed: glucose is the carbon source; use default sensitivity range from template
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
# Extracted/Confirmed: plan used -20 (20.0 uptake); keep default sensitivity range
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# SLOT: Genes to test for knockout analysis
# No explicit TEST_GENES provided in the plan; using template defaults for E. coli core experiments
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# SLOT: Key reactions to track in detailed analysis
# Updated biomass reaction to match plan ("Biomass_Ecoli_core") and kept other key exchanges
KEY_REACTIONS = [
    'Biomass_Ecoli_core',               # Biomass reaction specified in plan
    'EX_glc__D_e',                      # Glucose exchange - carbon source
    'EX_o2_e',                          # Oxygen exchange - electron acceptor
    'EX_co2_e',                         # CO2 exchange - waste product
    'EX_h2o_e',                         # Water exchange - byproduct
    'ATPS4rpp',                         # ATP synthase - energy production (kept as a key energy reaction)
    'CYTBO3_4pp'                        # Cytochrome oxidase - respiration
]

# =============================================================================
# PATHWAY CATEGORIZATION SLOTS
# =============================================================================

PATHWAY_PATTERNS = {
    'Exchange': ['EX_'],
    'Transport': ['pp', 'ex', 't'],
    'Biomass': ['BIOMASS', 'Biomass'],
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

REQUIRED_REACTIONS = [
    'EX_glc__D_e',  # Glucose exchange - primary carbon source
    'EX_o2_e'       # Oxygen exchange - electron acceptor for aerobic growth
]

# Baseline growth rate: plan did not provide a measured baseline; keep template example.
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
    
    # Output directory check removed - directory will be handled externally
    
    # Model URL check removed - model parameters are handled externally
    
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
    
    # Ensure carbon uptake rate is non-negative (positive number representing magnitude)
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
            'block_other_carbon_sources': BLOCK_OTHER_CARBON_SOURCES,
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