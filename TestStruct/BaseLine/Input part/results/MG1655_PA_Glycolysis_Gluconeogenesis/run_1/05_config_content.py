"""
Pathway Analysis Template Configuration
This file contains all configurable slots for the Pathway Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# -----------------------------------------------------------------------------
# CONTEXT / USER METADATA (inferred from experimental plan)
# -----------------------------------------------------------------------------
USER_RESEARCH_FOCUS = "Pathway Analysis - central carbon metabolism (glycolysis)"
USER_ORGANISM = "Escherichia coli K-12 (iAF1260 model)"
USER_PRECISION_LEVEL = "standard"  # options: 'low', 'standard', 'high'

# -----------------------------------------------------------------------------
# PATHWAY SPECIFICATION (PRIMARY PARAMETERS)
# -----------------------------------------------------------------------------

# Pathway subsystem to analyze (extracted from experimental plan)
PATHWAY_SUBSYSTEM = "Glycolysis/Gluconeogenesis"

# Key reactions in the pathway (extracted from experimental plan)
KEY_REACTIONS = [
    "PGI", "PFK", "FBA", "TPI", "GAPD",
    "PGK", "PGM", "ENO", "PYK"
]

# Pathway analysis method (user-specified: sum of absolute fluxes)
PATHWAY_ANALYSIS_METHOD = "flux_sum"

# Activity threshold (default/sensitive detection)
ACTIVITY_THRESHOLD = 0.01

# -----------------------------------------------------------------------------
# CARBON SOURCE CONFIGURATION
# -----------------------------------------------------------------------------

# Carbon source exchange reaction (glucose)
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# Carbon uptake rate (positive value; plan specified EX_glc uptake of -10.0)
CARBON_UPTAKE_RATE = 10.0

# -----------------------------------------------------------------------------
# OXYGEN CONFIGURATION
# -----------------------------------------------------------------------------

# Oxygen availability (user-specified)
OXYGEN_AVAILABILITY = "aerobic"

# Oxygen uptake rate (not specified by user -> use aerobic default)
OXYGEN_UPTAKE_RATE = 20.0

# Record how oxygen bound decision was made
EX_O2_BOUND_SELECTION = "model_default_or_suggested"  # choices: "model_default", "suggest_-20", "custom"

# -----------------------------------------------------------------------------
# MEDIUM CONFIGURATION
# -----------------------------------------------------------------------------

# Medium type (user-specified)
MEDIUM_TYPE = "minimal"

# Inorganic exchanges to open (template defaults)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# Block alternative carbon sources when using single carbon minimal medium
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# If using a standard minimal medium, use a typical M9-like set (flag to instruct experiment_core)
USE_STANDARD_M9 = True

# -----------------------------------------------------------------------------
# MODEL / RUN CONFIGURATION
# -----------------------------------------------------------------------------

# Model file provided by user
MODEL_LOCATION = "./downloads/iAF1260.mat"
MODEL_NAME = "iAF1260"
MODEL_ID = "iAF1260"

# Objective function and optimization method
OBJECTIVE_FUNCTION_NAME = "Ec_biomass_iAF1260_core_59p81M"
OPTIMIZATION_METHOD = "FBA"  # primary method specified in plan

# Permission to load local model file (user confirmation required in plan; default conservative)
CONFIRM_LOAD_MODEL = False

# Execution output paths (defaults inferred)
OUTPUT_DIR = "./results/iAF1260_pathway_analysis"
EXPERIMENT_RESULT_FILE = "pathway_analysis_results_iAF1260.json"

# Temperature (for documentation only)
TEMPERATURE_C = 37.0

# -----------------------------------------------------------------------------
# OUTPUT CONFIGURATION
# -----------------------------------------------------------------------------

FIGURE_SIZE = (16, 12)
DPI = 300
FIGURE_FORMAT = "png"

# Report sections derived from experimental plan (expected outputs)
REPORT_SECTIONS = [
    "flux_distribution",        # reaction IDs and fluxes (model.optimize().fluxes)
    "pathway_activity_score",   # sum(|flux_i|) over pathway reactions
    "reaction_fluxes",          # reaction-level fluxes for key reactions (PGI, PFK, ...)
    "pathway_ranking",          # rank of pathway activity among other central pathways
    "interpretation",           # qualitative interpretation tying fluxes to metabolic state
    "essentiality_analysis",    # optional: reaction/gene essentiality (user may request)
    "fva_summary"               # optional: FVA summary if requested
]

# -----------------------------------------------------------------------------
# PRECISION CONFIGURATION
# -----------------------------------------------------------------------------

GROWTH_RATE_PRECISION = 6
SUMMARY_PRECISION = 3

# -----------------------------------------------------------------------------
# ANALYSIS PARAMETERS
# -----------------------------------------------------------------------------

MIN_PATHWAY_SIZE = 3
KNOCKOUT_GROWTH_THRESHOLD = 0.01
FVA_FRACTION_OF_OPTIMUM = 0.9

LETHAL_THRESHOLD = 0.99
SEVERE_THRESHOLD = 0.50
MILD_THRESHOLD = 0.10

MAX_PATHWAYS_TO_DISPLAY = 10
SIGNIFICANCE_LEVEL = 0.05

# -----------------------------------------------------------------------------
# FEATURE FLAGS
# -----------------------------------------------------------------------------

ENABLE_STATISTICAL_ANALYSIS = True
ENABLE_FVA = False  # not explicitly requested; keep disabled by default
ENABLE_KNOCKOUT_ANALYSIS = False  # optional follow-up; disabled until requested
ENABLE_FLUX_SAMPLING = False

# -----------------------------------------------------------------------------
# VISUALIZATION CONFIGURATION
# -----------------------------------------------------------------------------

PLOT_STYLE = "seaborn-v0_8-darkgrid"
SEABORN_PALETTE = "husl"

COLORS = {
    'lethal': '#d62728',
    'severe': '#ff7f0e',
    'mild': '#ffbb78',
    'minimal': '#2ca02c'
}

# -----------------------------------------------------------------------------
# PATHWAY CATEGORIZATION
# -----------------------------------------------------------------------------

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

# -----------------------------------------------------------------------------
# SYSTEM PARAMETERS (provided by experiment_core)
# -----------------------------------------------------------------------------

# These are set by experiment_core and should not be modified here unless explicitly required
# (Defaults filled from experimental plan where available)
# MODEL_LOCATION, MODEL_NAME, MODEL_ID already set above based on plan
# OUTPUT_DIR and EXPERIMENT_RESULT_FILE set above as inferred defaults

# -----------------------------------------------------------------------------
# HELPER FUNCTIONS
# -----------------------------------------------------------------------------

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []
    
    # Check pathway parameters
    if not PATHWAY_SUBSYSTEM:
        errors.append("PATHWAY_SUBSYSTEM cannot be empty")
    
    if not KEY_REACTIONS or len(KEY_REACTIONS) == 0:
        warnings.append("KEY_REACTIONS is empty")
    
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
    
    # Model file and objective checks (best-effort warnings; loading requires confirmation)
    if not MODEL_LOCATION:
        warnings.append("MODEL_LOCATION is empty; model will not be loaded")
    if not OBJECTIVE_FUNCTION_NAME:
        warnings.append("OBJECTIVE_FUNCTION_NAME not set; objective may be auto-selected by model loader")
    if not CONFIRM_LOAD_MODEL:
        warnings.append("CONFIRM_LOAD_MODEL is False; the pipeline will not load the local model until user confirmation")
    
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
            'uptake_rate': OXYGEN_UPTAKE_RATE,
            'o2_bound_selection': EX_O2_BOUND_SELECTION
        },
        'medium': {
            'type': MEDIUM_TYPE,
            'block_alternative_carbons': BLOCK_ALTERNATIVE_CARBON_SOURCES,
            'use_standard_m9': USE_STANDARD_M9,
            'inorganic_exchanges_count': len(INORGANIC_EXCHANGES)
        },
        'model': {
            'location': MODEL_LOCATION,
            'name': MODEL_NAME,
            'id': MODEL_ID,
            'objective': OBJECTIVE_FUNCTION_NAME,
            'confirm_load_model': CONFIRM_LOAD_MODEL
        },
        'output': {
            'output_dir': OUTPUT_DIR,
            'result_file': EXPERIMENT_RESULT_FILE,
            'figure_size': FIGURE_SIZE,
            'dpi': DPI
        },
        'report': {
            'sections': REPORT_SECTIONS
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
    
    # Print metadata
    metadata = summary['metadata']
    print(f"\nMETADATA:")
    for k, v in metadata.items():
        print(f"  {k}: {v}")
    
    # Print pathway config
    pathway = summary['pathway']
    print(f"\nPATHWAY:")
    for k, v in pathway.items():
        print(f"  {k}: {v}")
    
    # Print carbon/oxygen/medium
    carbon = summary['carbon_source']
    oxygen = summary['oxygen']
    medium = summary['medium']
    print(f"\nCARBON SOURCE:")
    for k, v in carbon.items():
        print(f"  {k}: {v}")
    print(f"\nOXYGEN:")
    for k, v in oxygen.items():
        print(f"  {k}: {v}")
    print(f"\nMEDIUM:")
    for k, v in medium.items():
        print(f"  {k}: {v}")
    
    # Print model and output info
    model_info = summary['model']
    output_info = summary['output']
    print(f"\nMODEL:")
    for k, v in model_info.items():
        print(f"  {k}: {v}")
    print(f"\nOUTPUT:")
    for k, v in output_info.items():
        print(f"  {k}: {v}")
    
    # Report sections
    print(f"\nREPORT SECTIONS: {', '.join(REPORT_SECTIONS)}")
    
    errors = summary['validation']['errors']
    warnings = summary['validation']['warnings']
    
    if errors:
        print(f"\nVALIDATION ERRORS:")
        for error in errors:
            print(f"  - {error}")
    
    if warnings:
        print(f"\nVALIDATION WARNINGS:")
        for warning in warnings:
            print(f"  - {warning}")
    
    if not errors:
        print(f"\nConfiguration validated (no errors).")