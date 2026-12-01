"""
Constraint-Based Analysis Template Configuration  
This file contains all configurable slots for the Constraint-Based Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT / USER METADATA (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================
USER_RESEARCH_FOCUS = "Constraint-based analysis of nitrogen limitation (EX_nh4_e) on E. coli core growth"
USER_ORGANISM = "Escherichia coli K-12 (e_coli_core / E_coli_Core)"
USER_PRECISION_LEVEL = "standard"  # options: 'low', 'standard', 'high'

# =============================================================================
# CONSTRAINT SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# SLOT: Constraint parameter being varied
# Purpose: Specifies which parameter is being tested
# Format: String: "GAM", "NGAM", "glucose_uptake", "EX_nh4_e", etc.
# Impact: This is the PRIMARY parameter - determines what constraint to vary
CONSTRAINT_PARAMETER = "EX_nh4_e"

# SLOT: Baseline value
# Purpose: Reference value for the constraint parameter (positive magnitude)
# For exchange reactions we use positive magnitudes here (will be applied as negative uptake)
BASELINE_VALUE = 20.0  # corresponds to EX_nh4_e = -20 mmol/gDW/hr (baseline in plan)

# SLOT: Test value
# Purpose: Modified value for the constraint parameter (positive magnitude used here)
# Intended to represent the maximum magnitude tested (e.g., will apply -TEST_VALUE as uptake)
TEST_VALUE = 50.0  # will be applied as EX_nh4_e = -50 mmol/gDW/hr at most (matches sweep up to -50)

# SLOT: Expected effect direction
# Purpose: Predicted direction of change in biomass when constraint is tightened (more negative uptake)
EXPECTED_EFFECT_DIRECTION = "decrease"

# =============================================================================
# CONSTRAINT VALUES (APPLIED BASED ON CONSTRAINT_PARAMETER)
# =============================================================================

# SLOT: GAM value (if constraint is GAM)
GAM_VALUE = None  # use model default

# SLOT: NGAM value (if constraint is NGAM)
NGAM_VALUE = None  # use model default

# SLOT: Ammonium bound (applied as negative uptake in model)
# Format: Negative number (mmol/gDW/hr) when applied to model bounds
BASELINE_NH4_BOUND = -BASELINE_VALUE
NH4_BOUND = None  # will be set by apply_constraint_values() as -TEST_VALUE when relevant

# Suggested sweep values for ammonium (positive magnitudes); will be applied as negative uptakes
NH4_SWEEP_MAGNITUDES = [0, 1, 2, 5, 10, 20, 30, 50]  # corresponds to bounds [0, -1, -2, ... -50]

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"
CARBON_UPTAKE_RATE = 10.0  # corresponds to EX_glc__D_e = -10 mmol/gDW/hr

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

OXYGEN_AVAILABILITY = "aerobic"
OXYGEN_UPTAKE_RATE = 20.0  # corresponds to EX_o2_e = -20 mmol/gDW/hr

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
# ANALYSIS PARAMETERS
# =============================================================================

ESSENTIALITY_THRESHOLD = 0.01  # 1% of wild-type growth

CARBON_SOURCES = ["Glucose", "Fructose", "Acetate", "Succinate"]

CARBON_EXCHANGE_MAPPING = {
    "Glucose": "EX_glc__D_e",
    "Fructose": "EX_fru_e",
    "Acetate": "EX_ac_e",
    "Succinate": "EX_succ_e"
}

ENVIRONMENTAL_CONDITIONS = ["aerobic", "anaerobic"]

PH_CONDITIONS = {
    "pH_5": 5.0, "pH_7": 7.0, "pH_9": 9.0
}

TEMPERATURE_CONDITIONS = {
    "20C": 20, "37C": 37, "45C": 45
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
PERFORM_GROWTH_ANALYSIS = False  # targeted constraint analysis, so disabled
PERFORM_ENVIRONMENTAL_ANALYSIS = False
PERFORM_ESSENTIALITY_ANALYSIS = True  # include single gene/reaction deletions under baseline and constrained conditions
CREATE_VISUALIZATIONS = True

# Additional analysis feature toggles (not in original template) - set for planned analyses
PERFORM_SENSITIVITY_SWEEP = True  # sweep EX_nh4_e across NH4_SWEEP_MAGNITUDES
PERFORM_FVA = True  # compute flux variability analysis (optionally at 99% of optimum)
EXTRACT_SHADOW_PRICES = True  # extract dual values for exchange metabolites

# =============================================================================
# MODEL LOADING OPTIONS
# =============================================================================

MODEL_FORMAT = "auto"
PREPROCESS_MODEL = False
REMOVE_BLOCKED_REACTIONS = False

# Set objective to the biomass reaction used in the plan
SET_OBJECTIVE = "Biomass_Ecoli_core"

# =============================================================================
# VALIDATION AND ERROR HANDLING
# =============================================================================

REQUIRED_REACTIONS = ["EX_nh4_e", "EX_glc__D_e", "EX_o2_e", SET_OBJECTIVE]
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
    "ph": "pH Effects on Growth",
    "nh4_sweep": "Biomass vs NH4 uptake (EX_nh4_e)"
}

# =============================================================================
# SYSTEM PARAMETERS (PROVIDED BY experiment_core.py)
# =============================================================================

OUTPUT_DIR = ""
EXPERIMENT_RESULT_FILE = ""
MODEL_NAME = ""
MODEL_ID = ""
MODEL_LOCATION = ""

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def apply_constraint_values():
    """Apply constraint values based on CONSTRAINT_PARAMETER"""
    global GAM_VALUE, NGAM_VALUE, NH4_BOUND, BASELINE_NH4_BOUND
    
    if CONSTRAINT_PARAMETER == "GAM":
        GAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER == "NGAM":
        NGAM_VALUE = TEST_VALUE
    elif CONSTRAINT_PARAMETER.startswith("EX_"):
        # For exchange constraints (like EX_nh4_e), store negative uptake bounds
        # BASELINE_VALUE and TEST_VALUE are provided as positive magnitudes; apply as negative uptake bounds.
        NH4_BOUND = -TEST_VALUE
        BASELINE_NH4_BOUND = -BASELINE_VALUE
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
    
    # Required reactions presence can't be checked here (no model loaded), just validate format
    if not isinstance(REQUIRED_REACTIONS, list):
        warnings.append("REQUIRED_REACTIONS should be a list of reaction IDs")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'context': {
            'user_research_focus': USER_RESEARCH_FOCUS,
            'user_organism': USER_ORGANISM,
            'precision_level': USER_PRECISION_LEVEL
        },
        'constraint': {
            'parameter': CONSTRAINT_PARAMETER,
            'baseline_value_magnitude': BASELINE_VALUE,
            'test_value_magnitude': TEST_VALUE,
            'expected_direction': EXPECTED_EFFECT_DIRECTION,
            'gam_value': GAM_VALUE,
            'ngam_value': NGAM_VALUE,
            'baseline_nh4_bound': BASELINE_NH4_BOUND,
            'current_nh4_bound': NH4_BOUND,
            'nh4_sweep_magnitudes': NH4_SWEEP_MAGNITUDES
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
            'inorganic_exchanges_count': len(INORGANIC_EXCHANGES),
            'inorganic_exchanges': INORGANIC_EXCHANGES
        },
        'features': {
            'perform_fba': PERFORM_FBA,
            'perform_fva': PERFORM_FVA,
            'perform_sensitivity_sweep': PERFORM_SENSITIVITY_SWEEP,
            'perform_essentiality_analysis': PERFORM_ESSENTIALITY_ANALYSIS,
            'extract_shadow_prices': EXTRACT_SHADOW_PRICES,
            'create_visualizations': CREATE_VISUALIZATIONS
        },
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI,
            'save_intermediate_results': SAVE_INTERMEDIATE_RESULTS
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
    
    # Print context
    context = summary.get('context', {})
    print("\nCONTEXT / USER METADATA:")
    for k, v in context.items():
        print(f"  {k}: {v}")
    
    # Print constraint section
    constraint = summary.get('constraint', {})
    print("\nCONSTRAINT:")
    for key, value in constraint.items():
        print(f"  {key}: {value}")
    
    # Carbon source
    carbon = summary.get('carbon_source', {})
    print("\nCARBON SOURCE:")
    for key, value in carbon.items():
        print(f"  {key}: {value}")
    
    # Oxygen
    oxy = summary.get('oxygen', {})
    print("\nOXYGEN:")
    for key, value in oxy.items():
        print(f"  {key}: {value}")
    
    # Medium
    med = summary.get('medium', {})
    print("\nMEDIUM:")
    for key, value in med.items():
        if key == 'inorganic_exchanges':
            print(f"  {key}: {', '.join(value)}")
        else:
            print(f"  {key}: {value}")
    
    # Features
    feats = summary.get('features', {})
    print("\nFEATURES / ANALYSES ENABLED:")
    for key, value in feats.items():
        print(f"  {key}: {value}")
    
    # Output
    out = summary.get('output', {})
    print("\nOUTPUT:")
    for key, value in out.items():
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