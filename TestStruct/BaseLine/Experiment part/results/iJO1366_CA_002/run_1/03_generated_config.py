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
# Format: String: "GAM", "NGAM", "glucose_uptake", etc.
# Impact: This is the PRIMARY parameter - determines what constraint to vary
# Example: "GAM", "NGAM"
CONSTRAINT_PARAMETER = "carbon_source"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter
# Format: For carbon_source: string name of baseline carbon source (e.g., "glucose")
#         For numeric constraints: positive number with appropriate units
# Impact: Used for comparison with test value
BASELINE_VALUE = "glucose"

# SLOT: Test value
# Purpose: Modified value for the constraint parameter
# Format: For carbon_source: string name of test carbon source (e.g., "lactate")
#         For numeric constraints: positive number
# Impact: The value to test against baseline
TEST_VALUE = "lactate"

# SLOT: Expected effect direction
# Purpose: Predicted direction of change
# Format: String: "increase", "decrease", "no_change"
# Impact: For validation/comparison purposes
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
# Purpose: Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW)
# Impact: Affects biomass reaction stoichiometry
# Example: 45.0
GAM_VALUE = None  # Set to TEST_VALUE if CONSTRAINT_PARAMETER == "GAM"

# SLOT: NGAM value (if constraint is NGAM)
# Purpose: Non-Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW/hr)
# Impact: Affects ATPM reaction flux
# Example: 5.0
NGAM_VALUE = None  # Set to TEST_VALUE if CONSTRAINT_PARAMETER == "NGAM"

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# SLOT: Carbon source exchange reaction
# Purpose: Specifies the carbon source (will be set from BASELINE_VALUE for carbon_source constraint)
# Format: Exchange reaction ID string
# Example: "EX_glc__D_e"
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source
# Format: Positive number (mmol/gDW/h)
# Example: 10.0
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
# Example: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen
# Format: Positive number (mmol/gDW/h)
# Example: 20.0
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Format: String: "minimal", "rich", or "custom"
# Example: "minimal"
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions
# Format: List of exchange reaction IDs
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# Purpose: Whether to block other carbon sources
# Format: Boolean
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# OUTPUT CONFIGURATION
# =============================================================================

# SLOT: Figure size for plots
# Format: Tuple of (width, height) in inches
# Example: (16, 12)
FIGURE_SIZE = (16, 12)

# SLOT: DPI for saved figures
# Format: Integer representing dots per inch
# Example: 300
DPI = 300

# =============================================================================
# ANALYSIS PARAMETERS (ADDED FOR COMPREHENSIVE ANALYSIS)
# =============================================================================

# SLOT: Essentiality threshold for reaction knockout
# Purpose: Growth rate ratio threshold for determining essentiality
# Format: Float between 0 and 1
# Example: 0.01 (1% of wild-type growth)
ESSENTIALITY_THRESHOLD = 0.01

# SLOT: Carbon sources to test for growth capability
# Purpose: List of carbon sources for growth capability analysis
# Format: List of carbon source names
CARBON_SOURCES = ["Glucose", "Fructose", "Acetate", "Succinate", "Lactate"]

# SLOT: Carbon source to exchange reaction mapping
# Purpose: Maps carbon source names to exchange reaction IDs
# Format: Dictionary
CARBON_EXCHANGE_MAPPING = {
    "Glucose": "EX_glc__D_e",
    "glucose": "EX_glc__D_e",
    "Fructose": "EX_fru_e",
    "fructose": "EX_fru_e",
    "Acetate": "EX_ac_e",
    "acetate": "EX_ac_e",
    "Succinate": "EX_succ_e",
    "succinate": "EX_succ_e",
    "Lactate": "EX_lac__L_e",
    "lactate": "EX_lac__L_e"
}

# SLOT: Environmental conditions to test
# Purpose: List of environmental condition names
ENVIRONMENTAL_CONDITIONS = ["aerobic", "anaerobic"]

# SLOT: pH conditions to test
PH_CONDITIONS = {
    "pH_5": 5.0,
    "pH_7": 7.0,
    "pH_9": 9.0
}

# SLOT: Temperature conditions to test
TEMPERATURE_CONDITIONS = {
    "20C": 20,
    "37C": 37,
    "45C": 45
}

# SLOT: Central metabolism reactions to test for essentiality
CENTRAL_REACTIONS = [
    "PGI", "PFK", "FBA", "TPI", "GAPD", "PGK", "PGM", "ENO", "PYK",
    "CS", "ACONT", "ICDHyr", "AKGDH", "SUCOAS", "SUCDi", "FUM", "MDH"
]

# =============================================================================
# FEATURE FLAGS (ANALYSIS OPTIONS)
# =============================================================================

PERFORM_BASIC_INFO = True
PERFORM_FBA = True
PERFORM_GROWTH_ANALYSIS = False
PERFORM_ENVIRONMENTAL_ANALYSIS = False
PERFORM_ESSENTIALITY_ANALYSIS = False
CREATE_VISUALIZATIONS = True

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

MODEL_FORMAT = "mat"
PREPROCESS_MODEL = False
REMOVE_BLOCKED_REACTIONS = False

# SLOT: Objective function to set
# Purpose: Specifies which reaction to use as objective
# Format: String (reaction ID) or None
# Provided by user: maximize biomass using BIOMASS_Ec_iJO1366_core_53p95M
SET_OBJECTIVE = "BIOMASS_Ec_iJO1366_core_53p95M"

# Model identification and location (user-provided model file)
MODEL_NAME = "iJO1366"
MODEL_ID = "iJO1366"
MODEL_LOCATION = "./downloads/iJO1366.mat"

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

REQUIRED_REACTIONS = ["BIOMASS_Ec_iJO1366_core_53p95M"]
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
# USER CONTEXT (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================

USER_RESEARCH_FOCUS = "Effect of swapping carbon source from glucose to lactate on biomass production"
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_PRECISION_LEVEL = "high"

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER"""
    global GAM_VALUE, NGAM_VALUE, CARBON_SOURCE_EXCHANGE, BASELINE_CARBON_EXCHANGE, TEST_CARBON_EXCHANGE
    
    BASELINE_CARBON_EXCHANGE = None
    TEST_CARBON_EXCHANGE = None

    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "carbon_source":
        # Resolve baseline and test carbon exchange IDs using mapping (case-insensitive)
        baseline_key = str(BASELINE_VALUE)
        test_key = str(TEST_VALUE)
        # Try direct lookup with different casings
        if baseline_key in CARBON_EXCHANGE_MAPPING:
            BASELINE_CARBON_EXCHANGE = CARBON_EXCHANGE_MAPPING[baseline_key]
        elif baseline_key.capitalize() in CARBON_EXCHANGE_MAPPING:
            BASELINE_CARBON_EXCHANGE = CARBON_EXCHANGE_MAPPING[baseline_key.capitalize()]
        elif baseline_key.lower() in CARBON_EXCHANGE_MAPPING:
            BASELINE_CARBON_EXCHANGE = CARBON_EXCHANGE_MAPPING[baseline_key.lower()]

        if test_key in CARBON_EXCHANGE_MAPPING:
            TEST_CARBON_EXCHANGE = CARBON_EXCHANGE_MAPPING[test_key]
        elif test_key.capitalize() in CARBON_EXCHANGE_MAPPING:
            TEST_CARBON_EXCHANGE = CARBON_EXCHANGE_MAPPING[test_key.capitalize()]
        elif test_key.lower() in CARBON_EXCHANGE_MAPPING:
            TEST_CARBON_EXCHANGE = CARBON_EXCHANGE_MAPPING[test_key.lower()]

        # If baseline mapping found, set as active carbon source exchange
        if BASELINE_CARBON_EXCHANGE:
            CARBON_SOURCE_EXCHANGE = BASELINE_CARBON_EXCHANGE

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []
    
    # Check constraint parameters
    if not CONSTRAINT_PARAMETER:
        errors.append("CONSTRAINT_PARAMETER cannot be empty")
    
    # For numeric constraints check positivity
    if CONSTRAINT_PARAMETER not in ["carbon_source"]:
        # expect numeric baseline and test
        try:
            if BASELINE_VALUE <= 0:
                errors.append("BASELINE_VALUE must be positive for numeric constraints")
        except Exception:
            errors.append("BASELINE_VALUE must be numeric for numeric constraints")
        
        try:
            if TEST_VALUE <= 0:
                errors.append("TEST_VALUE must be positive for numeric constraints")
        except Exception:
            errors.append("TEST_VALUE must be numeric for numeric constraints")
    else:
        # For carbon_source, expect string names
        if not isinstance(BASELINE_VALUE, str) or not BASELINE_VALUE:
            errors.append("For carbon_source constraint, BASELINE_VALUE must be a non-empty string (e.g., 'glucose')")
        if not isinstance(TEST_VALUE, str) or not TEST_VALUE:
            errors.append("For carbon_source constraint, TEST_VALUE must be a non-empty string (e.g., 'lactate')")

    if EXPECTED_EFFECT_DIRECTION not in ["increase", "decrease", "no_change"]:
        warnings.append("EXPECTED_EFFECT_DIRECTION should be 'increase', 'decrease', or 'no_change'")
    
    # Check carbon source
    if not CARBON_SOURCE_EXCHANGE:
        warnings.append("CARBON_SOURCE_EXCHANGE is empty; will attempt to resolve from BASELINE_VALUE")
    
    if not isinstance(CARBON_UPTAKE_RATE, (int, float)) or CARBON_UPTAKE_RATE <= 0:
        errors.append("CARBON_UPTAKE_RATE must be a positive number")
    
    # Check oxygen
    if OXYGEN_AVAILABILITY not in ["aerobic", "anaerobic"]:
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    
    if not isinstance(OXYGEN_UPTAKE_RATE, (int, float)) or OXYGEN_UPTAKE_RATE < 0:
        errors.append("OXYGEN_UPTAKE_RATE must be a non-negative number")
    
    # Check medium
    if MEDIUM_TYPE not in ["minimal", "rich", "custom"]:
        errors.append("MEDIUM_TYPE must be 'minimal', 'rich', or 'custom'")
    
    if not INORGANIC_EXCHANGES:
        warnings.append("INORGANIC_EXCHANGES is empty")
    
    # Model file checks (basic)
    if not MODEL_LOCATION:
        warnings.append("MODEL_LOCATION is empty; model may not be loaded")
    
    if SET_OBJECTIVE and not isinstance(SET_OBJECTIVE, str):
        warnings.append("SET_OBJECTIVE should be a string reaction ID")
    
    # Required reactions presence cannot be validated here without loading model; warn if list empty
    if not REQUIRED_REACTIONS:
        warnings.append("REQUIRED_REACTIONS list is empty; no reactions enforced")
    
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
            'uptake_rate': CARBON_UPTAKE_RATE,
            'baseline_exchange': globals().get('BASELINE_CARBON_EXCHANGE', None),
            'test_exchange': globals().get('TEST_CARBON_EXCHANGE', None)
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
            'model_location': MODEL_LOCATION,
            'objective': SET_OBJECTIVE
        },
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI
        },
        'user_context': {
            'research_focus': USER_RESEARCH_FOCUS,
            'organism': USER_ORGANISM,
            'precision': USER_PRECISION_LEVEL
        },
        'validation': {
            'errors': errors,
            'warnings': warnings
        }
    }

if __name__ == "__main__":
    # Apply constraint values (resolve carbon exchange IDs if needed)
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