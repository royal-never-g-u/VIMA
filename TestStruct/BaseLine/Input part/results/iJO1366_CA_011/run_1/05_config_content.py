"""
Constraint-Based Analysis Template Configuration  
This file contains all configurable slots for the Constraint-Based Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONSTRAINT SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# SLOT: Constraint parameter being varied
# Purpose: Specifies which parameter is being tested
# Chosen based on Experimental Plan: oxygen availability (oxygen_unlimited vs oxygen_limited)
CONSTRAINT_PARAMETER = "oxygen_availability"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter
# For oxygen_unlimited the plan uses EX_o2_e lower bound = -1000 (effectively unlimited).
# Represented here as positive uptake magnitude.
BASELINE_VALUE = 1000.0

# SLOT: Test value
# Purpose: Modified value for the constraint parameter
# Test condition chosen in the plan: EX_o2_e lower bound = -5 mmol/gDW/hr (moderate limitation).
TEST_VALUE = 5.0

# SLOT: Expected effect direction
# Predicted direction of change in biomass under oxygen limitation (plan expects decrease)
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
# Not varied in this experiment (using model defaults)
GAM_VALUE = None

# SLOT: NGAM value (if constraint is NGAM)
# Not varied in this experiment (using model defaults)
NGAM_VALUE = None

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# SLOT: Carbon source exchange reaction
# From plan: use glucose
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate
# From plan: glucose uptake lower bound = -10 mmol/gDW/hr -> uptake magnitude = 10
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Baseline is aerobic (oxygen_unlimited). Test will lower O2 uptake to TEST_VALUE.
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Baseline uptake magnitude corresponding to -1000 lower bound in the plan
# Typical workflow: set to BASELINE_VALUE for baseline, then override to TEST_VALUE for oxygen_limited runs.
OXYGEN_UPTAKE_RATE = BASELINE_VALUE

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# From plan: minimal medium (M9-like)
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
# From plan: open essential inorganic exchanges to large negative bounds
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# From plan: keep other carbon sources closed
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

# Keep a small list of additional carbon sources for optional analyses
CARBON_SOURCES = ["Glucose", "Fructose", "Acetate", "Succinate"]

CARBON_EXCHANGE_MAPPING = {
    "Glucose": "EX_glc__D_e",
    "Fructose": "EX_fru_e",
    "Acetate": "EX_ac_e",
    "Succinate": "EX_succ_e"
}

# Environmental conditions to test: using explicit labels from plan
ENVIRONMENTAL_CONDITIONS = ["oxygen_unlimited", "oxygen_limited"]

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

# Growth analysis across many carbon sources is not primary for this experiment
PERFORM_GROWTH_ANALYSIS = False

# pH/temperature environmental testing not primary here
PERFORM_ENVIRONMENTAL_ANALYSIS = False

# Reaction essentiality analysis optional (disable by default)
PERFORM_ESSENTIALITY_ANALYSIS = False

# Enable visualizations as per plan's recommendation
CREATE_VISUALIZATIONS = True

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

# From plan: local model file './downloads/iJO1366.mat', iJO1366 model
MODEL_FORMAT = "mat"
PREPROCESS_MODEL = False
REMOVE_BLOCKED_REACTIONS = False

# Set objective to the iJO1366 biomass reaction recommended in the plan
SET_OBJECTIVE = "BIOMASS_Ec_iJO1366_core_53p95M"

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

REQUIRED_REACTIONS = [
    "EX_glc__D_e", "EX_o2_e", "ATPM", "BIOMASS_Ec_iJO1366_core_53p95M"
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
    "aerobic_anaerobic": "Oxygen Supply Effects on Growth",
    "temperature": "Temperature Effects on Growth",
    "ph": "pH Effects on Growth"
}

# =============================================================================
# SYSTEM PARAMETERS (PROVIDED BY experiment_core.py)
# =============================================================================

OUTPUT_DIR = ""
EXPERIMENT_RESULT_FILE = ""
MODEL_NAME = "iJO1366"
MODEL_ID = "iJO1366"
MODEL_LOCATION = "./downloads/iJO1366.mat"

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER"""
    global GAM_VALUE, NGAM_VALUE, OXYGEN_UPTAKE_RATE
    
    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "oxygen_availability":
        # Set oxygen uptake rate to baseline by default; callers may override to TEST_VALUE
        OXYGEN_UPTAKE_RATE = BASELINE_VALUE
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
    
    # Model file/location checks (lightweight)
    if MODEL_FORMAT not in ["auto", "sbml", "json", "mat"]:
        warnings.append("MODEL_FORMAT is unusual; expected one of 'auto', 'sbml', 'json', 'mat'")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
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
            'uptake_rate': OXYGEN_UPTAKE_RATE,
            'baseline_lower_bound_repr': f"-{BASELINE_VALUE}",
            'test_lower_bound_repr': f"-{TEST_VALUE}"
        },
        'medium': {
            'type': MEDIUM_TYPE,
            'block_alternative_carbons': BLOCK_ALTERNATIVE_CARBON_SOURCES,
            'inorganic_exchanges': len(INORGANIC_EXCHANGES)
        },
        'model': {
            'name': MODEL_NAME,
            'location': MODEL_LOCATION,
            'format': MODEL_FORMAT,
            'objective': SET_OBJECTIVE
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