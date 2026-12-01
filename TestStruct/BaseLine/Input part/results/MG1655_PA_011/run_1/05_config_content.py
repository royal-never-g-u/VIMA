"""
Pathway Analysis Template Configuration
This file contains all configurable slots for the Pathway Analysis template.
Agent system can modify these values to customize the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CONTEXT / USER METADATA (INFERRED FROM EXPERIMENTAL PLAN)
# =============================================================================
USER_RESEARCH_FOCUS = "Pathway Analysis - Mixed Acid Fermentation under anaerobic glucose minimal conditions"
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_PRECISION_LEVEL = "high"

# =============================================================================
# PATHWAY SPECIFICATION (PRIMARY PARAMETERS)
# =============================================================================

# SLOT: Pathway subsystem to analyze
# Purpose: Specifies which metabolic pathway to analyze
# Format: String (pathway name from model subsystems)
# Impact: This is the PRIMARY parameter - determines which pathway to analyze
# Set from experimental plan: Mixed Acid Fermentation (acetate, lactate, succinate, formate branches)
PATHWAY_SUBSYSTEM = "Mixed Acid Fermentation"

# SLOT: Key reactions in the pathway
# Purpose: List of important reactions to monitor in the pathway
# Format: Python list of reaction IDs
# Impact: These reactions are used to calculate pathway activity
# Extracted from experimental plan: curated representative reactions for mixed-acid fermentation branches
KEY_REACTIONS = [
    # Formate branch / pyruvate cleavage
    "PFL",      # Pyruvate formate-lyase (formate production)
    "FDH",      # Formate dehydrogenase (formate oxidation; model-specific IDs may vary)
    "FORt",     # Formate transport (exchange/transport reaction id may vary)
    # Lactate branch
    "LDH_D",    # D-lactate dehydrogenase (lactate production)
    # Acetate branch
    "PTAr",     # Phosphate acetyltransferase (acetyl-CoA -> acetyl-phosphate)
    "ACKr",     # Acetate kinase (acetyl-phosphate -> acetate)
    # Succinate branch (via fumarate reduction)
    "FRD",      # Fumarate reductase (fumarate -> succinate)
    "SUCCt2_2pp", # Succinate transport (model-specific)
    # Central carbon monitoring
    "PYK",      # Pyruvate kinase (glycolytic flux to pyruvate)
    "PYRDC"     # Pyruvate decarboxylase / pyruvate dehydrogenase-like monitoring (model-specific)
]

# SLOT: Pathway analysis method
# Purpose: Method to calculate pathway activity
# Format: String: "flux_sum", "flux_average", "min_flux"
# Impact: Determines how pathway activity is quantified
# Experimental plan specifies sum of absolute fluxes
PATHWAY_ANALYSIS_METHOD = "flux_sum"

# SLOT: Activity threshold
# Purpose: Minimum flux sum to classify pathway as "active"
# Format: Positive number (mmol/gDW/h)
# Impact: Determines boundary between active and inactive pathways
# Using sensitive detection as recommended in plan
ACTIVITY_THRESHOLD = 0.01

# =============================================================================
# CARBON SOURCE CONFIGURATION
# =============================================================================

# SLOT: Carbon source exchange reaction
# Purpose: Specifies the carbon source for the analysis
# Format: Exchange reaction ID string
# Example: "EX_glc__D_e" for glucose
# Experimental plan: glucose minimal medium
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source
# Format: Positive number (mmol/gDW/h)
# Experimental plan recommended: -10 mmol/gDW/h (use positive magnitude here)
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
# Experimental plan: anaerobic
OXYGEN_AVAILABILITY = "anaerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen (if aerobic)
# Format: Positive number (mmol/gDW/h)
# Experimental plan: anaerobic => 0 uptake
OXYGEN_UPTAKE_RATE = 0.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Format: String: "minimal", "rich", or "custom"
# Experimental plan: minimal (M9-like)
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions to make available
# Format: List of exchange reaction IDs
# Experimental plan: allow common inorganics (NH4, Pi, SO4, K, Na, etc.)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e",
    "EX_k_e", "EX_na1_e"
]

# SLOT: Block alternative carbon sources
# Purpose: Whether to block other carbon sources
# Format: Boolean
# Experimental plan: single carbon source -> block alternatives
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# OUTPUT CONFIGURATION
# =============================================================================

# SLOT: Figure size for plots
# Format: Tuple of (width, height) in inches
FIGURE_SIZE = (16, 12)

# SLOT: DPI for saved figures
# Format: Integer representing dots per inch
DPI = 300

# SLOT: Figure format
# Format: String
FIGURE_FORMAT = "png"

# =============================================================================
# PRECISION CONFIGURATION
# =============================================================================

# SLOT: Growth rate precision
# Purpose: Number of decimal places for growth rate output
# Format: Integer
GROWTH_RATE_PRECISION = 6

# SLOT: Summary precision
# Purpose: Number of decimal places for summary statistics
# Format: Integer
SUMMARY_PRECISION = 3

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================

# SLOT: Minimum pathway size
# Purpose: Minimum number of reactions for a pathway to be analyzed
# Format: Integer
MIN_PATHWAY_SIZE = 3

# SLOT: Knockout growth threshold
# Purpose: Growth rate below which a knockout is considered lethal
# Format: Float (0-1)
KNOCKOUT_GROWTH_THRESHOLD = 0.01

# SLOT: FVA fraction of optimum
# Purpose: Fraction of optimal growth rate for FVA
# Format: Float (0-1)
# Experimental plan specifies FVA at optimal biomass -> use 1.0
FVA_FRACTION_OF_OPTIMUM = 1.0

# SLOT: Impact thresholds
# Purpose: Thresholds for classifying pathway knockout impact
# Format: Float (0-1)
LETHAL_THRESHOLD = 0.99      # ≥99% growth reduction
SEVERE_THRESHOLD = 0.50      # 50-99% reduction
MILD_THRESHOLD = 0.10        # 10-50% reduction

# SLOT: Display limits
# Purpose: Maximum number of pathways to display in visualizations
# Format: Integer
MAX_PATHWAYS_TO_DISPLAY = 10

# SLOT: Statistical significance level
# Purpose: P-value threshold for statistical tests
# Format: Float (0-1)
SIGNIFICANCE_LEVEL = 0.05

# =============================================================================
# FEATURE FLAGS
# =============================================================================

# SLOT: Enable statistical analysis
# Purpose: Whether to perform statistical analysis
# Format: Boolean
ENABLE_STATISTICAL_ANALYSIS = True

# SLOT: Report sections
# Purpose: Which sections to include in report
# Format: List of strings
# Expanded to explicitly include FVA and pFBA outputs as requested
REPORT_SECTIONS = [
    "pathway_categorization",
    "flux_analysis",
    "fva_analysis",
    "pfba_analysis",
    "pathway_summary",
    "essentiality_analysis",
    "knockout_analysis",
    "statistical_analysis"
]

# =============================================================================
# VISUALIZATION CONFIGURATION
# =============================================================================

# SLOT: Plot style
# Purpose: Matplotlib style for plots
# Format: String
PLOT_STYLE = "seaborn-v0_8-darkgrid"

# SLOT: Seaborn palette
# Purpose: Color palette for seaborn plots
# Format: String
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
CELLULAR_FUNCTIONS = {
    "Energy_Production": [],
    "Biosynthesis": [],
    "Transport": [],
    "Catabolism": []
}

# =============================================================================
# SYSTEM PARAMETERS (provided by experiment_core / filled from plan)
# =============================================================================

# These are set by experiment_core; filled with recommended values from experimental plan
MODEL_LOCATION = "./downloads/iAF1260.mat"
MODEL_NAME = "iAF1260"
MODEL_ID = "iAF1260_Ecoli_K12"
OUTPUT_DIR = "./results"
EXPERIMENT_RESULT_FILE = "pathway_analysis_results.json"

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
        'context': {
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
            'location': MODEL_LOCATION,
            'name': MODEL_NAME,
            'id': MODEL_ID,
            'output_dir': OUTPUT_DIR,
            'result_file': EXPERIMENT_RESULT_FILE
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
    summary = get_config_summary()
    print("Pathway Analysis Configuration Summary:")
    print("=" * 60)
    
    # Context
    print("\nCONTEXT:")
    for k, v in summary['context'].items():
        print(f"  {k}: {v}")
    
    # Pathway
    print("\nPATHWAY:")
    for key, value in summary['pathway'].items():
        print(f"  {key}: {value}")
    
    # Carbon / Oxygen / Medium
    print("\nCARBON SOURCE:")
    for key, value in summary['carbon_source'].items():
        print(f"  {key}: {value}")
    
    print("\nOXYGEN:")
    for key, value in summary['oxygen'].items():
        print(f"  {key}: {value}")
    
    print("\nMEDIUM:")
    for key, value in summary['medium'].items():
        print(f"  {key}: {value}")
    
    # Model and output
    print("\nMODEL:")
    for key, value in summary['model'].items():
        print(f"  {key}: {value}")
    
    print("\nOUTPUT:")
    for key, value in summary['output'].items():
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