# Pathway Analysis Template Configuration (modified per Experimental Plan)
# Generated for: Saccharomyces cerevisiae BY4741, pathway "Cofactor Biosynthesis - Biotin"
# Model: iMM904 (substitute for requested Yeast5 which is not available)

# =============================================================================
# USER / CONTEXT
# =============================================================================
USER_ORGANISM = "Saccharomyces cerevisiae BY4741"
USER_RESEARCH_FOCUS = "Cofactor Biosynthesis - Biotin pathway analysis"
USER_PRECISION_LEVEL = "standard"  # options: "low", "standard", "high"

# =============================================================================
# PATHWAY SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# Pathway subsystem to analyze (extracted from experimental plan)
PATHWAY_SUBSYSTEM = "Cofactor Biosynthesis - Biotin"

# Key reactions in the pathway (inferred plausible reaction IDs for biotin biosynthesis)
# Note: These IDs are provided as informed placeholders and should be mapped to
# the model-specific reaction IDs (iMM904) prior to running analyses.
KEY_REACTIONS = [
    "BIOF",  # 8-amino-7-oxononanoate synthase (BioF)
    "BIOA",  # 7,8-diaminopelargonic acid aminotransferase (BioA)
    "BIOD",  # Dethiobiotin synthase (BioD)
    "BIOB"   # Biotin synthase (BioB)
]

# Pathway analysis method (default from plan: sum of absolute fluxes)
PATHWAY_ANALYSIS_METHOD = "flux_sum"

# Activity threshold for classifying pathway as active
ACTIVITY_THRESHOLD = 0.01

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# Carbon source exchange reaction (glucose provided by user)
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# Carbon uptake rate (user suggested default -10 mmol/gDW/hr -> absolute value used)
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# Oxygen availability (user specified "aerobic")
OXYGEN_AVAILABILITY = "aerobic"

# Oxygen uptake rate (user suggested default -20 mmol/gDW/hr -> absolute value used)
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# Medium type (user specified "minimal")
MEDIUM_TYPE = "minimal"

# Inorganic exchanges to open (template defaults for minimal medium)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# Block alternative carbon sources (True for minimal single carbon source)
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# MODEL / SYSTEM PARAMETERS
# =============================================================================

# Model selection: user requested Yeast5 (not available) -> substitute iMM904
MODEL_NAME = "iMM904"
MODEL_ID = "iMM904_Scerevisiae_BY4741"
MODEL_LOCATION = ""  # set by experiment_core or pipeline when available
OUTPUT_DIR = ""
EXPERIMENT_RESULT_FILE = ""

# Objective reaction: substitute Yeast5 objective with iMM904 biomass (placeholder)
# Confirm exact biomass reaction ID in the iMM904 model prior to execution
OBJECTIVE_REACTION = "biomass_iMM904"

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
KNOCKOUT_GROWTH_THRESHOLD = 0.01
FVA_FRACTION_OF_OPTIMUM = 0.9

LETHAL_THRESHOLD = 0.99
SEVERE_THRESHOLD = 0.50
MILD_THRESHOLD = 0.10

MAX_PATHWAYS_TO_DISPLAY = 10
SIGNIFICANCE_LEVEL = 0.05

# =============================================================================
# FEATURE FLAGS
# =============================================================================

ENABLE_STATISTICAL_ANALYSIS = True

# Report sections chosen based on experimental plan preferences
REPORT_SECTIONS = [
    "pathway_categorization",
    "fluxes",
    "pathway_activity",
    "fva",
    "essentiality_analysis",
    "visualizations",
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
# HELPER / VALIDATION FUNCTIONS
# =============================================================================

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
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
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
            'model_name': MODEL_NAME,
            'model_id': MODEL_ID,
            'objective_reaction': OBJECTIVE_REACTION
        },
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