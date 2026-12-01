"""
Constraint-Based Analysis Template Configuration  
This file contains all configurable slots for the Constraint-Based Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT / USER INFO (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================
USER_RESEARCH_FOCUS = "Effect of phosphate availability on E. coli biomass (constraint-based analysis)"
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_PRECISION_LEVEL = "standard"  # options: 'low', 'standard', 'high'

# =============================================================================
# CONSTRAINT SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# SLOT: Constraint parameter being varied
# Purpose: Specifies which parameter is being tested
# Format: String: "GAM", "NGAM", "glucose_uptake", etc.
# Impact: This is the PRIMARY parameter - determines what constraint to vary
# Example: "GAM", "NGAM"
# For this experiment we vary phosphate uptake (EX_pi_e) comparing high vs low availability
CONSTRAINT_PARAMETER = "EX_pi_e"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter (positive magnitudes)
# Format: Positive number with appropriate units (magnitudes for exchange; negation applied at model-binding)
# Impact: Used for comparison with test value
# Example: For phosphate_high use magnitude 10 -> model bound = -10
BASELINE_VALUE = 10.0  # corresponds to phosphate_high (model bound set to -BASELINE_VALUE)

# SLOT: Test value
# Purpose: Modified value for the constraint parameter
# Format: Positive number (magnitude)
# Impact: The value to test against baseline
# Example: For phosphate_low use magnitude 0.1 -> model bound = -0.1
TEST_VALUE = 0.1  # corresponds to phosphate_low (model bound set to -TEST_VALUE)

# SLOT: Expected effect direction
# Purpose: Predicted direction of change
# Format: String: "increase", "decrease", "no_change"
# Impact: For validation/comparison purposes
# Expected: lowering phosphate reduces biomass
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
GAM_VALUE = None  # Not modified in this experiment

# SLOT: NGAM value (if constraint is NGAM)
NGAM_VALUE = None  # Not modified in this experiment

# SLOT: Phosphate (EX_pi_e) baseline/test magnitudes (positive numbers; apply negation when setting exchange LB)
PHOSPHATE_BASELINE = None  # Set to BASELINE_VALUE if CONSTRAINT_PARAMETER == "EX_pi_e"
PHOSPHATE_TEST = None      # Set to TEST_VALUE if CONSTRAINT_PARAMETER == "EX_pi_e"

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# SLOT: Carbon source exchange reaction
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate (magnitude)
CARBON_UPTAKE_RATE = 10.0  # corresponds to model lower bound = -10

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate (magnitude)
OXYGEN_UPTAKE_RATE = 20.0  # corresponds to model lower bound = -20

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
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

# Growth analysis across many carbons is not the primary focus here
PERFORM_GROWTH_ANALYSIS = False

# Environmental pH/temperature analyses not required in this focused experiment
PERFORM_ENVIRONMENTAL_ANALYSIS = False

# Perform essentiality scans to identify phosphate-sensitive essentials under each phosphate condition
PERFORM_ESSENTIALITY_ANALYSIS = True

# Visualizations useful for reporting
CREATE_VISUALIZATIONS = True

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

# Model file format - explicit since a .mat file is provided
MODEL_FORMAT = "mat"

PREPROCESS_MODEL = False
REMOVE_BLOCKED_REACTIONS = False

# Objective reaction provided by the user
SET_OBJECTIVE = "Biomass_Ecoli_core"

# Local model file path (as provided in plan)
MODEL_LOCATION = "./downloads/e_coli_core.mat"
MODEL_NAME = "E_coli_Core"
MODEL_ID = "e_coli_core"

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

REQUIRED_REACTIONS = [
    "EX_glc__D_e", "EX_o2_e", "EX_pi_e", "Biomass_Ecoli_core"
]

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

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER"""
    global GAM_VALUE, NGAM_VALUE, PHOSPHATE_BASELINE, PHOSPHATE_TEST
    
    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER in ("EX_pi_e", "phosphate_uptake", "phosphate"):
        # Store magnitudes; when applying to model, set lower bound to -magnitude
        PHOSPHATE_BASELINE = BASELINE_VALUE
        PHOSPHATE_TEST = TEST_VALUE
    # Add more constraint types as needed

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []
    
    # Check constraint parameters
    if not CONSTRAINT_PARAMETER:
        errors.append("CONSTRAINT_PARAMETER cannot be empty")
    
    if BASELINE_VALUE <= 0:
        errors.append("BASELINE_VALUE must be positive")
    
    if TEST_VALUE <= 0:
        errors.append("TEST_VALUE must be positive")
    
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
    
    # Check model location and objective
    if not MODEL_LOCATION:
        warnings.append("MODEL_LOCATION is empty; ensure model file path is provided")
    if not SET_OBJECTIVE:
        warnings.append("SET_OBJECTIVE is not set; model default objective will be used")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'context': {
            'research_focus': USER_RESEARCH_FOCUS,
            'organism': USER_ORGANISM,
            'precision': USER_PRECISION_LEVEL
        },
        'constraint': {
            'parameter': CONSTRAINT_PARAMETER,
            'baseline_value_magnitude': BASELINE_VALUE,
            'test_value_magnitude': TEST_VALUE,
            'expected_direction': EXPECTED_EFFECT_DIRECTION,
            'gam_value': GAM_VALUE,
            'ngam_value': NGAM_VALUE,
            'phosphate_baseline_magnitude': PHOSPHATE_BASELINE,
            'phosphate_test_magnitude': PHOSPHATE_TEST
        },
        'carbon_source': {
            'exchange_id': CARBON_SOURCE_EXCHANGE,
            'uptake_rate_magnitude': CARBON_UPTAKE_RATE
        },
        'oxygen': {
            'availability': OXYGEN_AVAILABILITY,
            'uptake_rate_magnitude': OXYGEN_UPTAKE_RATE
        },
        'medium': {
            'type': MEDIUM_TYPE,
            'block_alternative_carbons': BLOCK_ALTERNATIVE_CARBON_SOURCES,
            'inorganic_exchanges_count': len(INORGANIC_EXCHANGES)
        },
        'model': {
            'model_name': MODEL_NAME,
            'model_id': MODEL_ID,
            'model_location': MODEL_LOCATION,
            'model_format': MODEL_FORMAT,
            'objective': SET_OBJECTIVE
        },
        'analysis_flags': {
            'perform_fba': PERFORM_FBA,
            'perform_essentiality_analysis': PERFORM_ESSENTIALITY_ANALYSIS,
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
    print("=" * 60)
    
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