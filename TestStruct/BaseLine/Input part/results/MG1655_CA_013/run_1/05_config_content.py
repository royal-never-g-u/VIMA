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
# Chosen based on experimental plan: varying carbon availability / glucose uptake to model multi-nutrient stress
CONSTRAINT_PARAMETER = "glucose_uptake"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter
# Format: Positive number with appropriate units
# Impact: Used for comparison with test value
# Baseline glucose uptake (mmol/gDW/h) per recommended defaults in plan
BASELINE_VALUE = 10.0

# SLOT: Test value
# Purpose: Modified value for the constraint parameter
# Format: Positive number
# Impact: The value to test against baseline
# Representative glucose-limited test (e.g., severe limitation to 25% of baseline)
TEST_VALUE = 2.5

# SLOT: Expected effect direction
# Purpose: Predicted direction of change
# Format: String: "increase", "decrease", "no_change"
# Impact: For validation/comparison purposes
# Reducing glucose uptake is expected to decrease biomass
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
# Purpose: Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW)
# Impact: Affects biomass reaction stoichiometry
# Not the primary varied parameter in this experiment; leave None unless GAM is selected
GAM_VALUE = None  # Set to TEST_VALUE if CONSTRAINT_PARAMETER == "GAM"

# SLOT: NGAM value (if constraint is NGAM)
# Purpose: Non-Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW/hr)
# Impact: Affects ATPM reaction flux
# Not the primary varied parameter here
NGAM_VALUE = None  # Set to TEST_VALUE if CONSTRAINT_PARAMETER == "NGAM"

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# SLOT: Carbon source exchange reaction
# Purpose: Specifies the carbon source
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
# Experimental plan specifies aerobic conditions
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen
# Format: Positive number (mmol/gDW/h)
# Example: 20.0
# Use recommended baseline oxygen uptake from plan
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Format: String: "minimal", "rich", or "custom"
# Example: "minimal"
# Experimental plan specifies minimal medium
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
# For minimal medium experiments, block other carbon sources by default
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
# Keep a small set but primary focus is glucose as per experimental plan
CARBON_SOURCES = ["Glucose", "Fructose", "Acetate", "Succinate"]

# SLOT: Carbon source to exchange reaction mapping
# Purpose: Maps carbon source names to exchange reaction IDs
# Format: Dictionary
CARBON_EXCHANGE_MAPPING = {
    "Glucose": "EX_glc__D_e",
    "Fructose": "EX_fru_e",
    "Acetate": "EX_ac_e",
    "Succinate": "EX_succ_e"
}

# SLOT: Environmental conditions to test
# Purpose: List of environmental condition names
# Format: List of strings
# Include aerobic/anaerobic; plan focuses on aerobic but include anaerobic for comparison if desired
ENVIRONMENTAL_CONDITIONS = ["aerobic", "anaerobic"]

# SLOT: pH conditions to test
# Purpose: pH levels for environmental analysis
# Format: Dictionary with condition names and values
PH_CONDITIONS = {
    "pH_5": 5.0,
    "pH_7": 7.0,
    "pH_9": 9.0
}

# SLOT: Temperature conditions to test
# Purpose: Temperature levels for environmental analysis
# Format: Dictionary with condition names and values (Celsius)
# Experimental plan records 37°C for documentation
TEMPERATURE_CONDITIONS = {
    "20C": 20,
    "37C": 37,
    "45C": 45
}

# SLOT: Central metabolism reactions to test for essentiality
# Purpose: List of reaction IDs to test
# Format: List of reaction ID strings
CENTRAL_REACTIONS = [
    "PGI", "PFK", "FBA", "TPI", "GAPD", "PGK", "PGM", "ENO", "PYK",
    "CS", "ACONT", "ICDHyr", "AKGDH", "SUCOAS", "SUCDi", "FUM", "MDH"
]

# =============================================================================
# FEATURE FLAGS (ANALYSIS OPTIONS)
# =============================================================================

# SLOT: Whether to perform basic model information analysis
# Purpose: Enable/disable basic info collection
# Format: Boolean
PERFORM_BASIC_INFO = True

# SLOT: Whether to perform FBA
# Purpose: Enable/disable flux balance analysis
# Format: Boolean
PERFORM_FBA = True

# SLOT: Whether to perform growth capability analysis
# Purpose: Enable/disable testing different carbon sources
# Format: Boolean
# Not primary for this targeted constraint analysis; keep disabled by default
PERFORM_GROWTH_ANALYSIS = False

# SLOT: Whether to perform environmental condition analysis
# Purpose: Enable/disable pH/temperature testing
# Format: Boolean
PERFORM_ENVIRONMENTAL_ANALYSIS = False

# SLOT: Whether to perform reaction essentiality analysis
# Purpose: Enable/disable essentiality testing
# Format: Boolean
# Recommended in plan; enable essentiality analysis
PERFORM_ESSENTIALITY_ANALYSIS = True

# SLOT: Whether to create visualizations
# Purpose: Enable/disable plot generation
# Format: Boolean
CREATE_VISUALIZATIONS = True

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

# SLOT: Model file format
# Purpose: Specifies the format of the model file
# Format: String: "auto", "sbml", "json", "mat"
# Example: "auto"
# User provided a local .mat file path, select explicit "mat"
MODEL_FORMAT = "mat"

# SLOT: Whether to preprocess model
# Purpose: Enable/disable model preprocessing
# Format: Boolean
PREPROCESS_MODEL = False

# SLOT: Whether to remove blocked reactions
# Purpose: Enable/disable removal of blocked reactions
# Format: Boolean
REMOVE_BLOCKED_REACTIONS = False

# SLOT: Objective function to set
# Purpose: Specifies which reaction to use as objective
# Format: String (reaction ID) or None
# Set to user-specified biomass reaction from plan
SET_OBJECTIVE = "Ec_biomass_iAF1260_core_59p81M"

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

# SLOT: Required reactions that must exist in the model
# Purpose: List of reaction IDs that must be present
# Format: List of reaction ID strings
# Require biomass and principal exchanges
REQUIRED_REACTIONS = [
    "Ec_biomass_iAF1260_core_59p81M",
    "EX_glc__D_e",
    "EX_o2_e",
    "ATPM"
]

# SLOT: Whether to continue if required reactions are missing
# Purpose: Controls behavior when required reactions not found
# Format: Boolean
CONTINUE_ON_MISSING_REACTIONS = True

# SLOT: Whether to show warnings for missing reactions
# Purpose: Enable/disable warning messages
# Format: Boolean
SHOW_MISSING_REACTION_WARNINGS = True

# =============================================================================
# OUTPUT OPTIONS
# =============================================================================

# SLOT: Maximum number of reactions to display in top results
# Purpose: Limits the number of reactions in summary outputs
# Format: Integer
MAX_TOP_REACTIONS = 20

# SLOT: Whether to save intermediate results
# Purpose: Enable/disable saving detailed JSON results
# Format: Boolean
SAVE_INTERMEDIATE_RESULTS = True

# SLOT: Color scheme for plots
# Purpose: Defines colors for different plot elements
# Format: Dictionary
COLOR_SCHEME = {
    "carbon_sources": "steelblue",
    "conditions": ["red", "blue"],
    "temperature": "orange",
    "ph": "green"
}

# SLOT: Plot titles and labels
# Purpose: Customizable titles and labels for plots
# Format: Dictionary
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

# NOTE: These parameters are automatically filled by experiment_core.py
# DO NOT manually set these values - they will be overridden

# SLOT: Output directory for results
OUTPUT_DIR = ""

# SLOT: Experiment result file path
EXPERIMENT_RESULT_FILE = ""

# SLOT: Model name
MODEL_NAME = "iAF1260"

# SLOT: Model ID
MODEL_ID = "iAF1260_K12_MG1655"

# SLOT: Model file location
MODEL_LOCATION = "./downloads/iAF1260.mat"

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER"""
    global GAM_VALUE, NGAM_VALUE, CARBON_UPTAKE_RATE, OXYGEN_UPTAKE_RATE, BASELINE_VALUE, TEST_VALUE

    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER in ("glucose_uptake", "carbon_uptake", "EX_glc__D_e"):
        # Interpret TEST_VALUE as reduced uptake rate (positive, mmol/gDW/h)
        CARBON_UPTAKE_RATE = float(TEST_VALUE)
    elif CONSTRAINT_PARAMETER in ("oxygen_uptake", "EX_o2_e"):
        OXYGEN_UPTAKE_RATE = float(TEST_VALUE)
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
    
    # Check model file location if provided
    if MODEL_LOCATION:
        if not isinstance(MODEL_LOCATION, str) or MODEL_LOCATION.strip() == "":
            warnings.append("MODEL_LOCATION provided but appears empty")
    
    # Validate objective presence hint
    if SET_OBJECTIVE and not isinstance(SET_OBJECTIVE, str):
        warnings.append("SET_OBJECTIVE should be a string reaction ID")
    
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