"""
Gene Deletion Analysis Template Configuration
This file contains all configurable slots for the Gene Deletion analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Gene Deletion template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.
"""

# =============================================================================
# CONTEXT / USER METADATA
# =============================================================================
# Added context inferred from the Experimental Plan

# USER organism and research focus
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_RESEARCH_FOCUS = "Gene Knockout Analysis"
USER_PRECISION_LEVEL = "standard"

# Model file and biomass reaction (from Experimental Plan)
MODEL_FILEPATH = "./downloads/iAF1260.mat"
BIOMASS_REACTION_ID = "Ec_biomass_iAF1260_core_59p81M"

# Reactions to be constrained (knockout implementation)
KNOCKOUT_REACTIONS = ["FMNAT", "RBFK"]

# =============================================================================
# GENE KNOCKOUT SPECIFICATION
# =============================================================================
# These slots specify which genes to knock out

# SLOT: Genes to knock out
# Purpose: Specifies which gene(s) to knock out in the analysis
# Format: List of gene IDs as strings
# Impact: These specific genes will be knocked out and effects analyzed
# Note: This is the PRIMARY parameter - extracted from the Experimental Plan
GENE_KNOCKOUT_LIST = ["b0025"]

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================
# These slots configure the growth medium conditions

# SLOT: Carbon source exchange reaction
# Purpose: Specifies the carbon source for growth medium
# Format: Exchange reaction ID string
# Impact: Determines primary carbon source for growth
# Set according to Experimental Plan (uses EX_glc_e)
CARBON_SOURCE_EXCHANGE = "EX_glc_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source (positive number)
# Experimental Plan: EX_glc_e lower bound = -10.0 => uptake rate = 10.0
CARBON_UPTAKE_RATE = 10.0

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Experimental Plan: aerobic
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen (positive number)
# Experimental Plan: EX_o2_e lower bound = -20.0 => uptake rate = 20.0
OXYGEN_UPTAKE_RATE = 20.0

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Experimental Plan: minimal
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions to make available
# Experimental Plan: minimal salts; include standard minimal inorganic exchanges
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# Purpose: Whether to block other carbon sources for single carbon source condition
# Experimental Plan: True (single glucose source)
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# ESSENTIALITY ANALYSIS
# =============================================================================
# These slots control gene essentiality determination

# SLOT: Essentiality threshold
# Purpose: Growth rate threshold for gene essentiality classification
# Experimental Plan: 0.01 1/hr
ESSENTIALITY_THRESHOLD = 0.01

# SLOT: Calculate wildtype baseline
# Purpose: Whether to calculate WT growth or use provided value
# Experimental Plan: calculate WT baseline
CALCULATE_WILDTYPE_BASELINE = True

# SLOT: Baseline growth rate (if not calculated)
# Purpose: Reference growth rate if CALCULATE_WILDTYPE_BASELINE = False
# Experimental Plan: not provided => None
BASELINE_GROWTH_RATE = None

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================
# These slots control how results are saved

FIGURE_SIZE = (16, 12)
DPI = 300

# =============================================================================
# GENE SELECTION PARAMETER SLOTS
# =============================================================================

MAX_GENES_TO_ANALYZE = 500
GENE_SELECTION_STRATEGY = "representative"
FOCUS_PATHWAYS = ['glycolysis', 'tca_cycle', 'fermentation', 'amino_acid_metabolism']
EXCLUDE_ESSENTIAL_GENES = True
MIN_GROWTH_RATE_THRESHOLD = 0.1

# =============================================================================
# KNOCKOUT EFFECT CLASSIFICATION SLOTS
# =============================================================================

LETHAL_THRESHOLD = 0.01
SEVERE_EFFECT_THRESHOLD = 0.1
MODERATE_EFFECT_THRESHOLD = 0.8
MILD_EFFECT_THRESHOLD = 0.95

# =============================================================================
# TARGET PRODUCTS CONFIGURATION SLOTS
# =============================================================================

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

KEY_REACTIONS = [
    BIOMASS_REACTION_ID,  # Biomass reaction - growth objective (user-specified)
    'EX_glc_e',           # Glucose exchange - carbon source (plan uses EX_glc_e)
    'EX_o2_e',            # Oxygen exchange - electron acceptor
    'EX_co2_e',           # CO2 exchange - waste product
    'EX_h2o_e',           # Water exchange - byproduct
    'ATPS4rpp',           # ATP synthase - energy production
    'CYTBO3_4pp'          # Cytochrome oxidase - respiration
]

# =============================================================================
# PATHWAY KEYWORDS CONFIGURATION SLOTS
# =============================================================================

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

OPTIMIZATION_CONSTRAINTS = {
    'min_biomass_rate': 0.05,
    'max_biomass_rate': 0.9,
    'glucose_uptake_rate': CARBON_UPTAKE_RATE,
    'oxygen_uptake_rate': OXYGEN_UPTAKE_RATE,
    'maintenance_atp': 8.39
}

# =============================================================================
# VISUALIZATION CONFIGURATION SLOTS
# =============================================================================

COLOR_SCHEME = {
    'growth_curve': 'navy',
    'knockout_effects': 'steelblue',
    'product_bars': 'lightgreen',
    'essential': 'red',
    'non_essential': 'green',
    'beneficial': 'orange'
}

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

REQUIRED_REACTIONS = [
    'EX_glc_e',  # Glucose exchange - primary carbon source (per plan)
    'EX_o2_e'    # Oxygen exchange - electron acceptor for aerobic growth
]

# Baseline growth rate reference (kept None to force calculation per plan)
BASELINE_GROWTH_RATE = None

# =============================================================================
# ERROR HANDLING SLOTS
# =============================================================================

CONTINUE_ON_MISSING_REACTIONS = True
SHOW_MISSING_REACTION_WARNINGS = True

# =============================================================================
# PERFORMANCE SLOTS
# =============================================================================

MAX_TOP_KNOCKOUTS = 10
MAX_PRODUCT_CANDIDATES = 100
SAVE_INTERMEDIATE_RESULTS = True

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
    
    # Validate model filepath and biomass reaction id presence
    if not MODEL_FILEPATH:
        warnings.append("MODEL_FILEPATH is empty - model loading will fail without a valid path")
    if not BIOMASS_REACTION_ID:
        warnings.append("BIOMASS_REACTION_ID is empty - objective setting may fail")
    
    # Check knockout reactions list
    if not KNOCKOUT_REACTIONS and not GENE_KNOCKOUT_LIST:
        warnings.append("No knockouts specified via KNOCKOUT_REACTIONS or GENE_KNOCKOUT_LIST")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'user': {
            'organism': USER_ORGANISM,
            'research_focus': USER_RESEARCH_FOCUS,
            'precision_level': USER_PRECISION_LEVEL
        },
        'model': {
            'model_filepath': MODEL_FILEPATH,
            'biomass_reaction': BIOMASS_REACTION_ID
        },
        'gene_knockout': {
            'genes': GENE_KNOCKOUT_LIST,
            'count': len(GENE_KNOCKOUT_LIST),
            'knockout_reactions': KNOCKOUT_REACTIONS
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
        }
    }

if __name__ == "__main__":
    # Print configuration summary when run directly
    summary = get_config_summary()
    print("Gene Deletion Analysis Configuration Summary:")
    print("=" * 60)
    
    for section, config in summary.items():
        if section != 'validation_errors':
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