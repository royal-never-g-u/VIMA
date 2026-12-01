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
PATHWAY_SUBSYSTEM = "Glycolysis"

# SLOT: Key reactions in the pathway
# Purpose: List of important reactions to monitor in the pathway
# Format: Python list of reaction IDs
# Impact: These reactions are used to calculate pathway activity
# Example: ["PGI", "PFK", "FBA", "TPI", "GAPD", "PGK", "PGM", "ENO", "PYK"]
KEY_REACTIONS = [
    "PGI",   # Phosphoglucose isomerase
    "PFK",   # Phosphofructokinase
    "FBA",   # Fructose-bisphosphate aldolase
    "TPI",   # Triose-phosphate isomerase
    "GAPD",  # Glyceraldehyde-3-phosphate dehydrogenase
    "PGK",   # Phosphoglycerate kinase
    "PGM",   # Phosphoglycerate mutase
    "ENO",   # Enolase
    "PYK"    # Pyruvate kinase
]

# SLOT: Pathway analysis method
# Purpose: Method to calculate pathway activity
# Format: String: "flux_sum", "flux_average", "min_flux"
# Impact: Determines how pathway activity is quantified
# Example: "flux_sum" for sum of absolute fluxes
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
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source
# Format: Positive number (mmol/gDW/h)
# Range: Typically 10.0 to 20.0
# Example: 10.0 for standard conditions
# Note: user suggested default uptake bound: -10 mmol/gDW/h (uptake) -> use positive 10.0 here
CARBON_UPTAKE_RATE = 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
# Example: "aerobic"
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen (if aerobic)
# Format: Positive number (mmol/gDW/h)
# Example: 20.0 for aerobic conditions (user suggested -20 mmol/gDW/h in plan)
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Format: String: "minimal", "rich", or "custom"
# Example: "minimal"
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
# Logic: True for minimal medium (user specified minimal)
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
FVA_FRACTION_OF_OPTIMUM = 0.9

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
REPORT_SECTIONS = [
    "pathway_categorization",
    "essentiality_analysis",
    "knockout_analysis",
    "statistical_analysis",
    "fva_results",
    "sensitivity_analysis"
]

# Additional runtime toggles inferred from plan (defaults chosen when user pending)
RUN_FVA = True
RUN_SINGLE_KNOCKOUTS = True
RUN_SENSITIVITY_SWEEP = True   # sweep glucose uptake as suggested
RUN_FLUX_SAMPLING = False      # optional, keep off by default
EXPORT_CSV = True
SAVE_FIGURES = True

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

# These are set by experiment_core and should not be modified here
MODEL_LOCATION = "./downloads/e_coli_core.mat"
MODEL_NAME = "E_coli_Core"
MODEL_ID = "e_coli_core"
OUTPUT_DIR = "./results"
EXPERIMENT_RESULT_FILE = "pathway_analysis_results.json"

# Additional inferred experiment variables (from experimental plan)
USER_RESEARCH_FOCUS = "Pathway Analysis: glycolysis activity and essentiality"
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_PRECISION_LEVEL = "standard"

# Biomass / objective reaction id (as suggested in plan)
BIOMASS_REACTION_ID = "Biomass_Ecoli_core"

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
    
    # Check model location and biomass id
    if not MODEL_LOCATION:
        warnings.append("MODEL_LOCATION is empty; model may not load")
    if not BIOMASS_REACTION_ID:
        warnings.append("BIOMASS_REACTION_ID not set; objective may be ambiguous")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'meta': {
            'user_research_focus': USER_RESEARCH_FOCUS,
            'organism': USER_ORGANISM,
            'precision_level': USER_PRECISION_LEVEL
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
            'biomass_reaction_id': BIOMASS_REACTION_ID
        },
        'output': {
            'output_dir': OUTPUT_DIR,
            'experiment_result_file': EXPERIMENT_RESULT_FILE,
            'figure_size': FIGURE_SIZE,
            'dpi': DPI
        },
        'runtime_flags': {
            'run_fva': RUN_FVA,
            'run_single_knockouts': RUN_SINGLE_KNOCKOUTS,
            'run_sensitivity_sweep': RUN_SENSITIVITY_SWEEP,
            'run_flux_sampling': RUN_FLUX_SAMPLING,
            'export_csv': EXPORT_CSV,
            'save_figures': SAVE_FIGURES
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
    
    # Meta
    meta = summary.get('meta', {})
    print("\nMETA:")
    for k, v in meta.items():
        print(f"  {k}: {v}")
    
    # Pathway
    pathway = summary.get('pathway', {})
    print("\nPATHWAY:")
    for key, value in pathway.items():
        print(f"  {key}: {value}")
    
    # Carbon / Oxygen / Medium
    carbon = summary.get('carbon_source', {})
    oxygen = summary.get('oxygen', {})
    medium = summary.get('medium', {})
    print("\nCARBON SOURCE:")
    for k, v in carbon.items():
        print(f"  {k}: {v}")
    print("\nOXYGEN:")
    for k, v in oxygen.items():
        print(f"  {k}: {v}")
    print("\nMEDIUM:")
    for k, v in medium.items():
        print(f"  {k}: {v}")
    
    # Model / Output
    model_info = summary.get('model', {})
    output_info = summary.get('output', {})
    print("\nMODEL:")
    for k, v in model_info.items():
        print(f"  {k}: {v}")
    print("\nOUTPUT:")
    for k, v in output_info.items():
        print(f"  {k}: {v}")
    
    # Runtime flags
    runtime = summary.get('runtime_flags', {})
    print("\nRUNTIME FLAGS:")
    for k, v in runtime.items():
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