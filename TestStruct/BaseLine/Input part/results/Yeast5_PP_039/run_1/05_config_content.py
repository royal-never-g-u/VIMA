"""
Phenotype Prediction Analysis Template Configuration
This file contains all configurable slots for the Phenotype Prediction analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Phenotype Prediction template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================
USER_RESEARCH_FOCUS = "Phenotype Prediction"
USER_ORGANISM = "Saccharomyces cerevisiae BY4741"
USER_PRECISION_LEVEL = "standard"

# Preferred supported model (user requested Yeast5 which is unsupported;
# agent selected iMM904 as the recommended substitute)
MODEL_NAME = "iMM904"
MODEL_ID = "iMM904"
MODEL_LOCATION = ""  # set to filepath/URL when available
OUTPUT_DIR = "./results"
EXPERIMENT_RESULT_FILE = "phenotype_prediction_results.json"

# Recommended objective reaction provided by user (may be auto-detected if not present)
OBJECTIVE_REACTION = "BIOMASS_SC5_notrace"
AUTODETECT_OBJECTIVE = True  # if True, agent will search model for appropriate biomass reaction

# =============================================================================
# CARBON SOURCE SPECIFICATION (PRIMARY PARAMETER)
# =============================================================================

# SLOT: Carbon source to test
# User specified glucose -> mapped to BiGG exchange ID
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate (positive value, mmol/gDW/h)
# User proposed default glucose uptake; using standard 10.0 as per guidance
CARBON_UPTAKE_RATE = 10.0  # standard uptake rate (NOT 1000.0)

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability (user: aerobic)
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate (positive value)
# Using standard aerobic default 20.0 (agent will convert to negative bound when applying to model)
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type (user: minimal)
MEDIUM_TYPE = "minimal"

# SLOT: Nitrogen source (standard minimal medium assumption)
NITROGEN_SOURCE = "ammonia"

# SLOT: Inorganic exchanges to open (standard minimal inorganic set)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources for single-carbon testing (True for minimal)
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# GROWTH THRESHOLD
# =============================================================================

# SLOT: Growth threshold (user asked to confirm; using standard 0.01)
GROWTH_THRESHOLD = 0.01

# =============================================================================
# GENE KNOCKOUT CONFIGURATION (NEW - EXTRACTED)
# =============================================================================

# SLOT: Gene knockout list
# User-specified knockout: YDL048C
GENE_KNOCKOUT_LIST = ["YDL048C"]

# =============================================================================
# NUTRIENT AVAILABILITY CONFIGURATION (NEW - EXTRACTED)
# =============================================================================

# SLOT: Specific nutrients to block/limit
# User specified minimal medium lacking L-histidine -> block histidine exchange
# Standard BiGG-style exchange ID used for L-histidine: "EX_his__L_e"
NUTRIENT_AVAILABILITY = {
    "EX_his__L_e": False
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

# Run wildtype baseline in addition to knockout (useful to compare effect of YDL048C)
CALCULATE_WILDTYPE_BASELINE = True

# Default: single-condition phenotype prediction (fast)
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
# SYSTEM PARAMETERS (CAN BE OVERRIDDEN BY PIPELINE)
# =============================================================================

# Model selection: using iMM904 as substitute for requested Yeast5
# MODEL_NAME and MODEL_ID set above in CONTEXT
# MODEL_LOCATION left blank for pipeline to populate if needed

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
    
    # Validate nutrient availability dict
    if not isinstance(NUTRIENT_AVAILABILITY, dict):
        errors.append("NUTRIENT_AVAILABILITY must be a dict")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'context': {
            'research_focus': USER_RESEARCH_FOCUS,
            'organism': USER_ORGANISM,
            'model_name': MODEL_NAME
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
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI,
            'format': FIGURE_FORMAT,
            'result_file': EXPERIMENT_RESULT_FILE
        },
        'analysis': {
            'calculate_wildtype_baseline': CALCULATE_WILDTYPE_BASELINE,
            'enable_extended_analysis': ENABLE_EXTENDED_ANALYSIS,
            'objective_reaction': OBJECTIVE_REACTION,
            'autodetect_objective': AUTODETECT_OBJECTIVE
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