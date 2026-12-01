"""
Phenotype Prediction Analysis Template Configuration
This file contains all configurable slots for the Phenotype Prediction analysis template.
Agent system modified these values based on the provided experimental plan.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT / USER METADATA (inferred from Experimental Plan)
# =============================================================================
USER_RESEARCH_FOCUS = "Phenotype Prediction"
USER_ORGANISM = "Escherichia coli K-12"
USER_PRECISION_LEVEL = "standard"
SUBSTRATE_TYPE = "mixed"

# =============================================================================
# CARBON SOURCE SPECIFICATION (PRIMARY PARAMETER)
# =============================================================================

# For mixed substrates we represent the carbon sources as a list.
# Primary carbon sources specified by user: glucose + acetate
CARBON_SOURCE_EXCHANGE = ["EX_glc__D_e", "EX_ac_e"]

# Representative carbon uptake rate (positive number, mmol/gDW/h).
# The experimental plan specifies explicit uptake constraints for each carbon source;
# this scalar is kept as a standard per-carbon reference and must be positive.
CARBON_UPTAKE_RATE = 5.0  # per-carbon reference uptake rate (mmol/gDW/h)

# Detailed uptake constraints provided by user (exchange reaction bounds as negative fluxes).
# These are authoritative for setting reaction lower bounds in the model.
UPTAKE_CONSTRAINTS = {
    "EX_glc__D_e": -5.0,   # glucose uptake (mmol/gDW/h)
    "EX_ac_e": -5.0,       # acetate uptake (mmol/gDW/h)
    # Oxygen bound not specified by user; suggested default for aerobic is -20.0
    "EX_o2_e": -20.0
}

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# User specified aerobic conditions
OXYGEN_AVAILABILITY = "aerobic"

# Oxygen uptake rate (positive number; used to set EX_o2_e lower bound as -OXYGEN_UPTAKE_RATE)
# EX_o2_e was not provided by user; using suggested default for aerobic conditions.
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# Minimal medium as specified by user
MEDIUM_TYPE = "minimal"

# Because the user explicitly requested mixed carbon sources (glucose + acetate),
# allow multiple carbon sources rather than blocking alternatives.
BLOCK_ALTERNATIVE_CARBON_SOURCES = False

# Standard inorganic exchanges for minimal medium
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# Nitrogen source inferred as standard minimal medium ammonia
NITROGEN_SOURCE = "ammonia"

# =============================================================================
# GROWTH THRESHOLD
# =============================================================================

# Default growth threshold for classifying "grow" vs "no-grow"
GROWTH_THRESHOLD = 0.01

# =============================================================================
# GENE KNOCKOUT CONFIGURATION (NEW)
# =============================================================================

# No gene knockouts provided in the experimental plan => wildtype
GENE_KNOCKOUT_LIST = []

# =============================================================================
# NUTRIENT AVAILABILITY CONFIGURATION (NEW)
# =============================================================================

# No nutrient blocks were specified in the plan
NUTRIENT_AVAILABILITY = {}

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

FIGURE_SIZE = (12, 10)
DPI = 300
FIGURE_FORMAT = "png"

# =============================================================================
# PRECISION CONFIGURATION
# =============================================================================

GROWTH_RATE_PRECISION = 6
SUMMARY_PRECISION = 3

# =============================================================================
# ANALYSIS CONFIGURATION
# =============================================================================

# Run a wildtype baseline since user did not request knockouts but baseline is useful
CALCULATE_WILDTYPE_BASELINE = True

# Single-condition phenotype prediction (fast)
ENABLE_EXTENDED_ANALYSIS = False

# =============================================================================
# EXTENDED ANALYSIS PARAMETERS (ONLY USED IF ENABLE_EXTENDED_ANALYSIS = True)
# =============================================================================

AEROBIC_OXYGEN_UPTAKE = -20.0
ANAEROBIC_OXYGEN_UPTAKE = 0.0

GLUCOSE_CONCENTRATIONS = [1, 2, 5, 10, 15, 20]
OXYGEN_CONCENTRATIONS = [0, 5, 10, 15, 20, 25]
PHOSPHATE_CONCENTRATIONS = [0.1, 0.5, 1, 2, 5, 10]

HIGH_GLUCOSE_UPTAKE = -20.0
LOW_GLUCOSE_UPTAKE = -5.0

KEY_METABOLITES = ['EX_ac_e', 'EX_etoh_e', 'EX_for_e', 'EX_lac__D_e', 'EX_succ_e']
FLUX_THRESHOLD = 0.01

ENABLE_KM_ANALYSIS = False
ENABLE_STATISTICAL_ANALYSIS = False

COLORS = {
    'aerobic': '#2E8B57',
    'anaerobic': '#DC143C',
    'glucose': '#FF6B6B',
    'oxygen': '#4ECDC4',
    'phosphate': '#45B7D1'
}

REPORT_SECTIONS = ['environmental_conditions', 'nutrient_limitation', 'metabolite_production']

# =============================================================================
# MODEL / SYSTEM PARAMETERS (populated from Experimental Plan)
# =============================================================================

MODEL_NAME = "E_coli_Core"
MODEL_ID = "E_coli_Core"
MODEL_LOCATION = "./downloads/e_coli_core.mat"
OUTPUT_DIR = "./results"
EXPERIMENT_RESULT_FILE = "./results/phenotype_prediction_result.json"

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []
    
    # Check critical parameters
    if not CARBON_SOURCE_EXCHANGE:
        errors.append("CARBON_SOURCE_EXCHANGE cannot be empty")
    
    # CARBON_UPTAKE_RATE must be numeric and positive
    try:
        if CARBON_UPTAKE_RATE <= 0:
            errors.append("CARBON_UPTAKE_RATE must be positive")
    except Exception:
        errors.append("CARBON_UPTAKE_RATE must be a positive number")
    
    if OXYGEN_AVAILABILITY not in ["aerobic", "anaerobic"]:
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    
    # OXYGEN_UPTAKE_RATE must be non-negative (stored as positive scalar)
    try:
        if OXYGEN_UPTAKE_RATE < 0:
            errors.append("OXYGEN_UPTAKE_RATE must be non-negative")
    except Exception:
        errors.append("OXYGEN_UPTAKE_RATE must be a numeric value")
    
    if MEDIUM_TYPE not in ["minimal", "rich", "custom"]:
        errors.append("MEDIUM_TYPE must be 'minimal', 'rich', or 'custom'")
    
    if GROWTH_THRESHOLD <= 0:
        errors.append("GROWTH_THRESHOLD must be positive")
    
    if not INORGANIC_EXCHANGES:
        warnings.append("INORGANIC_EXCHANGES is empty - may cause medium issues")
    
    # Check if figure size is valid
    try:
        if len(FIGURE_SIZE) != 2 or FIGURE_SIZE[0] <= 0 or FIGURE_SIZE[1] <= 0:
            errors.append("FIGURE_SIZE must be a tuple of two positive numbers")
    except Exception:
        errors.append("FIGURE_SIZE must be a tuple of two positive numbers")
    
    # Check if DPI is positive
    try:
        if DPI <= 0:
            errors.append("DPI must be positive")
    except Exception:
        errors.append("DPI must be a positive integer")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'meta': {
            'user_focus': USER_RESEARCH_FOCUS,
            'organism': USER_ORGANISM,
            'substrate_type': SUBSTRATE_TYPE
        },
        'carbon_source': {
            'exchange_id': CARBON_SOURCE_EXCHANGE,
            'representative_uptake_rate': CARBON_UPTAKE_RATE,
            'detailed_uptake_constraints': UPTAKE_CONSTRAINTS
        },
        'oxygen': {
            'availability': OXYGEN_AVAILABILITY,
            'uptake_rate': OXYGEN_UPTAKE_RATE
        },
        'medium': {
            'type': MEDIUM_TYPE,
            'nitrogen_source': NITROGEN_SOURCE,
            'block_alternative_carbons': BLOCK_ALTERNATIVE_CARBON_SOURCES,
            'inorganic_exchanges': len(INORGANIC_EXCHANGES)
        },
        'growth_threshold': GROWTH_THRESHOLD,
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI,
            'format': FIGURE_FORMAT,
            'result_file': EXPERIMENT_RESULT_FILE
        },
        'model': {
            'name': MODEL_NAME,
            'id': MODEL_ID,
            'location': MODEL_LOCATION
        },
        'validation': {
            'errors': errors,
            'warnings': warnings
        }
    }

if __name__ == "__main__":
    # Print configuration summary when run directly
    summary = get_config_summary()
    print("Phenotype Prediction Analysis Configuration Summary:")
    print("=" * 72)
    
    meta = summary.get('meta', {})
    print(f"\nUSER CONTEXT:")
    for k, v in meta.items():
        print(f"  {k}: {v}")
    
    print(f"\nCARBON SOURCE:")
    cs = summary['carbon_source']
    print(f"  exchange_id: {cs['exchange_id']}")
    print(f"  representative_uptake_rate: {cs['representative_uptake_rate']}")
    print(f"  detailed_uptake_constraints: {cs['detailed_uptake_constraints']}")
    
    oxy = summary['oxygen']
    print(f"\nOXYGEN:")
    print(f"  availability: {oxy['availability']}")
    print(f"  uptake_rate: {oxy['uptake_rate']}")
    
    med = summary['medium']
    print(f"\nMEDIUM:")
    for k, v in med.items():
        print(f"  {k}: {v}")
    
    out = summary['output']
    print(f"\nOUTPUT:")
    for k, v in out.items():
        print(f"  {k}: {v}")
    
    model = summary['model']
    print(f"\nMODEL:")
    for k, v in model.items():
        print(f"  {k}: {v}")
    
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