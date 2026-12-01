"""
Pathway Analysis Template Configuration
This file contains all configurable slots for the Pathway Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# PATHWAY SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# SLOT: Pathway subsystem to analyze
# Purpose: Specifies which metabolic pathway to analyze
# Format: String (pathway name from model subsystems)
# Impact: This is the PRIMARY parameter - determines which pathway to analyze
# Example: "Glycolysis/Gluconeogenesis", "TCA Cycle", "Pyruvate Metabolism"
PATHWAY_SUBSYSTEM = "Pentose Phosphate Pathway"

# SLOT: Key reactions in the pathway
# Purpose: List of important reactions to monitor in the pathway
# Format: Python list of reaction IDs
# Impact: These reactions are used to calculate pathway activity
# Example: ["PGI", "PFK", "FBA", "TPI", "GAPD", "PGK", "PGM", "ENO", "PYK"]
# Inferred for iJO1366 PPP (common reaction IDs in iJO1366)
KEY_REACTIONS = [
    "G6PDH2r",  # Glucose-6-phosphate dehydrogenase (oxidative branch)
    "PGL",      # 6-phosphogluconolactonase (may be PGL/PGLS in some models)
    "GND",      # 6-phosphogluconate dehydrogenase (decarboxylating)
    "RPI",      # Ribose-5-phosphate isomerase
    "RPE",      # Ribulose-phosphate 3-epimerase
    "TKT1",     # Transketolase 1
    "TKT2",     # Transketolase 2
    "TALA"      # Transaldolase
]

# SLOT: Pathway analysis method
# Purpose: Method to calculate pathway activity
# Format: String: "flux_sum", "flux_average", "min_flux"
# Impact: Determines how pathway activity is quantified
# Example: "flux_sum" for sum of absolute fluxes
# From plan: use sum of absolute fluxes through pathway reactions
PATHWAY_ANALYSIS_METHOD = "flux_sum"

# SLOT: Activity threshold
# Purpose: Minimum flux sum to classify pathway as "active"
# Format: Positive number (mmol/gDW/h)
# Impact: Determines boundary between active and inactive pathways
# Range: Typically 0.01 to 1.0
# Example: 0.01 for sensitive detection
ACTIVITY_THRESHOLD = 0.01

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# SLOT: Carbon source exchange reaction
# Purpose: Specifies the carbon source for the analysis
# Format: Exchange reaction ID string
# Example: "EX_glc__D_e" for glucose
# From plan: glucose as carbon source
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source
# Format: Positive number (mmol/gDW/h)
# Range: Typically 10.0 to 20.0
# Example: 10.0 for standard conditions
# From plan: proposed default -10 mmol/gDW/hr (set as positive magnitude here)
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
# Example: "aerobic"
# From plan: aerobic
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen (if aerobic)
# Format: Positive number (mmol/gDW/h)
# Example: 20.0 for aerobic conditions
# From plan: proposed default -20 mmol/gDW/hr (set as positive magnitude here)
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Format: String: "minimal", "rich", or "custom"
# Example: "minimal"
# From plan: minimal medium
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions to make available
# Format: List of exchange reaction IDs
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# Purpose: Whether to block other carbon sources
# Format: Boolean
# Example: True for single carbon source condition
# From plan: minimal single-carbon source -> block alternatives
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# OUTPUT CONFIGURATION
# =============================================================================

# SLOT: Figure size for plots
# Format: Tuple of (width, height) in inches
# Example: (16, 12)
FIGURE_SIZE = (16, 12)

# SLOT: DPI for saved figures
# Format: Integer representing dots per inch
# Example: 300
DPI = 300

# SLOT: Figure format
# Format: String
# Example: "png"
FIGURE_FORMAT = "png"

# =============================================================================
# PRECISION CONFIGURATION
# =============================================================================

# SLOT: Growth rate precision
# Purpose: Number of decimal places for growth rate output
# Format: Integer
# Example: 6
GROWTH_RATE_PRECISION = 6

# SLOT: Summary precision
# Purpose: Number of decimal places for summary statistics
# Format: Integer
# Example: 3
SUMMARY_PRECISION = 3

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================

# SLOT: Minimum pathway size
# Purpose: Minimum number of reactions for a pathway to be analyzed
# Format: Integer
# Example: 3
MIN_PATHWAY_SIZE = 3

# SLOT: Knockout growth threshold
# Purpose: Growth rate below which a knockout is considered lethal
# Format: Float (0-1)
# Example: 0.01
KNOCKOUT_GROWTH_THRESHOLD = 0.01

# SLOT: FVA fraction of optimum
# Purpose: Fraction of optimal growth rate for FVA
# Format: Float (0-1)
# Example: 0.9
# From plan: recommend FVA optionally; use 0.99 or 0.9; choose 0.99 to examine near-optimal variability per plan suggestion
FVA_FRACTION_OF_OPTIMUM = 0.99

# SLOT: Impact thresholds
# Purpose: Thresholds for classifying pathway knockout impact
# Format: Float (0-1)
LETHAL_THRESHOLD = 0.99      # ≥99% growth reduction
SEVERE_THRESHOLD = 0.50      # 50-99% reduction
MILD_THRESHOLD = 0.10        # 10-50% reduction

# SLOT: Display limits
# Purpose: Maximum number of pathways to display in visualizations
# Format: Integer
# Example: 10
MAX_PATHWAYS_TO_DISPLAY = 10

# SLOT: Statistical significance level
# Purpose: P-value threshold for statistical tests
# Format: Float (0-1)
# Example: 0.05
SIGNIFICANCE_LEVEL = 0.05

# =============================================================================
# FEATURE FLAGS
# =============================================================================

# SLOT: Enable statistical analysis
# Purpose: Whether to perform statistical analysis
# Format: Boolean
# Example: True
ENABLE_STATISTICAL_ANALYSIS = True

# SLOT: Report sections
# Purpose: Which sections to include in report
# Format: List of strings
# Example: ["pathway_categorization", "essentiality_analysis", "knockout_analysis"]
# From plan: include pathway outputs, FVA (optional), essentiality/knockouts
REPORT_SECTIONS = [
    "model_loading_and_verification",
    "fba_solution_summary",
    "pathway_categorization",
    "pathway_flux_table",
    "fva_results",
    "essentiality_analysis",
    "knockout_analysis",
    "visualizations",
    "reproducibility"
]

# =============================================================================
# VISUALIZATION CONFIGURATION
# =============================================================================

# SLOT: Plot style
# Purpose: Matplotlib style for plots
# Format: String
# Example: "seaborn-v0_8-darkgrid"
PLOT_STYLE = "seaborn-v0_8-darkgrid"

# SLOT: Seaborn palette
# Purpose: Color palette for seaborn plots
# Format: String
# Example: "husl"
SEABORN_PALETTE = "husl"

# SLOT: Colors for impact categories
# Purpose: Color mapping for different impact levels
# Format: Dict of string to color
COLORS = {
    'lethal': '#d62728',    # Red
    'severe': '#ff7f0e',    # Orange
    'mild': '#ffbb78',      # Light orange
    'minimal': '#2ca02c'    # Green
}

# =============================================================================
# PATHWAY CATEGORIZATION
# =============================================================================

# SLOT: Pathway categories
# Purpose: Categories for pathway classification
# Format: List of strings
# Example: ["Glycolysis", "TCA_Cycle", "Pentose_Phosphate"]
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

# SLOT: Metabolite identifiers for pathway categorization
# Purpose: Metabolite patterns to identify pathways
# Format: Lists of metabolite ID patterns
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

# SLOT: Cellular functions
# Purpose: Map functions to key reactions
# Format: Dict of function name to reaction IDs
# Example: {"Energy_Production": ["ATPS4r", "ATPM"], ...}
CELLULAR_FUNCTIONS = {
    "Energy_Production": [],
    "Biosynthesis": [],
    "Transport": [],
    "Catabolism": []
}

# =============================================================================
# SYSTEM PARAMETERS (provided by experiment_core)
# =============================================================================

# These are set by experiment_core and should not be modified here.
# Populated from the experimental plan where available.

# Local path to the model file (user specified)
MODEL_LOCATION = "./downloads/iJO1366.mat"

# Model name / identifier
MODEL_NAME = "iJO1366"

# Model ID (same as name here)
MODEL_ID = "iJO1366"

# Output directory for results (default)
OUTPUT_DIR = "./results"

# Experimental result file (default)
EXPERIMENT_RESULT_FILE = "pathway_analysis_results.json"

# User-specified biomass objective reaction (from plan)
# Confirm existence in model prior to running
BIOMASS_REACTION = "BIOMASS_Ec_iJO1366_core_53p95M"

# Organism and research focus (inferred from plan)
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_RESEARCH_FOCUS = "Pathway Analysis - Pentose Phosphate Pathway (PPP)"
USER_PRECISION_LEVEL = "standard"  # options: low, standard, high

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
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI,
            'format': FIGURE_FORMAT,
            'output_dir': OUTPUT_DIR,
            'result_file': EXPERIMENT_RESULT_FILE
        },
        'model': {
            'location': MODEL_LOCATION,
            'name': MODEL_NAME,
            'id': MODEL_ID,
            'biomass_reaction': BIOMASS_REACTION,
            'organism': USER_ORGANISM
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