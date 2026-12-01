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
# From experimental plan: testing multiple nutrients (baseline vs stress)
CONSTRAINT_PARAMETER = "multiple_nutrients"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter
# Format: Positive number with appropriate units
# Impact: Used for comparison with test value
# For multi-nutrient protocol we use BASELINE_VALUE as a multiplicative reference (1.0 = 100%)
BASELINE_VALUE = 1.0

# SLOT: Test value
# Purpose: Modified value for the constraint parameter
# Format: Positive number
# Impact: The value to test against baseline
# From plan: use fractional reduction option (Option A), choose 50% stress
TEST_VALUE = 0.5

# SLOT: Expected effect direction
# Purpose: Predicted direction of change
# Format: String: "increase", "decrease", "no_change"
# Impact: For validation/comparison purposes
# Reducing nutrient uptakes is expected to decrease growth
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
# Purpose: Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW)
# Impact: Affects biomass reaction stoichiometry
# Kept as None unless GAM is explicitly varied
GAM_VALUE = None  # Set to TEST_VALUE if CONSTRAINT_PARAMETER == "GAM"

# SLOT: NGAM value (if constraint is NGAM)
# Purpose: Non-Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW/hr)
# Impact: Affects ATPM reaction flux
# Kept as None unless NGAM is explicitly varied
NGAM_VALUE = None  # Set to TEST_VALUE if CONSTRAINT_PARAMETER == "NGAM"

# =============================================================================
# MULTI-NUTRIENT SPECIFICATION (for CONSTRAINT_PARAMETER == "multiple_nutrients")
# =============================================================================

# SLOT: List of exchange reactions included in the multi-nutrient test
# Purpose: Which nutrients will be considered in the "multiple_nutrients" constraint
# Format: List of exchange reaction IDs
MULTI_NUTRIENT_LIST = [
    "EX_glc__D_e",  # glucose (carbon source)
    "EX_o2_e",      # oxygen
    "EX_nh4_e",     # ammonium (nitrogen source)
    "EX_pi_e",      # phosphate
    "EX_so4_e"      # sulfate
]

# SLOT: Baseline uptake bounds for multi-nutrient baseline condition
# Purpose: Absolute uptake bounds (lower bounds negative for uptake)
# Format: Dict mapping exchange IDs to numeric bounds
# From experimental plan defaults: glucose -10, O2 -20, inorganics unbounded (-1000)
MULTI_NUTRIENT_BASELINE = {
    "EX_glc__D_e": -10.0,
    "EX_o2_e": -20.0,
    "EX_nh4_e": -1000.0,
    "EX_pi_e": -1000.0,
    "EX_so4_e": -1000.0
}

# SLOT: Stress uptake bounds for multi-nutrient stress condition
# Purpose: Absolute uptake bounds under stress
# Format: Dict mapping exchange IDs to numeric bounds
# Selected stress protocol: Option A (fractional reduction) with TEST_VALUE = 0.5 (50%)
# For unbounded inorganics, we apply a 50% cap to ammonium and keep phosphate/sulfate unbounded
MULTI_NUTRIENT_STRESS = {
    k: (v * TEST_VALUE if v > -10000 else v)  # apply fractional reduction for finite bounds
    for k, v in MULTI_NUTRIENT_BASELINE.items()
}
# If any baseline was -1000.0 (unbounded sentinel), interpret fractional reduction to -500.0
for k, v in MULTI_NUTRIENT_BASELINE.items():
    if v <= -1000.0:
        # apply 50% reduction for ammonium, but keep phosphate and sulfate effectively permissive
        if k == "EX_nh4_e":
            MULTI_NUTRIENT_STRESS[k] = v * TEST_VALUE  # -500.0
        else:
            MULTI_NUTRIENT_STRESS[k] = v  # keep -1000.0 (not limiting)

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
# Use baseline absolute value for carbon uptake (positive numeric representation for user)
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
# From plan: aerobic
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen
# Format: Positive number (mmol/gDW/h)
# Use baseline absolute value for oxygen uptake
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Format: String: "minimal", "rich", or "custom"
# From plan: minimal medium
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions
# Format: List of exchange reaction IDs
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_k_e", "EX_na1_e", "EX_mg2_e", "EX_ca2_e",
    "EX_fe2_e", "EX_fe3_e"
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
# Example: {"pH_5": 5.0, "pH_7": 7.0, "pH_9": 9.0}
PH_CONDITIONS = {
    "pH_5": 5.0,
    "pH_7": 7.0,
    "pH_9": 9.0
}

# SLOT: Temperature conditions to test
# Purpose: Temperature levels for environmental analysis
# Format: Dictionary with condition names and values (Celsius)
# From plan: record 37C but not used in FBA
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
# From plan: local MAT file for iJO1366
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
# From plan: BIOMASS_Ec_iJO1366_core_53p95M
SET_OBJECTIVE = "BIOMASS_Ec_iJO1366_core_53p95M"

# SLOT: Model file location
# Purpose: Local path or remote ID
# From plan: ./downloads/iJO1366.mat
MODEL_LOCATION = "./downloads/iJO1366.mat"

# SLOT: Model name / id
MODEL_NAME = "iJO1366"
MODEL_ID = "iJO1366"

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

# SLOT: Required reactions that must exist in the model
# Purpose: List of reaction IDs that must be present
# Format: List of reaction ID strings
REQUIRED_REACTIONS = [
    "BIOMASS_Ec_iJO1366_core_53p95M",
    "EX_glc__D_e",
    "EX_o2_e",
    "EX_nh4_e",
    "EX_pi_e",
    "EX_so4_e"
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

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER
    
    This will populate GAM_VALUE/NGAM_VALUE if those are the parameters,
    or will prepare MULTI_NUTRIENT_BASELINE and MULTI_NUTRIENT_STRESS usage.
    """
    global GAM_VALUE, NGAM_VALUE, MULTI_NUTRIENT_BASELINE, MULTI_NUTRIENT_STRESS
    
    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "multiple_nutrients":
        # MULTI_NUTRIENT_BASELINE and MULTI_NUTRIENT_STRESS are already set above.
        # Ensure values are numeric and TEST_VALUE applied where relevant.
        for k in MULTI_NUTRIENT_BASELINE:
            baseline = MULTI_NUTRIENT_BASELINE[k]
            if baseline is None:
                continue
            # For finite baseline values (not extremely negative sentinel), apply scaling
            if baseline > -10000:
                MULTI_NUTRIENT_STRESS[k] = baseline * TEST_VALUE
            else:
                # keep as-is
                MULTI_NUTRIENT_STRESS[k] = baseline
    # Add more constraint types as needed


def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []
    
    # Check constraint parameters
    if not CONSTRAINT_PARAMETER:
        errors.append("CONSTRAINT_PARAMETER cannot be empty")
    
    try:
        if BASELINE_VALUE <= 0:
            errors.append("BASELINE_VALUE must be positive")
    except Exception:
        errors.append("BASELINE_VALUE must be numeric and positive")
    
    try:
        if TEST_VALUE <= 0:
            errors.append("TEST_VALUE must be positive")
    except Exception:
        errors.append("TEST_VALUE must be numeric and positive")
    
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
    
    # Check multi-nutrient consistency if used
    if CONSTRAINT_PARAMETER == "multiple_nutrients":
        if not MULTI_NUTRIENT_LIST:
            errors.append("MULTI_NUTRIENT_LIST must be provided when CONSTRAINT_PARAMETER == 'multiple_nutrients'")
        else:
            for ex in MULTI_NUTRIENT_LIST:
                if ex not in MULTI_NUTRIENT_BASELINE:
                    warnings.append(f"{ex} is in MULTI_NUTRIENT_LIST but missing in MULTI_NUTRIENT_BASELINE")
                if ex not in MULTI_NUTRIENT_STRESS:
                    warnings.append(f"{ex} is in MULTI_NUTRIENT_LIST but missing in MULTI_NUTRIENT_STRESS")
    
    # Check required reactions presence (structure only - existence checked at runtime when model loaded)
    if not isinstance(REQUIRED_REACTIONS, list):
        errors.append("REQUIRED_REACTIONS must be a list")
    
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
            'ngam_value': NGAM_VALUE,
            'multi_nutrient_list': MULTI_NUTRIENT_LIST,
            'multi_nutrient_baseline': MULTI_NUTRIENT_BASELINE,
            'multi_nutrient_stress': MULTI_NUTRIENT_STRESS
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
            'location': MODEL_LOCATION,
            'objective': SET_OBJECTIVE,
            'required_reactions_count': len(REQUIRED_REACTIONS)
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