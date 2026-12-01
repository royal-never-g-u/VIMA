"""
Gene Deletion Analysis Template Configuration
This file contains all configurable slots for the Gene Deletion analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Gene Deletion template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.
"""

# =============================================================================
# MODEL / EXPERIMENT METADATA
# =============================================================================
# Model and experiment-specific metadata (inferred from Experimental Plan)

# SLOT: Local model file path (user-provided)
# Purpose: Path to the iJO1366 model file provided by the user
MODEL_FILE = "./downloads/iJO1366.mat"

# SLOT: Biomass reaction to use as objective (user-specified)
# Purpose: Reaction ID used as the growth objective for FBA
MODEL_BIOMASS = "BIOMASS_Ec_iJO1366_core_53p95M"

# Organism and experimental metadata (informational)
USER_ORGANISM = "Escherichia coli K-12 MG1655"
EXPERIMENT_TEMPERATURE_C = 37.0
USER_RESEARCH_FOCUS = "Gene knockout essentiality analysis (single gene b3952)"
USER_PRECISION_LEVEL = "standard"  # "standard" (default) or "high" (more stringent numerical tolerances)

# =============================================================================
# GENE KNOCKOUT SPECIFICATION
# =============================================================================
# These slots specify which genes to knock out

# SLOT: Genes to knock out
# Purpose: Specifies which gene(s) to knock out in the analysis
# Format: List of gene IDs as strings
# Impact: These specific genes will be knocked out and effects analyzed
# Note: Extracted from the provided Experimental Plan: single gene b3952
GENE_KNOCKOUT_LIST = ["b3952"]

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================
# These slots configure the growth medium conditions

# SLOT: Carbon source exchange reaction
# Purpose: Specifies the carbon source for growth medium
# Format: Exchange reaction ID string (e.g., "EX_glc__D_e")
# Impact: Determines primary carbon source for growth
# Set to glucose per plan
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source (mmol/gDW/h)
# Format: Positive number representing mmol/gDW/h
# Set to standard default proposed in plan: 10.0 mmol/gDW/h
CARBON_UPTAKE_RATE = 10.0

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Set to aerobic per plan
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen (if aerobic), mmol/gDW/h
# Set to the proposed default: 20.0 mmol/gDW/h
OXYGEN_UPTAKE_RATE = 20.0

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Set to minimal per plan
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions to make available
# Format: List of exchange reaction IDs
# Impact: These exchanges set to unlimited uptake (-1000)
# Set to include common inorganics for minimal medium (allow uptake)
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_k_e", "EX_na1_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# Purpose: Whether to block other carbon sources for single carbon source condition
# Set True for minimal medium single carbon source experiments
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# ESSENTIALITY ANALYSIS
# =============================================================================
# These slots control gene essentiality determination

# SLOT: Essentiality threshold (absolute growth cutoff)
# Purpose: Growth rate threshold for gene essentiality classification (absolute)
# Format: Positive number representing h⁻¹
# Decision from plan: use strict absolute threshold (suggested absolute < 1e-6)
ESSENTIALITY_THRESHOLD = 1e-6

# SLOT: Essentiality relative threshold
# Purpose: Relative growth threshold (fraction of WT) for essentiality classification
# Format: Number between 0 and 1
# Decision from plan: use suggested relative threshold of 5% (0.05)
ESSENTIAL_RELATIVE_THRESHOLD = 0.05

# SLOT: Calculate wildtype baseline
# Purpose: Whether to calculate WT growth or use provided value
# Set True to compute WT under specified conditions (recommended)
CALCULATE_WILDTYPE_BASELINE = True

# SLOT: Baseline growth rate (if not calculated)
# Purpose: Reference growth rate if CALCULATE_WILDTYPE_BASELINE = False
# Format: Positive number representing h⁻¹ or None
# Not provided by user; will be calculated at runtime
BASELINE_GROWTH_RATE = None

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================
# These slots control how results are saved
# - FIGURE_SIZE: Dimensions for generated plots
# - DPI: Resolution for saved figures

# SLOT: Figure size for plots (width, height)
FIGURE_SIZE = (16, 12)

# SLOT: DPI for saved figures
DPI = 300

# =============================================================================
# GENE SELECTION PARAMETER SLOTS
# =============================================================================
# These slots control the parameters used in gene selection and analysis

MAX_GENES_TO_ANALYZE = 500
GENE_SELECTION_STRATEGY = "representative"
FOCUS_PATHWAYS = ['glycolysis', 'tca_cycle', 'fermentation', 'amino_acid_metabolism']
EXCLUDE_ESSENTIAL_GENES = False  # For this analysis we want to include essential genes (we are testing one)
MIN_GROWTH_RATE_THRESHOLD = 0.1

# =============================================================================
# KNOCKOUT EFFECT CLASSIFICATION SLOTS
# =============================================================================
# These slots control how knockout effects are classified

# SLOT: Growth rate threshold for lethal effect (absolute)
# Align lethal threshold with absolute essentiality threshold from plan
LETHAL_THRESHOLD = 1e-6

# SLOT: Growth rate threshold for severe effect
SEVERE_EFFECT_THRESHOLD = 0.1

# SLOT: Growth ratio threshold for moderate effect
MODERATE_EFFECT_THRESHOLD = 0.8

# SLOT: Growth ratio threshold for mild effect
MILD_EFFECT_THRESHOLD = 0.95

# =============================================================================
# TARGET PRODUCTS CONFIGURATION SLOTS
# (left as defaults; not central to single-gene essentiality analysis)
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
# These slots define key reactions for detailed analysis

KEY_REACTIONS = [
    MODEL_BIOMASS,                     # Biomass reaction specified by the user
    'EX_glc__D_e',                     # Glucose exchange - carbon source
    'EX_o2_e',                         # Oxygen exchange - electron acceptor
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
OPTIMIZATION_CONSTRAINTS = {
    'min_biomass_rate': 0.0,           # allow 0 for WT/min check; essentiality handled separately
    'max_biomass_rate': 100.0,
    'glucose_uptake_rate': CARBON_UPTAKE_RATE,   # 10.0 from plan
    'oxygen_uptake_rate': OXYGEN_UPTAKE_RATE,    # 20.0 from plan
    'maintenance_atp': None            # use model defaults for GAM/NGAM unless user requests change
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
    'EX_glc__D_e',       # Glucose exchange - primary carbon source
    'EX_o2_e',           # Oxygen exchange - electron acceptor for aerobic growth
    MODEL_BIOMASS        # Biomass reaction must exist in model
]

# Note: BASELINE_GROWTH_RATE is defined above (None by default)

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
    if not (0 < ESSENTIAL_RELATIVE_THRESHOLD < 1):
        errors.append("ESSENTIAL_RELATIVE_THRESHOLD must be between 0 and 1")
    
    # Check if max values are positive
    if MAX_GENES_TO_ANALYZE <= 0:
        errors.append("MAX_GENES_TO_ANALYZE must be positive")
    if MAX_PRODUCT_CANDIDATES <= 0:
        errors.append("MAX_PRODUCT_CANDIDATES must be positive")
    if MAX_TOP_KNOCKOUTS <= 0:
        errors.append("MAX_TOP_KNOCKOUTS must be positive")
    
    # Check model file path string
    if not isinstance(MODEL_FILE, str) or MODEL_FILE.strip() == "":
        warnings.append("MODEL_FILE is empty or not a string - ensure the provided model path is correct")
    
    # Check biomass ID
    if not MODEL_BIOMASS or not isinstance(MODEL_BIOMASS, str):
        errors.append("MODEL_BIOMASS must be provided as a string and correspond to a reaction in the model")
    
    return errors, warnings

def get_config_summary():
    """Return a summary of the current configuration"""
    errors, warnings = validate_config()
    return {
        'model': {
            'model_file': MODEL_FILE,
            'model_biomass': MODEL_BIOMASS,
            'organism': USER_ORGANISM,
            'temperature_C': EXPERIMENT_TEMPERATURE_C
        },
        'gene_knockout': {
            'genes': GENE_KNOCKOUT_LIST,
            'count': len(GENE_KNOCKOUT_LIST)
        },
        'medium': {
            'carbon_source': CARBON_SOURCE_EXCHANGE,
            'carbon_uptake_rate': CARBON_UPTAKE_RATE,
            'oxygen_availability': OXYGEN_AVAILABILITY,
            'oxygen_uptake_rate': OXYGEN_UPTAKE_RATE,
            'medium_type': MEDIUM_TYPE,
            'block_alternative_carbons': BLOCK_ALTERNATIVE_CARBON_SOURCES,
            'inorganic_exchanges': INORGANIC_EXCHANGES
        },
        'essentiality': {
            'essentiality_threshold_absolute': ESSENTIALITY_THRESHOLD,
            'essentiality_threshold_relative': ESSENTIAL_RELATIVE_THRESHOLD,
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
        if section != 'validation':
            print(f"\n{section.upper()}:")
            # print nested dictionaries in a readable way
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