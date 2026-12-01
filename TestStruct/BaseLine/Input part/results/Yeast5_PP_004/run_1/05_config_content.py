"""
Phenotype Prediction Analysis Template Configuration
This file contains all configurable slots for the Phenotype Prediction analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Phenotype Prediction template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT / USER METADATA (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================
USER_RESEARCH_FOCUS = "Phenotype Prediction"
USER_ORGANISM = "Saccharomyces cerevisiae BY4741"
USER_PRECISION_LEVEL = "physiological"  # meaning physiologically meaningful threshold (standard)

# Preferred model (from plan): substitute Yeast5 with iMM904
PREFERRED_MODEL = "iMM904"

# =============================================================================
# CARBON SOURCE SPECIFICATION (PRIMARY PARAMETER)
# =============================================================================

# SLOT: Carbon source to test
# Purpose: Specifies the carbon source for phenotype prediction
# Format: Exchange reaction ID string (e.g., "EX_fru_e")
# Impact: This is the PRIMARY parameter - determines which carbon source to test
# Source: Experimental Plan: glucose -> mapped to EX_glc__D_e
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source
# Format: Positive number (mmol/gDW/h)
# Note: Experimental Plan suggested EX_glc__D_e lower bound = -10 -> magnitude = 10
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h (standard realistic uptake for glucose)

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Source: Experimental Plan: aerobic
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Source: Experimental Plan suggested EX_o2_e lower bound = -20 -> magnitude = 20
OXYGEN_UPTAKE_RATE = 20.0  # mmol/gDW/h

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Source: Experimental Plan: minimal
MEDIUM_TYPE = "minimal"

# SLOT: Nitrogen source
# Purpose: Specifies the nitrogen source
# Default/minimal: ammonium
NITROGEN_SOURCE = "ammonia"

# SLOT: Inorganic exchanges to open (defaults appropriate for minimal medium)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# For minimal medium single-carbon testing -> block alternative carbon sources
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# GROWTH THRESHOLD
# =============================================================================

# SLOT: Growth threshold
# Experimental Plan suggested either 1e-6 or 0.01; choose physiologically meaningful default 0.01
GROWTH_THRESHOLD = 0.01  # h^-1; biomass flux above this is considered 'growth'

# =============================================================================
# GENE KNOCKOUT CONFIGURATION (NEW)
# =============================================================================

# SLOT: Gene knockout list
# Source: Experimental Plan: single gene knockout YGL168W
# Format: list of gene IDs
GENE_KNOCKOUT_LIST = ["YGL168W"]

# Knockout implementation notes:
# - Intended as strict single-gene deletion via model GPR rules
# - Implemented by setting associated reactions according to GPR evaluation in runtime code

# =============================================================================
# NUTRIENT AVAILABILITY CONFIGURATION (NEW)
# =============================================================================

# SLOT: Specific nutrients to block/limit
# Source: Experimental Plan: L-arginine absent in minimal medium
# Map L-arginine to exchange reaction EX_arg__L_e (as used in plan)
NUTRIENT_AVAILABILITY = {
    "EX_arg__L_e": False
}

# Note: Carbon source and oxygen are handled separately (CARBON_SOURCE_EXCHANGE, OXYGEN_*)

# Also apply explicit suggested uptake constraints (to be applied by runtime code)
# Suggested uptake bounds from experimental plan (lower bounds expressed as negative uptake limits):
# - EX_glc__D_e: lb = -10.0
# - EX_o2_e: lb = -20.0
# - EX_arg__L_e: lb = 0.0 (disabled)
SUGGESTED_UPTAKE_BOUNDS = {
    "EX_glc__D_e": -10.0,
    "EX_o2_e": -20.0,
    "EX_arg__L_e": 0.0
}

# =============================================================================
# OBJECTIVE / MODEL HANDLING
# =============================================================================

# SLOT: Requested objective reaction name (user requested BIOMASS_SC5_notrace)
OBJECTIVE_REACTION = "BIOMASS_SC5_notrace"
# If OBJECTIVE_REACTION not found in chosen model, fall back to model default biomass reaction
FALLBACK_TO_MODEL_DEFAULT_BIOMASS = True

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

FIGURE_SIZE = (12, 10)
DPI = 300
FIGURE_FORMAT = "png"

# =============================================================================
# PRECISION CONFIGURATION
# =============================================================================

GROWTH_RATE_PRECISION = 6
SUMMARY_PRECISION = 3

# =============================================================================
# ANALYSIS CONFIGURATION
# =============================================================================

# Run wildtype baseline (no knockout) as comparison for knockout effect
CALCULATE_WILDTYPE_BASELINE = True

# Extended analyses disabled by default for fast single-condition phenotype prediction
ENABLE_EXTENDED_ANALYSIS = False

# =============================================================================
# EXTENDED ANALYSIS PARAMETERS (ONLY USED IF ENABLE_EXTENDED_ANALYSIS = True)
# =============================================================================

AEROBIC_OXYGEN_UPTAKE = -20.0
ANAEROBIC_OXYGEN_UPTAKE = 0.0

GLUCOSE_CONCENTRATIONS = [1, 2, 5, 10, 15, 20]
OXYGEN_CONCENTRATIONS = [0, 5, 10, 15, 20, 25]
PHOSPHATE_CONCENTRATIONS = [0.1, 0.5, 1, 2, 5, 10]

HIGH_GLUCOSE_UPTAKE = -20.0
LOW_GLUCOSE_UPTAKE = -5.0

KEY_METABOLITES = ['EX_ac_e', 'EX_etoh_e', 'EX_for_e', 'EX_lac__D_e', 'EX_succ_e']
FLUX_THRESHOLD = 0.01

ENABLE_KM_ANALYSIS = False
ENABLE_STATISTICAL_ANALYSIS = False

COLORS = {
    'aerobic': '#2E8B57',
    'anaerobic': '#DC143C',
    'glucose': '#FF6B6B',
    'oxygen': '#4ECDC4',
    'phosphate': '#45B7D1'
}

REPORT_SECTIONS = ['environmental_conditions', 'nutrient_limitation', 'metabolite_production']

# =============================================================================
# SYSTEM PARAMETERS (DO NOT MODIFY)
# =============================================================================

# These are filled by the system; keep placeholders for system to complete
MODEL_NAME = "{{{{MODEL_NAME}}}}"
MODEL_ID = "{{{{MODEL_ID}}}}"
MODEL_LOCATION = "{{{{MODEL_LOCATION}}}}"
OUTPUT_DIR = "{{{{OUTPUT_DIR}}}}"
EXPERIMENT_RESULT_FILE = "{{{{EXPERIMENT_RESULT_FILE}}}}"

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []
    
    # Check critical parameters
    if not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE cannot be empty")
    
    if CARBON_UPTAKE_RATE <= 0:
        errors.append("CARBON_UPTAKE_RATE must be positive")
    
    if OXYGEN_AVAILABILITY not in ["aerobic", "anaerobic"]:
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    
    if OXYGEN_UPTAKE_RATE < 0:
        errors.append("OXYGEN_UPTAKE_RATE must be non-negative")
    
    if MEDIUM_TYPE not in ["minimal", "rich", "custom"]:
        errors.append("MEDIUM_TYPE must be 'minimal', 'rich', or 'custom'")
    
    if GROWTH_THRESHOLD <= 0:
        errors.append("GROWTH_THRESHOLD must be positive")
    
    if not INORGANIC_EXCHANGES:
        warnings.append("INORGANIC_EXCHANGES is empty - may cause medium issues")
    
    # Check if figure size is valid
    if len(FIGURE_SIZE) != 2 or FIGURE_SIZE[0] <= 0 or FIGURE_SIZE[1] <= 0:
        errors.append("FIGURE_SIZE must be a tuple of two positive numbers")
    
    # Check if DPI is positive
    if DPI <= 0:
        errors.append("DPI must be positive")
    
    # Validate gene knockout list format
    if not isinstance(GENE_KNOCKOUT_LIST, list):
        errors.append("GENE_KNOCKOUT_LIST must be a list")
    
    # Validate nutrient availability mapping keys/values
    if not isinstance(NUTRIENT_AVAILABILITY, dict):
        errors.append("NUTRIENT_AVAILABILITY must be a dict")
    else:
        for k, v in NUTRIENT_AVAILABILITY.items():
            if not isinstance(k, str):
                errors.append("NUTRIENT_AVAILABILITY keys must be exchange ID strings")
            if not (isinstance(v, bool) or isinstance(v, (int, float))):
                errors.append("NUTRIENT_AVAILABILITY values must be bool or numeric limits")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'user': {
            'research_focus': USER_RESEARCH_FOCUS,
            'organism': USER_ORGANISM,
            'precision_level': USER_PRECISION_LEVEL,
            'preferred_model': PREFERRED_MODEL
        },
        'carbon_source': {
            'exchange_id': CARBON_SOURCE_EXCHANGE,
            'uptake_rate': CARBON_UPTAKE_RATE
        },
        'oxygen': {
            'availability': OXYGEN_AVAILABILITY,
            'uptake_rate': OXYGEN_UPTAKE_RATE
        },
        'medium': {
            'type': MEDIUM_TYPE,
            'nitrogen_source': NITROGEN_SOURCE,
            'block_alternative_carbons': BLOCK_ALTERNATIVE_CARBON_SOURCES,
            'inorganic_exchanges': len(INORGANIC_EXCHANGES)
        },
        'gene_knockouts': GENE_KNOCKOUT_LIST,
        'nutrient_availability': NUTRIENT_AVAILABILITY,
        'growth_threshold': GROWTH_THRESHOLD,
        'objective': {
            'requested_objective': OBJECTIVE_REACTION,
            'fallback_to_model_default': FALLBACK_TO_MODEL_DEFAULT_BIOMASS
        },
        'suggested_uptake_bounds': SUGGESTED_UPTAKE_BOUNDS,
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI,
            'format': FIGURE_FORMAT
        },
        'validation': {
            'errors': errors,
            'warnings': warnings
        }
    }

if __name__ == "__main__":
    # Print configuration summary when run directly
    summary = get_config_summary()
    print("Phenotype Prediction Analysis Configuration Summary:")
    print("=" * 60)
    
    for section, config in summary.items():
        if section != 'validation':
            print(f"\n{section.upper()}:")
            if isinstance(config, dict):
                for key, value in config.items():
                    print(f"  {key}: {value}")
            else:
                print(f"  {config}")
    
    errors = summary['validation']['errors']
    warnings = summary['validation']['warnings']
    
    if errors:
        print(f"\nVALIDATION ERRORS:")
        for error in errors:
            print(f"  ❌ {error}")
    
    if warnings:
        print(f"\nVALIDATION WARNINGS:")
        for warning in warnings:
            print(f"  ⚠️  {warning}")
    
    if not errors:
        print(f"\n✅ Configuration is valid!")