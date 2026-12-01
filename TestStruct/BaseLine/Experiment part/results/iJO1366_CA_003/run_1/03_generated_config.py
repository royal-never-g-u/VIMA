"""
Constraint-Based Analysis Template Configuration  
This file contains all configurable slots for the Constraint-Based Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT / USER METADATA (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================

# Research focus inferred from user request
USER_RESEARCH_FOCUS = "constraint_effect on carbon_source (glucose vs succinate)"

# Organism under study
USER_ORGANISM = "Escherichia coli K-12 MG1655"

# Precision level requested by user for numerical outputs
USER_PRECISION_LEVEL = "standard"

# =============================================================================
# CONSTRAINT SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# SLOT: Constraint parameter being varied
# Purpose: Specifies which parameter is being tested
# Format: String: "GAM", "NGAM", "glucose_uptake", "carbon_source", etc.
# Impact: This is the PRIMARY parameter - determines what constraint to vary
CONSTRAINT_PARAMETER = "carbon_source"

# SLOT: Baseline value (numeric placeholder)
# Note: For carbon_source constraint we also provide BASELINE_CARBON (string)
BASELINE_VALUE = 1.0

# SLOT: Test value (numeric placeholder)
# Note: For carbon_source constraint we also provide TEST_CARBON (string)
TEST_VALUE = 1.0

# SLOT: Baseline carbon source name (inferred from request: glucose)
BASELINE_CARBON = "Glucose"

# SLOT: Test carbon source name (inferred from request: succinate)
TEST_CARBON = "Succinate"

# SLOT: Expected effect direction
# Predicted that switching from glucose -> succinate on minimal aerobic medium will decrease biomass
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# (GAM/NGAM left as None unless those constraints are used)
# =============================================================================

GAM_VALUE = None
NGAM_VALUE = None

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# SLOT: Carbon source exchange reaction (will be set by apply_constraint_values to baseline exchange)
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate (default reasonable uptake)
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

OXYGEN_AVAILABILITY = "aerobic"
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

MEDIUM_TYPE = "minimal"

INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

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

# Enable growth analysis since we are explicitly comparing carbon sources
PERFORM_GROWTH_ANALYSIS = True

PERFORM_ENVIRONMENTAL_ANALYSIS = False
PERFORM_ESSENTIALITY_ANALYSIS = False
CREATE_VISUALIZATIONS = True

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

MODEL_FORMAT = "mat"
PREPROCESS_MODEL = False
REMOVE_BLOCKED_REACTIONS = False

# Use the biomass objective requested by the user
SET_OBJECTIVE = "BIOMASS_Ec_iJO1366_core_53p95M"

# Local file path provided by user
MODEL_LOCATION = "./downloads/iJO1366.mat"
MODEL_NAME = "iJO1366"
MODEL_ID = "iJO1366"

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

REQUIRED_REACTIONS = [
    SET_OBJECTIVE,
    CARBON_EXCHANGE_MAPPING.get("Glucose", "EX_glc__D_e"),
    CARBON_EXCHANGE_MAPPING.get("Succinate", "EX_succ_e")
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
    global GAM_VALUE, NGAM_VALUE, CARBON_SOURCE_EXCHANGE
    global BASELINE_CARBON, TEST_CARBON
    global CARBON_SOURCE_BASELINE_EXCHANGE, CARBON_SOURCE_TEST_EXCHANGE

    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "carbon_source":
        # Map the baseline/test carbon names to exchange reactions
        CARBON_SOURCE_BASELINE_EXCHANGE = CARBON_EXCHANGE_MAPPING.get(BASELINE_CARBON, CARBON_SOURCE_EXCHANGE)
        CARBON_SOURCE_TEST_EXCHANGE = CARBON_EXCHANGE_MAPPING.get(TEST_CARBON, CARBON_EXCHANGE_MAPPING.get("Succinate", "EX_succ_e"))
        # Default currently active CARBON_SOURCE_EXCHANGE is set to baseline
        CARBON_SOURCE_EXCHANGE = CARBON_SOURCE_BASELINE_EXCHANGE
    # Add more constraint types as needed

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []
    
    # Check constraint parameters
    if not CONSTRAINT_PARAMETER:
        errors.append("CONSTRAINT_PARAMETER cannot be empty")
    
    # For numeric constraints, ensure baseline/test are positive.
    # If the constraint parameter is 'carbon_source' we expect BASELINE_CARBON/TEST_CARBON strings,
    # so numeric checks on BASELINE_VALUE/TEST_VALUE are not required.
    if CONSTRAINT_PARAMETER not in ["carbon_source"]:
        try:
            if BASELINE_VALUE is None or BASELINE_VALUE <= 0:
                errors.append("BASELINE_VALUE must be positive")
        except Exception:
            errors.append("BASELINE_VALUE must be a positive number for the selected CONSTRAINT_PARAMETER")
        
        try:
            if TEST_VALUE is None or TEST_VALUE <= 0:
                errors.append("TEST_VALUE must be positive")
        except Exception:
            errors.append("TEST_VALUE must be a positive number for the selected CONSTRAINT_PARAMETER")
    else:
        # For carbon_source constraint, verify baseline/test carbon names are present
        if not isinstance(BASELINE_CARBON, str) or BASELINE_CARBON.strip() == "":
            errors.append("BASELINE_CARBON must be a non-empty string when CONSTRAINT_PARAMETER == 'carbon_source'")
        if not isinstance(TEST_CARBON, str) or TEST_CARBON.strip() == "":
            errors.append("TEST_CARBON must be a non-empty string when CONSTRAINT_PARAMETER == 'carbon_source'")
        # Warn if baseline/test not in mapping
        if BASELINE_CARBON not in CARBON_EXCHANGE_MAPPING:
            warnings.append(f"Baseline carbon '{BASELINE_CARBON}' not found in CARBON_EXCHANGE_MAPPING; using provided CARBON_SOURCE_EXCHANGE")
        if TEST_CARBON not in CARBON_EXCHANGE_MAPPING:
            warnings.append(f"Test carbon '{TEST_CARBON}' not found in CARBON_EXCHANGE_MAPPING; ensure exchange reaction ID provided")
    
    if EXPECTED_EFFECT_DIRECTION not in ["increase", "decrease", "no_change"]:
        warnings.append("EXPECTED_EFFECT_DIRECTION should be 'increase', 'decrease', or 'no_change'")
    
    # Check carbon source exchange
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
    
    # Model location validation
    if not MODEL_LOCATION:
        warnings.append("MODEL_LOCATION is empty; if using remote model, set MODEL_FORMAT appropriately")
    
    # Required reactions presence is checked later in analysis; we only ensure list shape here
    if not isinstance(REQUIRED_REACTIONS, list):
        errors.append("REQUIRED_REACTIONS must be a list")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    # Ensure constraint-derived values are applied for summary
    try:
        apply_constraint_values()
    except Exception:
        pass

    constraint_info = {
        'parameter': CONSTRAINT_PARAMETER,
        'baseline_value': BASELINE_VALUE,
        'test_value': TEST_VALUE,
        'expected_direction': EXPECTED_EFFECT_DIRECTION,
        'gam_value': GAM_VALUE,
        'ngam_value': NGAM_VALUE
    }

    # If carbon_source constraint, add human-friendly baseline/test
    if CONSTRAINT_PARAMETER == "carbon_source":
        constraint_info['baseline_carbon'] = BASELINE_CARBON
        constraint_info['test_carbon'] = TEST_CARBON
        # Add mapped exchanges if available
        constraint_info['baseline_exchange'] = CARBON_EXCHANGE_MAPPING.get(BASELINE_CARBON, CARBON_SOURCE_EXCHANGE)
        constraint_info['test_exchange'] = CARBON_EXCHANGE_MAPPING.get(TEST_CARBON, CARBON_EXCHANGE_MAPPING.get("Succinate", "EX_succ_e"))

    return {
        'constraint': constraint_info,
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
            'model_format': MODEL_FORMAT,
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
    # Apply constraint values (sets baseline/test exchanges for carbon sources)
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