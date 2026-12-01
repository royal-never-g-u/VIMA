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
# For this experiment we compare oxygen availability (oxygen uptake) between aerobic and anaerobic
CONSTRAINT_PARAMETER = "oxygen_uptake"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter
# Format: Positive number with appropriate units
# Impact: Used for comparison with test value
# Example: 59.81 for GAM (mmol ATP/gDW)
# Baseline (aerobic) oxygen uptake rate (mmol/gDW/h)
BASELINE_VALUE = 20.0

# SLOT: Test value
# Purpose: Modified value for the constraint parameter
# Format: Positive number
# Impact: The value to test against baseline
# Example: 45.0 for GAM
# Use a small positive test value to avoid zero-value validation errors in generic checks;
# the explicit per-condition uptake map below contains the anaerobic value of 0.0
TEST_VALUE = 0.1

# SLOT: Expected effect direction
# Purpose: Predicted direction of change
# Format: String: "increase", "decrease", "no_change"
# Impact: For validation/comparison purposes
# Example: "decrease"
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
# Purpose: Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW)
# Impact: Affects biomass reaction stoichiometry
# Example: 45.0
GAM_VALUE = None  # Not modified in this experiment

# SLOT: NGAM value (if constraint is NGAM)
# Purpose: Non-Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW/hr)
# Impact: Affects ATPM reaction flux
# Example: 5.0
NGAM_VALUE = None  # Not modified in this experiment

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
# User proposed glucose uptake of -10 mmol/gDW/hr -> set positive magnitude 10.0
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
# Example: "aerobic"
# Default primary condition for runs (will test both conditions)
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen
# Format: Positive number (mmol/gDW/h)
# Example: 20.0
# Primary (aerobic) uptake rate magnitude
OXYGEN_UPTAKE_RATE = 20.0

# Explicit per-condition oxygen uptake mapping (actual run-time values)
# aerobic: -20 mmol/gDW/hr, anaerobic: 0 mmol/gDW/hr (signed uptake handled by model code)
OXYGEN_UPTAKE_RATES = {
    "aerobic": 20.0,
    "anaerobic": 0.0
}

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
# Example: True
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
# Example: ["Glucose", "Fructose", "Acetate"]
# Keep default list but primary focus is Glucose
CARBON_SOURCES = ["Glucose", "Fructose", "Acetate", "Succinate"]

# SLOT: Carbon source to exchange reaction mapping
# Purpose: Maps carbon source names to exchange reaction IDs
# Format: Dictionary
# Example: {"Glucose": "EX_glc__D_e"}
CARBON_EXCHANGE_MAPPING = {
    "Glucose": "EX_glc__D_e",
    "Fructose": "EX_fru_e",
    "Acetate": "EX_ac_e",
    "Succinate": "EX_succ_e"
}

# SLOT: Environmental conditions to test
# Purpose: List of environmental condition names
# Format: List of strings
# Example: ["pH_acidic", "pH_neutral", "pH_basic"]
# Primary experiment compares aerobic vs anaerobic
ENVIRONMENTAL_CONDITIONS = ["aerobic", "anaerobic"]

# SLOT: pH conditions to test
# Purpose: pH levels for environmental analysis
# Format: Dictionary with condition names and values
# Example: {"pH_5": 5.0, "pH_7": 7.0, "pH_9": 9.0}
PH_CONDITIONS = {
    "pH_5": 5.0,
    "pH_7": 7.0,
    "pH_9": 9.0
}

# SLOT: Temperature conditions to test
# Purpose: Temperature levels for environmental analysis
# Format: Dictionary with condition names and values (Celsius)
# Example: {"20C": 20, "37C": 37, "45C": 45}
# Record of user temperature (37C) included for metadata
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
# Example: True
PERFORM_BASIC_INFO = True

# SLOT: Whether to perform FBA
# Purpose: Enable/disable flux balance analysis
# Format: Boolean
# Example: True
PERFORM_FBA = True

# SLOT: Whether to perform growth capability analysis
# Purpose: Enable/disable testing different carbon sources
# Format: Boolean
# Example: False (disable for targeted constraint analysis)
PERFORM_GROWTH_ANALYSIS = False

# SLOT: Whether to perform environmental condition analysis
# Purpose: Enable/disable pH/temperature testing
# Format: Boolean
# Example: False (disable for targeted constraint analysis)
# Set False: targeted aerobic vs anaerobic oxygen uptake comparison will be driven by ENVIRONMENTAL_CONDITIONS and PERFORM_FBA
PERFORM_ENVIRONMENTAL_ANALYSIS = False

# SLOT: Whether to perform reaction essentiality analysis
# Purpose: Enable/disable essentiality testing
# Format: Boolean
# Example: False (disable for targeted constraint analysis)
PERFORM_ESSENTIALITY_ANALYSIS = False

# SLOT: Whether to create visualizations
# Purpose: Enable/disable plot generation
# Format: Boolean
# Example: True
CREATE_VISUALIZATIONS = True

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

# SLOT: Model file format
# Purpose: Specifies the format of the model file
# Format: String: "auto", "sbml", "json", "mat"
# Example: "auto"
# User provided a MATLAB model file (.mat)
MODEL_FORMAT = "mat"

# SLOT: Whether to preprocess model
# Purpose: Enable/disable model preprocessing
# Format: Boolean
# Example: False
PREPROCESS_MODEL = False

# SLOT: Whether to remove blocked reactions
# Purpose: Enable/disable removal of blocked reactions
# Format: Boolean
# Example: False
REMOVE_BLOCKED_REACTIONS = False

# SLOT: Objective function to set
# Purpose: Specifies which reaction to use as objective
# Format: String (reaction ID) or None
# Example: None (use model default)
# User-specified biomass reaction for iJO1366
SET_OBJECTIVE = "BIOMASS_Ec_iJO1366_core_53p95M"

# Model file location - provided by user
MODEL_LOCATION = "./downloads/iJO1366.mat"

# Model name / ID and organism metadata (filled for clarity)
MODEL_NAME = "iJO1366"
MODEL_ID = "iJO1366_Ecoli_K12_MG1655"
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_RESEARCH_FOCUS = "Compare aerobic vs anaerobic glucose growth; analyze biomass and flux distribution changes"
USER_PRECISION_LEVEL = "standard"

# Preferred loader note: use cobra.io.load_matlab_model to load MODEL_LOCATION when MODEL_FORMAT == "mat"

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

# SLOT: Required reactions that must exist in the model
# Purpose: List of reaction IDs that must be present
# Format: List of reaction ID strings
REQUIRED_REACTIONS = [
    CARBON_SOURCE_EXCHANGE,
    "EX_o2_e",
    SET_OBJECTIVE
]

# SLOT: Whether to continue if required reactions are missing
# Purpose: Controls behavior when required reactions not found
# Format: Boolean
# Example: True
CONTINUE_ON_MISSING_REACTIONS = True

# SLOT: Whether to show warnings for missing reactions
# Purpose: Enable/disable warning messages
# Format: Boolean
# Example: True
SHOW_MISSING_REACTION_WARNINGS = True

# =============================================================================
# OUTPUT OPTIONS
# =============================================================================

# SLOT: Maximum number of reactions to display in top results
# Purpose: Limits the number of reactions in summary outputs
# Format: Integer
# Example: 20
MAX_TOP_REACTIONS = 20

# SLOT: Whether to save intermediate results
# Purpose: Enable/disable saving detailed JSON results
# Format: Boolean
# Example: True
SAVE_INTERMEDIATE_RESULTS = True

# SLOT: Color scheme for plots
# Purpose: Defines colors for different plot elements
# Format: Dictionary
# Example: {"carbon_sources": "steelblue", "temperature": "orange"}
COLOR_SCHEME = {
    "carbon_sources": "steelblue",
    "conditions": ["red", "blue"],
    "temperature": "orange",
    "ph": "green"
}

# SLOT: Plot titles and labels
# Purpose: Customizable titles and labels for plots
# Format: Dictionary
# Example: {"main_title": "Constraint-Based Analysis Results"}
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
# (Model metadata provided above; these will still be overwritten by experiment_core.py)
# MODEL_NAME = ""
# MODEL_ID = ""

# SLOT: Model file location
# MODEL_LOCATION = ""

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER"""
    global GAM_VALUE, NGAM_VALUE, OXYGEN_UPTAKE_RATE, TEST_VALUE, BASELINE_VALUE
    
    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER in ("oxygen_uptake", "oxygen_availability"):
        # Adjust the primary oxygen uptake rate used by downstream code to the baseline or test as required.
        # Keep OXYGEN_UPTAKE_RATES dict as authoritative for per-condition runs.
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
        # Some generic checks require TEST_VALUE > 0; keep TEST_VALUE small positive if representing 'zero' case.
        errors.append("TEST_VALUE must be positive (use a small positive number if representing an effective zero uptake)")
    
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
    
    # Check required reactions presence in model is deferred to model loader; ensure list is not empty
    if not REQUIRED_REACTIONS:
        warnings.append("REQUIRED_REACTIONS is empty; no required checks will be performed")
    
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
            'per_condition_rates': OXYGEN_UPTAKE_RATES
        },
        'medium': {
            'type': MEDIUM_TYPE,
            'block_alternative_carbons': BLOCK_ALTERNATIVE_CARBON_SOURCES,
            'inorganic_exchanges': len(INORGANIC_EXCHANGES)
        },
        'model': {
            'format': MODEL_FORMAT,
            'location': MODEL_LOCATION,
            'objective': SET_OBJECTIVE,
            'model_name': MODEL_NAME,
            'model_id': MODEL_ID,
            'organism': USER_ORGANISM
        },
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI
        },
        'metadata': {
            'user_research_focus': USER_RESEARCH_FOCUS,
            'user_precision_level': USER_PRECISION_LEVEL,
            'temperature_recorded_C': TEMPERATURE_CONDITIONS.get("37C", 37)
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