"""
Pathway Analysis Template Configuration
This file contains all configurable slots for the Pathway Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# USER / EXPERIMENT CONTEXT (inferred from Experimental Plan)
# =============================================================================
USER_RESEARCH_FOCUS = "Pathway Analysis - Methionine biosynthesis"
USER_ORGANISM = "Saccharomyces cerevisiae BY4741"
USER_PRECISION_LEVEL = "standard"

# Selected model (user requested Yeast5 but unavailable; alternative chosen)
# Recommended alternative: iMM904
MODEL_NAME = "iMM904"
MODEL_ID = "iMM904"
MODEL_LOCATION = ""  # set by experiment_core or user (path to model file)

# Use model default biomass reaction (recommended)
USE_MODEL_BIOMASS = True
REQUESTED_BIOMASS = "BIOMASS_SC5_notrace"  # user provided; mapping not supplied
BIOMASS_MAPPING = {}  # mapping to be provided if user insists on non-default biomass

# =============================================================================
# PATHWAY SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# Pathway subsystem to analyze (extracted from user-provided pathway_name)
PATHWAY_SUBSYSTEM = "Amino Acid Biosynthesis - Methionine"

# Key reactions in the pathway
# NOTE: User did not provide explicit key_reactions. Per instructions these are primary
# parameters extracted from user input; none were supplied. Leave empty to prompt mapping
# or allow automatic extraction from model annotations at runtime.
KEY_REACTIONS = []

# Pathway analysis method
PATHWAY_ANALYSIS_METHOD = "flux_sum"

# Activity threshold (mmol/gDW/h)
ACTIVITY_THRESHOLD = 0.01

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# Carbon source (user specified glucose) mapped to exchange ID
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# Carbon uptake rate (positive number; user suggested -10 mmol/gDW/h -> use 10.0)
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# Oxygen availability (user specified aerobic)
OXYGEN_AVAILABILITY = "aerobic"

# Oxygen uptake rate (user allowed unconstrained or -20; use standard aerobic default)
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# Medium type (user specified minimal)
MEDIUM_TYPE = "minimal"

# Block alternative carbon sources for minimal single-carbon condition
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# Inorganic exchanges to open (template defaults)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# =============================================================================
# ANALYSIS FEATURE FLAGS (defaults inferred from plan recommendations)
# =============================================================================

# Core analyses
ENABLE_FBA = True
ENABLE_FVA = True                 # recommended in plan
ENABLE_KNOCKOUT_ANALYSIS = True   # recommended for bottleneck identification
ENABLE_FLUX_SAMPLING = False      # optional; default False unless requested
ENABLE_MOMA = False               # optional; default off unless perturbation study requested

# If knockouts enabled, use single-gene and single-reaction knockouts by default
KNOCKOUT_TARGETS = "genes"  # options: "genes", "reactions", "both"

# =============================================================================
# OUTPUT CONFIGURATION
# =============================================================================

FIGURE_SIZE = (16, 12)
DPI = 300
FIGURE_FORMAT = "png"

# Report sections (include pathway_activity and FVA/knockout outputs as requested)
REPORT_SECTIONS = [
    "pathway_categorization",
    "pathway_activity",
    "essentiality_analysis",
    "knockout_analysis",
    "fva_results",
    "statistical_analysis"
]

# File outputs
OUTPUT_DIR = ""               # to be set by experiment_core or user
EXPERIMENT_RESULT_FILE = ""   # to be set at runtime

# =============================================================================
# PRECISION CONFIGURATION
# =============================================================================

GROWTH_RATE_PRECISION = 6
SUMMARY_PRECISION = 3

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================

MIN_PATHWAY_SIZE = 3
KNOCKOUT_GROWTH_THRESHOLD = 0.01
FVA_FRACTION_OF_OPTIMUM = 0.9

LETHAL_THRESHOLD = 0.99
SEVERE_THRESHOLD = 0.50
MILD_THRESHOLD = 0.10

MAX_PATHWAYS_TO_DISPLAY = 10
SIGNIFICANCE_LEVEL = 0.05

# =============================================================================
# VISUALIZATION / STYLING
# =============================================================================

PLOT_STYLE = "seaborn-v0_8-darkgrid"
SEABORN_PALETTE = "husl"
COLORS = {
    'lethal': '#d62728',
    'severe': '#ff7f0e',
    'mild': '#ffbb78',
    'minimal': '#2ca02c'
}

# =============================================================================
# PATHWAY CATEGORIZATION - template defaults retained
# =============================================================================

PATHWAY_CATEGORIES = [
    "Glycolysis",
    "TCA_Cycle",
    "Pentose_Phosphate",
    "Respiratory_Chain",
    "Fermentation",
    "Biomass_Formation",
    "Transport",
    "Other"
]

GLYCOLYSIS_METABOLITES = [
    "g6p", "f6p", "fdp", "dhap", "g3p", "13dpg", "3pg", "2pg", "pep", "pyr"
]

TCA_METABOLITES = [
    "cit", "icit", "akg", "succoa", "succ", "fum", "mal", "oaa"
]

PPP_METABOLITES = [
    "6pgl", "6pgc", "ru5p", "r5p", "xu5p", "s7p", "e4p"
]

RESPIRATORY_METABOLITES = [
    "q8h2", "q8", "nadh", "nad", "fadh2", "fad", "o2", "h2o"
]

FERMENTATION_METABOLITES = [
    "etoh", "ac", "for", "lac"
]

CELLULAR_FUNCTIONS = {
    "Energy_Production": [],
    "Biosynthesis": [],
    "Transport": [],
    "Catabolism": []
}

# =============================================================================
# SYSTEM PARAMETERS (provided by experiment_core)
# =============================================================================

# These are set by experiment_core and should not be modified here
# Keeping placeholders (will be filled by the execution environment)
# MODEL_LOCATION, MODEL_NAME, MODEL_ID already set above as needed

# =============================================================================
# HELPER FLAGS / MAPPINGS FOR RUNTIME BEHAVIOR
# =============================================================================

# Whether to automatically extract pathway reactions from model annotations
AUTO_EXTRACT_KEY_REACTIONS = True  # If True and KEY_REACTIONS empty, code will find reactions annotated to PATHWAY_SUBSYSTEM

# If AUTO_EXTRACT_KEY_REACTIONS is False and KEY_REACTIONS empty, execution will prompt for mapping
AUTO_EXTRACT_STRATEGY = "subsystem_annotation"  # options: 'subsystem_annotation', 'metabolite_pattern', 'user_prompt'

# If blocking alternative carbon sources, provide a list of common carbon exchanges to close at runtime
COMMON_CARBON_EXCHANGES = [
    "EX_sucr_e", "EX_fructose_e", "EX_gal_e", "EX_glyc_e", "EX_pyr_e", "EX_ac_e", "EX_lac__D_e"
]

# =============================================================================
# VALIDATION / SANITY CHECKS
# =============================================================================

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []
    
    # Check pathway parameters
    if not PATHWAY_SUBSYSTEM:
        errors.append("PATHWAY_SUBSYSTEM cannot be empty")
    
    if not KEY_REACTIONS or len(KEY_REACTIONS) == 0:
        # Per experimental plan, KEY_REACTIONS were not provided. Warn and allow AUTO_EXTRACT.
        warnings.append("KEY_REACTIONS is empty; enable AUTO_EXTRACT_KEY_REACTIONS to derive reactions from model annotations at runtime")
    
    if ACTIVITY_THRESHOLD <= 0:
        errors.append("ACTIVITY_THRESHOLD must be positive")
    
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
    
    # Check precision parameters
    if GROWTH_RATE_PRECISION < 0:
        errors.append("GROWTH_RATE_PRECISION must be non-negative")
    
    if SUMMARY_PRECISION < 0:
        errors.append("SUMMARY_PRECISION must be non-negative")
    
    # Check analysis parameters
    if MIN_PATHWAY_SIZE < 1:
        errors.append("MIN_PATHWAY_SIZE must be at least 1")
    
    if not (0 <= KNOCKOUT_GROWTH_THRESHOLD <= 1):
        errors.append("KNOCKOUT_GROWTH_THRESHOLD must be between 0 and 1")
    
    if not (0 <= FVA_FRACTION_OF_OPTIMUM <= 1):
        errors.append("FVA_FRACTION_OF_OPTIMUM must be between 0 and 1")
    
    # Check thresholds
    if not (0 <= LETHAL_THRESHOLD <= 1):
        errors.append("LETHAL_THRESHOLD must be between 0 and 1")
    
    if not (0 <= SEVERE_THRESHOLD <= 1):
        errors.append("SEVERE_THRESHOLD must be between 0 and 1")
    
    if not (0 <= MILD_THRESHOLD <= 1):
        errors.append("MILD_THRESHOLD must be between 0 and 1")
    
    if LETHAL_THRESHOLD <= SEVERE_THRESHOLD or SEVERE_THRESHOLD <= MILD_THRESHOLD:
        warnings.append("Threshold order should be: LETHAL > SEVERE > MILD")
    
    # Check model selection vs user original request
    if MODEL_NAME.lower() in ["yeast5", "yeast_5", "yeast-5"]:
        warnings.append("User requested Yeast5 which is unsupported; ensure MODEL_NAME points to an available alternative (iMM904 recommended)")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'context': {
            'research_focus': USER_RESEARCH_FOCUS,
            'organism': USER_ORGANISM,
            'selected_model': MODEL_NAME
        },
        'pathway': {
            'subsystem': PATHWAY_SUBSYSTEM,
            'key_reactions': KEY_REACTIONS,
            'analysis_method': PATHWAY_ANALYSIS_METHOD,
            'activity_threshold': ACTIVITY_THRESHOLD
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
        'analyses': {
            'fba': ENABLE_FBA,
            'fva': ENABLE_FVA,
            'knockouts': ENABLE_KNOCKOUT_ANALYSIS,
            'flux_sampling': ENABLE_FLUX_SAMPLING,
            'moma': ENABLE_MOMA
        },
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI,
            'report_sections': REPORT_SECTIONS
        },
        'validation': {
            'errors': errors,
            'warnings': warnings
        }
    }

if __name__ == "__main__":
    summary = get_config_summary()
    print("Pathway Analysis Configuration Summary:")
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