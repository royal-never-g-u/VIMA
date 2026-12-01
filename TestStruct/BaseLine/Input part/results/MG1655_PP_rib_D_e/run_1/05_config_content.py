"""
Phenotype Prediction Analysis Template Configuration
This file contains all configurable slots for the Phenotype Prediction analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Phenotype Prediction template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CARBON SOURCE SPECIFICATION (PRIMARY PARAMETER)
# =============================================================================

# SLOT: Carbon source to test
# Purpose: Specifies the carbon source for phenotype prediction
# Format: Exchange reaction ID string (e.g., "EX_fru_e")
# Impact: This is the PRIMARY parameter - determines which carbon source to test
# Example: "EX_fru_e" for fructose, "EX_gal_e" for galactose
# From experimental plan: user-specified exchange "EX_rib_D(e)" -> normalized to "EX_rib_D_e"
CARBON_SOURCE_EXCHANGE = "EX_rib_D_e"

# SLOT: Carbon uptake rate (positive magnitude)
# Purpose: Maximum uptake rate for carbon source (report as positive magnitude)
# Note: Experimental plan requests "unlimited" with exchange lower_bound = -1000.0.
#       To remain compatible with this template's positive-uptake convention,
#       set CARBON_UPTAKE_RATE to 1000.0 (magnitude) and specify explicit
#       exchange lower_bound in EXCHANGE_LOWER_BOUNDS below.
CARBON_UPTAKE_RATE = 1000.0  # magnitude (mmol/gDW/h); user requested unlimited -> lower_bound -1000.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
# From experimental plan: aerobic
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate (positive magnitude)
# Purpose: Maximum uptake rate for oxygen (if aerobic)
# From experimental plan: recommended bound -20.0 (use magnitude 20.0 here)
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# From experimental plan: minimal
MEDIUM_TYPE = "minimal"

# SLOT: Nitrogen source
# Purpose: Specifies the nitrogen source
# From experimental plan (standard minimal): ammonia
NITROGEN_SOURCE = "ammonia"

# SLOT: Inorganic exchanges to open
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# Purpose: Enforce D-ribose as sole carbon source in minimal medium
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# GROWTH THRESHOLD
# =============================================================================

# From experimental plan: viability growth threshold 0.01 1/hr
GROWTH_THRESHOLD = 0.01

# =============================================================================
# GENE KNOCKOUT CONFIGURATION (NEW)
# =============================================================================

# No gene knockouts specified in plan (wildtype)
GENE_KNOCKOUT_LIST = []

# =============================================================================
# NUTRIENT AVAILABILITY CONFIGURATION (NEW)
# =============================================================================

# No specific nutrient blocks mentioned in plan
NUTRIENT_AVAILABILITY = {}

# =============================================================================
# MODEL / OBJECTIVE SPECIFIC SETTINGS
# =============================================================================

# Biomass reaction to use as objective (from plan)
BIOMASS_REACTION = "Ec_biomass_iAF1260_core_59p81M"

# Explicit per-exchange lower bounds (use negative values for uptake)
# This preserves the plan's explicit instructions for exchange bounds.
# NOTE: Do not include nutrients here that should be handled via NUTRIENT_AVAILABILITY.
EXCHANGE_LOWER_BOUNDS = {
    # D-ribose: plan requested "unlimited" -> set lower bound to -1000.0
    "EX_rib_D_e": -1000.0,
    # Oxygen: plan recommended -20.0 mmol/gDW/h
    "EX_o2_e": -20.0
}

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

CALCULATE_WILDTYPE_BASELINE = True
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

# These are filled by the system, not by LLM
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
    
    # Warn if exchange lower bounds contain keys for carbon/oxygen (informational)
    if "EX_rib_D_e" in EXCHANGE_LOWER_BOUNDS and EXCHANGE_LOWER_BOUNDS["EX_rib_D_e"] >= 0:
        warnings.append("EX_rib_D_e lower bound is non-negative; expected negative for uptake")
    if "EX_o2_e" in EXCHANGE_LOWER_BOUNDS and EXCHANGE_LOWER_BOUNDS["EX_o2_e"] >= 0:
        warnings.append("EX_o2_e lower bound is non-negative; expected negative for uptake")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'carbon_source': {
            'exchange_id': CARBON_SOURCE_EXCHANGE,
            'uptake_rate_magnitude': CARBON_UPTAKE_RATE,
            'exchange_lower_bound': EXCHANGE_LOWER_BOUNDS.get(CARBON_SOURCE_EXCHANGE)
        },
        'oxygen': {
            'availability': OXYGEN_AVAILABILITY,
            'uptake_rate_magnitude': OXYGEN_UPTAKE_RATE,
            'exchange_lower_bound': EXCHANGE_LOWER_BOUNDS.get("EX_o2_e")
        },
        'medium': {
            'type': MEDIUM_TYPE,
            'nitrogen_source': NITROGEN_SOURCE,
            'block_alternative_carbons': BLOCK_ALTERNATIVE_CARBON_SOURCES,
            'inorganic_exchanges': len(INORGANIC_EXCHANGES)
        },
        'growth_threshold': GROWTH_THRESHOLD,
        'biomass_reaction': BIOMASS_REACTION,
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