"""
Gene Deletion Analysis Template Configuration
This file contains all configurable slots for the Gene Deletion analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Gene Deletion template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.
"""

# =============================================================================
# GENE KNOCKOUT SPECIFICATION
# =============================================================================
# These slots specify which genes to knock out

# SLOT: Genes to knock out
# Purpose: Specifies which gene(s) to knock out in the analysis
# Format: List of gene IDs as strings
# Impact: These specific genes will be knocked out and effects analyzed
# Note: This is the PRIMARY parameter - extract from user's CoreTable
# Example: ["b0025"] for single gene, ["b0048", "b0123"] for multiple genes
GENE_KNOCKOUT_LIST = ["b3368"]

# Additional mapping: reactions affected by each knocked-out gene (inferred from user plan)
# Format: dict mapping gene id to list of reaction IDs to constrain
GENE_KNOCKOUT_AFFECTED_REACTIONS = {
    "b3368": ["SHCHD2", "SHCHF", "UPP3MT"]
}

# Knockout application method description
# Options (informative): 'constrain_reactions_to_zero', 'remove_gene_association', 'block_reactions'
KNOCKOUT_METHOD = "constrain_reactions_to_zero"

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================
# These slots configure the growth medium conditions

# SLOT: Carbon source exchange reaction
# Purpose: Specifies the carbon source for growth medium
# Format: Exchange reaction ID string (e.g., "EX_glc__D_e")
# Impact: Determines primary carbon source for growth
# Standard mappings: glucose="EX_glc__D_e", glycerol="EX_glyc_e", acetate="EX_ac_e"
# Example: "EX_glc__D_e" for glucose minimal medium
# NOTE: User provided uptake constraint uses "EX_glc_e" so we use that identifier
CARBON_SOURCE_EXCHANGE = "EX_glc_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source
# Format: Positive number representing mmol/gDW/h
# Impact: Limits carbon availability, affects growth rate
# Range: Typically 5.0 to 20.0 mmol/gDW/h
# Standard: 10.0 mmol/gDW/h for glucose
# Example: 10.0 for standard glucose minimal medium
# User specified EX_glc_e: -10.0 mmol/gDW/hr -> store positive magnitude here
CARBON_UPTAKE_RATE = 10.0

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
# Impact: Determines oxygen exchange bounds and metabolic pathways
# Example: "aerobic" for aerobic respiration, "anaerobic" for fermentation
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen (if aerobic)
# Format: Positive number representing mmol/gDW/h (ignored if anaerobic)
# Impact: Limits oxygen availability in aerobic conditions
# Range: Typically 10.0 to 30.0 mmol/gDW/h
# Standard: 20.0 mmol/gDW/h for aerobic conditions
# User specified EX_o2_e: -20.0 mmol/gDW/hr -> store positive magnitude here
OXYGEN_UPTAKE_RATE = 20.0

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Format: String: "minimal", "rich", or "custom"
# Impact: Determines which nutrients are available
# Note: Affects whether alternative carbon sources are blocked
# Example: "minimal" for M9 minimal medium, "rich" for LB medium
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions to make available
# Format: List of exchange reaction IDs
# Impact: These exchanges set to unlimited uptake (-1000)
# Note: Essential inorganic nutrients for minimal medium
# Example: ["EX_nh4_e", "EX_pi_e", "EX_so4_e"]
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# Purpose: Whether to block other carbon sources for single carbon source condition
# Format: Boolean (True/False)
# Impact: True ensures single carbon source, False allows multiple
# Note: Should be True for minimal medium, False for rich medium
# Example: True for defined single carbon source experiments
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# ESSENTIALITY ANALYSIS
# =============================================================================
# These slots control gene essentiality determination

# SLOT: Essentiality threshold
# Purpose: Growth rate threshold for gene essentiality classification
# Format: Positive number representing h⁻¹
# Impact: Genes causing growth below this are classified as essential
# Range: Typically 0.001 to 0.1 h⁻¹
# Standard: 0.01 h⁻¹ (Baba et al. 2006, Mol Syst Biol)
# Example: 0.01 for strict essentiality definition
ESSENTIALITY_THRESHOLD = 0.01

# SLOT: Calculate wildtype baseline
# Purpose: Whether to calculate WT growth or use provided value
# Format: Boolean (True/False)
# Impact: True calculates WT under specified conditions, False uses BASELINE_GROWTH_RATE
# Note: Should be True for accurate comparison under different conditions
# Example: True for dynamic baseline calculation
CALCULATE_WILDTYPE_BASELINE = True

# SLOT: Baseline growth rate (if not calculated)
# Purpose: Reference growth rate if CALCULATE_WILDTYPE_BASELINE = False
# Format: Positive number representing h⁻¹ or None
# Impact: Used as baseline for knockout comparison if provided
# Note: Will be calculated automatically if None
# Example: 0.876997 for E. coli iML1515 optimal glucose aerobic
BASELINE_GROWTH_RATE = None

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
# Example: (16, 12) for large detailed plots, (10, 8) for standard plots
FIGURE_SIZE = (16, 12)

# SLOT: DPI for saved figures
# Purpose: Controls the resolution of saved figure files
# Format: Integer representing dots per inch
# Impact: Higher DPI produces sharper images but larger file sizes
# Example: 300 for publication quality, 150 for screen display
DPI = 300

# =============================================================================
# GENE SELECTION PARAMETER SLOTS
# =============================================================================
# These slots control the parameters used in gene selection and analysis
# - MAX_GENES_TO_ANALYZE: Maximum number of genes to analyze
# - GENE_SELECTION_STRATEGY: Strategy for selecting genes
# - FOCUS_PATHWAYS: Pathways to focus on
# - EXCLUDE_ESSENTIAL_GENES: Whether to exclude essential genes
# - MIN_GROWTH_RATE_THRESHOLD: Minimum growth rate threshold

# SLOT: Maximum number of genes to analyze
# Purpose: Limits the number of genes analyzed to control computation time
# Format: Positive integer
# Impact: Higher values provide more comprehensive analysis but increase computation time
# Range: Typically 100 to 2000 genes
# Example: 500 for balanced analysis, 1000 for comprehensive analysis
MAX_GENES_TO_ANALYZE = 500

# SLOT: Gene selection strategy
# Purpose: Defines how genes are selected for analysis
# Format: String with strategy name
# Impact: Different strategies focus on different gene subsets
# Options: "representative", "pathway_focused", "all_genes", "custom"
# Example: "representative" for balanced sampling, "pathway_focused" for specific pathways
GENE_SELECTION_STRATEGY = "representative"

# SLOT: Focus pathways for gene selection
# Purpose: Specifies which metabolic pathways to focus on
# Format: List of pathway names as strings
# Impact: Determines which pathways are prioritized in gene selection
# Options: glycolysis, tca_cycle, fermentation, amino_acid_metabolism, etc.
# Example: ['glycolysis', 'tca_cycle'] for central carbon metabolism
FOCUS_PATHWAYS = ['glycolysis', 'tca_cycle', 'fermentation', 'amino_acid_metabolism']

# SLOT: Whether to exclude essential genes
# Purpose: Controls whether essential genes are excluded from analysis
# Format: Boolean (True/False)
# Impact: True excludes lethal knockouts, False includes all genes
# Note: Essential genes typically cause lethal effects when knocked out
# Example: True for non-lethal analysis, False for comprehensive analysis
EXCLUDE_ESSENTIAL_GENES = True

# SLOT: Minimum growth rate threshold
# Purpose: Minimum growth rate considered viable
# Format: Positive number representing h⁻¹
# Impact: Lower values include more genes but may include non-viable strains
# Range: Typically 0.01 to 0.5 h⁻¹
# Example: 0.1 for viable strains, 0.05 for marginally viable strains
MIN_GROWTH_RATE_THRESHOLD = 0.1

# =============================================================================
# KNOCKOUT EFFECT CLASSIFICATION SLOTS
# =============================================================================
# These slots control how knockout effects are classified
# - LETHAL_THRESHOLD: Growth rate threshold for lethal effect
# - SEVERE_EFFECT_THRESHOLD: Growth rate threshold for severe effect
# - MODERATE_EFFECT_THRESHOLD: Growth ratio threshold for moderate effect
# - MILD_EFFECT_THRESHOLD: Growth ratio threshold for mild effect

# SLOT: Growth rate threshold for lethal effect
# Purpose: Growth rate below which knockout is considered lethal
# Format: Positive number representing h⁻¹
# Impact: Lower values are more restrictive for lethal classification
# Range: Typically 0.001 to 0.1 h⁻¹
# Example: 0.01 for strict lethal definition, 0.05 for lenient definition
LETHAL_THRESHOLD = 0.01

# SLOT: Growth rate threshold for severe effect
# Purpose: Growth rate below which knockout has severe effect
# Format: Positive number representing h⁻¹
# Impact: Defines boundary between lethal and severe effects
# Range: Typically 0.05 to 0.3 h⁻¹
# Example: 0.1 for moderate severe threshold, 0.2 for lenient severe threshold
SEVERE_EFFECT_THRESHOLD = 0.1

# SLOT: Growth ratio threshold for moderate effect
# Purpose: Growth ratio below which knockout has moderate effect
# Format: Number between 0 and 1
# Impact: Defines boundary between severe and moderate effects
# Range: Typically 0.5 to 0.9
# Example: 0.8 for moderate threshold, 0.6 for more restrictive threshold
MODERATE_EFFECT_THRESHOLD = 0.8

# SLOT: Growth ratio threshold for mild effect
# Purpose: Growth ratio below which knockout has mild effect
# Format: Number between 0 and 1
# Impact: Defines boundary between moderate and mild effects
# Range: Typically 0.8 to 0.98
# Example: 0.95 for mild threshold, 0.9 for more restrictive threshold
MILD_EFFECT_THRESHOLD = 0.95

# =============================================================================
# TARGET PRODUCTS CONFIGURATION SLOTS
# =============================================================================
# These slots define target products for optimization analysis
# - TARGET_PRODUCTS: Dictionary of target products with their properties

# SLOT: Target products for optimization
# Purpose: Specifies which products to optimize through gene knockouts
# Format: Dictionary with product IDs as keys and product info as values
# Impact: Determines which products are analyzed for optimization potential
# Note: Product IDs must exist in the model's reaction list
# Example: {'EX_succ_e': {'name': 'Succinate', 'priority': 1, 'target_improvement': 10.0}}}}
TARGET_PRODUCTS = {
    'EX_succ_e': {
        'name': 'Succinate',
        'priority': 1,
        'target_improvement': 10.0,
        'min_production_rate': 5.0
    },
    'EX_lac__L_e': {
        'name': 'L-Lactate', 
        'priority': 2,
        'target_improvement': 15.0,
        'min_production_rate': 10.0
    },
    'EX_ac_e': {
        'name': 'Acetate',
        'priority': 3, 
        'target_improvement': 20.0,
        'min_production_rate': 15.0
    },
    'EX_etoh_e': {
        'name': 'Ethanol',
        'priority': 4,
        'target_improvement': 25.0,
        'min_production_rate': 12.0
    },
    'EX_for_e': {
        'name': 'Formate',
        'priority': 5,
        'target_improvement': 30.0,
        'min_production_rate': 50.0
    },
    'EX_pyr_e': {
        'name': 'Pyruvate',
        'priority': 6,
        'target_improvement': 18.0,
        'min_production_rate': 8.0
    }
}

# =============================================================================
# KEY REACTIONS CONFIGURATION SLOTS
# =============================================================================
# These slots define key reactions for detailed analysis
# - KEY_REACTIONS: List of important reactions to monitor

# SLOT: Key reactions to track in detailed analysis
# Purpose: Specifies which reactions to monitor for flux changes during analysis
# Format: List of reaction IDs as strings
# Impact: These reactions are tracked across different knockout conditions
# Note: Reaction IDs must exist in the model's reaction list
# Categories: Exchange reactions, energy metabolism, central carbon metabolism
# NOTE: Updated biomass objective to match user-specified objective for iAF1260
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction - growth objective (user-specified)
    'EX_glc_e',                        # Glucose exchange - carbon source (user-specified)
    'EX_o2_e',                         # Oxygen exchange - electron acceptor
    'EX_co2_e',                        # CO2 exchange - waste product
    'EX_h2o_e',                        # Water exchange - byproduct
    'ATPS4rpp',                        # ATP synthase - energy production
    'CYTBO3_4pp'                       # Cytochrome oxidase - respiration
]

# =============================================================================
# PATHWAY KEYWORDS CONFIGURATION SLOTS
# =============================================================================
# These slots define keywords for pathway-based gene selection
# - PATHWAY_KEYWORDS: List of keywords for identifying pathway genes

# SLOT: Pathway keywords for gene selection
# Purpose: Keywords used to identify genes belonging to specific pathways
# Format: List of strings representing reaction name patterns
# Impact: Determines which genes are selected for pathway-focused analysis
# Note: Keywords are matched against reaction IDs (case-insensitive)
# Example: ['pgi', 'pfk'] for glycolysis genes
PATHWAY_KEYWORDS = [
    # Glycolysis
    'pgi', 'pfk', 'fba', 'tpi', 'gapdh', 'pyk', 'eno',
    # TCA Cycle
    'cs', 'acont', 'icd', 'akgdh', 'sucoas', 'sdh', 'fum', 'mdh',
    # PEP metabolism
    'ppc', 'pck', 'mae', 'pps',
    # Fermentation
    'ack', 'pta', 'ldh', 'adh', 'pfl'
]

# =============================================================================
# OPTIMIZATION CONSTRAINTS SLOTS
# =============================================================================
# These slots define constraints for optimization analysis
# - OPTIMIZATION_CONSTRAINTS: Dictionary of optimization constraints

# SLOT: Optimization constraints
# Purpose: Defines constraints for product optimization analysis
# Format: Dictionary with constraint names and values
# Impact: Determines feasible solution space for optimization
# Note: Constraints must be compatible with the metabolic model
# Example: {'min_biomass_rate': 0.05, 'glucose_uptake_rate': 10.0}
# Updated to reflect user-specified uptake rates (glucose=10, oxygen=20)
OPTIMIZATION_CONSTRAINTS = {
    'min_biomass_rate': 0.05,      # Minimum biomass production rate
    'max_biomass_rate': 0.9,       # Maximum biomass production rate
    'glucose_uptake_rate': 10.0,   # Glucose uptake rate constraint (user: -10.0)
    'oxygen_uptake_rate': 20.0,    # Oxygen uptake rate constraint (user: -20.0)
    'maintenance_atp': 8.39        # Maintenance ATP requirement
}

# =============================================================================
# VISUALIZATION CONFIGURATION SLOTS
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
    'knockout_effects': 'steelblue',     # Color for knockout effect plots
    'product_bars': 'lightgreen',        # Color for product optimization bars
    'essential': 'red',                  # Color for essential genes
    'non_essential': 'green',            # Color for non-essential genes
    'beneficial': 'orange'               # Color for beneficial knockouts
}

# SLOT: Plot titles and labels
# Purpose: Defines text labels used in plots and visualizations
# Format: Dictionary with element names as keys and text strings as values
# Impact: Affects clarity and professional appearance of plots
# Note: Text should be concise but descriptive
# Usage: Used in plot titles, axis labels, and legends
PLOT_LABELS = {
    'main_title': 'Gene Deletion Analysis Results',
    'knockout_effects': 'Gene Knockout Effect Distribution',
    'growth_analysis': 'Growth Rate vs Growth Ratio',
    'product_optimization': 'Beneficial Knockouts by Product',
    'improvement_distribution': 'Production Improvement Distribution',
    'essentiality_analysis': 'Gene Essentiality Analysis',
    'analysis_summary': 'Analysis Summary'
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
# NOTE: Use user-specified exchange IDs where provided
REQUIRED_REACTIONS = [
    'EX_glc_e',  # Glucose exchange - primary carbon source (user-specified)
    'EX_o2_e'    # Oxygen exchange - electron acceptor for aerobic growth
]

# SLOT: Baseline growth rate for knockout analysis
# Purpose: Reference growth rate used to calculate knockout effects
# Format: Positive number representing h⁻¹
# Impact: Used to calculate percentage growth reduction in knockout analysis
# Note: Should be the wild-type growth rate under standard conditions
# Example: 0.876997 h⁻¹ for E. coli iML1515 under optimal conditions
# We calculate WT baseline dynamically for this experiment (set to None)
BASELINE_GROWTH_RATE = None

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
# PERFORMANCE SLOTS
# =============================================================================
# These slots control analysis performance and output limits
# - MAX_TOP_KNOCKOUTS: Maximum number of knockouts to display in top results
# - MAX_PRODUCT_CANDIDATES: Maximum number of candidate genes per product
# - SAVE_INTERMEDIATE_RESULTS: Whether to save intermediate analysis results

# SLOT: Maximum number of knockouts to display in top results
# Purpose: Limits the number of knockouts shown in top result visualizations
# Format: Positive integer
# Impact: Higher values show more detail but may clutter visualizations
# Range: Typically 5-20 knockouts
# Example: 10 for balanced detail and readability
MAX_TOP_KNOCKOUTS = 10

# SLOT: Maximum number of candidate genes per product
# Purpose: Limits the number of candidate genes analyzed per target product
# Format: Positive integer
# Impact: Higher values provide more comprehensive analysis but increase computation time
# Range: Typically 50-200 genes
# Example: 100 for balanced analysis, 200 for comprehensive analysis
MAX_PRODUCT_CANDIDATES = 100

# SLOT: Whether to save intermediate results
# Purpose: Controls whether intermediate analysis results are saved to files
# Format: Boolean (True/False)
# Impact: True saves more files but uses more disk space
# Note: Useful for debugging and detailed analysis
# Usage: Set to True for comprehensive analysis, False for minimal output
SAVE_INTERMEDIATE_RESULTS = True

# =============================================================================
# CONTEXT / METADATA (INFERRED FROM USER PLAN)
# =============================================================================
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_RESEARCH_FOCUS = "gene_essentiality"
USER_PRECISION_LEVEL = "high"  # high precision for single-gene essentiality assessment

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    warnings = []
    
    # Check new critical parameters
    if not GENE_KNOCKOUT_LIST:
        warnings.append("GENE_KNOCKOUT_LIST is empty - will use gene selection strategy instead")
    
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
    
    if ESSENTIALITY_THRESHOLD <= 0:
        errors.append("ESSENTIALITY_THRESHOLD must be positive")
    
    if BASELINE_GROWTH_RATE is not None and BASELINE_GROWTH_RATE < 0:
        errors.append("BASELINE_GROWTH_RATE must be positive or None")
    
    # Check if lists are not empty (for optional parameters)
    if not TARGET_PRODUCTS:
        warnings.append("TARGET_PRODUCTS is empty - product optimization will be skipped")
    if not KEY_REACTIONS:
        warnings.append("KEY_REACTIONS is empty")
    if not PATHWAY_KEYWORDS:
        warnings.append("PATHWAY_KEYWORDS is empty")
    if not INORGANIC_EXCHANGES:
        warnings.append("INORGANIC_EXCHANGES is empty - may cause medium issues")
    
    # Check if thresholds are positive
    if LETHAL_THRESHOLD <= 0:
        errors.append("LETHAL_THRESHOLD must be positive")
    if SEVERE_EFFECT_THRESHOLD <= 0:
        errors.append("SEVERE_EFFECT_THRESHOLD must be positive")
    if MIN_GROWTH_RATE_THRESHOLD < 0:
        errors.append("MIN_GROWTH_RATE_THRESHOLD must be non-negative")
    
    # Check if ratios are in valid range
    if not (0 < MODERATE_EFFECT_THRESHOLD < 1):
        errors.append("MODERATE_EFFECT_THRESHOLD must be between 0 and 1")
    if not (0 < MILD_EFFECT_THRESHOLD < 1):
        errors.append("MILD_EFFECT_THRESHOLD must be between 0 and 1")
    
    # Check if max values are positive
    if MAX_GENES_TO_ANALYZE <= 0:
        errors.append("MAX_GENES_TO_ANALYZE must be positive")
    if MAX_PRODUCT_CANDIDATES <= 0:
        errors.append("MAX_PRODUCT_CANDIDATES must be positive")
    if MAX_TOP_KNOCKOUTS <= 0:
        errors.append("MAX_TOP_KNOCKOUTS must be positive")
    
    # Basic validation for required reactions
    for rxn in REQUIRED_REACTIONS:
        if not isinstance(rxn, str) or not rxn:
            errors.append(f"REQUIRED_REACTIONS contains invalid entry: {rxn}")
    
    # Validate GENE_KNOCKOUT_AFFECTED_REACTIONS structure if provided
    if GENE_KNOCKOUT_AFFECTED_REACTIONS:
        if not isinstance(GENE_KNOCKOUT_AFFECTED_REACTIONS, dict):
            errors.append("GENE_KNOCKOUT_AFFECTED_REACTIONS must be a dict mapping gene -> [reactions]")
        else:
            for g, rlist in GENE_KNOCKOUT_AFFECTED_REACTIONS.items():
                if not isinstance(g, str) or not g:
                    errors.append(f"Invalid gene key in GENE_KNOCKOUT_AFFECTED_REACTIONS: {g}")
                if not isinstance(rlist, (list, tuple)):
                    errors.append(f"Reactions for gene {g} must be a list")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'gene_knockout': {
            'genes': GENE_KNOCKOUT_LIST,
            'count': len(GENE_KNOCKOUT_LIST),
            'affected_reactions': GENE_KNOCKOUT_AFFECTED_REACTIONS,
            'method': KNOCKOUT_METHOD
        },
        'medium': {
            'carbon_source': CARBON_SOURCE_EXCHANGE,
            'carbon_uptake_rate': CARBON_UPTAKE_RATE,
            'oxygen_availability': OXYGEN_AVAILABILITY,
            'oxygen_uptake_rate': OXYGEN_UPTAKE_RATE,
            'medium_type': MEDIUM_TYPE,
            'block_alternative_carbons': BLOCK_ALTERNATIVE_CARBON_SOURCES,
            'inorganic_exchanges': len(INORGANIC_EXCHANGES)
        },
        'essentiality': {
            'essentiality_threshold': ESSENTIALITY_THRESHOLD,
            'calculate_wt_baseline': CALCULATE_WILDTYPE_BASELINE,
            'baseline_growth_rate': BASELINE_GROWTH_RATE
        },
        'output': {
            'figure_size': FIGURE_SIZE,
            'dpi': DPI
        },
        'analysis': {
            'max_genes_to_analyze': MAX_GENES_TO_ANALYZE,
            'gene_selection_strategy': GENE_SELECTION_STRATEGY,
            'focus_pathways': FOCUS_PATHWAYS,
            'exclude_essential_genes': EXCLUDE_ESSENTIAL_GENES,
            'min_growth_rate_threshold': MIN_GROWTH_RATE_THRESHOLD
        },
        'thresholds': {
            'lethal_threshold': LETHAL_THRESHOLD,
            'severe_effect_threshold': SEVERE_EFFECT_THRESHOLD,
            'moderate_effect_threshold': MODERATE_EFFECT_THRESHOLD,
            'mild_effect_threshold': MILD_EFFECT_THRESHOLD
        },
        'target_products': {
            'count': len(TARGET_PRODUCTS),
            'products': list(TARGET_PRODUCTS.keys())
        },
        'key_reactions': {
            'count': len(KEY_REACTIONS),
            'reactions': KEY_REACTIONS
        },
        'pathway_keywords': {
            'count': len(PATHWAY_KEYWORDS),
            'keywords': PATHWAY_KEYWORDS
        },
        'validation': {
            'errors': errors,
            'warnings': warnings
        },
        'metadata': {
            'user_organism': USER_ORGANISM,
            'user_research_focus': USER_RESEARCH_FOCUS,
            'user_precision_level': USER_PRECISION_LEVEL
        }
    }

if __name__ == "__main__":
    # Print configuration summary when run directly
    summary = get_config_summary()
    print("Gene Deletion Analysis Configuration Summary:")
    print("=" * 60)
    
    for section, config in summary.items():
        if section != 'validation':
            print(f"\n{section.upper()}:")
            if isinstance(config, dict):
                for key, value in config.items():
                    print(f"  {key}: {value}")
            else:
                print(f"  {config}")
    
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