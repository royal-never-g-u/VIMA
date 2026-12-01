"""
Constraint-Based Analysis Template Configuration  
This file contains all configurable slots for the Constraint-Based Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT / USER METADATA (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================

USER_RESEARCH_FOCUS = "constraint-based analysis of nutrient limitations and uptake sensitivity"
USER_ORGANISM = "Escherichia coli K-12 (core model)"
USER_PRECISION_LEVEL = "moderate"

# =============================================================================
# CONSTRAINT SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# SLOT: Constraint parameter being varied
# Purpose: Specifies which parameter is being tested
# Format: String: "GAM", "NGAM", "glucose_uptake", "EX_nh4_e", etc.
# Impact: This is the PRIMARY parameter - determines what constraint to vary
# Example: "GAM", "NGAM"
CONSTRAINT_PARAMETER = "EX_nh4_e"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter (magnitude, positive)
# Format: Positive number with appropriate units
# Impact: Used for comparison with test value
# For EX_nh4_e baseline provided by user: -5 mmol/gDW/hr -> stored as magnitude 5.0
BASELINE_VALUE = 5.0

# SLOT: Test value
# Purpose: Modified value for the constraint parameter
# Format: Positive number
# Impact: The value to test against baseline
# Plan suggests sweeping EX_nh4_e from 0 to -10; single test magnitude set to 10.0
TEST_VALUE = 10.0

# SLOT: Expected effect direction
# Purpose: Predicted direction of change
# Format: String: "increase", "decrease", "no_change"
# Based on reduced ammonium uptake expected to decrease growth
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
# Purpose: Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW)
# Impact: Affects biomass reaction stoichiometry
GAM_VALUE = None  # Set to TEST_VALUE if CONSTRAINT_PARAMETER == "GAM"

# SLOT: NGAM value (if constraint is NGAM)
# Purpose: Non-Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW/hr)
# Impact: Affects ATPM reaction flux
NGAM_VALUE = None  # Set to TEST_VALUE if CONSTRAINT_PARAMETER == "NGAM"

# SLOT: Ammonium (EX_nh4_e) specific baseline/test (magnitudes)
AMMONIUM_BASELINE = None
AMMONIUM_TEST = None

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# SLOT: Carbon source exchange reaction
# Purpose: Specifies the carbon source
# Format: Exchange reaction ID string
# Example: "EX_glc__D_e"
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source (magnitude)
# Format: Positive number (mmol/gDW/h)
# Example: 10.0 (represents -10 mmol/gDW/hr uptake)
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen (magnitude)
# Format: Positive number (mmol/gDW/h)
# Proposed by user: -20 mmol/gDW/hr -> stored as 20.0
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Format: String: "minimal", "rich", or "custom"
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
FIGURE_SIZE = (16, 12)

# SLOT: DPI for saved figures
# Format: Integer representing dots per inch
DPI = 300

# =============================================================================
# ANALYSIS PARAMETERS (ADDED FOR COMPREHENSIVE ANALYSIS)
# =============================================================================

# SLOT: Essentiality threshold for reaction knockout
# Purpose: Growth rate ratio threshold for determining essentiality
# Format: Float between 0 and 1
ESSENTIALITY_THRESHOLD = 0.01

# SLOT: Carbon sources to test for growth capability
# Purpose: List of carbon sources for growth capability analysis
# Format: List of carbon source names
CARBON_SOURCES = ["Glucose", "Fructose", "Acetate", "Succinate"]

# SLOT: Carbon source to exchange reaction mapping
CARBON_EXCHANGE_MAPPING = {
    "Glucose": "EX_glc__D_e",
    "Fructose": "EX_fru_e",
    "Acetate": "EX_ac_e",
    "Succinate": "EX_succ_e"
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
PERFORM_GROWTH_ANALYSIS = False  # disabled by default; targeted constraint analysis preferred
PERFORM_ENVIRONMENTAL_ANALYSIS = False
PERFORM_ESSENTIALITY_ANALYSIS = False  # optional: user may enable for knockout sweeps
CREATE_VISUALIZATIONS = True

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

MODEL_FORMAT = "mat"  # user supplied .mat file
PREPROCESS_MODEL = False
REMOVE_BLOCKED_REACTIONS = False

# SLOT: Objective function to set
# Purpose: Specifies which reaction to use as objective
# Format: String (reaction ID) or None
# User-specified objective (pending confirmation in plan)
SET_OBJECTIVE = "Biomass_Ecoli_core"

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

REQUIRED_REACTIONS = ["EX_glc__D_e", "EX_o2_e", "EX_nh4_e", "Biomass_Ecoli_core"]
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
MODEL_NAME = "E_coli_Core"
MODEL_ID = "e_coli_core"
MODEL_LOCATION = "./downloads/e_coli_core.mat"

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER"""
    global GAM_VALUE, NGAM_VALUE, AMMONIUM_BASELINE, AMMONIUM_TEST
    
    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "EX_nh4_e":
        # store magnitudes for ammonium uptake baseline/test (user provided as negative fluxes)
        AMMONIUM_BASELINE = BASELINE_VALUE
        AMMONIUM_TEST = TEST_VALUE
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
    
    # Model file location basic check
    if not MODEL_LOCATION:
        warnings.append("MODEL_LOCATION not set; experiment_core.py may override this.")
    
    # Objective presence check
    if SET_OBJECTIVE is None:
        warnings.append("No SET_OBJECTIVE provided; model default objective will be used.")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'metadata': {
            'user_focus': USER_RESEARCH_FOCUS,
            'organism': USER_ORGANISM,
            'precision': USER_PRECISION_LEVEL
        },
        'constraint': {
            'parameter': CONSTRAINT_PARAMETER,
            'baseline_value': BASELINE_VALUE,
            'test_value': TEST_VALUE,
            'expected_direction': EXPECTED_EFFECT_DIRECTION,
            'gam_value': GAM_VALUE,
            'ngam_value': NGAM_VALUE,
            'ammonium_baseline': AMMONIUM_BASELINE,
            'ammonium_test': AMMONIUM_TEST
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
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI
        },
        'model': {
            'model_name': MODEL_NAME,
            'model_id': MODEL_ID,
            'model_location': MODEL_LOCATION,
            'model_format': MODEL_FORMAT,
            'objective': SET_OBJECTIVE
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