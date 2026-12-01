"""
Phenotype Prediction Analysis Template Configuration
This file contains all configurable slots for the Phenotype Prediction analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Phenotype Prediction template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# USER / EXPERIMENT METADATA
# =============================================================================

# User-specified organism and experiment focus
USER_ORGANISM = "Saccharomyces cerevisiae BY4741"
USER_RESEARCH_FOCUS = "phenotype_prediction"
USER_PRECISION_LEVEL = "standard"

# Additional experiment-specific metadata
OBJECTIVE_FUNCTION = "BIOMASS_SC5_notrace"  # user-specified objective function name in Yeast5
OPTIMIZATION_METHOD = "FBA"                 # optimization method: FBA
OBJECTIVE_DIRECTION = "maximize"            # objective direction

# =============================================================================
# CARBON SOURCE SPECIFICATION (PRIMARY PARAMETER)
# =============================================================================

# SLOT: Carbon source to test
# Purpose: Specifies the carbon source for phenotype prediction
# Format: Exchange reaction ID string (e.g., "EX_fru_e")
# Impact: This is the PRIMARY parameter - determines which carbon source to test
# Example: "EX_fru_e" for fructose, "EX_gal_e" for galactose
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source
# Format: Positive number (mmol/gDW/h)
# Impact: Limits carbon availability
# Range: Typically 10.0 (standard FBA) to 20.0 (high)
# Default: 10.0 (standard uptake rate for realistic growth prediction)
# Example: 10.0 for standard phenotype prediction
# Note: Do NOT use 1000.0 "unlimited" - causes unrealistic high growth rates
CARBON_UPTAKE_RATE = 10.0  # Default: standard uptake rate

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
# Impact: Determines oxygen exchange bounds and metabolic pathways
# Example: "aerobic" for aerobic growth testing
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen (if aerobic)
# Format: Positive number (mmol/gDW/h)
# Impact: Limits oxygen availability in aerobic conditions
# Range: Typically 20.0 or 1000.0 (unlimited)
# Example: 20.0 for standard aerobic, 1000.0 for unlimited
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Format: String: "minimal", "rich", or "custom"
# Impact: Determines which nutrients are available
# Example: "minimal" for minimal medium growth testing
MEDIUM_TYPE = "minimal"

# SLOT: Nitrogen source
# Purpose: Specifies the nitrogen source
# Format: String: "ammonia", "nitrate", etc.
# Impact: Determines nitrogen nutrient availability
# Example: "ammonia" for standard minimal medium
NITROGEN_SOURCE = "ammonia"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions to make available
# Format: List of exchange reaction IDs
# Impact: These exchanges set to unlimited uptake (-1000)
# Note: Essential inorganic nutrients for minimal medium
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# Purpose: Whether to block other carbon sources for single carbon source testing
# Format: Boolean (True/False)
# Impact: True ensures single carbon source, False allows multiple
# Example: True for phenotype testing on specific carbon source
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# GROWTH THRESHOLD
# =============================================================================

# SLOT: Growth threshold
# Purpose: Minimum growth rate to classify as "can grow"
# Format: Positive number (h⁻¹)
# Impact: Determines boundary between growth and no-growth classification
# Range: Typically 0.001 to 0.1 h⁻¹
# Standard: 0.01 h⁻¹ (Biolog phenotype testing)
# Example: 0.01 for standard classification
GROWTH_THRESHOLD = 0.01

# =============================================================================
# GENE KNOCKOUT CONFIGURATION (NEW)
# =============================================================================

# SLOT: Gene knockout list
# Purpose: List of genes to knock out for phenotype prediction
# Format: List of gene IDs (e.g., ["b2278", "b1276"])
# Impact: These genes will be deleted from the model before FBA
# Example: ["YBL047C"] for yeast, ["b0001"] for E. coli
# Note: Empty list [] means no gene knockouts (wildtype)
GENE_KNOCKOUT_LIST = ["YOR359W"]  # extracted from user: gene_knockout: YOR359W

# =============================================================================
# NUTRIENT AVAILABILITY CONFIGURATION (NEW)
# =============================================================================

# SLOT: Specific nutrients to block/limit
# Purpose: Dictionary of nutrients that should be unavailable or limited
# Format: Dict {exchange_id: availability_status}
# Impact: Controls specific nutrient availability beyond standard medium
# Example: {"EX_btn_e": False} to block biotin for auxotrophy testing
# Note: False = blocked (lb=0), True = available, float = specific limit

# User specified: fatty acid supplementation: minimal medium lacking fatty acid
# Map 'fatty acid' to a generic fatty acid exchange ID "EX_fa_e"
# (Yeast5 may use specific fatty acid exchange IDs; this generic mapping
# captures the user's intent to block fatty acid uptake.)
NUTRIENT_AVAILABILITY = {"EX_fa_e": False}

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

# SLOT: Figure size for plots (width, height)
# Purpose: Controls the dimensions of generated plots in inches
# Format: Tuple of (width, height) in inches
# Impact: Larger figures provide better detail but use more memory
# Example: (20, 16) for large detailed plots
FIGURE_SIZE = (12, 10)

# SLOT: DPI for saved figures
# Purpose: Controls the resolution of saved figure files
# Format: Integer representing dots per inch
# Impact: Higher DPI produces sharper images but larger file sizes
# Example: 300 for publication quality, 150 for screen display
DPI = 300

# SLOT: Figure format
# Purpose: Format for saving visualizations
# Format: String: "png", "pdf", "svg"
# Impact: File format for output figures
# Example: "png" for raster images
FIGURE_FORMAT = "png"

# =============================================================================
# PRECISION CONFIGURATION
# =============================================================================

# SLOT: Growth rate precision
# Purpose: Number of decimal places for growth rate reporting
# Format: Integer (number of decimal places)
# Impact: Controls decimal precision in output
# Example: 4 for 0.1234, 6 for 0.123456
GROWTH_RATE_PRECISION = 6

# SLOT: Summary precision
# Purpose: Number of decimal places for summary statistics
# Format: Integer (number of decimal places)
# Impact: Controls decimal precision in reports
# Example: 3 for 0.123
SUMMARY_PRECISION = 3

# =============================================================================
# ANALYSIS CONFIGURATION
# =============================================================================

# SLOT: Calculate wildtype baseline
# Purpose: Whether to run wildtype (no knockout) analysis for comparison
# Format: Boolean (True/False)
# Impact: If True, runs analysis both with and without knockouts
# Example: True for gene knockout studies
CALCULATE_WILDTYPE_BASELINE = True

# SLOT: Enable extended analysis
# Purpose: Whether to run additional multi-condition analyses
# Format: Boolean (True/False)
# Impact: If True, runs environmental/nutrient limitation/metabolite analysis
# Note: Extended analysis provides richer insights but takes more time
# Default: False for fast single-condition prediction
ENABLE_EXTENDED_ANALYSIS = False

# =============================================================================
# EXTENDED ANALYSIS PARAMETERS (ONLY USED IF ENABLE_EXTENDED_ANALYSIS = True)
# =============================================================================

# Parameters for extended multi-condition scanning
# These are preserved from original implementation but not used by default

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
# SYSTEM PARAMETERS (DO NOT MODIFY)
# =============================================================================

# These are filled by the system, not by LLM
MODEL_NAME = "{{{{MODEL_NAME}}}}"
MODEL_ID = "{{{{MODEL_ID}}}}"
MODEL_LOCATION = "{{{{MODEL_LOCATION}}}}"
OUTPUT_DIR = "{{{{OUTPUT_DIR}}}}"
EXPERIMENT_RESULT_FILE = "{{{{EXPERIMENT_RESULT_FILE}}}}"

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
        'experiment': {
            'organism': USER_ORGANISM,
            'objective_function': OBJECTIVE_FUNCTION,
            'optimization_method': OPTIMIZATION_METHOD,
            'objective_direction': OBJECTIVE_DIRECTION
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
    # Print configuration summary when run directly
    summary = get_config_summary()
    print("Phenotype Prediction Analysis Configuration Summary:")
    print("=" * 60)
    
    # Print experiment metadata
    print("\nEXPERIMENT METADATA:")
    for k, v in summary['experiment'].items():
        print(f"  {k}: {v}")
    
    print("\nCARBON SOURCE:")
    for key, value in summary['carbon_source'].items():
        print(f"  {key}: {value}")
    
    print("\nOXYGEN:")
    for key, value in summary['oxygen'].items():
        print(f"  {key}: {value}")
    
    print("\nMEDIUM:")
    for key, value in summary['medium'].items():
        print(f"  {key}: {value}")
    
    print(f"\nGROWTH THRESHOLD: {summary['growth_threshold']}")
    print(f"\nGENE KNOCKOUTS: {summary['gene_knockouts']}")
    print(f"\nNUTRIENT AVAILABILITY: {summary['nutrient_availability']}")
    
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