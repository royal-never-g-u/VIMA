"""
FBA Template Configuration
This file contains all configurable slots for the FBA analysis template.
Agent-populated values are based on the provided Experimental Plan.
"""

# =============================================================================
# CARBON SOURCE CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure the carbon source for FBA analysis

# NOTE: Experimental plan indicated the carbon source was pending clarification
# (citrate or ethanol). Following the conservative decision rule (when in doubt
# treat as a positive control and use a standard, well-supported carbon source),
# and because no explicit user-specified uptake rate was provided (only
# "recommended" values were listed in the plan), we default to glucose to ensure
# a robust, reproducible baseline for iJO1366 E. coli simulations.
# If the user confirms citrate or ethanol later, update these two parameters.
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"  # Defaulted to glucose (plan ambiguous)

# CARBON_UPTAKE_RATE:
# No explicit numeric uptake rate was confirmed in the plan (recommended values
# were present but marked as suggestions). Per extraction rules, ignore
# "recommended" labels and use RAG knowledge / defaults. Glucose (sugar) uses
# standard uptake ~10 mmol/gDW/h.
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h - standard for sugars (glucose)

# Human-readable metabolite name for documentation
CARBON_SOURCE_METABOLITE = "glucose"  # Defaulted due to ambiguity in plan

# Block other organic carbon sources because medium_type in the plan is "minimal"
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# The plan did not explicitly state aerobic vs anaerobic; default to aerobic
# which is standard for iJO1366 E. coli FBA unless user specifies anaerobic.
OXYGEN_AVAILABILITY = "aerobic"

# The plan suggested an O2 lower bound of -20 as a recommendation, but this was
# a suggested value (not an explicit user-specified numeric constraint). Use the
# template default for aerobic conditions (standard physiological value).
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h for aerobic simulations

OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
FORCED_ZERO_FLUX_REACTIONS = []  # No forced zeros specified in the plan
CUSTOM_REACTION_BOUNDS = {}      # No custom reaction bounds specified

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# Plan did not provide explicit NGAM/GAM numeric values (only model name iJO1366).
NGAM_VALUE = None
NGAM_REACTION_ID = "ATPM"  # Default NGAM reaction for E. coli models
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
MEDIUM_TYPE = "minimal"  # Extracted from plan: "medium type: minimal"
ALLOW_INORGANIC_EXCHANGES = True  # Minimal medium typically allows inorganic ions
REQUIRED_SUPPLEMENTS = []  # None specified in plan

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
VALIDATE_CARBON_SOURCE = True
VALIDATE_OXYGEN_EXCHANGE = True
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
# GLUCOSE_UPTAKE_RATES: keep template defaults for sensitivity analysis
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# OXYGEN_AVAILABILITY_RATES: keep template defaults
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================
# Plan specified iJO1366 model and suggested biomass reaction:
# "BIOMASS_Ec_iJO1366_core_53p95M" (pending confirmation in plan).
# Use that biomass ID in key reactions for iJO1366-based analyses.
KEY_REACTIONS = [
    'BIOMASS_Ec_iJO1366_core_53p95M',  # Biomass reaction for iJO1366 (from plan)
    'EX_glc__D_e',                     # Glucose exchange - carbon source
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
REQUIRED_REACTIONS = [
    'EX_glc__D_e',  # Glucose exchange - primary carbon source (default)
    'EX_o2_e'       # Oxygen exchange - electron acceptor
]

# Baseline growth rate left as provided in template; user may update after a WT run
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
    
    if not GLUCOSE_UPTAKE_RATES:
        errors.append("GLUCOSE_UPTAKE_RATES cannot be empty")
    if not OXYGEN_AVAILABILITY_RATES:
        errors.append("OXYGEN_AVAILABILITY_RATES cannot be empty")
    if not KEY_REACTIONS:
        errors.append("KEY_REACTIONS cannot be empty")
    
    if SIGNIFICANT_FLUX_THRESHOLD <= 0:
        errors.append("SIGNIFICANT_FLUX_THRESHOLD must be positive")
    
    # Validate oxygen availability string
    if OXYGEN_AVAILABILITY not in ("aerobic", "anaerobic"):
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    
    # If oxygen set to anaerobic, oxygen uptake rate should be 0.0 by convention
    if OXYGEN_AVAILABILITY == "anaerobic" and OXYGEN_UPTAKE_RATE != 0.0:
        errors.append("For anaerobic OXYGEN_UPTAKE_RATE should be 0.0")
    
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
            'medium_type': MEDIUM_TYPE,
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
    print("=" * 60)
    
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
    # Informative note about carbon source ambiguity
    print("\nNOTE: Carbon source was ambiguous in the Experimental Plan (citrate or ethanol).")
    print("Defaulted to glucose (EX_glc__D_e, uptake 10.0 mmol/gDW/h). Update CARBON_SOURCE_EXCHANGE")
    print("and CARBON_UPTAKE_RATE if the user confirms citrate or ethanol, or provides explicit uptake bounds.")