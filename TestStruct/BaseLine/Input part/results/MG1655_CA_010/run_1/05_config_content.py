"""
Constraint-Based Analysis Template Configuration  
This file contains all configurable slots for the Constraint-Based Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT / USER METADATA (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================

# Research focus inferred from plan
USER_RESEARCH_FOCUS = "nitrogen_availability_effects_on_biomass_and_fluxes"

# Organism under study
USER_ORGANISM = "Escherichia coli K-12 MG1655"

# Precision level / desired rigor ("low", "medium", "high")
USER_PRECISION_LEVEL = "high"

# =============================================================================
# CONSTRAINT SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# SLOT: Constraint parameter being varied
# Purpose: Specifies which parameter is being tested
# Format: String: can be a descriptive name or specific exchange reaction
# From plan: varying nitrogen availability (ammonium)
CONSTRAINT_PARAMETER = "EX_nh4_e"  # ammonium uptake exchange reaction

# SLOT: Baseline value (positive magnitude, mmol/gDW/hr)
# Purpose: Reference value for the constraint parameter (magnitude)
# From plan recommendation: baseline (nitrogen_moderate) = 5.0 mmol/gDW/hr
BASELINE_VALUE = 5.0

# SLOT: Test value (positive magnitude, mmol/gDW/hr)
# Purpose: Modified value for the constraint parameter (magnitude)
# From plan recommendation: test (nitrogen_minimal) = 0.5 mmol/gDW/hr
TEST_VALUE = 0.5

# SLOT: Expected effect direction
# Purpose: Predicted direction of change in biomass under nitrogen limitation
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
GAM_VALUE = None  # not modified in this experiment

# SLOT: NGAM value (if constraint is NGAM)
NGAM_VALUE = None  # not modified in this experiment

# For clarity: numeric uptake bounds will be applied as negative flux bounds in model
# i.e., EX_nh4_e lower bound = -BASELINE_VALUE for baseline, -TEST_VALUE for test

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# SLOT: Carbon source exchange reaction
# Purpose: Specifies the carbon source
# From plan: glucose
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate (positive magnitude, mmol/gDW/hr)
# From plan recommended default: 10.0 (corresponds to -10 uptake bound)
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# From plan: aerobic
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate (positive magnitude, mmol/gDW/hr)
# From plan recommended default: 20.0 (corresponds to -20 uptake bound)
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# From plan: minimal
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions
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
# ANALYSIS PARAMETERS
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

# Growth analysis across carbon sources is not primary; keep disabled
PERFORM_GROWTH_ANALYSIS = False

# pH/temperature sweep not primary for this experiment
PERFORM_ENVIRONMENTAL_ANALYSIS = False

# Enable essentiality analysis (single deletions) as proposed in plan
PERFORM_ESSENTIALITY_ANALYSIS = True

# Enable visualizations (robustness plot, flux heatmap, etc.)
CREATE_VISUALIZATIONS = True

# Additionally enable secondary analyses implied by the plan:
# - FVA for significant reactions
# - Robustness analysis (biomass vs NH4 uptake)
PERFORM_FVA = True
PERFORM_ROBUSTNESS_ANALYSIS = True

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

MODEL_FORMAT = "mat"  # plan provided a .mat file
PREPROCESS_MODEL = False
REMOVE_BLOCKED_REACTIONS = False

# SLOT: Objective function to set
SET_OBJECTIVE = "Ec_biomass_iAF1260_core_59p81M"

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

REQUIRED_REACTIONS = [
    "Ec_biomass_iAF1260_core_59p81M",
    "EX_nh4_e",
    "EX_glc__D_e",
    "EX_o2_e"
]

# Fail if required reactions missing so user can confirm model contents
CONTINUE_ON_MISSING_REACTIONS = False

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
    "main_title": "Constraint-Based Analysis Results (Nitrogen Availability)",
    "carbon_sources": "Growth Rates on Different Carbon Sources",
    "aerobic_anaerobic": "Aerobic vs Anaerobic Growth",
    "temperature": "Temperature Effects on Growth",
    "ph": "pH Effects on Growth"
}

# =============================================================================
# SYSTEM PARAMETERS (PROVIDED BY experiment_core.py) - filled with plan defaults
# =============================================================================

OUTPUT_DIR = "./results"
EXPERIMENT_RESULT_FILE = "./results/experiment_results.json"
MODEL_NAME = "iAF1260"
MODEL_ID = "iAF1260"
MODEL_LOCATION = "./downloads/iAF1260.mat"

# =============================================================================
# ADDITIONAL HELPER VARIABLES (for clarity in downstream code)
# =============================================================================

# Nitrogen exchange reaction and bound magnitudes (positive magnitudes)
NITROGEN_EXCHANGE = "EX_nh4_e"
NITROGEN_BASELINE = BASELINE_VALUE  # 5.0 mmol/gDW/hr
NITROGEN_TEST = TEST_VALUE         # 0.5 mmol/gDW/hr

# Interpretation: model uptake bounds will be set as negative values:
# baseline lower bound = -NITROGEN_BASELINE, test lower bound = -NITROGEN_TEST

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER.
    This function sets GAM/NGAM if those are the constrained parameters.
    For exchange-based constraints (e.g., EX_nh4_e), downstream code should
    read BASELINE_VALUE/TEST_VALUE and apply negative uptake bounds accordingly.
    """
    global GAM_VALUE, NGAM_VALUE

    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    # For exchange reactions (e.g., EX_nh4_e) no GAM/NGAM assignment is necessary here.

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []

    # Check constraint parameter
    if not CONSTRAINT_PARAMETER:
        errors.append("CONSTRAINT_PARAMETER cannot be empty")

    # Baseline/Test values must be positive magnitudes (uptake magnitudes)
    try:
        if BASELINE_VALUE <= 0:
            errors.append("BASELINE_VALUE must be positive")
    except Exception:
        errors.append("BASELINE_VALUE must be a positive number")

    try:
        if TEST_VALUE <= 0:
            errors.append("TEST_VALUE must be positive")
    except Exception:
        errors.append("TEST_VALUE must be a positive number")

    if EXPECTED_EFFECT_DIRECTION not in ["increase", "decrease", "no_change"]:
        warnings.append("EXPECTED_EFFECT_DIRECTION should be 'increase', 'decrease', or 'no_change'")

    # Check carbon source
    if not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE cannot be empty")

    try:
        if CARBON_UPTAKE_RATE <= 0:
            errors.append("CARBON_UPTAKE_RATE must be positive")
    except Exception:
        errors.append("CARBON_UPTAKE_RATE must be a positive number")

    # Check oxygen
    if OXYGEN_AVAILABILITY not in ["aerobic", "anaerobic"]:
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")

    try:
        if OXYGEN_UPTAKE_RATE < 0:
            errors.append("OXYGEN_UPTAKE_RATE must be non-negative")
    except Exception:
        errors.append("OXYGEN_UPTAKE_RATE must be a number")

    # Check medium
    if MEDIUM_TYPE not in ["minimal", "rich", "custom"]:
        errors.append("MEDIUM_TYPE must be 'minimal', 'rich', or 'custom'")

    if not INORGANIC_EXCHANGES:
        warnings.append("INORGANIC_EXCHANGES is empty")

    # Model file presence check (string)
    if not MODEL_LOCATION:
        warnings.append("MODEL_LOCATION is empty; ensure the model file path is set")

    # Required reactions validity basic check
    if not isinstance(REQUIRED_REACTIONS, list):
        errors.append("REQUIRED_REACTIONS must be a list")

    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'user': {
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
            'ngam_value': NGAM_VALUE,
            'nitrogen_exchange': NITROGEN_EXCHANGE,
            'nitrogen_baseline_magnitude': NITROGEN_BASELINE,
            'nitrogen_test_magnitude': NITROGEN_TEST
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
            'inorganic_exchanges_count': len(INORGANIC_EXCHANGES)
        },
        'model': {
            'name': MODEL_NAME,
            'location': MODEL_LOCATION,
            'format': MODEL_FORMAT,
            'objective': SET_OBJECTIVE
        },
        'analysis_flags': {
            'perform_fba': PERFORM_FBA,
            'perform_fva': PERFORM_FVA,
            'perform_robustness': PERFORM_ROBUSTNESS_ANALYSIS,
            'perform_essentiality': PERFORM_ESSENTIALITY_ANALYSIS,
            'visualizations': CREATE_VISUALIZATIONS
        },
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI,
            'output_dir': OUTPUT_DIR
        },
        'validation': {
            'errors': errors,
            'warnings': warnings
        }
    }

if __name__ == "__main__":
    # Apply constraint values (GAM/NGAM if appropriate)
    apply_constraint_values()

    summary = get_config_summary()
    print("Constraint-Based Analysis Configuration Summary:")
    print("=" * 80)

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
        print(f"\n✅ Configuration is valid and ready for the experimental pipeline.")