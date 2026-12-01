"""
FBA Template Configuration
This file contains all configurable slots for the FBA analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all FBA template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.
"""

# =============================================================================
# CARBON SOURCE CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure the carbon source for FBA analysis

# SLOT: Carbon source exchange reaction ID
# Purpose: Specifies which exchange reaction to use as the sole carbon source
# Format: String - reaction ID as it appears in the model
# Impact: Determines the sole carbon source for the simulation
# Note: CRITICAL - This overrides the default glucose assumption
# Example: "EX_glc__D_e" for glucose, "EX_fru_e" for fructose, "EX_succ_e" for succinate
# Extracted from user request: Carbon source specified as EX_glc(e) for iAF1260.
# Mapped to model-standard ID for D-glucose exchange.
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon source uptake rate
# Purpose: Defines the uptake rate for the specified carbon source
# Format: Positive number representing mmol/gDW/h
# Impact: Higher rates allow faster growth but may not be physiologically realistic
# Range: Typically 3 to 20 mmol/gDW/h for E. coli
# Example: 10.0 for standard conditions, 8.0 for glucose-limited
# Decision: No explicit uptake constraint provided in request. For glucose (a sugar)
# use a standard uptake rate of 10.0 mmol/gDW/h (within 10-12 guideline).
CARBON_UPTAKE_RATE = 10.0

# SLOT: Carbon source metabolite name
# Purpose: Human-readable name of the carbon source for documentation
# Format: String
# Impact: Used in reports and logs only
# Example: "glucose", "fructose", "succinate", "acetate"
CARBON_SOURCE_METABOLITE = "glucose"

# SLOT: Whether to block other carbon sources
# Purpose: If True, sets all other organic exchange reactions to zero to ensure single carbon source
# Format: Boolean
# Impact: Critical for minimal medium simulations - prevents using multiple carbon sources
# Note: Recommended True for minimal medium, False for rich medium
# Decision: Medium type specified as minimal in user request -> block other carbon sources
BLOCK_OTHER_CARBON_SOURCES = True

# =============================================================================
# OXYGEN AVAILABILITY CONFIGURATION (NEW - CRITICAL)
# =============================================================================
# These slots configure oxygen availability for aerobic/anaerobic conditions

# SLOT: Oxygen availability condition
# Purpose: Specifies whether the simulation is aerobic or anaerobic
# Format: String - "aerobic" or "anaerobic"
# Impact: Controls oxygen uptake; anaerobic blocks oxygen completely
# Example: "aerobic" for standard E. coli growth, "anaerobic" for fermentation
# Extracted from user request: aerobic
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Defines the oxygen uptake rate for aerobic conditions
# Format: Positive number representing mmol/gDW/h
# Impact: Only used when OXYGEN_AVAILABILITY is "aerobic"
# Range: Typically 10 to 25 mmol/gDW/h for E. coli
# Example: 18.5 for standard aerobic conditions
# Decision: No explicit oxygen uptake constraint provided; use standard default 18.5
OXYGEN_UPTAKE_RATE = 18.5

# SLOT: Oxygen exchange reaction ID
# Purpose: Specifies the exchange reaction ID for oxygen
# Format: String - reaction ID as it appears in the model
# Impact: Different models may use different IDs
# Example: "EX_o2_e", "EX_o2(e)", "EX_o2_LPAREN_e_RPAREN_"
OXYGEN_EXCHANGE_ID = "EX_o2_e"

# =============================================================================
# REACTION CONSTRAINTS (NEW)
# =============================================================================
# These slots configure specific reaction constraints

# SLOT: Forced zero flux reactions
# Purpose: List of reactions that must have zero flux
# Format: List of reaction ID strings
# Impact: Useful for disabling specific pathways or modeling gene knockouts
# Example: ["CAT", "SPODM", "SPODMpp", "FHL"] to disable specific pathways
# Note: Use empty list [] if no reactions need to be forced to zero
FORCED_ZERO_FLUX_REACTIONS = []

# SLOT: Custom reaction bounds
# Purpose: Dictionary of custom lower and upper bounds for specific reactions
# Format: Dict with reaction IDs as keys and (lower_bound, upper_bound) tuples as values
# Impact: Allows fine-grained control over specific reactions
# Example: {"ATPM": (8.39, 8.39)} to fix NGAM, {"ENO": (0, 100)} to limit ENO flux
# Note: Use empty dict {} if no custom bounds needed
CUSTOM_REACTION_BOUNDS = {}

# =============================================================================
# MAINTENANCE ENERGY (NEW)
# =============================================================================
# These slots configure growth-associated and non-growth-associated maintenance

# SLOT: Non-Growth Associated Maintenance value
# Purpose: Sets the NGAM (ATP maintenance) requirement
# Format: Positive number representing mmol ATP/gDW/hr, or None to use model default
# Impact: Higher NGAM reduces predicted growth rate
# Example: 8.39 for E. coli iAF1260, None to use model default
# Decision: User did not specify NGAM in the request; leave as None to use model default embedded in iAF1260
NGAM_VALUE = None

# SLOT: NGAM reaction ID
# Purpose: Specifies which reaction represents NGAM
# Format: String - reaction ID
# Impact: This reaction's lower bound will be set to NGAM_VALUE
# Example: "ATPM" for most E. coli models, "ATPM_c" for some models
NGAM_REACTION_ID = "ATPM"

# SLOT: Growth Associated Maintenance value
# Purpose: Documents the GAM value (usually embedded in biomass reaction)
# Format: Positive number representing mmol ATP/gDW, or None
# Impact: Informational only - GAM is typically part of biomass stoichiometry
# Example: 59.81 for E. coli iAF1260
# Note: This is for documentation; changing GAM requires modifying biomass reaction
GAM_VALUE = None

# =============================================================================
# MEDIUM COMPOSITION (NEW)
# =============================================================================
# Configuration for medium composition and exchange reactions

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Format: String - "minimal", "rich", or "custom"
# Impact: Controls which exchange reactions are opened
# Example: "minimal" for M9 medium, "rich" for LB medium
MEDIUM_TYPE = "minimal"

# SLOT: Allow inorganic exchanges
# Purpose: If True, allows unlimited uptake of inorganic nutrients (NH4, PO4, SO4, etc.)
# Format: Boolean
# Impact: Critical for minimal medium - cells need inorganic nutrients
# Example: True for minimal medium, False for very restricted simulations
ALLOW_INORGANIC_EXCHANGES = True

# SLOT: Required supplements
# Purpose: List of additional exchange reactions that must be opened
# Format: List of reaction ID strings
# Impact: Useful for auxotrophs or special requirements (e.g., ergosterol for yeast)
# Example: ["EX_ergst_e", "EX_hdca_e"] for anaerobic yeast
REQUIRED_SUPPLEMENTS = []

# NOTE: CLOSE_ALL_EXCHANGES parameter has been removed
# Reason: It causes infeasibility and is not needed for standard FBA
# Use BLOCK_OTHER_CARBON_SOURCES = True instead to ensure single carbon source

# =============================================================================
# VALIDATION AND DEBUGGING (NEW)
# =============================================================================
# Configuration for validation and debugging

# SLOT: Validate carbon source existence
# Purpose: If True, raises error if carbon source reaction not found
# Format: Boolean
# Impact: Ensures correct carbon source is used
# Example: True for production, False for exploratory
VALIDATE_CARBON_SOURCE = True

# SLOT: Validate oxygen exchange existence  
# Purpose: If True, raises error if oxygen exchange reaction not found
# Format: Boolean
# Impact: Ensures correct oxygen handling
# Example: True for production, False for models without oxygen
VALIDATE_OXYGEN_EXCHANGE = True

# SLOT: Report all exchange fluxes
# Purpose: If True, reports all non-zero exchange fluxes in results
# Format: Boolean
# Impact: Useful for debugging medium composition
# Example: True for detailed analysis, False for concise output
REPORT_EXCHANGE_FLUXES = False

# SLOT: Debug mode
# Purpose: If True, enables verbose debugging output
# Format: Boolean
# Impact: Prints detailed information about constraints and reactions
# Example: True for debugging, False for production
DEBUG_MODE = False

# =============================================================================
# ANALYSIS PARAMETERS
# =============================================================================
# These slots define the analysis parameters and conditions

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================
# These slots control how results are saved
# - FIGURE_SIZE: Dimensions for generated plots
# - DPI: Resolution for saved figures

# SLOT: Figure size for plots (width, height)
# Purpose: Controls the dimensions of generated plots in inches
# Format: Tuple of (width, height) in inches
# Impact: Larger figures provide better detail but use more memory
# Example: (18, 12) for large detailed plots, (10, 8) for standard plots
FIGURE_SIZE = (18, 12)

# SLOT: DPI for saved figures
# Purpose: Controls the resolution of saved figure files
# Format: Integer representing dots per inch
# Impact: Higher DPI produces sharper images but larger file sizes
# Example: 300 for publication quality, 150 for screen display
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================
# These slots control the parameters used in the FBA analysis
# - GLUCOSE_UPTAKE_RATES: Range of glucose uptake rates to test
# - OXYGEN_AVAILABILITY_RATES: Range of oxygen availability rates to test
# - SIGNIFICANT_FLUX_THRESHOLD: Minimum flux value considered significant

# SLOT: Glucose uptake rates to test (mmol/gDW/h)
# Purpose: Defines the range of glucose uptake rates for sensitivity analysis
# Format: List of positive numbers representing mmol/gDW/h
# Impact: More values provide better resolution but increase computation time
# Range: Typically 0.1 to 50 mmol/gDW/h for E. coli
# Example: [5, 10, 15, 20, 25] for standard analysis
# Decision: Keep default sensible range for sensitivity testing
GLUCOSE_UPTAKE_RATES = [5, 10, 15, 20, 25]

# SLOT: Oxygen availability rates to test (mmol/gDW/h)
# Purpose: Defines the range of oxygen availability rates for sensitivity analysis
# Format: List of positive numbers representing mmol/gDW/h
# Impact: Tests aerobic vs anaerobic metabolic capabilities
# Range: Typically 0 to 50 mmol/gDW/h (0 = anaerobic)
# Example: [10, 20, 30, 40, 50] for aerobic analysis
OXYGEN_AVAILABILITY_RATES = [10, 20, 30, 40, 50]

# SLOT: Threshold for significant flux values
# Purpose: Minimum absolute flux value considered significant for analysis
# Format: Positive number representing mmol/gDW/h
# Impact: Lower values include more reactions but may include noise
# Range: Typically 0.001 to 0.1 mmol/gDW/h
# Example: 0.001 for comprehensive analysis, 0.01 for focused analysis
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# =============================================================================
# GENE ANALYSIS SLOTS
# =============================================================================
# These slots control gene knockout analysis parameters
# - TEST_GENES: List of genes to test for knockout effects

# SLOT: Genes to test for knockout analysis
# Purpose: Specifies which genes to test for knockout effects on growth
# Format: List of gene IDs as strings
# Impact: More genes provide comprehensive analysis but increase computation time
# Note: Gene IDs must exist in the model's gene list
# Example: ['b0008', 'b0114', 'b1136', 'b2925', 'b0720'] for E. coli genes
TEST_GENES = ['b0008', 'b0114', 'b1136', 'b2925', 'b0720']

# =============================================================================
# REACTION ANALYSIS SLOTS
# =============================================================================
# These slots control which reactions are tracked in detailed analysis
# - KEY_REACTIONS: List of important reactions to monitor

# SLOT: Key reactions to track in detailed analysis
# Purpose: Specifies which reactions to monitor for flux changes during sensitivity analysis
# Format: List of reaction IDs as strings
# Impact: These reactions are tracked across different environmental conditions
# Note: Reaction IDs must exist in the model's reaction list
# Categories: Exchange reactions, energy metabolism, central carbon metabolism
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction provided in user request (iAF1260 core biomass)
    'EX_glc__D_e',                     # Glucose exchange - carbon source
    'EX_o2_e',                         # Oxygen exchange - electron acceptor
    'EX_co2_e',                        # CO2 exchange - waste product
    'EX_h2o_e',                        # Water exchange - byproduct
    'ATPS4rpp',                        # ATP synthase - energy production
    'CYTBO3_4pp'                       # Cytochrome oxidase - respiration
]

# =============================================================================
# PATHWAY CATEGORIZATION SLOTS
# =============================================================================
# These slots define how reactions are categorized into metabolic pathways
# - PATHWAY_PATTERNS: Dictionary mapping pathway names to reaction ID patterns

# SLOT: Reaction patterns for pathway categorization
# Purpose: Defines patterns used to automatically categorize reactions into metabolic pathways
# Format: Dictionary with pathway names as keys and lists of patterns as values
# Impact: Determines how reactions are grouped in pathway analysis and visualizations
# Note: Patterns are matched against reaction IDs (case-sensitive)
# Usage: Reactions containing any pattern are assigned to that pathway category
PATHWAY_PATTERNS = {
    'Exchange': ['EX_'],                    # Exchange reactions with environment
    'Transport': ['pp', 'ex', 't'],         # Transport reactions across membranes
    'Biomass': ['BIOMASS'],                 # Biomass production reactions
    'Energy': ['ATPS', 'NADH', 'CYTBO'],    # Energy metabolism reactions
    'Glycolysis': ['PYK', 'PGI', 'FBP', 'GAPD', 'PGK', 'PGM', 'ENO'],  # Glycolysis pathway
    'TCA_Cycle': ['PDH', 'CS', 'AKGDH', 'SUCOAS', 'FUM', 'MDH'],        # TCA cycle
    'Pentose_Phosphate': ['G6PDH2r', 'PGL', 'GND', 'RPE', 'RPI']        # Pentose phosphate pathway
}

# =============================================================================
# VISUALIZATION SLOTS
# =============================================================================
# These slots control the appearance and content of generated plots
# - COLOR_SCHEME: Colors used for different plot elements
# - PLOT_LABELS: Titles and labels for plot elements

# SLOT: Color scheme for plots
# Purpose: Defines colors used for different elements in visualizations
# Format: Dictionary with element names as keys and color specifications as values
# Impact: Affects visual appeal and readability of generated plots
# Note: Colors can be named colors, hex codes, or RGB tuples
# Usage: Matplotlib-compatible color specifications
COLOR_SCHEME = {
    'growth_curve': 'navy',              # Color for growth rate curves
    'oxygen_curve': 'darkred',           # Color for oxygen sensitivity curves
    'flux_bars': 'steelblue',            # Color for flux bar charts
    'uptake': 'lightcoral',              # Color for uptake reactions
    'secretion': 'lightblue',            # Color for secretion reactions
    'conditions': ['green', 'orange', 'red']  # Colors for different growth conditions
}

# SLOT: Plot titles and labels
# Purpose: Defines text labels used in plots and visualizations
# Format: Dictionary with element names as keys and text strings as values
# Impact: Affects clarity and professional appearance of plots
# Note: Text should be concise but descriptive
# Usage: Used in plot titles, axis labels, and legends
PLOT_LABELS = {
    'main_title': 'Metabolic Model - Flux Balance Analysis Results',
    'growth_vs_glucose': 'Growth Rate vs Glucose Uptake',
    'growth_vs_oxygen': 'Growth Rate vs Oxygen Availability',
    'pathway_distribution': 'Active Reactions by Pathway Category',
    'top_fluxes': 'Top 15 Reaction Fluxes',
    'exchange_fluxes': 'Total Uptake vs Secretion Fluxes',
    'condition_comparison': 'Growth Rate Under Different Conditions'
}

# =============================================================================
# VALIDATION SLOTS
# =============================================================================
# These slots define validation criteria and baseline values
# - REQUIRED_REACTIONS: Reactions that must exist for analysis to proceed
# - BASELINE_GROWTH_RATE: Reference growth rate for knockout analysis

# SLOT: Required reactions that must exist in the model
# Purpose: Specifies reactions that are essential for the analysis to proceed
# Format: List of reaction IDs as strings
# Impact: Analysis will fail if any required reaction is missing
# Note: These are typically exchange reactions for basic nutrients
# Usage: Used for model validation before analysis begins
REQUIRED_REACTIONS = [
    'EX_glc__D_e',  # Glucose exchange - primary carbon source (mapped from user EX_glc(e))
    'EX_o2_e'       # Oxygen exchange - electron acceptor for aerobic growth
]

# SLOT: Baseline growth rate for knockout analysis
# Purpose: Reference growth rate used to calculate knockout effects
# Format: Positive number representing h⁻¹
# Impact: Used to calculate percentage growth reduction in knockout analysis
# Note: Should be the wild-type growth rate under standard conditions
# Example: 0.876997 h⁻¹ for E. coli iML1515 under optimal conditions
# Decision: Keep template default as a placeholder; actual baseline should be set from model optimization results
BASELINE_GROWTH_RATE = 0.876997

# =============================================================================
# ERROR HANDLING SLOTS
# =============================================================================
# These slots control how the analysis handles errors and missing data
# - CONTINUE_ON_MISSING_REACTIONS: Whether to proceed if some reactions are missing
# - SHOW_MISSING_REACTION_WARNINGS: Whether to display warnings for missing reactions

# SLOT: Whether to continue analysis if some reactions are missing
# Purpose: Controls whether analysis continues when optional reactions are not found
# Format: Boolean (True/False)
# Impact: True allows analysis to continue with warnings, False stops on missing reactions
# Note: Required reactions (REQUIRED_REACTIONS) will always cause failure if missing
# Usage: Set to True for robust analysis, False for strict validation
CONTINUE_ON_MISSING_REACTIONS = True

# SLOT: Whether to show warnings for missing reactions
# Purpose: Controls whether warnings are displayed when reactions are not found
# Format: Boolean (True/False)
# Impact: True shows detailed warnings, False suppresses them
# Note: Useful for debugging and understanding analysis limitations
# Usage: Set to True during development, False for clean output
SHOW_MISSING_REACTION_WARNINGS = True

# =============================================================================
# BACKWARD COMPATIBILITY ALIASES (NEW)
# =============================================================================
# Provide legacy variable names expected by older prompts or downstream tools.
# These assignments do not override user-specified values if they already exist
# and keep defaults (None) when dataset provides no maintenance metadata so the
# behavior remains identical to previous releases.

if 'GAM' not in globals():
    GAM = GAM_VALUE

if 'NGAM' not in globals():
    NGAM = NGAM_VALUE

if 'NGAM_REACTION' not in globals():
    NGAM_REACTION = NGAM_REACTION_ID

# =============================================================================
# PERFORMANCE SLOTS
# =============================================================================
# These slots control analysis performance and output limits
# - MAX_TOP_FLUXES: Maximum number of reactions to display in top fluxes
# - MAX_EXCHANGE_REACTIONS: Maximum number of exchange reactions to display
# - SAVE_INTERMEDIATE_RESULTS: Whether to save intermediate analysis results

# SLOT: Maximum number of reactions to display in top fluxes
# Purpose: Limits the number of reactions shown in top flux visualizations
# Format: Positive integer
# Impact: Higher values show more detail but may clutter visualizations
# Range: Typically 10-50 reactions
# Example: 15 for balanced detail and readability
MAX_TOP_FLUXES = 15

# SLOT: Maximum number of exchange reactions to display
# Purpose: Limits the number of exchange reactions shown in uptake/secretion analysis
# Format: Positive integer
# Impact: Higher values show more exchange reactions but may include noise
# Range: Typically 5-20 reactions
# Example: 10 for focused analysis of major exchange reactions
MAX_EXCHANGE_REACTIONS = 10

# SLOT: Whether to save intermediate results
# Purpose: Controls whether intermediate analysis results are saved to files
# Format: Boolean (True/False)
# Impact: True saves more files but uses more disk space
# Note: Useful for debugging and detailed analysis
# Usage: Set to True for comprehensive analysis, False for minimal output
SAVE_INTERMEDIATE_RESULTS = True

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    
    # Output directory check removed - directory will be handled externally
    
    # Model URL check removed - model parameters are handled externally
    
    # Check if lists are not empty
    if not GLUCOSE_UPTAKE_RATES:
        errors.append("GLUCOSE_UPTAKE_RATES cannot be empty")
    if not OXYGEN_AVAILABILITY_RATES:
        errors.append("OXYGEN_AVAILABILITY_RATES cannot be empty")
    if not KEY_REACTIONS:
        errors.append("KEY_REACTIONS cannot be empty")
    
    # Check if threshold is positive
    if SIGNIFICANT_FLUX_THRESHOLD <= 0:
        errors.append("SIGNIFICANT_FLUX_THRESHOLD must be positive")
    
    return errors

def get_config_summary():
    """Return a summary of the current configuration"""
    return {
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI
        },
        'analysis': {
            'glucose_rates': GLUCOSE_UPTAKE_RATES,
            'oxygen_rates': OXYGEN_AVAILABILITY_RATES,
            'flux_threshold': SIGNIFICANT_FLUX_THRESHOLD,
            'test_genes': TEST_GENES,
            'key_reactions': KEY_REACTIONS
        },
        'validation_errors': validate_config()
    }

if __name__ == "__main__":
    # Print configuration summary when run directly
    summary = get_config_summary()
    print("FBA Template Configuration Summary:")
    print("=" * 50)
    
    for section, config in summary.items():
        if section != 'validation_errors':
            print(f"\n{section.upper()}:")
            for key, value in config.items():
                print(f"  {key}: {value}")
    
    errors = summary['validation_errors']
    if errors:
        print(f"\nVALIDATION ERRORS:")
        for error in errors:
            print(f"  - {error}")
    else:
        print(f"\nConfiguration is valid!")