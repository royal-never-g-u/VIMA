"""
Constraint-Based Analysis Template Configuration  
This file contains all configurable slots for the Constraint-Based Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================
# User research focus and organism inferred from the Experimental Plan
USER_RESEARCH_FOCUS = "Effects of oxygen availability on metabolic flux distribution"
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_PRECISION_LEVEL = "standard"

# =============================================================================
# CONSTRAINT SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# SLOT: Constraint parameter being varied
# Purpose: Specifies which parameter is being tested
# Format: String: "GAM", "NGAM", "glucose_uptake", "oxygen_uptake", etc.
# Impact: This is the PRIMARY parameter - determines what constraint to vary
# Based on the experimental plan: varying oxygen availability / oxygen uptake
CONSTRAINT_PARAMETER = "oxygen_uptake"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter
# Format: Positive number with appropriate units (mmol/gDW/h)
# For oxygen uptake baseline (moderate oxygen) -> 20 mmol/gDW/h
BASELINE_VALUE = 20.0

# SLOT: Test value
# Purpose: Modified value for the constraint parameter
# Format: Positive number
# For oxygen uptake test (minimal oxygen) -> 1 mmol/gDW/h
TEST_VALUE = 1.0

# SLOT: Expected effect direction
# Purpose: Predicted direction of change
# For reduced oxygen we expect a decrease in growth rate
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
GAM_VALUE = None  # Use model defaults unless specified

# SLOT: NGAM value (if constraint is NGAM)
NGAM_VALUE = None  # Use model defaults unless specified

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# SLOT: Carbon source exchange reaction
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"  # minimal medium with glucose

# SLOT: Carbon uptake rate
# Experimental plan recommends -10 mmol/gDW/h -> use positive magnitude
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Default environment for baseline tests is aerobic (baseline = moderate oxygen)
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Baseline set to BASELINE_VALUE initially; apply_constraint_values may change to TEST_VALUE
OXYGEN_UPTAKE_RATE = BASELINE_VALUE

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
# Disable broad growth capability analysis to focus on oxygen constraint testing
PERFORM_GROWTH_ANALYSIS = False
PERFORM_ENVIRONMENTAL_ANALYSIS = False
PERFORM_ESSENTIALITY_ANALYSIS = False
CREATE_VISUALIZATIONS = True

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

MODEL_FORMAT = "mat"  # plan references ./downloads/iJO1366.mat
PREPROCESS_MODEL = False
REMOVE_BLOCKED_REACTIONS = False

# SLOT: Objective function to set
# Plan provided: BIOMASS_Ec_iJO1366_core_53p95M (user to confirm existence)
SET_OBJECTIVE = "BIOMASS_Ec_iJO1366_core_53p95M"

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

REQUIRED_REACTIONS = [
    "BIOMASS_Ec_iJO1366_core_53p95M",
    "EX_glc__D_e",
    "EX_o2_e"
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
MODEL_NAME = ""
MODEL_ID = ""
MODEL_LOCATION = ""

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER"""
    global GAM_VALUE, NGAM_VALUE, OXYGEN_UPTAKE_RATE, CARBON_UPTAKE_RATE, OXYGEN_AVAILABILITY
    
    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER in ["oxygen_uptake", "oxygen_availability"]:
        # Set oxygen uptake rate to the TEST_VALUE (magnitude in mmol/gDW/h)
        OXYGEN_UPTAKE_RATE = float(TEST_VALUE)
        # If test value corresponds to near-anaerobic, reflect availability label
        if TEST_VALUE <= 1.0:
            OXYGEN_AVAILABILITY = "anaerobic"
        else:
            OXYGEN_AVAILABILITY = "aerobic"
    elif CONSTRAINT_PARAMETER == "glucose_uptake":
        CARBON_UPTAKE_RATE = float(TEST_VALUE)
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
    
    # Check model format
    if MODEL_FORMAT not in ["auto", "sbml", "json", "mat"]:
        warnings.append("MODEL_FORMAT is not one of ['auto','sbml','json','mat']")
    
    # Check required reactions format
    if not isinstance(REQUIRED_REACTIONS, list):
        errors.append("REQUIRED_REACTIONS must be a list of reaction IDs")
    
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
            'format': MODEL_FORMAT,
            'set_objective': SET_OBJECTIVE,
            'required_reactions': REQUIRED_REACTIONS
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
    # Apply constraint values (this will set oxygen uptake to TEST_VALUE for the test scenario)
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