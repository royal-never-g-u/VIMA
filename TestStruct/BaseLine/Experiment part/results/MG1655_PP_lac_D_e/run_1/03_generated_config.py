"""
Phenotype Prediction Analysis Template Configuration
This file contains all configurable slots for the Phenotype Prediction analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Phenotype Prediction template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT / USER / MODEL INFO (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================
USER_RESEARCH_FOCUS = "phenotype_prediction"
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_PRECISION_LEVEL = "standard"

# Model and file locations (local model provided by user)
MODEL_NAME = "iAF1260"
MODEL_ID = "iAF1260"
MODEL_LOCATION = "./downloads/iAF1260.mat"
OUTPUT_DIR = "./results"
EXPERIMENT_RESULT_FILE = "./results/iAF1260_phenotype_prediction.json"

# Analysis meta
OPTIMIZATION_METHOD = "FBA"
OBJECTIVE_FUNCTION = "Ec_biomass_iAF1260_core_59p81M"

# =============================================================================
# CARBON SOURCE SPECIFICATION (PRIMARY PARAMETER)
# =============================================================================

# SLOT: Carbon source to test
# Provided: D-lactate -> map to EX_lac__D_e
CARBON_SOURCE_EXCHANGE = "EX_lac__D_e"

# SLOT: Carbon uptake rate
# Provided: EX_lac_D(e): unlimited -> per rules use default 10.0 (not 1000.0)
CARBON_UPTAKE_RATE = 10.0  # Unlimited -> use standard realistic uptake

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# Provided: aerobic
OXYGEN_AVAILABILITY = "aerobic"

# Default for aerobic per template
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# Provided: minimal
MEDIUM_TYPE = "minimal"

# Provided/assumed: standard minimal medium uses ammonia as nitrogen source
NITROGEN_SOURCE = "ammonia"

# Inorganic exchanges to open (defaults preserved)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# For single carbon-source phenotype testing on minimal medium, block alternatives
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# GROWTH THRESHOLD
# =============================================================================

# Provided: 0.01 1/hr
GROWTH_THRESHOLD = 0.01

# =============================================================================
# GENE KNOCKOUT CONFIGURATION (NEW)
# =============================================================================

# No gene knockouts specified in the experimental plan -> wildtype
GENE_KNOCKOUT_LIST = []

# =============================================================================
# NUTRIENT AVAILABILITY CONFIGURATION (NEW)
# =============================================================================

# No nutrient blocks specified in the plan (biotin etc.) -> empty dict
NUTRIENT_AVAILABILITY = {}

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

# For phenotype prediction of single condition, calculate wildtype baseline True
CALCULATE_WILDTYPE_BASELINE = True

# Extended analysis not required for this single-condition test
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
# VALIDATION / HELPER FUNCTIONS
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
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'model': {
            'model_name': MODEL_NAME,
            'model_id': MODEL_ID,
            'model_location': MODEL_LOCATION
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
        'growth_threshold': GROWTH_THRESHOLD,
        'objective': {
            'method': OPTIMIZATION_METHOD,
            'objective_function': OBJECTIVE_FUNCTION
        },
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI,
            'format': FIGURE_FORMAT,
            'result_file': EXPERIMENT_RESULT_FILE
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
    print("=" * 70)
    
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