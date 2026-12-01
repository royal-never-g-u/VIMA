"""
FBA Template Configuration
This file contains all configurable slots for the FBA analysis template.
Agent system modified the following values based on the provided experimental plan:
- Model: iJO1366 (E. coli K-12 MG1655)
- Carbon source: asn-L[e] (EX_asn-L(e) provided in plan)
- Oxygen: aerobic
- Medium: minimal
- Objective: BIOMASS_Ec_iJO1366_core_53p95M
"""

# =============================================================================
# CARBON SOURCE CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure the carbon source for FBA analysis

# NOTE: Experimental plan specified carbon_source_exchange: EX_asn-L(e)
# Convert to model-compatible reaction ID by replacing '-' with '_' and '(e)' -> '_e'
# This is NOT a negative control (EX_asn-L(e) is not in the confirmed negative control list)
CARBON_SOURCE_EXCHANGE = "EX_asn_L_e"  # Converted from EX_asn-L(e) in the experimental plan

# Carbon source uptake rate:
# No explicit numeric uptake rate provided in the plan. Asn-L is an amino acid -> use RAG guideline
# for amino acids (18-22 mmol/gDW/h). Use a representative value of 20.0 mmol/gDW/h.
CARBON_UPTAKE_RATE = 20.0  # mmol/gDW/h (chosen based on amino acid category guidance)

# Human-readable carbon source metabolite name (remove exchange prefix and compartment suffix)
CARBON_SOURCE_METABOLITE = "asn-L"  # Extracted from EX_asn-L(e)

# Block other organic carbon sources because medium_type is "minimal"
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# Oxygen availability extracted from experimental plan ("aerobic")
OXYGEN_AVAILABILITY = "aerobic"

# No explicit oxygen uptake rate provided; default for aerobic conditions used
OXYGEN_UPTAKE_RATE = 18.5  # mmol/gDW/h (standard aerobic default)

# Exchange reaction ID for oxygen (model default)
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# No forced zero-flux reactions specified in the plan
FORCED_ZERO_FLUX_REACTIONS = []

# No custom reaction bounds specified in the plan
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# No NGAM provided in the plan -> use model default (None indicates no override)
NGAM_VALUE = None

# NGAM reaction identifier (typical for E. coli)
NGAM_REACTION_ID = "ATPM"

# GAM informational only (not provided; keep None to use model embedded GAM)
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# Medium specified in plan as "minimal"
MEDIUM_TYPE = "minimal"

# Allow inorganic exchanges (NH4, PO4, SO4, etc.) for minimal medium
ALLOW_INORGANIC_EXCHANGES = True

# No additional required supplements specified
REQUIRED_SUPPLEMENTS = []

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================

# Validate carbon source existence in the model before running analysis
VALIDATE_CARBON_SOURCE = True

# Validate oxygen exchange existence in the model
VALIDATE_OXYGEN_EXCHANGE = True

# Do not report all exchange fluxes by default (keeps output concise)
REPORT_EXCHANGE_FLUXES = False

# Debug mode off by default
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

# GLUCOSE_UPTAKE_RATES retained as a sensitivity vector.
# Adjusted to include higher uptake values appropriate to amino-acid carbon sources.
GLUCOSE_UPTAKE_RATES = [10, 15, 20, 25, 30]  # mmol/gDW/h (sensitivity points; includes amino-acid-relevant rates)

# Oxygen availability rates to test (default set suitable for aerobic analysis)
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]  # mmol/gDW/h

# Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001  # mmol/gDW/h

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================

# Default test genes (no gene knockout list provided in the plan)
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================

# Key reactions updated to include the iJO1366 biomass reaction and asn-L exchange
KEY_REACTIONS = [
    'BIOMASS_Ec_iJO1366_core_53p95M',  # Biomass reaction specified as objective in the plan
    'EX_asn_L_e',                      # Asparagine-L exchange - sole carbon source in this experiment
    'EX_o2_e',                         # Oxygen exchange - electron acceptor for aerobic growth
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
    'growth_vs_glucose': 'Growth Rate vs Carbon Uptake',
    'growth_vs_oxygen': 'Growth Rate vs Oxygen Availability',
    'pathway_distribution': 'Active Reactions by Pathway Category',
    'top_fluxes': 'Top 15 Reaction Fluxes',
    'exchange_fluxes': 'Total Uptake vs Secretion Fluxes',
    'condition_comparison': 'Growth Rate Under Different Conditions'
}

# =============================================================================
# VALIDATION SLOTS
# =============================================================================

# REQUIRED_REACTIONS updated to reflect the experimental carbon source
REQUIRED_REACTIONS = [
    'EX_asn_L_e',  # Asparagine-L exchange - required for the experiment
    'EX_o2_e'      # Oxygen exchange - required for aerobic growth
]

# Baseline growth rate left as provided in template (can be overwritten after WT sim)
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
    
    # Validate carbon and oxygen exchange IDs if requested
    if VALIDATE_CARBON_SOURCE and (not isinstance(CARBON_SOURCE_EXCHANGE, str) or CARBON_SOURCE_EXCHANGE == ""):
        errors.append("CARBON_SOURCE_EXCHANGE must be a non-empty string")
    if VALIDATE_OXYGEN_EXCHANGE and (not isinstance(OXYGEN_EXCHANGE_ID, str) or OXYGEN_EXCHANGE_ID == ""):
        errors.append("OXYGEN_EXCHANGE_ID must be a non-empty string")
    
    # Validate oxygen availability
    if OXYGEN_AVAILABILITY not in ("aerobic", "anaerobic"):
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    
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