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
# Format: String: "GAM", "NGAM", "glucose_uptake", "oxygen_uptake_rate", etc.
# Impact: This is the PRIMARY parameter - determines what constraint to vary
CONSTRAINT_PARAMETER = "oxygen_uptake_rate"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter (positive magnitude)
# Note: uptake rates are represented as positive magnitudes here (model conventions may use negative fluxes for uptake)
BASELINE_VALUE = 1000.0  # corresponds to "oxygen_unlimited" (practically unconstrained)

# SLOT: Test value
# Purpose: Modified value for the constraint parameter (positive magnitude)
TEST_VALUE = 1.0  # corresponds to oxygen-limited (~1 mmol/gDW/h)

# SLOT: Expected effect direction
EXPECTED_EFFECT_DIRECTION = "decrease"  # biomass expected to decrease under oxygen limitation

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
GAM_VALUE = None  # use model default

# SLOT: NGAM value (if constraint is NGAM)
NGAM_VALUE = None  # use model default

# Additional explicit oxygen baseline/test slots (magnitudes, positive)
BASELINE_OXYGEN_UPTAKE_RATE = BASELINE_VALUE
TEST_OXYGEN_UPTAKE_RATE = TEST_VALUE

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"
CARBON_UPTAKE_RATE = 10.0  # corresponds to -10 mmol/gDW/h uptake in model flux convention

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

OXYGEN_AVAILABILITY = "aerobic"  # baseline environment; test uses reduced uptake rate
# Primary oxygen uptake rate used by default (set to baseline magnitude)
OXYGEN_UPTAKE_RATE = BASELINE_OXYGEN_UPTAKE_RATE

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
    "30C": 30,  # user-specified temperature recorded in plan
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
PERFORM_GROWTH_ANALYSIS = False
PERFORM_ENVIRONMENTAL_ANALYSIS = False
PERFORM_ESSENTIALITY_ANALYSIS = False
CREATE_VISUALIZATIONS = True

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

MODEL_FORMAT = "auto"
PREPROCESS_MODEL = False
REMOVE_BLOCKED_REACTIONS = False

# User requested objective: will be remapped to model-specific ID if needed
SET_OBJECTIVE = "BIOMASS_SC5_notrace"

# Recommended model selection based on plan (user recommended alternative iMM904)
# Note: These SYSTEM parameters may be overridden by the experiment runner
MODEL_NAME = "iMM904"
MODEL_ID = "iMM904"
MODEL_LOCATION = ""

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

REQUIRED_REACTIONS = ["EX_glc__D_e", "EX_o2_e", "BIOMASS_SC5_notrace"]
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
    """Apply constraint values based on CONSTRAINT_PARAMETER.
    This function initializes runtime constraint variables for the analysis runner.
    """
    global GAM_VALUE, NGAM_VALUE, OXYGEN_UPTAKE_RATE
    # GAM/NGAM handled explicitly if selected
    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    # Oxygen uptake rate (represented as positive magnitude here)
    elif CONSTRAINT_PARAMETER in ("oxygen_uptake_rate", "oxygen_availability"):
        # By default use baseline for model setup; test value stored separately
        OXYGEN_UPTAKE_RATE = BASELINE_OXYGEN_UPTAKE_RATE
    # Additional constraint types can be added as needed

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
    
    # Oxygen uptake stored as positive magnitude; ensure non-negative
    if OXYGEN_UPTAKE_RATE < 0:
        errors.append("OXYGEN_UPTAKE_RATE must be non-negative")
    
    # Check medium
    if MEDIUM_TYPE not in ["minimal", "rich", "custom"]:
        errors.append("MEDIUM_TYPE must be 'minimal', 'rich', or 'custom'")
    
    if not INORGANIC_EXCHANGES:
        warnings.append("INORGANIC_EXCHANGES is empty")
    
    # Check model objective presence (best-effort)
    if SET_OBJECTIVE is None:
        warnings.append("No SET_OBJECTIVE specified; using model default objective")
    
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
            'uptake_rate_baseline': BASELINE_OXYGEN_UPTAKE_RATE,
            'uptake_rate_test': TEST_OXYGEN_UPTAKE_RATE,
            'current_uptake_rate': OXYGEN_UPTAKE_RATE
        },
        'medium': {
            'type': MEDIUM_TYPE,
            'block_alternative_carbons': BLOCK_ALTERNATIVE_CARBON_SOURCES,
            'inorganic_exchanges': len(INORGANIC_EXCHANGES)
        },
        'model': {
            'recommended_model': MODEL_NAME,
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
    # Apply constraint values for initial configuration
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