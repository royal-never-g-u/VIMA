# Pathway Analysis Template Configuration
# This file contains all configurable slots for the Pathway Analysis template.
# Agent system has modified these values to customize the analysis for the provided experimental plan.
# OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern

# -----------------------------------------------------------------------------
# Metadata filled from experimental plan
# -----------------------------------------------------------------------------
USER_RESEARCH_FOCUS = "Pathway Analysis - Pyruvate_Metabolism"
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_PRECISION_LEVEL = "high"

# -----------------------------------------------------------------------------
# PATHWAY SPECIFICATION (PRIMARY PARAMETERS)
# -----------------------------------------------------------------------------

# Pathway subsystem to analyze (extracted from experimental plan: focus on pyruvate metabolism)
PATHWAY_SUBSYSTEM = "Pyruvate_Metabolism"

# Key reactions in the pathway
# NOTE: No explicit key_reactions list was provided in the experimental plan.
# Per instructions, do not invent defaults. Leave empty to be populated from model annotations or by user.
KEY_REACTIONS = []

# Pathway analysis method
# Chosen based on plan: sum of absolute fluxes normalized by biomass flux is intended.
# Using "flux_sum_normalized" to indicate normalization by biomass flux.
PATHWAY_ANALYSIS_METHOD = "flux_sum_normalized"

# Activity threshold (default sensitive detection)
ACTIVITY_THRESHOLD = 0.01

# -----------------------------------------------------------------------------
# CARBON SOURCE CONFIGURATION
# -----------------------------------------------------------------------------

# Carbon source exchange reaction (glucose -> EX_glc__D_e for iJO1366 / BiGG mapping)
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# Carbon uptake rate (positive value; experimental plan suggested typical -10 mmol/gDW/h)
CARBON_UPTAKE_RATE = 10.0

# -----------------------------------------------------------------------------
# OXYGEN CONFIGURATION
# -----------------------------------------------------------------------------

# Oxygen availability (aerobic per plan)
OXYGEN_AVAILABILITY = "aerobic"

# Oxygen uptake rate (typical aerobic default suggested in plan)
OXYGEN_UPTAKE_RATE = 20.0

# -----------------------------------------------------------------------------
# MEDIUM CONFIGURATION
# -----------------------------------------------------------------------------

# Medium type (minimal per plan)
MEDIUM_TYPE = "minimal"

# Inorganic exchanges to open (template defaults retained)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# Block alternative carbon sources for single-carbon minimal conditions (True for minimal)
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# -----------------------------------------------------------------------------
# MODEL / OBJECTIVE / FILE LOCATIONS (from experimental plan)
# -----------------------------------------------------------------------------

# Model file provided by user
MODEL_LOCATION = "./downloads/iJO1366.mat"
MODEL_NAME = "iJO1366"
MODEL_ID = "iJO1366"  # identifier to use in scripts

# Objective reaction specified in plan (user requested confirmation)
# Keep as provided; code should verify existence in the model at runtime.
OBJECTIVE_REACTION = "BIOMASS_Ec_iJO1366_core_53p95M"

# Use model default GAM/NGAM values unless overridden
USE_MODEL_GAM_NGAM = True

# Output locations (set sensible defaults; can be overridden by experiment_core)
OUTPUT_DIR = "./results/pathway_analysis"
EXPERIMENT_RESULT_FILE = "pathway_analysis_results.json"

# -----------------------------------------------------------------------------
# OUTPUT CONFIGURATION
# -----------------------------------------------------------------------------

FIGURE_SIZE = (16, 12)
DPI = 300
FIGURE_FORMAT = "png"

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

# Report sections chosen to match proposed report in the plan
REPORT_SECTIONS = [
    "methods",
    "flux_distribution",
    "pathway_summary",
    "fva_results",
    "top_contributors",
    "essentiality_analysis",
    "knockout_analysis",
    "figures",
    "statistical_analysis"
]

# -----------------------------------------------------------------------------
# VISUALIZATION CONFIGURATION
# -----------------------------------------------------------------------------

PLOT_STYLE = "seaborn-v0_8-darkgrid"
SEABORN_PALETTE = "husl"

COLORS = {
    'lethal': '#d62728',    # Red
    'severe': '#ff7f0e',    # Orange
    'mild': '#ffbb78',      # Light orange
    'minimal': '#2ca02c'    # Green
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
# These may be overridden by experiment_core at runtime; set to sensible defaults.
# If experiment_core will populate these, it can overwrite them.
# Do not modify unless necessary.
# -----------------------------------------------------------------------------

# MODEL_LOCATION, MODEL_NAME, MODEL_ID already set above for runtime scripts to use.
# OUTPUT_DIR and EXPERIMENT_RESULT_FILE already set above.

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
        warnings.append("KEY_REACTIONS is empty — populate from model annotations or provide custom list for Pyruvate_Metabolism")
    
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
        'model': {
            'model_location': MODEL_LOCATION,
            'model_name': MODEL_NAME,
            'objective_reaction': OBJECTIVE_REACTION,
            'use_model_gam_ngam': USE_MODEL_GAM_NGAM
        },
        'output': {
            'output_dir': OUTPUT_DIR,
            'result_file': EXPERIMENT_RESULT_FILE,
            'figure_size': FIGURE_SIZE,
            'dpi': DPI,
            'figure_format': FIGURE_FORMAT
        },
        'validation': {
            'errors': errors,
            'warnings': warnings
        }
    }

if __name__ == "__main__":
    summary = get_config_summary()
    print("Pathway Analysis Configuration Summary:")
    print("=" * 68)
    
    meta = summary['metadata']
    print(f"\nMETADATA:")
    for k, v in meta.items():
        print(f"  {k}: {v}")
    
    print(f"\nPATHWAY:")
    for k, v in summary['pathway'].items():
        print(f"  {k}: {v}")
    
    print(f"\nCARBON SOURCE:")
    for k, v in summary['carbon_source'].items():
        print(f"  {k}: {v}")
    
    print(f"\nOXYGEN:")
    for k, v in summary['oxygen'].items():
        print(f"  {k}: {v}")
    
    print(f"\nMEDIUM:")
    for k, v in summary['medium'].items():
        print(f"  {k}: {v}")
    
    print(f"\nMODEL:")
    for k, v in summary['model'].items():
        print(f"  {k}: {v}")
    
    print(f"\nOUTPUT:")
    for k, v in summary['output'].items():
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
        print(f"\n✅ Configuration is valid (subject to KEY_REACTIONS being populated).")