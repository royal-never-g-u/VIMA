"""
Constraint-Based Analysis Template Configuration  
This file contains all configurable slots for the Constraint-Based Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT / USER METADATA (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================

# USER research focus inferred from plan
USER_RESEARCH_FOCUS = "Constraint-Based Analysis"

# USER organism (from plan)
USER_ORGANISM = "Saccharomyces cerevisiae BY4741"

# Precision / scope level for analyses (inferred)
USER_PRECISION_LEVEL = "strain-level"

# =============================================================================
# CONSTRAINT SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# SLOT: Constraint parameter being varied
# Purpose: Specifies which parameter is being tested
# Format: String: "GAM", "NGAM", "glucose_uptake", etc.
# Impact: This is the PRIMARY parameter - determines what constraint to vary
# Based on the plan: testing simultaneous reductions in multiple nutrient uptakes
CONSTRAINT_PARAMETER = "multiple_nutrient_uptake"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter
# For multi-nutrient experiments this represents the baseline factor (1.0 = baseline/non-limiting)
BASELINE_VALUE = 1.0

# SLOT: Test value
# Purpose: Modified value for the constraint parameter
# For multi-nutrient experiments this represents a fractional reduction (e.g., 0.5 = 50% uptake)
# The plan suggested stepwise reductions; default single test set to 50% unless user provides schedule
TEST_VALUE = 0.5

# SLOT: Expected effect direction
# Purpose: Predicted direction of change
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
GAM_VALUE = None  # Not applicable for the current CONSTRAINT_PARAMETER

# SLOT: NGAM value (if constraint is NGAM)
NGAM_VALUE = None  # Not applicable for the current CONSTRAINT_PARAMETER

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# SLOT: Carbon source exchange reaction
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate (positive number representing absolute uptake limit)
# Plan suggested: EX_glc__D_e = -10 mmol/gDW/h → set uptake rate = 10
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# From plan: aerobic
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Plan suggested: EX_o2_e = -20 mmol/gDW/h (or leave unconstrained). We set default to 20.
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open (from plan suggestions)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# OUTPUT CONFIGURATION
# =============================================================================

FIGURE_SIZE = (16, 12)
DPI = 300

# =============================================================================
# ANALYSIS PARAMETERS (ADDED FOR COMPREHENSIVE ANALYSIS)
# =============================================================================

ESSENTIALITY_THRESHOLD = 0.01

CARBON_SOURCES = ["Glucose", "Fructose", "Acetate", "Succinate"]

CARBON_EXCHANGE_MAPPING = {
    "Glucose": "EX_glc__D_e",
    "Fructose": "EX_fru_e",
    "Acetate": "EX_ac_e",
    "Succinate": "EX_succ_e"
}

ENVIRONMENTAL_CONDITIONS = ["aerobic", "anaerobic"]

PH_CONDITIONS = {
    "pH_5": 5.0,
    "pH_7": 7.0,
    "pH_9": 9.0
}

TEMPERATURE_CONDITIONS = {
    "20C": 20,
    "37C": 37,
    "45C": 45
}

CENTRAL_REACTIONS = [
    "PGI", "PFK", "FBA", "TPI", "GAPD", "PGK", "PGM", "ENO", "PYK",
    "CS", "ACONT", "ICDHyr", "AKGDH", "SUCOAS", "SUCDi", "FUM", "MDH"
]

# =============================================================================
# FEATURE FLAGS (ANALYSIS OPTIONS)
# =============================================================================

PERFORM_BASIC_INFO = True
PERFORM_FBA = True

# Plan recommended FVA and reaction/gene essentiality and shadow price analyses:
PERFORM_FVA = True
PERFORM_ESSENTIALITY_ANALYSIS = True

# Growth capability testing is not the primary focus for targeted multi-nutrient constraint analysis
PERFORM_GROWTH_ANALYSIS = False
PERFORM_ENVIRONMENTAL_ANALYSIS = False

CREATE_VISUALIZATIONS = True

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

# Plan requested model Yeast5; Yeast5 unsupported. Recommended alternative: iMM904.
MODEL_FORMAT = "auto"

# Inferred/selected model based on plan recommendations:
MODEL_NAME = "iMM904"      # recommended by agent based on user's request for S. cerevisiae
MODEL_ID = "iMM904"

# Model location left empty; experiment_core.py or user can supply a path or use cobra.io.load_model('iMM904')
MODEL_LOCATION = ""

PREPROCESS_MODEL = False
REMOVE_BLOCKED_REACTIONS = False

# Objective function: user indicated BIOMASS_SC5_notrace (may not exist in iMM904).
# Defer to model default biomass unless user maps biomass explicitly in the follow-up plan.
SET_OBJECTIVE = None

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

REQUIRED_REACTIONS = []  # user to specify required biomass/ATPM reaction IDs if desired

CONTINUE_ON_MISSING_REACTIONS = True
SHOW_MISSING_REACTION_WARNINGS = True

# =============================================================================
# OUTPUT OPTIONS
# =============================================================================

MAX_TOP_REACTIONS = 20
SAVE_INTERMEDIATE_RESULTS = True

COLOR_SCHEME = {
    "carbon_sources": "steelblue",
    "conditions": ["red", "blue"],
    "temperature": "orange",
    "ph": "green"
}

PLOT_LABELS = {
    "main_title": "Constraint-Based Analysis Results",
    "carbon_sources": "Growth Rates on Different Carbon Sources",
    "aerobic_anaerobic": "Aerobic vs Anaerobic Growth",
    "temperature": "Temperature Effects on Growth",
    "ph": "pH Effects on Growth"
}

# =============================================================================
# SYSTEM PARAMETERS (PROVIDED BY experiment_core.py)
# =============================================================================

OUTPUT_DIR = ""
EXPERIMENT_RESULT_FILE = ""
MODEL_FILE = ""  # alias for model path if needed

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER"""
    global GAM_VALUE, NGAM_VALUE

    # For GAM/NGAM-specific constraints, map TEST_VALUE appropriately
    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    # For multi-nutrient uptake constraints, USER code should interpret BASELINE_VALUE/TEST_VALUE
    # as multiplicative factors applied to selected exchange reaction upper/lower bounds.

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []

    # Check constraint parameters
    if not CONSTRAINT_PARAMETER:
        errors.append("CONSTRAINT_PARAMETER cannot be empty")

    if BASELINE_VALUE is None or BASELINE_VALUE <= 0:
        errors.append("BASELINE_VALUE must be positive and non-zero")

    if TEST_VALUE is None or TEST_VALUE <= 0:
        errors.append("TEST_VALUE must be positive and non-zero")

    if EXPECTED_EFFECT_DIRECTION not in ["increase", "decrease", "no_change"]:
        warnings.append("EXPECTED_EFFECT_DIRECTION should be 'increase', 'decrease', or 'no_change'")

    # Check carbon source
    if not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE cannot be empty")

    if CARBON_UPTAKE_RATE <= 0:
        errors.append("CARBON_UPTAKE_RATE must be positive")

    # Check oxygen
    if OXYGEN_AVAILABILITY not in ["aerobic", "anaerobic"]:
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")

    if OXYGEN_UPTAKE_RATE < 0:
        errors.append("OXYGEN_UPTAKE_RATE must be non-negative")

    # Check medium
    if MEDIUM_TYPE not in ["minimal", "rich", "custom"]:
        errors.append("MEDIUM_TYPE must be 'minimal', 'rich', or 'custom'")

    if not INORGANIC_EXCHANGES:
        warnings.append("INORGANIC_EXCHANGES is empty")

    # Model name check (inferred but requires user confirmation)
    if not MODEL_NAME:
        warnings.append("MODEL_NAME is empty; user should confirm a supported model (e.g., 'iMM904')")

    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'context': {
            'research_focus': USER_RESEARCH_FOCUS,
            'organism': USER_ORGANISM,
            'precision_level': USER_PRECISION_LEVEL
        },
        'constraint': {
            'parameter': CONSTRAINT_PARAMETER,
            'baseline_value': BASELINE_VALUE,
            'test_value': TEST_VALUE,
            'expected_direction': EXPECTED_EFFECT_DIRECTION,
            'gam_value': GAM_VALUE,
            'ngam_value': NGAM_VALUE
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
            'block_alternative_carbons': BLOCK_ALTERNATIVE_CARBON_SOURCES,
            'inorganic_exchanges': len(INORGANIC_EXCHANGES)
        },
        'model': {
            'model_name': MODEL_NAME,
            'model_id': MODEL_ID,
            'model_location': MODEL_LOCATION,
            'set_objective': SET_OBJECTIVE
        },
        'features': {
            'perform_fba': PERFORM_FBA,
            'perform_fva': PERFORM_FVA,
            'perform_essentiality': PERFORM_ESSENTIALITY_ANALYSIS,
            'create_visualizations': CREATE_VISUALIZATIONS
        },
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI
        },
        'validation': {
            'errors': errors,
            'warnings': warnings
        }
    }

if __name__ == "__main__":
    # Apply constraint values
    apply_constraint_values()

    summary = get_config_summary()
    print("Constraint-Based Analysis Configuration Summary:")
    print("=" * 80)

    for section, config in summary.items():
        if section != 'validation':
            print(f"\n{section.upper()}:")
            if isinstance(config, dict):
                for key, value in config.items():
                    print(f"  {key}: {value}")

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