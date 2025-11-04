"""
Evolutionary Analysis Template Configuration
This file contains all configurable slots for the evolutionary analysis template.
Agent system can modify these values to customize the analysis.
"""

# =============================================================================
# SYSTEM CONFIGURATION VARIABLES (automatically set by experiment system)
# =============================================================================
# These variables are automatically filled by the experiment execution system
# DO NOT modify these manually - they are set at runtime

MODEL_LOCATION = "{{MODEL_LOCATION}}"  # Will be updated at runtime
MODEL_NAME = "{{MODEL_NAME}}"  # Will be updated at runtime
MODEL_ID = "{{MODEL_ID}}"  # Will be updated at runtime
OUTPUT_DIR = "{{OUTPUT_DIR}}"  # Will be updated at runtime
EXPERIMENT_RESULT_FILE = "{{EXPERIMENT_RESULT_FILE}}"  # Will be updated at runtime

# =============================================================================
# MODEL CONFIGURATION SLOTS
# =============================================================================

# SLOT: Model URL for download (if needed)
MODEL_URL = "http://bigg.ucsd.edu/static/models/iML1515.xml.gz"

# SLOT: Biomass reaction ID (specific to the model)
BIOMASS_REACTION_ID = "BIOMASS_Ec_iML1515_core_75p37M"

# SLOT: Figure size for plots (width, height)
FIGURE_SIZE = (20, 16)

# SLOT: DPI for saved figures
DPI = 300

# =============================================================================
# ANALYSIS PARAMETER SLOTS
# =============================================================================

# SLOT: Threshold for significant flux values
SIGNIFICANT_FLUX_THRESHOLD = 0.001

# SLOT: Threshold for network analysis
NETWORK_ANALYSIS_THRESHOLD = 0.01

# SLOT: Threshold for evolutionary constraint analysis
EVOLUTIONARY_CONSTRAINT_THRESHOLD = 0.01

# SLOT: Weights for adaptability calculation [adaptability, growth, diversity, robustness]
ADAPTABILITY_WEIGHTS = [0.4, 0.3, 0.2, 0.1]

# =============================================================================
# SPECIES CONFIGURATION SLOTS
# =============================================================================

# SLOT: Species configurations for evolutionary analysis
SPECIES_CONFIGS = {
    'E. coli (reference)': {
        'description': 'Reference wild-type E. coli',
        'exchange_modifications': {},
        'removed_reactions': [],
        'reaction_modifications': {}
    },
    
    'Salmonella enterica': {
        'description': 'Close relative with similar metabolism',
        'exchange_modifications': {
            'EX_glc__D_e': (-8.0, 1000.0),  # Slightly lower glucose uptake
        },
        'removed_reactions': [],
        'reaction_modifications': {
            'PFK': (-1000.0, 800.0),  # Slightly different phosphofructokinase activity
        }
    },
    
    'Shigella flexneri': {
        'description': 'Very close relative, minimal differences',
        'exchange_modifications': {},
        'removed_reactions': ['GLCDpp'],  # Loss of some peripheral glucose metabolism
        'reaction_modifications': {}
    },
    
    'Klebsiella pneumoniae': {
        'description': 'Related enterobacterium with enhanced capabilities',
        'exchange_modifications': {
            'EX_glc__D_e': (-15.0, 1000.0),  # Higher glucose uptake capacity
            'EX_o2_e': (-25.0, 1000.0),  # Enhanced oxygen utilization
        },
        'removed_reactions': [],
        'reaction_modifications': {}
    },
    
    'Pseudomonas aeruginosa': {
        'description': 'More distant relative, versatile metabolism',
        'exchange_modifications': {
            'EX_glc__D_e': (-5.0, 1000.0),  # Lower glucose dependence
        },
        'removed_reactions': ['LDH_D'],  # Different fermentation profile
        'reaction_modifications': {
            'CYTBD': (-1000.0, 1200.0),  # Enhanced respiratory capacity
        }
    },
    
    'Bacillus subtilis': {
        'description': 'Gram-positive, different cell envelope',
        'exchange_modifications': {
            'EX_pi_e': (-5.0, 1000.0),  # Different phosphate requirements
        },
        'removed_reactions': ['TALA', 'TKT1'],  # Modified pentose phosphate pathway
        'reaction_modifications': {}
    },
    
    'Mycoplasma genitalium': {
        'description': 'Minimal genome, reduced metabolism',
        'exchange_modifications': {
            'EX_glc__D_e': (-5.0, 1000.0),  # Reduced metabolic capacity
        },
        'removed_reactions': ['PPC', 'ME1', 'ME2', 'AKGDH', 'SUCOAS'],  # Major pathway losses
        'reaction_modifications': {}
    },
    
    'Thermophilic variant': {
        'description': 'High-temperature adapted variant',
        'exchange_modifications': {
            'EX_o2_e': (-15.0, 1000.0),  # Reduced oxygen solubility at high temp
        },
        'removed_reactions': [],
        'reaction_modifications': {
            'ATPS4rpp': (-1000.0, 800.0),  # Thermostable ATP synthase
        }
    }
}

# =============================================================================
# PATHWAY CATEGORIZATION SLOTS
# =============================================================================

# SLOT: Reaction patterns for pathway categorization
PATHWAY_PATTERNS = {
    'Exchange': ['EX_'],
    'Transport': ['pp', 'ex', 't'],
    'Biomass': ['BIOMASS'],
    'Energy': ['ATPS', 'NADH', 'CYTBO'],
    'Glycolysis': ['PYK', 'PGI', 'FBP', 'GAPD', 'PGK', 'PGM', 'ENO'],
    'TCA_Cycle': ['PDH', 'CS', 'AKGDH', 'SUCOAS', 'FUM', 'MDH'],
    'Pentose_Phosphate': ['G6PDH2r', 'PGL', 'GND', 'RPE', 'RPI']
}

# SLOT: Key reactions for detailed analysis
KEY_REACTIONS = [
    'BIOMASS_Ec_iML1515_core_75p37M',  # Biomass reaction
    'EX_glc__D_e',                     # Glucose exchange
    'EX_o2_e',                         # Oxygen exchange
    'EX_co2_e',                        # CO2 exchange
    'EX_h2o_e',                        # Water exchange
    'ATPS4rpp',                        # ATP synthase
    'CYTBO3_4pp',                      # Cytochrome oxidase
    'PFK',                             # Phosphofructokinase
    'GAPD',                            # Glyceraldehyde-3-phosphate dehydrogenase
    'PYK',                             # Pyruvate kinase
    'PDH',                             # Pyruvate dehydrogenase
    'CS',                              # Citrate synthase
    'G6PDH2r'                          # Glucose-6-phosphate dehydrogenase
]

# =============================================================================
# VISUALIZATION SLOTS
# =============================================================================

# SLOT: Color scheme for plots
COLOR_SCHEME = {
    'growth_curve': 'navy',
    'adaptability_curve': 'darkred',
    'flux_bars': 'steelblue',
    'constraint_bars': 'lightcoral',
    'trajectory_pie': 'Set3',
    'distance_matrix': 'Blues'
}

# SLOT: Plot titles and labels
PLOT_LABELS = {
    'main_title': 'Evolutionary Analysis of Metabolic Networks',
    'growth_comparison': 'Growth Rate Comparison Across Species',
    'adaptability_vs_growth': 'Adaptability vs Growth Rate',
    'constraint_analysis': 'Evolutionary Constraints by Species',
    'distance_matrix': 'Metabolic Distance Matrix',
    'trajectory_distribution': 'Distribution of Predicted Evolutionary Trajectories',
    'adaptability_vs_constraint': 'Adaptability vs Constraint Trade-off Analysis'
}

# =============================================================================
# EVOLUTIONARY ANALYSIS SLOTS
# =============================================================================

# SLOT: Trajectory prediction thresholds
TRAJECTORY_THRESHOLDS = {
    'rapid_diversification': {'adaptability': 0.8, 'growth': 0.8},
    'evolutionary_stability': {'constraints': 0.3, 'growth': 0.6},
    'evolutionary_bottleneck': {'adaptability': 0.5, 'growth': 0.5},
    'adaptive_radiation': {'robustness': 0.5, 'constraints': 0.5}
}

# SLOT: Hub analysis parameters
HUB_ANALYSIS = {
    'reaction_hub_percentile': 90,
    'metabolite_hub_percentile': 90,
    'hub_connectivity_threshold': 10
}

# =============================================================================
# VALIDATION SLOTS
# =============================================================================

# SLOT: Required reactions that must exist in the model
REQUIRED_REACTIONS = [
    'EX_glc__D_e',  # Glucose exchange
    'EX_o2_e'       # Oxygen exchange
]

# SLOT: Baseline growth rate for comparison
BASELINE_GROWTH_RATE = 0.876997

# =============================================================================
# ERROR HANDLING SLOTS
# =============================================================================

# SLOT: Whether to continue analysis if some reactions are missing
CONTINUE_ON_MISSING_REACTIONS = True

# SLOT: Whether to show warnings for missing reactions
SHOW_MISSING_REACTION_WARNINGS = True

# SLOT: Whether to use alternative model loading methods
USE_ALTERNATIVE_LOADING = True

# =============================================================================
# PERFORMANCE SLOTS
# =============================================================================

# SLOT: Maximum number of species to analyze
MAX_SPECIES_ANALYSIS = 20

# SLOT: Maximum number of reactions to display in top fluxes
MAX_TOP_FLUXES = 15

# SLOT: Whether to save intermediate results
SAVE_INTERMEDIATE_RESULTS = True

# SLOT: Whether to generate detailed visualizations
GENERATE_DETAILED_VISUALIZATIONS = True

# =============================================================================
# REPORT GENERATION SLOTS
# =============================================================================

# SLOT: Report format options
REPORT_FORMATS = ['markdown', 'text', 'html']

# SLOT: Include detailed species analysis in report
INCLUDE_DETAILED_SPECIES_ANALYSIS = True

# SLOT: Include correlation analysis in report
INCLUDE_CORRELATION_ANALYSIS = True

# SLOT: Include future directions section in report
INCLUDE_FUTURE_DIRECTIONS = True

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def validate_config():
    """Validate the configuration parameters"""
    errors = []
    
    # Check if OUTPUT_DIR is writable
    try:
        import os
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        test_file = os.path.join(OUTPUT_DIR, "test.txt")
        with open(test_file, 'w') as f:
            f.write("test")
        os.remove(test_file)
    except Exception as e:
        errors.append(f"OUTPUT_DIR is not writable: {e}")
    
    # Check if MODEL_URL is accessible
    try:
        import urllib.request
        urllib.request.urlopen(MODEL_URL, timeout=10)
    except Exception as e:
        errors.append(f"MODEL_URL is not accessible: {e}")
    
    # Check if species configs are not empty
    if not SPECIES_CONFIGS:
        errors.append("SPECIES_CONFIGS cannot be empty")
    
    # Check if thresholds are positive
    if SIGNIFICANT_FLUX_THRESHOLD <= 0:
        errors.append("SIGNIFICANT_FLUX_THRESHOLD must be positive")
    if NETWORK_ANALYSIS_THRESHOLD <= 0:
        errors.append("NETWORK_ANALYSIS_THRESHOLD must be positive")
    if EVOLUTIONARY_CONSTRAINT_THRESHOLD <= 0:
        errors.append("EVOLUTIONARY_CONSTRAINT_THRESHOLD must be positive")
    
    # Check if adaptability weights sum to 1
    if abs(sum(ADAPTABILITY_WEIGHTS) - 1.0) > 0.01:
        errors.append("ADAPTABILITY_WEIGHTS must sum to 1.0")
    
    # Check if figure size is reasonable
    if FIGURE_SIZE[0] <= 0 or FIGURE_SIZE[1] <= 0:
        errors.append("FIGURE_SIZE must have positive dimensions")
    
    return errors

def get_config_summary():
    """Return a summary of the current configuration"""
    return {
        'model': {
            'url': MODEL_URL,
            'name': MODEL_NAME,
            'id': MODEL_ID,
            'biomass_reaction': BIOMASS_REACTION_ID
        },
        'output': {
            'directory': OUTPUT_DIR,
            'result_file': EXPERIMENT_RESULT_FILE,
            'figure_size': FIGURE_SIZE,
            'dpi': DPI
        },
        'analysis': {
            'flux_threshold': SIGNIFICANT_FLUX_THRESHOLD,
            'network_threshold': NETWORK_ANALYSIS_THRESHOLD,
            'constraint_threshold': EVOLUTIONARY_CONSTRAINT_THRESHOLD,
            'adaptability_weights': ADAPTABILITY_WEIGHTS,
            'species_count': len(SPECIES_CONFIGS)
        },
        'visualization': {
            'detailed_visualizations': GENERATE_DETAILED_VISUALIZATIONS,
            'color_scheme': COLOR_SCHEME,
            'plot_labels': PLOT_LABELS
        },
        'validation_errors': validate_config()
    }

def get_species_summary():
    """Return a summary of species configurations"""
    species_summary = {}
    for species_name, config in SPECIES_CONFIGS.items():
        species_summary[species_name] = {
            'description': config.get('description', 'No description'),
            'exchange_modifications': len(config.get('exchange_modifications', {})),
            'removed_reactions': len(config.get('removed_reactions', [])),
            'reaction_modifications': len(config.get('reaction_modifications', {}))
        }
    return species_summary

if __name__ == "__main__":
    # Print configuration summary when run directly
    summary = get_config_summary()
    print("Evolutionary Analysis Template Configuration Summary:")
    print("=" * 60)
    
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
    
    print(f"\nSPECIES CONFIGURATION SUMMARY:")
    species_summary = get_species_summary()
    for species, config in species_summary.items():
        print(f"  {species}:")
        print(f"    Description: {config['description']}")
        print(f"    Exchange modifications: {config['exchange_modifications']}")
        print(f"    Removed reactions: {config['removed_reactions']}")
        print(f"    Reaction modifications: {config['reaction_modifications']}")
