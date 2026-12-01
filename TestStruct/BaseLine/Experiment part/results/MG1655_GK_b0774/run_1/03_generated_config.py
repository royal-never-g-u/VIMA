"""
Gene Deletion Analysis Template Configuration
This file contains all configurable slots for the Gene Deletion analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Gene Deletion template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.
"""

# Context inferred from the user's experimental plan
USER_RESEARCH_FOCUS = "gene_essentiality"
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_PRECISION_LEVEL = "standard"

# =============================================================================
# GENE KNOCKOUT SPECIFICATION
# =============================================================================
# These slots specify which genes to knock out

# SLOT: Genes to knock out
# Purpose: Specifies which gene(s) to knock out in the analysis
# Format: List of gene IDs as strings
# Impact: These specific genes will be knocked out and effects analyzed
# Note: This is the PRIMARY parameter - extracted from user request
GENE_KNOCKOUT_LIST = ["b0774"]

# Mapping from knocked-out genes to reactions known/declared to be affected
# Purpose: Provide direct reaction-level targets for the knockout procedure
# Format: Dict mapping gene_id -> list of reaction IDs to constrain to zero
# Source: user provided affected_reactions for b0774
GENE_KNOCKOUT_REACTION_MAP = {
    "b0774": ["AMAOTr"]
}

# Method describing how the knockout is implemented
# Options: "gene_reaction_rule", "block_gene_associated_reactions", "zero_reaction_flux"
# Selected based on user instruction: "reactions associated with knocked out gene are constrained to zero flux"
KNOCKOUT_METHOD = "zero_reaction_flux"

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================
# These slots configure the growth medium conditions

# SLOT: Carbon source exchange reaction
# Purpose: Specifies the carbon source for growth medium
# Format: Exchange reaction ID string
# Selected to match user-specified uptake constraint (user provided EX_glc_e)
CARBON_SOURCE_EXCHANGE = "EX_glc_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source
# Format: Positive number representing mmol/gDW/h
# User-specified: EX_glc_e: -10.0 mmol/gDW/hr -> set positive uptake value
CARBON_UPTAKE_RATE = 10.0

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen (if aerobic)
# User-specified: EX_o2_e: -20.0 mmol/gDW/hr -> set positive uptake value
OXYGEN_UPTAKE_RATE = 20.0

# SLOT: Medium type
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# ESSENTIALITY ANALYSIS
# =============================================================================

# SLOT: Essentiality threshold
# User-specified: 0.01 1/hr
ESSENTIALITY_THRESHOLD = 0.01

# SLOT: Calculate wildtype baseline
CALCULATE_WILDTYPE_BASELINE = True

# SLOT: Baseline growth rate (if not calculated)
BASELINE_GROWTH_RATE = None

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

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
# Update biomass reaction to match user-specified objective for iAF1260
KEY_REACTIONS = [
    'Ec_biomass_iAF1260_core_59p81M',  # Biomass reaction - growth objective (user-specified)
    'EX_glc_e',                        # Glucose exchange - carbon source (user-specified)
    'EX_o2_e',                         # Oxygen exchange - electron acceptor (aerobic)
    'EX_co2_e',                        # CO2 exchange - waste product
    'EX_h2o_e',                        # Water exchange - byproduct
    'ATPS4rpp',                        # ATP synthase - energy production
    'CYTBO3_4pp'                       # Cytochrome oxidase - respiration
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
# Adjust constraints to match user-specified uptake rates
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

# Include both common flavors of glucose EX id to increase robustness
REQUIRED_REACTIONS = [
    'EX_glc_e',      # user-specified exchange id
    'EX_glc__D_e',   # common BiGG id, included for compatibility
    'EX_o2_e'
]

# Baseline growth rate for knockout analysis (kept None to force recalculation)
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
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'context': {
            'research_focus': USER_RESEARCH_FOCUS,
            'organism': USER_ORGANISM,
            'precision_level': USER_PRECISION_LEVEL
        },
        'gene_knockout': {
            'genes': GENE_KNOCKOUT_LIST,
            'count': len(GENE_KNOCKOUT_LIST),
            'reaction_map': GENE_KNOCKOUT_REACTION_MAP,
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
        }
    }

if __name__ == "__main__":
    # Print configuration summary when run directly
    summary = get_config_summary()
    print("Gene Deletion Analysis Configuration Summary:")
    print("=" * 60)
    
    # Context
    print("\nCONTEXT:")
    for k, v in summary['context'].items():
        print(f"  {k}: {v}")
    
    print("\nGENE KNOCKOUT:")
    for key, value in summary['gene_knockout'].items():
        print(f"  {key}: {value}")
    
    print("\nMEDIUM:")
    for key, value in summary['medium'].items():
        print(f"  {key}: {value}")
    
    print("\nESSENTIALITY:")
    for key, value in summary['essentiality'].items():
        print(f"  {key}: {value}")
    
    print("\nOUTPUT:")
    for key, value in summary['output'].items():
        print(f"  {key}: {value}")
    
    print("\nANALYSIS PARAMETERS:")
    for key, value in summary['analysis'].items():
        print(f"  {key}: {value}")
    
    print("\nTHRESHOLDS:")
    for key, value in summary['thresholds'].items():
        print(f"  {key}: {value}")
    
    print("\nVALIDATION:")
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