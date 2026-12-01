"""
Pathway Analysis Template Configuration
This file contains all configurable slots for the Pathway Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT / USER METADATA (inferred from Experimental Plan)
# =============================================================================

# User research focus inferred from plan
USER_RESEARCH_FOCUS = "Pathway Analysis"

# Organism specified in plan
USER_ORGANISM = "Saccharomyces cerevisiae BY4741"

# Precision level inferred (standard FBA precision)
USER_PRECISION_LEVEL = "standard"

# =============================================================================
# PATHWAY SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# SLOT: Pathway subsystem to analyze
# Source: experimental plan (selected pathway_name)
PATHWAY_SUBSYSTEM = "Peroxisomal_Beta_Oxidation"

# SLOT: Key reactions in the pathway
# Note: The experimental plan did not list explicit reaction IDs for the peroxisomal
# beta-oxidation pathway. Per instructions, do not invent IDs — leave as empty list
# for the user to populate with model-specific reaction IDs (e.g., from iMM904).
KEY_REACTIONS = []

# SLOT: Pathway analysis method
# From plan: sum of absolute fluxes suggested
PATHWAY_ANALYSIS_METHOD = "flux_sum"

# SLOT: Activity threshold
ACTIVITY_THRESHOLD = 0.01

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# Source: experimental plan -> glucose
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# Source: recommended uptake bounds in plan (use positive value here)
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

OXYGEN_AVAILABILITY = "aerobic"

# Source: recommended oxygen uptake in plan
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

MEDIUM_TYPE = "minimal"

# For minimal medium, block alternative carbon sources
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# Use template/default inorganic exchanges (recommended minimal salts)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# =============================================================================
# MODEL / SYSTEM PARAMETERS (inferred/recommended)
# =============================================================================

# User requested Yeast5 but plan recommends substituting with iMM904 (confirmed by plan)
# MODEL_LOCATION and other runtime-managed fields remain empty (set by experiment_core)
MODEL_LOCATION = ""
MODEL_NAME = "iMM904"
MODEL_ID = "iMM904"
OUTPUT_DIR = ""
EXPERIMENT_RESULT_FILE = ""

# =============================================================================
# OUTPUT CONFIGURATION
# =============================================================================

FIGURE_SIZE = (16, 12)
DPI = 300
FIGURE_FORMAT = "png"

# =============================================================================
# PRECISION CONFIGURATION
# =============================================================================

GROWTH_RATE_PRECISION = 6
SUMMARY_PRECISION = 3

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================

MIN_PATHWAY_SIZE = 3

# From plan: use model defaults for GAM/NGAM and biomass unless user requests mapping
KNOCKOUT_GROWTH_THRESHOLD = 0.01

# FVA fraction recommended in template
FVA_FRACTION_OF_OPTIMUM = 0.9

LETHAL_THRESHOLD = 0.99
SEVERE_THRESHOLD = 0.50
MILD_THRESHOLD = 0.10

MAX_PATHWAYS_TO_DISPLAY = 10
SIGNIFICANCE_LEVEL = 0.05

# =============================================================================
# FEATURE FLAGS
# =============================================================================

# From experimental plan: user may want additional analyses (FVA, sampling, knockouts).
# Defaults enable statistical and knockout analyses; user can modify as needed.
ENABLE_STATISTICAL_ANALYSIS = True

# REPORT_SECTIONS set to include the sections proposed in the plan:
#   - flux table (reaction-level fluxes for pathway)
#   - FVA_ranges (flux variability)
#   - pathway_ranking (activity score)
#   - visualization (flux maps / plots)
#   - knockout_analysis (single/gene knockouts)
#   - statistical_analysis (if enabled)
REPORT_SECTIONS = [
    "flux_table",
    "FVA_ranges",
    "pathway_ranking",
    "visualization",
    "knockout_analysis",
    "statistical_analysis"
]

# =============================================================================
# VISUALIZATION CONFIGURATION
# =============================================================================

PLOT_STYLE = "seaborn-v0_8-darkgrid"
SEABORN_PALETTE = "husl"

COLORS = {
    'lethal': '#d62728',    # Red
    'severe': '#ff7f0e',    # Orange
    'mild': '#ffbb78',      # Light orange
    'minimal': '#2ca02c'    # Green
}

# =============================================================================
# PATHWAY CATEGORIZATION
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

# These are set by experiment_core and ideally left blank here
# (MODEL_NAME/MODEL_ID set above based on plan recommendation)
# MODEL_LOCATION = ""
# OUTPUT_DIR = ""
# EXPERIMENT_RESULT_FILE = ""

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []
    
    # Check pathway parameters
    if not PATHWAY_SUBSYSTEM:
        errors.append("PATHWAY_SUBSYSTEM cannot be empty")
    
    if not KEY_REACTIONS or len(KEY_REACTIONS) == 0:
        warnings.append("KEY_REACTIONS is empty — populate with model-specific reaction IDs for Peroxisomal_Beta_Oxidation")
    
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
        'meta': {
            'user_research_focus': USER_RESEARCH_FOCUS,
            'user_organism': USER_ORGANISM,
            'model_name': MODEL_NAME,
            'model_id': MODEL_ID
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