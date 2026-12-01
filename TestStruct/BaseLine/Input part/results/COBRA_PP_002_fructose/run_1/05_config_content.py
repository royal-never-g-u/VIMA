"""
Phenotype Prediction Analysis Template Configuration
This file contains all configurable slots for the Phenotype Prediction analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Phenotype Prediction template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT METADATA (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================
USER_RESEARCH_FOCUS = "Phenotype Prediction"
USER_ORGANISM = "Escherichia coli K-12"
USER_PRECISION_LEVEL = "standard"

# =============================================================================
# CARBON SOURCE SPECIFICATION (PRIMARY PARAMETER)
# =============================================================================

# SLOT: Carbon source to test
# Purpose: Specifies the carbon source for phenotype prediction
# Format: Exchange reaction ID string (e.g., "EX_fru_e")
# Impact: This is the PRIMARY parameter - determines which carbon source to test
# Based on Experimental Plan: fructose specified with EX_fru_e lower bound = -10.0
CARBON_SOURCE_EXCHANGE = "EX_fru_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source
# Format: Positive number (mmol/gDW/h)
# Impact: Limits carbon availability
# Based on Experimental Plan: EX_fru_e lower bound = -10.0 -> uptake rate = 10.0
CARBON_UPTAKE_RATE = 10.0  # standard uptake rate (NOT 1000.0)

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
# Based on Experimental Plan: user-specified "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen (if aerobic)
# Format: Positive number (mmol/gDW/h)
# Based on Experimental Plan: suggested EX_o2_e = -20 mmol/gDW/hr -> use 20.0
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Based on Experimental Plan: minimal (user-specified)
MEDIUM_TYPE = "minimal"

# SLOT: Nitrogen source
# Purpose: Specifies the nitrogen source
# Based on Experimental Plan: standard minimal medium -> ammonia
NITROGEN_SOURCE = "ammonia"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions to make available
# Based on template defaults for minimal medium
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# Purpose: Whether to block other carbon sources for single carbon source testing
# Logic: True for minimal medium
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# GROWTH THRESHOLD
# =============================================================================

# SLOT: Growth threshold
# Purpose: Minimum growth rate to classify as "can grow"
# Based on Experimental Plan: 0.01 1/hr (user-specified)
GROWTH_THRESHOLD = 0.01

# =============================================================================
# GENE KNOCKOUT CONFIGURATION (NEW)
# =============================================================================

# SLOT: Gene knockout list
# Purpose: List of genes to knock out for phenotype prediction
# Based on Experimental Plan: no gene knockouts specified
GENE_KNOCKOUT_LIST = []

# =============================================================================
# NUTRIENT AVAILABILITY CONFIGURATION (NEW)
# =============================================================================

# SLOT: Specific nutrients to block/limit
# Purpose: Dictionary of nutrients that should be unavailable or limited
# Based on Experimental Plan: no specific nutrient blocks mentioned
NUTRIENT_AVAILABILITY = {}

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

# SLOT: Figure size for plots (width, height)
FIGURE_SIZE = (12, 10)

# SLOT: DPI for saved figures
DPI = 300

# SLOT: Figure format
FIGURE_FORMAT = "png"

# =============================================================================
# PRECISION CONFIGURATION
# =============================================================================

# SLOT: Growth rate precision
GROWTH_RATE_PRECISION = 6

# SLOT: Summary precision
SUMMARY_PRECISION = 3

# =============================================================================
# ANALYSIS CONFIGURATION
# =============================================================================

# SLOT: Calculate wildtype baseline
CALCULATE_WILDTYPE_BASELINE = True

# SLOT: Enable extended analysis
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
# SYSTEM PARAMETERS (FILLED FROM EXPERIMENTAL PLAN WHERE APPLICABLE)
# =============================================================================

MODEL_NAME = "e_coli_core"
MODEL_ID = "E_coli_Core"
MODEL_LOCATION = "./downloads/e_coli_core.mat"
OUTPUT_DIR = "./results"
EXPERIMENT_RESULT_FILE = "./results/experiment_results.json"

# Confirmed objective function name (from plan)
MODEL_OBJECTIVE = "Biomass_Ecoli_core"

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
    
    if CARBON_UPTAKE_RATE <= 0:
        errors.append("CARBON_UPTAKE_RATE must be positive")
    
    if OXYGEN_AVAILABILITY not in ["aerobic", "anaerobic"]:
        errors.append("OXYGEN_AVAILABILITY must be 'aerobic' or 'anaerobic'")
    
    if OXYGEN_UPTAKE_RATE < 0:
        errors.append("OXYGEN_UPTAKE_RATE must be non-negative")
    
    if MEDIUM_TYPE not in ["minimal", "rich", "custom"]:
        errors.append("MEDIUM_TYPE must be 'minimal', 'rich', or 'custom'")
    
    if GROWTH_THRESHOLD <= 0:
        errors.append("GROWTH_THRESHOLD must be positive")
    
    if not INORGANIC_EXCHANGES:
        warnings.append("INORGANIC_EXCHANGES is empty - may cause medium issues")
    
    # Check if figure size is valid
    if len(FIGURE_SIZE) != 2 or FIGURE_SIZE[0] <= 0 or FIGURE_SIZE[1] <= 0:
        errors.append("FIGURE_SIZE must be a tuple of two positive numbers")
    
    # Check if DPI is positive
    if DPI <= 0:
        errors.append("DPI must be positive")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'metadata': {
            'user_research_focus': USER_RESEARCH_FOCUS,
            'user_organism': USER_ORGANISM,
            'user_precision_level': USER_PRECISION_LEVEL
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
            'nitrogen_source': NITROGEN_SOURCE,
            'block_alternative_carbons': BLOCK_ALTERNATIVE_CARBON_SOURCES,
            'inorganic_exchanges': len(INORGANIC_EXCHANGES)
        },
        'growth_threshold': GROWTH_THRESHOLD,
        'gene_knockouts': GENE_KNOCKOUT_LIST,
        'nutrient_availability': NUTRIENT_AVAILABILITY,
        'model': {
            'name': MODEL_NAME,
            'id': MODEL_ID,
            'location': MODEL_LOCATION,
            'objective': MODEL_OBJECTIVE
        },
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI,
            'format': FIGURE_FORMAT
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
    print("=" * 60)
    
    # Metadata
    meta = summary.get('metadata', {})
    print("\nMETADATA:")
    for k, v in meta.items():
        print(f"  {k}: {v}")
    
    # Carbon and oxygen
    print("\nCARBON SOURCE:")
    cs = summary['carbon_source']
    print(f"  exchange_id: {cs['exchange_id']}")
    print(f"  uptake_rate: {cs['uptake_rate']}")
    
    oxy = summary['oxygen']
    print("\nOXYGEN:")
    print(f"  availability: {oxy['availability']}")
    print(f"  uptake_rate: {oxy['uptake_rate']}")
    
    # Medium
    med = summary['medium']
    print("\nMEDIUM:")
    for k, v in med.items():
        print(f"  {k}: {v}")
    
    # Growth threshold
    print(f"\nGROWTH_THRESHOLD: {summary['growth_threshold']}")
    
    # Gene knockouts and nutrients
    print(f"\nGENE_KNOCKOUT_LIST: {summary['gene_knockouts']}")
    print(f"NUTRIENT_AVAILABILITY: {summary['nutrient_availability']}")
    
    # Model
    model_info = summary['model']
    print("\nMODEL:")
    for k, v in model_info.items():
        print(f"  {k}: {v}")
    
    # Output
    out = summary['output']
    print("\nOUTPUT:")
    for k, v in out.items():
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