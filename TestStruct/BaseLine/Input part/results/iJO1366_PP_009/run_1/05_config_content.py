"""
Phenotype Prediction Analysis Template Configuration
This file contains all configurable slots for the Phenotype Prediction analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Phenotype Prediction template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# Context / inferred user metadata
USER_RESEARCH_FOCUS = "Phenotype Prediction on defined minimal medium with specified carbon source"
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_PRECISION_LEVEL = "standard"  # options: 'standard', 'high', 'low'

# =============================================================================
# CARBON SOURCE SPECIFICATION (PRIMARY PARAMETER)
# =============================================================================

# SLOT: Carbon source to test
# Mapped from experimental plan: carbon source "23dappa[e]" -> assumed exchange ID "EX_23dappa_e"
CARBON_SOURCE_EXCHANGE = "EX_23dappa_e"

# SLOT: Carbon uptake rate
# No specific uptake constraints specified by user; use standard default 10.0 mmol/gDW/h
CARBON_UPTAKE_RATE = 10.0  # standard uptake rate (NOT 1000.0)

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability (from plan: aerobic)
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate (aerobic default from plan: 20.0)
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type (from plan: minimal)
MEDIUM_TYPE = "minimal"

# SLOT: Nitrogen source (standard minimal medium -> ammonia)
NITROGEN_SOURCE = "ammonia"

# SLOT: Inorganic exchanges to open (defaults kept; allowed in minimal medium)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# Plan suggests closing other carbon sources to enforce sole carbon source
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# GROWTH THRESHOLD
# =============================================================================

# SLOT: Growth threshold (recommended in plan: 0.01 h^-1)
GROWTH_THRESHOLD = 0.01

# =============================================================================
# GENE KNOCKOUT CONFIGURATION (NEW)
# =============================================================================

# No gene knockouts specified in the experimental plan -> wildtype
GENE_KNOCKOUT_LIST = []

# =============================================================================
# NUTRIENT AVAILABILITY CONFIGURATION (NEW)
# =============================================================================

# No specific nutrient blocks given in plan -> empty dict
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

# Run wildtype baseline for comparison (useful even if no knockouts)
CALCULATE_WILDTYPE_BASELINE = True

# Default: single-condition phenotype prediction (no extended multi-condition scan)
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
# MODEL / SYSTEM PARAMETERS
# NOTE: model location provided in experimental plan: ./downloads/iJO1366.mat
# =============================================================================

MODEL_NAME = "iJO1366"
MODEL_ID = "iJO1366"
MODEL_LOCATION = "./downloads/iJO1366.mat"
OUTPUT_DIR = "./results"
EXPERIMENT_RESULT_FILE = "./results/phenotype_prediction_results.json"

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
    
    # Validate model path format (basic check)
    if not isinstance(MODEL_LOCATION, str) or not MODEL_LOCATION:
        warnings.append("MODEL_LOCATION is empty or not a string")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'metadata': {
            'user_research_focus': USER_RESEARCH_FOCUS,
            'organism': USER_ORGANISM,
            'precision_level': USER_PRECISION_LEVEL,
            'model_name': MODEL_NAME,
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
        'gene_knockouts': GENE_KNOCKOUT_LIST,
        'nutrient_availability': NUTRIENT_AVAILABILITY,
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI,
            'figure_format': FIGURE_FORMAT,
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
    print("=" * 60)
    
    # Metadata
    meta = summary.get('metadata', {})
    print("\nMETADATA:")
    for k, v in meta.items():
        print(f"  {k}: {v}")
    
    # Carbon / oxygen / medium
    for section in ['carbon_source', 'oxygen', 'medium']:
        cfg = summary.get(section, {})
        print(f"\n{section.upper()}:")
        if isinstance(cfg, dict):
            for key, value in cfg.items():
                print(f"  {key}: {value}")
        else:
            print(f"  {cfg}")
    
    print(f"\nGROWTH_THRESHOLD: {summary.get('growth_threshold')}")
    print(f"\nGENE_KNOCKOUT_LIST: {summary.get('gene_knockouts')}")
    print(f"\nNUTRIENT_AVAILABILITY: {summary.get('nutrient_availability')}")
    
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