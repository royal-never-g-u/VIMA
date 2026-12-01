"""
Constraint-Based Analysis Template Configuration  
This file contains all configurable slots for the Constraint-Based Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# Context inferred from Experimental Plan
USER_RESEARCH_FOCUS = "Constraint-based analysis of oxygen availability effects on yeast biomass and flux distribution"
USER_ORGANISM = "Saccharomyces cerevisiae BY4741"
USER_PRECISION_LEVEL = "standard"

# =============================================================================
# CONSTRAINT SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# SLOT: Constraint parameter being varied
# Purpose: Specifies which parameter is being tested
# Format: String: "GAM", "NGAM", "glucose_uptake", etc.
# Impact: This is the PRIMARY parameter - determines what constraint to vary
# Example: "GAM", "NGAM"
# From experimental plan: primary constraint is oxygen availability (oxygen uptake bounds)
CONSTRAINT_PARAMETER = "oxygen_availability"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter
# Format: Positive number with appropriate units
# Impact: Used for comparison with test value
# NOTE: Experimental plan provided suggested numeric defaults for oxygen uptake:
#       oxygen_moderate: 10 mmol/gDW/h (absolute magnitude)
# We use positive magnitudes here; model implementation should apply negative uptake bounds.
BASELINE_VALUE = 10.0

# SLOT: Test value
# Purpose: Modified value for the constraint parameter
# Format: Positive number
# Impact: The value to test against baseline
# NOTE: Experimental plan suggested oxygen_minimal = 2 mmol/gDW/h (absolute magnitude)
TEST_VALUE = 2.0

# SLOT: Expected effect direction
# Purpose: Predicted direction of change
# Format: String: "increase", "decrease", "no_change"
# Impact: For validation/comparison purposes
# With reduced oxygen availability we expect decreased biomass/growth
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
# Purpose: Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW)
# Impact: Affects biomass reaction stoichiometry
# Example: 45.0
GAM_VALUE = None  # Not used for oxygen_availability constraint

# SLOT: NGAM value (if constraint is NGAM)
# Purpose: Non-Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW/hr)
# Impact: Affects ATPM reaction flux
# Example: 5.0
NGAM_VALUE = None  # Not used for oxygen_availability constraint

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
# Experimental plan suggested glucose uptake = 10 mmol/gDW/h (absolute magnitude)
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
# Use the baseline magnitude as the primary oxygen uptake rate (absolute value).
# Model scripts should set the exchange bound to -OXYGEN_UPTAKE_RATE for uptake.
OXYGEN_UPTAKE_RATE = BASELINE_VALUE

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
TEMPERATURE_CONDITIONS = {
    "20C": 20,
    "30C": 30,  # experimental plan records 30°C
    "37C": 37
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
# Experimental plan indicates targeted constraint analysis; disable broad growth screen by default
PERFORM_GROWTH_ANALYSIS = False

# SLOT: Whether to perform environmental condition analysis
# Purpose: Enable/disable pH/temperature testing
# Format: Boolean
PERFORM_ENVIRONMENTAL_ANALYSIS = False

# SLOT: Whether to perform reaction essentiality analysis
# Purpose: Enable/disable essentiality testing
# Format: Boolean
PERFORM_ESSENTIALITY_ANALYSIS = False

# SLOT: Whether to create visualizations
# Purpose: Enable/disable plot generation
# Format: Boolean
CREATE_VISUALIZATIONS = True

# OPTIONAL ADD-ONS (user can enable later)
# Suggested additional analyses from experimental plan:
PERFORM_FVA = False
PERFORM_PFBA = False
PERFORM_OXYGEN_SENSITIVITY_SCAN = True  # recommended: growth vs O2 curve
PERFORM_REACTION_DIFFERENTIAL_FLUX = True

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

# SLOT: Model file format
# Purpose: Specifies the format of the model file
# Format: String: "auto", "sbml", "json", "mat"
MODEL_FORMAT = "auto"

# SLOT: Whether to preprocess model
# Purpose: Enable/disable model preprocessing
PREPROCESS_MODEL = False

# SLOT: Whether to remove blocked reactions
# Purpose: Enable/disable removal of blocked reactions
REMOVE_BLOCKED_REACTIONS = False

# SLOT: Objective function to set
# Purpose: Specifies which reaction to use as objective
# Format: String (reaction ID) or None
# User specified objective name in plan: BIOMASS_SC5_notrace
# Note: mapping to the replacement model (iMM904) will be confirmed before run.
SET_OBJECTIVE = "BIOMASS_SC5_notrace"

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

# SLOT: Required reactions that must exist in the model
# Purpose: List of reaction IDs that must be present
REQUIRED_REACTIONS = [
    "EX_glc__D_e",
    "EX_o2_e",
    "BIOMASS_SC5_notrace"
]

# SLOT: Whether to continue if required reactions are missing
CONTINUE_ON_MISSING_REACTIONS = True

# SLOT: Whether to show warnings for missing reactions
SHOW_MISSING_REACTION_WARNINGS = True

# =============================================================================
# OUTPUT OPTIONS
# =============================================================================

# SLOT: Maximum number of reactions to display in top results
MAX_TOP_REACTIONS = 20

# SLOT: Whether to save intermediate results
SAVE_INTERMEDIATE_RESULTS = True

# SLOT: Color scheme for plots
COLOR_SCHEME = {
    "carbon_sources": "steelblue",
    "conditions": ["red", "blue"],
    "temperature": "orange",
    "ph": "green"
}

# SLOT: Plot titles and labels
PLOT_LABELS = {
    "main_title": "Constraint-Based Analysis Results",
    "carbon_sources": "Growth Rates on Different Carbon Sources",
    "aerobic_anaerobic": "Aerobic vs Anaerobic Growth",
    "temperature": "Temperature Effects on Growth",
    "ph": "pH Effects on Growth",
    "oxygen_sensitivity": "Growth rate vs Oxygen uptake"
}

# =============================================================================
# SYSTEM PARAMETERS (PROVIDED BY experiment_core.py)
# =============================================================================

# NOTE: These parameters are automatically filled by experiment_core.py
# DO NOT manually set these values - they will be overridden

OUTPUT_DIR = ""
EXPERIMENT_RESULT_FILE = ""
MODEL_NAME = "iMM904"  # suggested replacement for unsupported Yeast5
MODEL_ID = ""
MODEL_LOCATION = ""

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER"""
    global GAM_VALUE, NGAM_VALUE, OXYGEN_UPTAKE_RATE, CARBON_UPTAKE_RATE, BASELINE_VALUE, TEST_VALUE
    
    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER in ("oxygen_availability", "oxygen_uptake"):
        # BASELINE_VALUE and TEST_VALUE represent absolute uptake magnitudes (positive).
        # When applying to a COBRA model, set the exchange lower bound to -value for uptake.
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
        errors.append("OXYGEN_UPTAKE_RATE must be non-negative (use positive magnitude; model applies negative bound for uptake)")
    
    # Check medium
    if MEDIUM_TYPE not in ["minimal", "rich", "custom"]:
        errors.append("MEDIUM_TYPE must be 'minimal', 'rich', or 'custom'")
    
    if not INORGANIC_EXCHANGES:
        warnings.append("INORGANIC_EXCHANGES is empty")
    
    # Check objective presence (best-effort; mapping may be required)
    if SET_OBJECTIVE is None:
        warnings.append("SET_OBJECTIVE is None; model default objective will be used unless overridden")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'context': {
            'user_research_focus': USER_RESEARCH_FOCUS,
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
            'suggested_model': MODEL_NAME,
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