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
# Format: String: "GAM", "NGAM", "glucose_uptake", "EX_nh4_e", etc.
# Impact: This is the PRIMARY parameter - determines what constraint to vary
# Example: "GAM", "NGAM"
CONSTRAINT_PARAMETER = "EX_nh4_e"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter (positive magnitude)
# Format: Positive number with appropriate units
# Impact: Used for comparison with test value
# For exchange uptake rates, this is the absolute magnitude (uptake LB will be -value)
# Example: baseline EX_nh4_e lower bound = -1000 (effectively unconstrained) -> 1000.0
BASELINE_VALUE = 1000.0

# SLOT: Test value
# Purpose: Modified value for the constraint parameter
# Format: Positive number
# Impact: The value to test against baseline
# Example: test EX_nh4_e lower bound = -1 -> 1.0
TEST_VALUE = 1.0

# SLOT: Expected effect direction
# Purpose: Predicted direction of change (biomass expected to)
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
GAM_VALUE = None  # Set to TEST_VALUE if CONSTRAINT_PARAMETER == "GAM"

# SLOT: NGAM value (if constraint is NGAM)
# Purpose: Non-Growth-Associated Maintenance value
# Format: Positive number (mmol ATP/gDW/hr)
# Impact: Affects ATPM reaction flux
NGAM_VALUE = None  # Set to TEST_VALUE if CONSTRAINT_PARAMETER == "NGAM"

# SLOT: Nitrogen exchange reaction (primary constraint target)
# Purpose: Exchange reaction ID for nitrogen source (ammonium)
NITROGEN_EXCHANGE = "EX_nh4_e"

# SLOT: Nitrogen uptake baseline (absolute magnitude; LB = -value)
# Purpose: Baseline (nitrogen-excess) uptake magnitude
NITROGEN_UPTAKE_BASELINE = BASELINE_VALUE  # 1000.0 (effectively unconstrained)

# SLOT: Nitrogen uptake test (absolute magnitude; LB = -value)
# Purpose: Test (nitrogen-limited) uptake magnitude
NITROGEN_UPTAKE_TEST = TEST_VALUE  # 1.0 mmol/gDW/h (moderate limitation)

# SLOT: Optional severe nitrogen uptake limit
NITROGEN_UPTAKE_SEVERE = 0.1  # mmol/gDW/h (optional severe limitation)

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# SLOT: Carbon source exchange reaction
# Purpose: Specifies the carbon source
# Format: Exchange reaction ID string
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate (absolute magnitude)
# Purpose: Maximum uptake rate for carbon source (LB = -value)
CARBON_UPTAKE_RATE = 10.0  # mmol/gDW/h

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate (absolute magnitude; LB = -value)
# Purpose: Maximum uptake rate for oxygen
OXYGEN_UPTAKE_RATE = 20.0  # mmol/gDW/h

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# Purpose: Whether to block other carbon sources
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# OUTPUT CONFIGURATION
# =============================================================================

# SLOT: Figure size for plots
FIGURE_SIZE = (16, 12)

# SLOT: DPI for saved figures
DPI = 300

# =============================================================================
# ANALYSIS PARAMETERS (ADDED FOR COMPREHENSIVE ANALYSIS)
# =============================================================================

# SLOT: Essentiality threshold for reaction knockout
ESSENTIALITY_THRESHOLD = 0.01

# SLOT: Carbon sources to test for growth capability
CARBON_SOURCES = ["Glucose", "Fructose", "Acetate", "Succinate"]

# SLOT: Carbon source to exchange reaction mapping
CARBON_EXCHANGE_MAPPING = {
    "Glucose": "EX_glc__D_e",
    "Fructose": "EX_fru_e",
    "Acetate": "EX_ac_e",
    "Succinate": "EX_succ_e"
}

# SLOT: Environmental conditions to test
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

# Additional recommended analyses from experimental plan
PERFORM_FVA = True  # Flux Variability Analysis on key reactions
PERFORM_NITROGEN_SWEEP = True  # Sweep EX_nh4_e from 0 to -10 (or log-scale) to produce biomass curve
COMPUTE_DUALS = True  # Extract shadow prices/duals for nitrogen exchange

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

MODEL_FORMAT = "mat"  # user provided a .mat COBRA model
PREPROCESS_MODEL = False
REMOVE_BLOCKED_REACTIONS = False

# SLOT: Objective function to set
# Using the suggested biomass reaction from e_coli_core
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
MODEL_NAME = "e_coli_core"
MODEL_ID = "E_coli_Core"
MODEL_LOCATION = "./downloads/e_coli_core.mat"

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER"""
    global GAM_VALUE, NGAM_VALUE
    global NITROGEN_UPTAKE_BASELINE, NITROGEN_UPTAKE_TEST

    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER in ["EX_nh4_e", "nitrogen_uptake", "NH4_uptake"]:
        # Interpret BASELINE_VALUE and TEST_VALUE as absolute magnitudes for uptake
        NITROGEN_UPTAKE_BASELINE = float(BASELINE_VALUE)
        NITROGEN_UPTAKE_TEST = float(TEST_VALUE)
    # Add more constraint types as needed

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []

    # Check constraint parameters
    if not CONSTRAINT_PARAMETER:
        errors.append("CONSTRAINT_PARAMETER cannot be empty")

    try:
        if float(BASELINE_VALUE) <= 0:
            errors.append("BASELINE_VALUE must be positive")
    except Exception:
        errors.append("BASELINE_VALUE must be a number")

    try:
        if float(TEST_VALUE) <= 0:
            errors.append("TEST_VALUE must be positive")
    except Exception:
        errors.append("TEST_VALUE must be a number")

    if EXPECTED_EFFECT_DIRECTION not in ["increase", "decrease", "no_change"]:
        warnings.append("EXPECTED_EFFECT_DIRECTION should be 'increase', 'decrease', or 'no_change'")

    # Check carbon source
    if not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE cannot be empty")

    try:
        if float(CARBON_UPTAKE_RATE) <= 0:
            errors.append("CARBON_UPTAKE_RATE must be positive")
    except Exception:
        errors.append("CARBON_UPTAKE_RATE must be a number")

    # Check oxygen
    if OXYGEN_AVAILABILITY not in ["aerobic", "anaerobic"]:
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")

    try:
        if float(OXYGEN_UPTAKE_RATE) < 0:
            errors.append("OXYGEN_UPTAKE_RATE must be non-negative")
    except Exception:
        errors.append("OXYGEN_UPTAKE_RATE must be a number")

    # Check medium
    if MEDIUM_TYPE not in ["minimal", "rich", "custom"]:
        errors.append("MEDIUM_TYPE must be 'minimal', 'rich', or 'custom'")

    if not INORGANIC_EXCHANGES:
        warnings.append("INORGANIC_EXCHANGES is empty")

    # Check nitrogen uptake values
    try:
        if float(NITROGEN_UPTAKE_BASELINE) < 0:
            errors.append("NITROGEN_UPTAKE_BASELINE must be non-negative")
    except Exception:
        errors.append("NITROGEN_UPTAKE_BASELINE must be a number")

    try:
        if float(NITROGEN_UPTAKE_TEST) <= 0:
            errors.append("NITROGEN_UPTAKE_TEST must be positive")
    except Exception:
        errors.append("NITROGEN_UPTAKE_TEST must be a number")

    # Check model format
    if MODEL_FORMAT not in ["auto", "sbml", "json", "mat"]:
        errors.append("MODEL_FORMAT must be one of: 'auto', 'sbml', 'json', 'mat'")

    # Check required reactions list type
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
            'nitrogen_exchange': NITROGEN_EXCHANGE,
            'nitrogen_baseline': NITROGEN_UPTAKE_BASELINE,
            'nitrogen_test': NITROGEN_UPTAKE_TEST,
            'nitrogen_severe': NITROGEN_UPTAKE_SEVERE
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
        'analysis_flags': {
            'perform_fba': PERFORM_FBA,
            'perform_fva': PERFORM_FVA,
            'perform_nitrogen_sweep': PERFORM_NITROGEN_SWEEP,
            'compute_duals': COMPUTE_DUALS,
            'create_visualizations': CREATE_VISUALIZATIONS
        },
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI
        },
        'model': {
            'model_format': MODEL_FORMAT,
            'model_location': MODEL_LOCATION,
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