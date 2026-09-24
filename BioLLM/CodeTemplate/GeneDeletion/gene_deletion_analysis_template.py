"""
Gene Deletion Analysis Template
This template provides a complete Gene Deletion Analysis workflow with configurable slots.
Agent system can provide values for these slots to customize the analysis.
"""

import os
import cobra
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend to prevent popup windows
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
from pathlib import Path
import datetime

# Suppress warnings
warnings.filterwarnings('ignore')

# =============================================================================
# CONFIGURABLE SLOTS - Agent system can provide these values
# =============================================================================

# SLOT: BaseText directory for ExperimentResult file
SLOT_BASETEXT_DIR = "{{BASETEXT_DIR}}"
# Debug: Print BASETEXT_DIR value to verify it's absolute path
print(f"🔍 DEBUG: SLOT_BASETEXT_DIR = {SLOT_BASETEXT_DIR}")
print(f"🔍 DEBUG: Is absolute path? {os.path.isabs(SLOT_BASETEXT_DIR)}")

# SLOT: Model configuration
MODEL_PATH = "{{MODEL_PATH}}"
MODEL_NAME = "{{MODEL_NAME}}"
MODEL_ID = "{{MODEL_ID}}"

# SLOT: Output directory
OUTPUT_DIR = "{{OUTPUT_DIR}}"

# SLOT: Gene knockout specification (CRITICAL - PRIMARY PARAMETER)
GENE_KNOCKOUT_LIST = {{GENE_KNOCKOUT_LIST}}

# SLOT: Target gene ID (FALLBACK - used if GENE_KNOCKOUT_LIST is empty)
# This parameter can be set from parse_result.json target_gene_id field
# It ensures that even if GENE_KNOCKOUT_LIST extraction fails, we still analyze the correct gene
TARGET_GENE_ID = "{{TARGET_GENE_ID}}"

# SLOT: Carbon source configuration
CARBON_SOURCE_EXCHANGE = "{{CARBON_SOURCE_EXCHANGE}}"
CARBON_UPTAKE_RATE = {{CARBON_UPTAKE_RATE}}

# SLOT: Oxygen configuration
OXYGEN_AVAILABILITY = "{{OXYGEN_AVAILABILITY}}"
OXYGEN_UPTAKE_RATE = {{OXYGEN_UPTAKE_RATE}}

# SLOT: Medium configuration
MEDIUM_TYPE = "{{MEDIUM_TYPE}}"
BLOCK_ALTERNATIVE_CARBON_SOURCES = {{BLOCK_ALTERNATIVE_CARBON_SOURCES}}
INORGANIC_EXCHANGES = {{INORGANIC_EXCHANGES}}

# SLOT: Essentiality analysis
ESSENTIALITY_THRESHOLD = {{ESSENTIALITY_THRESHOLD}}
CALCULATE_WILDTYPE_BASELINE = {{CALCULATE_WILDTYPE_BASELINE}}
BASELINE_GROWTH_RATE = {{BASELINE_GROWTH_RATE}}

# SLOT: Analysis parameters
MAX_GENES_TO_ANALYZE = {{MAX_GENES_TO_ANALYZE}}
GENE_SELECTION_STRATEGY = "{{GENE_SELECTION_STRATEGY}}"
FOCUS_PATHWAYS = {{FOCUS_PATHWAYS}}
EXCLUDE_ESSENTIAL_GENES = {{EXCLUDE_ESSENTIAL_GENES}}
MIN_GROWTH_RATE_THRESHOLD = {{MIN_GROWTH_RATE_THRESHOLD}}

# SLOT: Target products configuration
TARGET_PRODUCTS = {{TARGET_PRODUCTS}}

# SLOT: Knockout effect classification
LETHAL_THRESHOLD = {{LETHAL_THRESHOLD}}
SEVERE_EFFECT_THRESHOLD = {{SEVERE_EFFECT_THRESHOLD}}
MODERATE_EFFECT_THRESHOLD = {{MODERATE_EFFECT_THRESHOLD}}
MILD_EFFECT_THRESHOLD = {{MILD_EFFECT_THRESHOLD}}

# SLOT: Visualization settings
FIGURE_SIZE = {{FIGURE_SIZE}}
DPI = {{DPI}}

# SLOT: Biomass reaction ID (if different from default)
BIOMASS_REACTION_ID = "{{BIOMASS_REACTION_ID}}"

# SLOT: Key reactions for detailed analysis
KEY_REACTIONS = {{KEY_REACTIONS}}

# =============================================================================
# DEFAULT VALUES (used when slots are not provided)
# =============================================================================

def get_default_values():
    """Return default values for all slots"""
    return {
        'BASETEXT_DIR': "BioLLM/BaseText",
        'OUTPUT_DIR': "results/gene_deletion_analysis",  # Will be updated with model name
        'GENE_KNOCKOUT_LIST': [],
        'CARBON_SOURCE_EXCHANGE': "EX_glc__D_e",
        'CARBON_UPTAKE_RATE': 10.0,
        'OXYGEN_AVAILABILITY': "aerobic",
        'OXYGEN_UPTAKE_RATE': 20.0,
        'MEDIUM_TYPE': "minimal",
        'BLOCK_ALTERNATIVE_CARBON_SOURCES': True,
        'INORGANIC_EXCHANGES': [
            "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
            "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
        ],
        'ESSENTIALITY_THRESHOLD': 0.01,
        'CALCULATE_WILDTYPE_BASELINE': True,
        'BASELINE_GROWTH_RATE': None,
        'MAX_GENES_TO_ANALYZE': 500,
        'GENE_SELECTION_STRATEGY': "representative",
        'FOCUS_PATHWAYS': ['glycolysis', 'tca_cycle', 'fermentation', 'amino_acid_metabolism'],
        'EXCLUDE_ESSENTIAL_GENES': True,
        'MIN_GROWTH_RATE_THRESHOLD': 0.1,
        'TARGET_PRODUCTS': {
            'EX_succ_e': {'name': 'Succinate', 'priority': 1, 'target_improvement': 10.0, 'min_production_rate': 5.0},
            'EX_lac__L_e': {'name': 'L-Lactate', 'priority': 2, 'target_improvement': 15.0, 'min_production_rate': 10.0},
            'EX_ac_e': {'name': 'Acetate', 'priority': 3, 'target_improvement': 20.0, 'min_production_rate': 15.0}
        },
        'LETHAL_THRESHOLD': 0.01,
        'SEVERE_EFFECT_THRESHOLD': 0.1,
        'MODERATE_EFFECT_THRESHOLD': 0.8,
        'MILD_EFFECT_THRESHOLD': 0.95,
        'FIGURE_SIZE': (16, 12),
        'DPI': 300
    }

# Apply default values if slots are not filled
defaults = get_default_values()

# Note: SLOT_BASETEXT_DIR and OUTPUT_DIR are always provided by the system
# If they contain placeholder patterns, it means replacement failed (which should not happen)
# We no longer override these with relative path defaults
if OUTPUT_DIR == "{{OUTPUT_DIR}}":
    OUTPUT_DIR = defaults['OUTPUT_DIR']
if MAX_GENES_TO_ANALYZE == {{MAX_GENES_TO_ANALYZE}}:
    MAX_GENES_TO_ANALYZE = defaults['MAX_GENES_TO_ANALYZE']
if GENE_SELECTION_STRATEGY == "{{GENE_SELECTION_STRATEGY}}":
    GENE_SELECTION_STRATEGY = defaults['GENE_SELECTION_STRATEGY']
if FOCUS_PATHWAYS == {{FOCUS_PATHWAYS}}:
    FOCUS_PATHWAYS = defaults['FOCUS_PATHWAYS']
if EXCLUDE_ESSENTIAL_GENES == {{EXCLUDE_ESSENTIAL_GENES}}:
    EXCLUDE_ESSENTIAL_GENES = defaults['EXCLUDE_ESSENTIAL_GENES']
if MIN_GROWTH_RATE_THRESHOLD == {{MIN_GROWTH_RATE_THRESHOLD}}:
    MIN_GROWTH_RATE_THRESHOLD = defaults['MIN_GROWTH_RATE_THRESHOLD']
if TARGET_PRODUCTS == {{TARGET_PRODUCTS}}:
    TARGET_PRODUCTS = defaults['TARGET_PRODUCTS']
if LETHAL_THRESHOLD == {{LETHAL_THRESHOLD}}:
    LETHAL_THRESHOLD = defaults['LETHAL_THRESHOLD']
if SEVERE_EFFECT_THRESHOLD == {{SEVERE_EFFECT_THRESHOLD}}:
    SEVERE_EFFECT_THRESHOLD = defaults['SEVERE_EFFECT_THRESHOLD']
if MODERATE_EFFECT_THRESHOLD == {{MODERATE_EFFECT_THRESHOLD}}:
    MODERATE_EFFECT_THRESHOLD = defaults['MODERATE_EFFECT_THRESHOLD']
if MILD_EFFECT_THRESHOLD == {{MILD_EFFECT_THRESHOLD}}:
    MILD_EFFECT_THRESHOLD = defaults['MILD_EFFECT_THRESHOLD']
if FIGURE_SIZE == {{FIGURE_SIZE}}:
    FIGURE_SIZE = defaults['FIGURE_SIZE']
if DPI == {{DPI}}:
    DPI = defaults['DPI']
# Model-specific parameters (MODEL_PATH, MODEL_NAME, MODEL_ID, BIOMASS_REACTION_ID, KEY_REACTIONS) 
# must be provided by the agent system - no default values

# =============================================================================
# EXPERIMENT RESULT FILE WRITING FUNCTIONS
# =============================================================================

def write_to_experiment_result(content, mode='a'):
    """
    Write content to BaseText/ExperimentResult.txt file
    
    Args:
        content (str): Content to write
        mode (str): File writing mode ('w' for overwrite, 'a' for append)
    """
    try:
        # Ensure BaseText directory exists
        os.makedirs(SLOT_BASETEXT_DIR, exist_ok=True)
        
        # Write to ExperimentResult.txt
        experiment_result_path = os.path.join(SLOT_BASETEXT_DIR, "ExperimentResult.txt")
        
        with open(experiment_result_path, mode, encoding='utf-8') as f:
            f.write(content)
            
        print(f"✓ Results written to: {experiment_result_path}")
        return True
        
    except Exception as e:
        print(f"❌ Error writing to ExperimentResult.txt: {e}")
        import traceback
        traceback.print_exc()
        return False

def clear_experiment_result():
    """Clear the ExperimentResult.txt file and write header"""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    header_content = f"""
# =============================================================================
# GENE DELETION ANALYSIS EXPERIMENT RESULTS
# =============================================================================
# Analysis Date: {timestamp}
# Model: {MODEL_NAME}
# Analysis Type: Gene Deletion Analysis
# =============================================================================

"""
    write_to_experiment_result(header_content, mode='w')

# =============================================================================
# MAIN GENE DELETION ANALYSIS WORKFLOW
# =============================================================================

def create_output_directory():
    """Create output directory based on model name"""
    # Create output directory: genedeletion_{model_name}
    global OUTPUT_DIR
    OUTPUT_DIR = f"results/genedeletion_{MODEL_NAME.lower()}"
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Output directory created: {OUTPUT_DIR}")

def load_local_model():
    """Load the metabolic model from local .mat file"""
    print(f"Step 1: Loading {MODEL_NAME} model from local file...")
    
    try:
        # Check if model file exists
        if not os.path.exists(MODEL_PATH):
            print(f"Error: Model file not found at {MODEL_PATH}")
            return None
        
        print(f"Loading model from: {MODEL_PATH}")
        
        # Load model using COBRApy from .mat file
        model = cobra.io.load_matlab_model(MODEL_PATH)
        
        # Set model ID if different
        if MODEL_ID and MODEL_ID != model.id:
            model.id = MODEL_ID
            
        print(f"\nModel loaded successfully!")
        print(f"Model ID: {model.id}")
        print(f"Number of reactions: {len(model.reactions)}")
        print(f"Number of metabolites: {len(model.metabolites)}")
        print(f"Number of genes: {len(model.genes)}")
        print(f"Objective function: {model.objective}")
        
        return model
        
    except Exception as e:
        print(f"Error loading model: {e}")
        return None

# =============================================================================
# MEDIUM SETUP HELPER FUNCTIONS
# =============================================================================

def setup_inorganic_exchanges(model):
    """
    Set up inorganic exchanges for minimal medium
    
    Opens essential inorganic nutrients with unlimited uptake.
    Uses exact matching to avoid false positives (like FBA optimization).
    """
    print("Setting up inorganic exchanges...")
    
    opened_count = 0
    for rxn in model.exchanges:
        if rxn.id in INORGANIC_EXCHANGES:
            rxn.lower_bound = -1000.0  # Unlimited uptake
            opened_count += 1
    
    print(f"✓ Opened {opened_count}/{len(INORGANIC_EXCHANGES)} inorganic exchanges")
    return opened_count

def block_alternative_carbon_sources(model):
    """
    Block alternative carbon sources to ensure single carbon source condition
    
    Uses whitelist approach: only blocks known primary carbon sources,
    allows metabolic byproducts to be exported (following FBA optimization pattern).
    """
    primary_carbon_sources = [
        # Sugars
        'glc', 'fru', 'gal', 'man', 'xyl', 'arab', 'rib', 'suc',
        # Organic acids (as carbon sources)
        'mal', 'fum', 'cit', 'lac', 'pyr', 'ac_', 'for_',
        # Alcohols
        'etoh', 'glyc',
        # Sugar derivatives
        'g6p', 'f6p', 'g1p',
    ]
    
    blocked_count = 0
    current_carbon = CARBON_SOURCE_EXCHANGE
    
    for rxn in model.exchanges:
        # Skip if this is the current carbon source
        if rxn.id == current_carbon:
            continue
        
        # Check if this is a primary carbon source to block
        rxn_id_lower = rxn.id.lower()
        for carbon_pattern in primary_carbon_sources:
            if carbon_pattern in rxn_id_lower:
                rxn.lower_bound = 0  # Block uptake
                blocked_count += 1
                break
    
    return blocked_count

def setup_carbon_source(model):
    """
    Configure carbon source for the experiment
    
    Sets the specified carbon source uptake rate and optionally blocks
    alternative carbon sources to ensure single carbon source condition.
    """
    print(f"Setting up carbon source: {CARBON_SOURCE_EXCHANGE}")
    
    # Find and configure carbon source exchange
    carbon_exchange = None
    for rxn in model.exchanges:
        if rxn.id == CARBON_SOURCE_EXCHANGE:
            carbon_exchange = rxn
            break
    
    if carbon_exchange is None:
        print(f"⚠️ Warning: Carbon source exchange {CARBON_SOURCE_EXCHANGE} not found")
        # Try alternate formats
        alt_formats = [
            CARBON_SOURCE_EXCHANGE.replace('_e', '(e)'),
            CARBON_SOURCE_EXCHANGE.replace('(e)', '_e'),
            CARBON_SOURCE_EXCHANGE.replace('__D_', '__L_'),
            CARBON_SOURCE_EXCHANGE.replace('__L_', '__D_')
        ]
        for alt_id in alt_formats:
            for rxn in model.exchanges:
                if rxn.id == alt_id:
                    carbon_exchange = rxn
                    print(f"✓ Found alternate format: {alt_id}")
                    break
            if carbon_exchange:
                break
    
    if carbon_exchange is None:
        print(f"❌ Error: Could not find carbon source exchange {CARBON_SOURCE_EXCHANGE}")
        return
    
    # Set carbon uptake rate
    carbon_exchange.lower_bound = -CARBON_UPTAKE_RATE
    print(f"✓ Carbon source {carbon_exchange.id} uptake set to {CARBON_UPTAKE_RATE} mmol/gDW/h")
    
    # Block alternative carbon sources if requested
    if BLOCK_ALTERNATIVE_CARBON_SOURCES:
        blocked_count = block_alternative_carbon_sources(model)
        print(f"✓ Blocked {blocked_count} alternative carbon sources")

def setup_oxygen_availability(model):
    """Configure oxygen availability based on aerobic/anaerobic condition"""
    print(f"Setting up oxygen availability: {OXYGEN_AVAILABILITY}")
    
    # Find oxygen exchange reaction
    oxygen_exchange = None
    oxygen_patterns = ['EX_o2_e', 'EX_o2(e)', 'EX_o2', 'EX_oxygen_e']
    
    for rxn in model.exchanges:
        if rxn.id in oxygen_patterns:
            oxygen_exchange = rxn
            break
    
    if oxygen_exchange is None:
        print("⚠️ Warning: Oxygen exchange not found")
        return
    
    # Set oxygen availability
    if OXYGEN_AVAILABILITY.lower() == "aerobic":
        oxygen_exchange.lower_bound = -OXYGEN_UPTAKE_RATE
        print(f"✓ Aerobic conditions: O2 uptake = {OXYGEN_UPTAKE_RATE} mmol/gDW/h")
    elif OXYGEN_AVAILABILITY.lower() == "anaerobic":
        oxygen_exchange.lower_bound = 0
        print("✓ Anaerobic conditions: O2 uptake blocked")
    else:
        print(f"⚠️ Warning: Unknown oxygen availability: {OXYGEN_AVAILABILITY}")

def configure_medium(model):
    """
    Configure the growth medium with all specified parameters
    
    Order matters: setup in logical sequence
    1. Inorganic nutrients (base medium)
    2. Carbon source (energy source)
    3. Oxygen (electron acceptor)
    """
    print("\n" + "=" * 60)
    print("CONFIGURING GROWTH MEDIUM")
    print("=" * 60)
    print(f"Medium type: {MEDIUM_TYPE}")
    print(f"Carbon source: {CARBON_SOURCE_EXCHANGE} ({CARBON_UPTAKE_RATE} mmol/gDW/h)")
    print(f"Oxygen: {OXYGEN_AVAILABILITY} ({OXYGEN_UPTAKE_RATE} mmol/gDW/h)")
    print("=" * 60)
    
    # Step 1: Setup inorganic nutrients
    setup_inorganic_exchanges(model)
    
    # Step 2: Setup carbon source
    setup_carbon_source(model)
    
    # Step 3: Setup oxygen
    setup_oxygen_availability(model)
    
    print("✓ Medium configuration complete")
    print("=" * 60 + "\n")

def calculate_wildtype_baseline(model):
    """
    Calculate wild type growth rate under specified conditions
    
    Returns the baseline growth rate for knockout comparison.
    This is critical for accurate knockout effect assessment.
    
    Enhanced with validation and diagnostic information.
    """
    print("\n" + "=" * 60)
    print("CALCULATING WILD TYPE BASELINE")
    print("=" * 60)
    
    try:
        # Validate model before optimization
        if model is None:
            print("❌ Model is None - cannot calculate baseline")
            print("=" * 60 + "\n")
            return 0.0
        
        # Check if model has an objective
        if model.objective is None:
            print("⚠️  Warning: Model has no objective function set")
            print("   Attempting to find and set biomass reaction...")
            biomass_rxn = find_biomass_reaction(model)
            if biomass_rxn:
                model.objective = biomass_rxn.id
                print(f"   Set objective to: {biomass_rxn.id}")
            else:
                print("   ❌ Could not find biomass reaction")
                print("=" * 60 + "\n")
                return 0.0
        
        with model:
            solution = model.optimize()
            
            if solution.status == 'optimal':
                wt_growth = solution.objective_value
                print(f"✓ Wild type growth rate: {wt_growth:.6f} h⁻¹")
                print(f"  Status: {solution.status}")
                
                # Enhanced validation and warnings
                if wt_growth < 0.01:
                    print(f"⚠️  Warning: Very low growth rate ({wt_growth:.6f}) - check medium configuration")
                    print("   Possible issues:")
                    print("   - Carbon source not properly configured")
                    print("   - Essential nutrients missing")
                    print("   - Constraints too restrictive")
                elif wt_growth < 0.1:
                    print(f"⚠️  Warning: Low growth rate ({wt_growth:.6f}) - may indicate suboptimal conditions")
                    print("   Consider checking:")
                    print("   - Carbon source uptake rate")
                    print("   - Medium composition")
                    print("   - Model parameters (GAM/NGAM)")
                elif wt_growth > 2.0:
                    print(f"⚠️  Warning: Unusually high growth rate ({wt_growth:.6f})")
                    print("   This may indicate:")
                    print("   - Model configuration issues")
                    print("   - Unrealistic constraints")
                
                # Validate growth rate is reasonable
                if wt_growth < 0:
                    print(f"❌ Error: Negative growth rate ({wt_growth:.6f}) - model configuration error")
                    print("=" * 60 + "\n")
                    return 0.0
                
                print("=" * 60 + "\n")
                return wt_growth
            else:
                print(f"❌ Wild type optimization failed: {solution.status}")
                print("   This usually indicates:")
                print("   - Missing essential nutrients")
                print("   - Incompatible medium configuration")
                print("   - Model infeasibility issues")
                
                # Additional diagnostics for infeasible models
                if solution.status == 'infeasible':
                    print("\n   Diagnostic suggestions:")
                    print("   1. Check carbon source exchange reaction bounds")
                    print("   2. Verify inorganic exchanges are open")
                    print("   3. Check for conflicting constraints")
                    print("   4. Review medium type configuration")
                
                print("=" * 60 + "\n")
                return 0.0
    except Exception as e:
        print(f"❌ Error calculating wild type baseline: {e}")
        import traceback
        print(f"   Traceback: {traceback.format_exc()}")
        print("=" * 60 + "\n")
        return 0.0

def perform_gene_knockout_analysis_with_specified_genes(model, wt_growth_rate):
    """
    Perform gene knockout analysis for user-specified genes
    
    This is the PRIMARY analysis method - uses GENE_KNOCKOUT_LIST from user input.
    Falls back to gene selection only if GENE_KNOCKOUT_LIST is empty.
    
    IMPORTANT: When target genes are specified, they MUST be analyzed.
    The fallback to gene_selection should only happen when no specific genes
    are requested (e.g., for exploratory analysis).
    """
    print("\n" + "=" * 60)
    print("GENE KNOCKOUT ANALYSIS")
    print("=" * 60)
    
    # Determine which genes to analyze
    if GENE_KNOCKOUT_LIST and len(GENE_KNOCKOUT_LIST) > 0:
        gene_list = GENE_KNOCKOUT_LIST
        print(f"✓ Using user-specified genes: {gene_list}")
        analysis_mode = "user_specified"
        
        # Validate that all specified genes exist in the model
        model_gene_ids = set(g.id for g in model.genes)
        missing_genes = [g for g in gene_list if g not in model_gene_ids]
        if missing_genes:
            print(f"\n⚠️  WARNING: The following specified genes were NOT found in the model:")
            for g in missing_genes:
                print(f"     - {g}")
            print(f"   Model has {len(model.genes)} genes. Please verify gene IDs match the model.")
            print(f"   Model gene ID examples: {list(model_gene_ids)[:5]}")
        
        found_genes = [g for g in gene_list if g in model_gene_ids]
        if found_genes:
            print(f"✓ Found {len(found_genes)}/{len(gene_list)} specified genes in model")
        
    else:
        # Check if TARGET_GENE_ID is available as a fallback
        target_gene_fallback = None
        try:
            if TARGET_GENE_ID and TARGET_GENE_ID != "{{TARGET_GENE_ID}}" and TARGET_GENE_ID.strip():
                target_gene_fallback = TARGET_GENE_ID.strip()
        except:
            pass
        
        if target_gene_fallback:
            # Use TARGET_GENE_ID as fallback
            print(f"⚠️  GENE_KNOCKOUT_LIST is empty, but TARGET_GENE_ID is set: {target_gene_fallback}")
            print(f"   Using TARGET_GENE_ID as the target gene for analysis.")
            gene_list = [target_gene_fallback]
            analysis_mode = "target_gene_fallback"
            
            # Validate the gene exists
            model_gene_ids = set(g.id for g in model.genes)
            if target_gene_fallback not in model_gene_ids:
                print(f"\n⚠️  WARNING: Target gene {target_gene_fallback} NOT found in model!")
                print(f"   Model gene ID examples: {list(model_gene_ids)[:10]}")
                print(f"   This may indicate a model-organism mismatch.")
        else:
            print("⚠️  WARNING: No genes specified in GENE_KNOCKOUT_LIST!")
            print("=" * 60)
            print("   IMPORTANT: For Gene Knockout Analysis, specific target genes")
            print("   should normally be provided. An empty GENE_KNOCKOUT_LIST means")
            print("   the analysis will use a generic gene selection strategy instead")
            print("   of testing the user's intended target gene(s).")
            print()
            print("   This may indicate:")
            print("   1. The config generation failed to extract the target gene")
            print("   2. The target gene was not properly passed to the template")
            print("   3. This is an intentional exploratory analysis")
            print("=" * 60)
            print("   Falling back to gene selection strategy...")
            gene_list = select_genes_for_analysis(model)
            print(f"✓ Selected {len(gene_list)} genes using '{GENE_SELECTION_STRATEGY}' strategy")
            analysis_mode = "gene_selection"
            
            # CRITICAL: Print warning about what this means
            print()
            print("⚠️  CRITICAL NOTE: If you expected a specific gene to be analyzed,")
            print("   the results may not contain that gene's knockout effect.")
            print("   Please verify the GENE_KNOCKOUT_LIST parameter was correctly set.")
    
    # Perform knockout analysis
    results = []
    
    for i, gene_id in enumerate(gene_list):
        if i % 10 == 0:
            print(f"\nProgress: {i}/{len(gene_list)} genes analyzed...")
        
        try:
            # Validate gene exists before attempting knockout
            if gene_id not in [g.id for g in model.genes]:
                print(f"  ⚠️  Gene {gene_id} not found in model")
                results.append({
                    'gene_id': gene_id,
                    'wt_growth_rate': wt_growth_rate,
                    'ko_growth_rate': 0.0,
                    'growth_ratio': 0.0,
                    'growth_reduction_percent': 100.0,
                    'essentiality': 'error',
                    'effect_category': 'Error',
                    'viable': False,
                    'status': 'gene_not_found',
                    'error_message': f'Gene {gene_id} not found in model',
                    'essentiality_threshold_used': None,
                    'threshold_type': None
                })
                continue
            
            with model:
                # Knock out the gene
                gene = model.genes.get_by_id(gene_id)
                gene.knock_out()
                
                # Optimize
                solution = model.optimize()
                
                if solution.status == 'optimal':
                    ko_growth = solution.objective_value
                    growth_ratio = ko_growth / wt_growth_rate if wt_growth_rate > 0 else 0
                    
                    # Classify essentiality using adaptive threshold
                    # Use absolute threshold for very low WT growth rates
                    # Use relative threshold (1% of WT) for normal WT growth rates
                    if wt_growth_rate < 0.1:
                        # For low WT growth, use absolute threshold
                        essentiality_threshold = ESSENTIALITY_THRESHOLD
                        threshold_type = 'absolute'
                        is_essential = ko_growth < essentiality_threshold
                    else:
                        # For normal WT growth, use relative threshold (1% of WT)
                        # This is more biologically accurate as it accounts for WT growth rate
                        relative_threshold = wt_growth_rate * 0.01  # 1% of WT growth
                        # Use the more lenient of absolute or relative threshold
                        essentiality_threshold = min(ESSENTIALITY_THRESHOLD, relative_threshold)
                        threshold_type = 'relative' if relative_threshold < ESSENTIALITY_THRESHOLD else 'absolute'
                        is_essential = ko_growth < essentiality_threshold
                    
                    essentiality = "essential" if is_essential else "non-essential"
                    
                    # Classify knockout effect using effect thresholds
                    effect = classify_knockout_effect(ko_growth, growth_ratio)
                    
                    results.append({
                        'gene_id': gene_id,
                        'wt_growth_rate': wt_growth_rate,
                        'ko_growth_rate': ko_growth,
                        'growth_ratio': growth_ratio,
                        'growth_reduction_percent': (1 - growth_ratio) * 100,
                        'essentiality': essentiality,
                        'effect_category': effect,
                        'viable': ko_growth >= MIN_GROWTH_RATE_THRESHOLD,
                        'status': 'optimal',
                        'essentiality_threshold_used': essentiality_threshold,
                        'threshold_type': threshold_type
                    })
                else:
                    # Infeasible or other status - classify as essential
                    # Determine threshold for consistency (even though result is infeasible)
                    if wt_growth_rate < 0.1:
                        essentiality_threshold = ESSENTIALITY_THRESHOLD
                        threshold_type = 'absolute'
                    else:
                        relative_threshold = wt_growth_rate * 0.01
                        essentiality_threshold = min(ESSENTIALITY_THRESHOLD, relative_threshold)
                        threshold_type = 'relative' if relative_threshold < ESSENTIALITY_THRESHOLD else 'absolute'
                    
                    results.append({
                        'gene_id': gene_id,
                        'wt_growth_rate': wt_growth_rate,
                        'ko_growth_rate': 0.0,
                        'growth_ratio': 0.0,
                        'growth_reduction_percent': 100.0,
                        'essentiality': 'essential',
                        'effect_category': 'Lethal',
                        'viable': False,
                        'status': solution.status,
                        'essentiality_threshold_used': essentiality_threshold,
                        'threshold_type': threshold_type
                    })
        
        except KeyError as e:
            # Gene not found error
            print(f"  ⚠️  Gene {gene_id} not found in model: {e}")
            results.append({
                'gene_id': gene_id,
                'wt_growth_rate': wt_growth_rate,
                'ko_growth_rate': 0.0,
                'growth_ratio': 0.0,
                'growth_reduction_percent': 100.0,
                'essentiality': 'error',
                'effect_category': 'Error',
                'viable': False,
                'status': 'gene_not_found',
                'error_message': f'Gene {gene_id} not found: {str(e)}',
                'essentiality_threshold_used': None,
                'threshold_type': None
            })
        except Exception as e:
            # Other errors
            print(f"  ⚠️  Error analyzing gene {gene_id}: {e}")
            results.append({
                'gene_id': gene_id,
                'wt_growth_rate': wt_growth_rate,
                'ko_growth_rate': 0.0,
                'growth_ratio': 0.0,
                'growth_reduction_percent': 100.0,
                'essentiality': 'error',
                'effect_category': 'Error',
                'viable': False,
                'status': 'error',
                'error_message': str(e),
                'essentiality_threshold_used': None,
                'threshold_type': None
            })
    
    print(f"\n✓ Completed analysis of {len(results)} genes")
    print("=" * 60 + "\n")
    
    return pd.DataFrame(results), analysis_mode

def perform_basic_gene_analysis(model, wt_growth_rate):
    """Perform basic gene deletion analysis"""
    print("\n" + "=" * 60)
    print("PERFORMING GENE DELETION ANALYSIS")
    print("=" * 60)
    
    # Perform gene knockout analysis with specified genes
    knockout_results, analysis_mode = perform_gene_knockout_analysis_with_specified_genes(model, wt_growth_rate)
    
    if knockout_results is None or len(knockout_results) == 0:
        print("❌ Gene analysis failed - no results generated")
        return None
    
    # Validate results before saving
    if knockout_results is None or len(knockout_results) == 0:
        print("❌ No results to save")
        return None
    
    # Check for required columns
    required_columns = ['gene_id', 'wt_growth_rate', 'ko_growth_rate', 'essentiality']
    missing_columns = [col for col in required_columns if col not in knockout_results.columns]
    if missing_columns:
        print(f"⚠️  Warning: Missing required columns: {missing_columns}")
        print("   Results may be incomplete")
    
    # Save knockout results
    knockout_file = os.path.join(OUTPUT_DIR, "gene_knockout_results.csv")
    try:
        knockout_results.to_csv(knockout_file, index=False)
        print(f"✓ Gene knockout results saved to: {knockout_file}")
        print(f"  Total genes analyzed: {len(knockout_results)}")
        print(f"  Columns saved: {list(knockout_results.columns)}")
    except Exception as e:
        print(f"❌ Error saving knockout results: {e}")
        return None
    
    # Generate summary statistics
    print("\n" + "=" * 60)
    print("KNOCKOUT ANALYSIS SUMMARY")
    print("=" * 60)
    print(f"Analysis mode: {analysis_mode}")
    print(f"Total genes analyzed: {len(knockout_results)}")
    print(f"Wild type growth rate: {wt_growth_rate:.6f} h⁻¹")
    
    # Essentiality summary
    if 'essentiality' in knockout_results.columns:
        essentiality_counts = knockout_results['essentiality'].value_counts()
        print("\nEssentiality Classification:")
        for ess_type, count in essentiality_counts.items():
            percentage = (count / len(knockout_results)) * 100
            print(f"  {ess_type}: {count} genes ({percentage:.1f}%)")
    
    # Effect category summary
    if 'effect_category' in knockout_results.columns:
        effect_counts = knockout_results['effect_category'].value_counts()
        print("\nKnockout Effect Distribution:")
        for effect, count in effect_counts.items():
            percentage = (count / len(knockout_results)) * 100
            print(f"  {effect}: {count} genes ({percentage:.1f}%)")
    
    print("=" * 60 + "\n")
    
    # Write basic gene analysis results to ExperimentResult.txt
    result_content = f"""
# =============================================================================
# GENE DELETION ANALYSIS RESULTS
# =============================================================================
# Computational Biology Significance: Gene deletion analysis reveals essential genes and metabolic bottlenecks
# - Wild type growth rate represents baseline metabolic performance under specified conditions
# - Knockout effects indicate gene essentiality and metabolic flexibility
# - Essentiality classification based on threshold: {ESSENTIALITY_THRESHOLD} h⁻¹
# - Effect classification helps identify potential targets for metabolic engineering
# =============================================================================

ANALYSIS CONFIGURATION:
- Analysis Mode: {analysis_mode}
- Genes Analyzed: {len(knockout_results)}
- Gene Knockout List: {GENE_KNOCKOUT_LIST if analysis_mode == 'user_specified' else 'N/A (used gene selection)'}
- Gene Selection Strategy: {GENE_SELECTION_STRATEGY if analysis_mode == 'gene_selection' else 'N/A (user specified genes)'}

MEDIUM CONFIGURATION:
- Carbon Source: {CARBON_SOURCE_EXCHANGE} ({CARBON_UPTAKE_RATE} mmol/gDW/h)
- Oxygen Availability: {OXYGEN_AVAILABILITY} ({OXYGEN_UPTAKE_RATE} mmol/gDW/h)
- Medium Type: {MEDIUM_TYPE}

WILD TYPE BASELINE:
- Growth Rate: {wt_growth_rate:.6f} h⁻¹
- Calculated Dynamically: {CALCULATE_WILDTYPE_BASELINE}

MODEL INFORMATION:
- Model ID: {model.id}
- Total Reactions: {len(model.reactions)}
- Total Metabolites: {len(model.metabolites)}
- Total Genes: {len(model.genes)}

CLASSIFICATION THRESHOLDS:
- Essentiality Threshold: {ESSENTIALITY_THRESHOLD} h⁻¹
- Lethal Effect: < {LETHAL_THRESHOLD} h⁻¹
- Severe Effect: < {SEVERE_EFFECT_THRESHOLD} h⁻¹
- Moderate Effect: < {MODERATE_EFFECT_THRESHOLD} (growth ratio)
- Mild Effect: < {MILD_EFFECT_THRESHOLD} (growth ratio)

ESSENTIALITY CLASSIFICATION:
"""
    
    # Add essentiality distribution
    if 'essentiality' in knockout_results.columns:
        essentiality_counts = knockout_results['essentiality'].value_counts()
        for ess_type, count in essentiality_counts.items():
            percentage = (count / len(knockout_results)) * 100
            result_content += f"- {ess_type}: {count} genes ({percentage:.1f}%)\n"
    
    result_content += "\nKNOCKOUT EFFECT DISTRIBUTION:\n"
    
    # Add effect distribution to result content
    if 'effect_category' in knockout_results.columns:
        effect_counts = knockout_results['effect_category'].value_counts()
        for effect, count in effect_counts.items():
            percentage = (count / len(knockout_results)) * 100
            result_content += f"- {effect}: {count} genes ({percentage:.1f}%)\n"
    
    result_content += f"""
OUTPUT FILES:
- Gene Knockout Results: {knockout_file}
- Contains detailed growth rates, ratios, and classifications for all analyzed genes

INTERPRETATION:
- Essential genes are critical for growth under these specific conditions
- Non-essential genes can be knocked out while maintaining viable growth
- Effect categories indicate the severity of growth impact
"""
    write_to_experiment_result(result_content)
    
    return knockout_results

def select_genes_for_analysis(model):
    """Select genes for analysis based on strategy"""
    print(f"Selecting genes using strategy: {GENE_SELECTION_STRATEGY}")
    
    all_genes = [gene.id for gene in model.genes]
    
    if GENE_SELECTION_STRATEGY == "representative":
        # Select representative genes
        if len(all_genes) <= MAX_GENES_TO_ANALYZE:
            selected_genes = all_genes
        else:
            step = len(all_genes) // MAX_GENES_TO_ANALYZE
            selected_genes = all_genes[::step][:MAX_GENES_TO_ANALYZE]
    
    elif GENE_SELECTION_STRATEGY == "pathway_focused":
        # Select pathway-focused genes
        pathway_genes = []
        pathway_keywords = ['pgi', 'pfk', 'fba', 'tpi', 'gapdh', 'pyk', 'eno',  # glycolysis
                           'cs', 'acont', 'icd', 'akgdh', 'sucoas', 'sdh', 'fum', 'mdh',  # TCA
                           'ppc', 'pck', 'mae', 'pps',  # PEP metabolism
                           'ack', 'pta', 'ldh', 'adh', 'pfl']  # fermentation
        
        for rxn in model.reactions:
            if any(keyword in rxn.id.lower() for keyword in pathway_keywords):
                pathway_genes.extend([gene.id for gene in rxn.genes])
        
        selected_genes = list(set(pathway_genes))[:MAX_GENES_TO_ANALYZE]
    
    elif GENE_SELECTION_STRATEGY == "all_genes":
        # Select all genes (limited by MAX_GENES_TO_ANALYZE)
        selected_genes = all_genes[:MAX_GENES_TO_ANALYZE]
    
    else:
        # Default to representative
        selected_genes = all_genes[:MAX_GENES_TO_ANALYZE]
    
    return selected_genes

def analyze_gene_knockouts(model, gene_list, wt_growth_rate):
    """Analyze gene knockouts"""
    print(f"Analyzing {len(gene_list)} gene knockouts...")
    
    results = []
    
    for i, gene_id in enumerate(gene_list):
        if i % 100 == 0:
            print(f"  Progress: {i}/{len(gene_list)} ({i/len(gene_list)*100:.1f}%)")
        
        try:
            with model:
                gene = model.genes.get_by_id(gene_id)
                gene.knock_out()
                solution = model.optimize()
                
                growth_rate = solution.objective_value if solution.status == 'optimal' else 0
                growth_ratio = growth_rate / wt_growth_rate if wt_growth_rate > 0 else 0
                
                # Classify knockout effect
                effect_category = classify_knockout_effect(growth_rate, growth_ratio)
                
                results.append({
                    'gene_id': gene_id,
                    'growth_rate': growth_rate,
                    'growth_ratio': growth_ratio,
                    'growth_reduction': (1 - growth_ratio) * 100,
                    'effect_category': effect_category,
                    'reactions_affected': len([rxn for rxn in gene.reactions]),
                    'viable': growth_rate >= MIN_GROWTH_RATE_THRESHOLD
                })
        
        except Exception as e:
            results.append({
                'gene_id': gene_id,
                'growth_rate': 0,
                'growth_ratio': 0,
                'growth_reduction': 100,
                'effect_category': "Analysis Error",
                'reactions_affected': 0,
                'viable': False,
                'error_message': str(e)
            })
    
    return pd.DataFrame(results)

def classify_knockout_effect(growth_rate, growth_ratio):
    """Classify knockout effect based on thresholds"""
    if growth_rate < LETHAL_THRESHOLD:
        return "Lethal"
    elif growth_rate < SEVERE_EFFECT_THRESHOLD:
        return "Severe"
    elif growth_ratio < MODERATE_EFFECT_THRESHOLD:
        return "Moderate"
    elif growth_ratio < MILD_EFFECT_THRESHOLD:
        return "Mild"
    else:
        return "No Effect"

def perform_product_optimization_analysis(model):
    """Perform product optimization analysis"""
    print("Step 3: Performing product optimization analysis...")
    
    # Get wild type baseline for each target product
    product_results = {}
    
    for product_id, product_info in TARGET_PRODUCTS.items():
        print(f"\nAnalyzing product: {product_info['name']} ({product_id})")
        
        # Get wild type production baseline
        wt_production, wt_growth = get_wild_type_product_baseline(model, product_id)
        
        print(f"Wild type production: {wt_production:.4f} mmol/gDW/h")
        print(f"Wild type growth: {wt_growth:.4f} h⁻¹")
        
        # Select candidate genes for product optimization
        candidate_genes = select_product_candidate_genes(model, product_id)
        print(f"Selected {len(candidate_genes)} candidate genes")
        
        # Analyze product knockouts
        product_knockout_results = analyze_product_knockouts(model, candidate_genes, product_id, wt_production, wt_growth)
        
        # Save product-specific results
        product_file = os.path.join(OUTPUT_DIR, f"product_optimization_{product_id}.csv")
        product_knockout_results.to_csv(product_file, index=False)
        print(f"Product optimization results saved to: {product_file}")
        
        product_results[product_id] = {
            'product_info': product_info,
            'wt_production': wt_production,
            'wt_growth': wt_growth,
            'knockout_results': product_knockout_results,
            'results_file': product_file
        }
    
    # Write product optimization results to ExperimentResult.txt
    result_content = f"""
# =============================================================================
# PRODUCT OPTIMIZATION ANALYSIS RESULTS
# =============================================================================
# Computational Biology Significance: Product optimization analysis identifies gene targets for metabolic engineering
# - Wild type production rates establish baseline performance
# - Knockout effects reveal genes that influence product formation
# - Beneficial knockouts suggest targets for strain improvement
# =============================================================================

TARGET PRODUCTS ANALYZED: {len(TARGET_PRODUCTS)}

PRODUCT OPTIMIZATION RESULTS:
"""
    
    for product_id, result_data in product_results.items():
        product_info = result_data['product_info']
        knockout_df = result_data['knockout_results']
        
        # Find beneficial knockouts
        beneficial_knockouts = knockout_df[
            (knockout_df['viable']) & 
            (knockout_df['production_improvement'] > 5)
        ]
        
        result_content += f"""
{product_info['name']} ({product_id}):
- Wild type production: {result_data['wt_production']:.4f} mmol/gDW/h
- Wild type growth: {result_data['wt_growth']:.4f} h⁻¹
- Candidate genes analyzed: {len(knockout_df)}
- Beneficial knockouts found: {len(beneficial_knockouts)}
- Results file: {result_data['results_file']}
"""
        
        if len(beneficial_knockouts) > 0:
            result_content += f"- Top beneficial knockouts:\n"
            top_targets = beneficial_knockouts.head(5)
            for _, row in top_targets.iterrows():
                result_content += f"  * {row['gene_id']}: {row['production_improvement']:.1f}% improvement\n"
    
    write_to_experiment_result(result_content)
    
    return product_results

def get_wild_type_product_baseline(model, target_product_id):
    """Get wild type product baseline"""
    try:
        with model:
            if target_product_id in [rxn.id for rxn in model.reactions]:
                model.objective = target_product_id
                
                # Find biomass reaction
                biomass_reaction = find_biomass_reaction(model)
                if biomass_reaction is None:
                    return 0, 0
                
                biomass_reaction.lower_bound = 0.1
                
                solution = model.optimize()
                if solution.status == 'optimal':
                    production = solution.objective_value
                    growth = solution.fluxes[biomass_reaction.id]
                    return production, growth
        
        return 0, 0
    except Exception as e:
        print(f"Error getting wild type baseline for {target_product_id}: {e}")
        return 0, 0

def find_biomass_reaction(model):
    """Find biomass reaction in the model"""
    biomass_keywords = ['BIOMASS', 'biomass', 'Biomass']
    
    for reaction in model.reactions:
        if any(keyword in reaction.id for keyword in biomass_keywords):
            return reaction
    
    # If no biomass reaction found, return the first reaction (fallback)
    if len(model.reactions) > 0:
        return model.reactions[0]
    
    return None

def select_product_candidate_genes(model, target_product_id):
    """Select candidate genes for product optimization"""
    pathway_keywords = ['pgi', 'pfk', 'fba', 'tpi', 'gapdh', 'pyk', 'eno',  # glycolysis
                       'cs', 'acont', 'icd', 'akgdh', 'sucoas', 'sdh', 'fum', 'mdh',  # TCA
                       'ppc', 'pck', 'mae', 'pps',  # PEP metabolism
                       'ack', 'pta', 'ldh', 'adh', 'pfl']  # fermentation
    
    pathway_genes = []
    for rxn in model.reactions:
        if any(keyword in rxn.id.lower() for keyword in pathway_keywords):
            pathway_genes.extend([gene.id for gene in rxn.genes])
    
    candidate_genes = list(set(pathway_genes))[:100]  # Limit to 100 candidates
    return candidate_genes

def analyze_product_knockouts(model, candidate_genes, target_product_id, wt_production, wt_growth):
    """Analyze product knockouts"""
    knockout_results = []
    
    for i, gene_id in enumerate(candidate_genes):
        if i % 20 == 0:
            print(f"  Progress: {i}/{len(candidate_genes)} ({i/len(candidate_genes)*100:.1f}%)")
        
        try:
            with model:
                gene = model.genes.get_by_id(gene_id)
                gene.knock_out()
                
                model.objective = target_product_id
                
                biomass_reaction = find_biomass_reaction(model)
                if biomass_reaction is None:
                    knockout_results.append(create_product_knockout_error_result(gene_id))
                    continue
                
                biomass_reaction.lower_bound = 0.05
                
                solution = model.optimize()
                
                if solution.status == 'optimal':
                    production = solution.objective_value
                    growth = solution.fluxes[biomass_reaction.id]
                    
                    production_improvement = ((production - wt_production) / wt_production) * 100 if wt_production > 0 else 0
                    yield_improvement = (production / growth - wt_production / wt_growth) / (wt_production / wt_growth) * 100 if wt_growth > 0 and growth > 0 else 0
                    
                    knockout_results.append({
                        'gene_id': gene_id,
                        'production': production,
                        'growth': growth,
                        'production_improvement': production_improvement,
                        'yield': production / growth if growth > 0 else 0,
                        'yield_improvement': yield_improvement,
                        'viable': growth >= 0.05
                    })
                else:
                    knockout_results.append(create_product_knockout_error_result(gene_id))
                    
        except Exception as e:
            print(f"  Error analyzing gene {gene_id}: {e}")
            knockout_results.append(create_product_knockout_error_result(gene_id))
    
    return pd.DataFrame(knockout_results)

def create_product_knockout_error_result(gene_id):
    """Create error result for product knockout analysis"""
    return {
        'gene_id': gene_id,
        'production': 0,
        'growth': 0,
        'production_improvement': -100,
        'yield': 0,
        'yield_improvement': -100,
        'viable': False
    }

def generate_visualizations(knockout_results, product_results):
    """Generate comprehensive visualizations"""
    print("Step 4: Generating visualizations...")
    
    # Set up the plotting style
    plt.style.use('seaborn-v0_8')
    fig, axes = plt.subplots(2, 3, figsize=FIGURE_SIZE)
    fig.suptitle(f'{MODEL_NAME} Gene Deletion Analysis Results', fontsize=16, fontweight='bold')
    
    # 1. Knockout effect distribution
    if knockout_results is not None and len(knockout_results) > 0:
        effect_counts = knockout_results['effect_category'].value_counts()
        colors = plt.cm.Set3(np.linspace(0, 1, len(effect_counts)))
        axes[0,0].pie(effect_counts.values, labels=effect_counts.index, autopct='%1.1f%%', 
                      colors=colors, startangle=90)
        axes[0,0].set_title('A. Gene Knockout Effect Distribution')
    
    # 2. Growth rate vs growth ratio scatter plot
    if knockout_results is not None and len(knockout_results) > 0:
        viable_genes = knockout_results[knockout_results['viable']]
        if len(viable_genes) > 0:
            axes[0,1].scatter(viable_genes['ko_growth_rate'], viable_genes['growth_ratio'], 
                            alpha=0.6, s=20, color='steelblue')
            axes[0,1].set_xlabel('Knockout Growth Rate (h⁻¹)')
            axes[0,1].set_ylabel('Growth Ratio')
            axes[0,1].set_title('B. Growth Rate vs Growth Ratio')
            axes[0,1].grid(True, alpha=0.3)
    
    # 3. Top beneficial knockouts for products
    if product_results:
        product_names = []
        beneficial_counts = []
        
        for product_id, result_data in product_results.items():
            product_info = result_data['product_info']
            knockout_df = result_data['knockout_results']
            beneficial_count = len(knockout_df[
                (knockout_df['viable']) & 
                (knockout_df['production_improvement'] > 5)
            ])
            
            product_names.append(product_info['name'])
            beneficial_counts.append(beneficial_count)
        
        if beneficial_counts:
            y_pos = range(len(product_names))
            axes[0,2].barh(y_pos, beneficial_counts, color='lightgreen')
            axes[0,2].set_yticks(y_pos)
            axes[0,2].set_yticklabels(product_names, fontsize=8)
            axes[0,2].set_xlabel('Number of Beneficial Knockouts')
            axes[0,2].set_title('C. Beneficial Knockouts by Product')
    
    # 4. Production improvement distribution
    if product_results:
        all_improvements = []
        for result_data in product_results.values():
            knockout_df = result_data['knockout_results']
            improvements = knockout_df[knockout_df['viable']]['production_improvement']
            all_improvements.extend(improvements.tolist())
        
        if all_improvements:
            axes[1,0].hist(all_improvements, bins=30, alpha=0.7, color='orange', edgecolor='black')
            axes[1,0].set_xlabel('Production Improvement (%)')
            axes[1,0].set_ylabel('Frequency')
            axes[1,0].set_title('D. Production Improvement Distribution')
            axes[1,0].grid(True, alpha=0.3)
    
    # 5. Gene essentiality analysis
    if knockout_results is not None and len(knockout_results) > 0:
        essential_genes = knockout_results[knockout_results['effect_category'] == 'Lethal']
        non_essential_genes = knockout_results[knockout_results['effect_category'] != 'Lethal']
        
        categories = ['Essential\n(Lethal)', 'Non-Essential']
        counts = [len(essential_genes), len(non_essential_genes)]
        colors = ['red', 'green']
        
        bars = axes[1,1].bar(categories, counts, color=colors, alpha=0.7)
        axes[1,1].set_ylabel('Number of Genes')
        axes[1,1].set_title('E. Gene Essentiality Analysis')
        
        # Add value labels on bars
        for bar, count in zip(bars, counts):
            axes[1,1].text(bar.get_x() + bar.get_width()/2., bar.get_height() + max(counts)*0.01,
                           f'{count}', ha='center', va='bottom', fontweight='bold')
    
    # 6. Analysis summary
    summary_text = f"""
Analysis Summary:
• Model: {MODEL_NAME}
• Genes Analyzed: {len(knockout_results) if knockout_results is not None else 0}
• Target Products: {len(TARGET_PRODUCTS)}
• Strategy: {GENE_SELECTION_STRATEGY}
• Max Genes: {MAX_GENES_TO_ANALYZE}
    """
    
    axes[1,2].text(0.1, 0.5, summary_text, transform=axes[1,2].transAxes, 
                   fontsize=10, verticalalignment='center',
                   bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.5))
    axes[1,2].set_title('F. Analysis Summary')
    axes[1,2].axis('off')
    
    plt.tight_layout()
    plot_file = os.path.join(OUTPUT_DIR, "gene_deletion_analysis_results.png")
    plt.savefig(plot_file, dpi=DPI, bbox_inches='tight')
    print(f"Comprehensive analysis plot saved to: {plot_file}")
    
    # Generate product-specific heatmap
    print("\nGenerating product optimization heatmap...")
    try:
        if product_results:
            # Create heatmap data for top beneficial knockouts
            heatmap_data = []
            product_names = []
            
            for product_id, result_data in product_results.items():
                product_info = result_data['product_info']
                knockout_df = result_data['knockout_results']
                
                beneficial_knockouts = knockout_df[
                    (knockout_df['viable']) & 
                    (knockout_df['production_improvement'] > 5)
                ].head(10)
                
                if len(beneficial_knockouts) > 0:
                    product_names.append(product_info['name'])
                    heatmap_data.append(beneficial_knockouts['production_improvement'].tolist())
            
            if heatmap_data and product_names:
                # Pad data to same length
                max_len = max(len(row) for row in heatmap_data)
                padded_data = []
                for row in heatmap_data:
                    padded_row = row + [0] * (max_len - len(row))
                    padded_data.append(padded_row)
                
                plt.figure(figsize=(12, 8))
                sns.heatmap(padded_data, annot=True, cmap='YlOrRd', 
                           yticklabels=product_names, fmt='.1f',
                           cbar_kws={'label': 'Production Improvement (%)'})
                plt.title('Top Beneficial Gene Knockouts by Product', fontsize=14, fontweight='bold')
                plt.xlabel('Rank of Beneficial Knockout')
                plt.ylabel('Target Products')
                plt.tight_layout()
                
                heatmap_file = os.path.join(OUTPUT_DIR, "product_optimization_heatmap.png")
                plt.savefig(heatmap_file, dpi=DPI, bbox_inches='tight')
                print(f"Product optimization heatmap saved to: {heatmap_file}")
    except Exception as e:
        print(f"Could not generate heatmap: {e}")
    
    # Generate additional visualizations
    print("\nGenerating additional visualizations...")
    additional_plots = generate_additional_gene_deletion_visualizations()
    
    # Write visualization information to ExperimentResult.txt
    result_content = f"""
# =============================================================================
# VISUALIZATION RESULTS
# =============================================================================
# Computational Biology Significance: Visualizations provide intuitive understanding of gene deletion effects
# - Effect distribution: Shows the proportion of genes with different knockout effects
# - Growth analysis: Reveals the relationship between growth rate and viability
# - Product optimization: Displays beneficial knockouts for metabolic engineering
# - Essentiality analysis: Identifies essential vs non-essential genes
# =============================================================================

GENERATED VISUALIZATION FILES:
- Main Analysis Plot: {plot_file}
- Product Optimization Heatmap: {heatmap_file if 'heatmap_file' in locals() else 'Not generated'}

VISUALIZATION DESCRIPTIONS:
1. Gene Knockout Effect Distribution: Shows the distribution of genes across different effect categories
2. Growth Rate vs Growth Ratio: Displays the relationship between absolute and relative growth rates
3. Beneficial Knockouts by Product: Shows the number of beneficial knockouts for each target product
4. Production Improvement Distribution: Histogram of production improvements across all knockouts
5. Gene Essentiality Analysis: Comparison of essential vs non-essential genes
6. Analysis Summary: Overview of analysis parameters and results

FIGURE SPECIFICATIONS:
- Figure Size: {FIGURE_SIZE[0]} x {FIGURE_SIZE[1]} inches
- DPI: {DPI}
- Style: Seaborn default with enhanced readability
"""
    write_to_experiment_result(result_content)
    
    # Close all figures to free memory (no need to show in UI environment)
    plt.close('all')

def generate_additional_gene_deletion_visualizations():
    """Generate additional PNG visualizations for gene deletion analysis using real data"""
    additional_plots = []
    
    try:
        # Load knockout results from CSV file
        knockout_file = os.path.join(OUTPUT_DIR, "gene_knockout_results.csv")
        
        if not os.path.exists(knockout_file):
            print(f"⚠️ Knockout results file not found: {knockout_file}")
            print("   Skipping additional visualizations")
            return additional_plots
        
        knockout_df = pd.read_csv(knockout_file)
        
        # 1. Gene essentiality pie chart - USE REAL DATA
        if 'effect_category' in knockout_df.columns:
            fig, ax = plt.subplots(figsize=(10, 8))
            
            # Count genes by effect category
            essentiality_counts = knockout_df['effect_category'].value_counts()
            
            # Define colors for different categories
            color_map = {
                'Lethal': 'red',
                'Severe': 'orange',
                'Moderate': 'yellow',
                'Mild': 'lightgreen',
                'No Effect': 'green'
            }
            colors = [color_map.get(cat, 'gray') for cat in essentiality_counts.index]
            
            wedges, texts, autotexts = ax.pie(essentiality_counts.values, labels=essentiality_counts.index, 
                                             autopct='%1.1f%%', colors=colors, startangle=90)
            
            # Enhance text readability
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
            
            ax.set_title('Gene Essentiality Distribution', fontsize=14, fontweight='bold')
            plt.tight_layout()
            
            essentiality_file = os.path.join(OUTPUT_DIR, "gene_essentiality_distribution.png")
            plt.savefig(essentiality_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            additional_plots.append(essentiality_file)
            print(f"✓ Gene essentiality distribution plot saved: {essentiality_file}")
        
        # 2. Growth rate impact analysis - USE REAL DATA
        if 'effect_category' in knockout_df.columns:
            fig, ax = plt.subplots(figsize=(12, 6))
            
            # Get counts from real data
            impact_counts = knockout_df['effect_category'].value_counts()
            
            # Sort by severity (define order)
            category_order = ['Lethal', 'Severe', 'Moderate', 'Mild', 'No Effect']
            sorted_categories = []
            sorted_counts = []
            
            for cat in category_order:
                if cat in impact_counts.index:
                    sorted_categories.append(cat)
                    sorted_counts.append(impact_counts[cat])
            
            # Define colors
            color_map = {
                'Lethal': 'darkred',
                'Severe': 'red',
                'Moderate': 'orange',
                'Mild': 'yellow',
                'No Effect': 'lightgreen'
            }
            colors = [color_map.get(cat, 'gray') for cat in sorted_categories]
            
            bars = ax.bar(sorted_categories, sorted_counts, color=colors, alpha=0.7)
            
            ax.set_ylabel('Number of Genes', fontsize=12)
            ax.set_title('Gene Deletion Impact Distribution', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            
            # Add value labels
            for bar, count in zip(bars, sorted_counts):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + max(sorted_counts)*0.01,
                       f'{count}', ha='center', va='bottom', fontweight='bold')
            
            plt.tight_layout()
            impact_file = os.path.join(OUTPUT_DIR, "gene_deletion_impact_analysis.png")
            plt.savefig(impact_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            additional_plots.append(impact_file)
            print(f"✓ Gene deletion impact analysis plot saved: {impact_file}")
        
        # 3. Metabolic pathway vulnerability - USE REAL DATA
        if 'gene_id' in knockout_df.columns and 'effect_category' in knockout_df.columns:
            fig, ax = plt.subplots(figsize=(14, 8))
            
            # Try to infer pathway from gene names/IDs
            # Define pathway keywords for gene classification
            pathway_keywords = {
                'Glycolysis': ['pgi', 'pfk', 'fba', 'tpi', 'gap', 'pgk', 'pgm', 'eno', 'pyk'],
                'TCA Cycle': ['cs', 'acn', 'idh', 'akgd', 'succ', 'sdh', 'fum', 'mdh'],
                'Pentose Phosphate': ['g6pd', 'pgl', 'gnd', 'rpe', 'rpi', 'tkt', 'tal'],
                'Amino Acid Synthesis': ['ser', 'gly', 'thr', 'met', 'leu', 'ile', 'val', 'arg', 'pro'],
                'Nucleotide Synthesis': ['pur', 'pyr', 'gua', 'ade', 'thym', 'cyt', 'ura'],
                'Lipid Metabolism': ['acc', 'fas', 'fab', 'plc', 'acyl'],
                'Transport': ['abc', 'permease', 'porter', 'exchanger'],
            }
            
            # Count essential genes (Lethal category) per pathway
            essential_genes = knockout_df[knockout_df['effect_category'] == 'Lethal']
            pathway_counts = {pathway: 0 for pathway in pathway_keywords.keys()}
            pathway_counts['Other'] = 0
            
            for _, gene_row in essential_genes.iterrows():
                gene_id = str(gene_row['gene_id']).lower()
                classified = False
                
                for pathway, keywords in pathway_keywords.items():
                    if any(keyword in gene_id for keyword in keywords):
                        pathway_counts[pathway] += 1
                        classified = True
                        break
                
                if not classified:
                    pathway_counts['Other'] += 1
            
            # Filter out pathways with zero counts
            pathway_counts = {k: v for k, v in pathway_counts.items() if v > 0}
            
            if pathway_counts:
                colors = plt.cm.viridis(np.linspace(0, 1, len(pathway_counts)))
                bars = ax.bar(pathway_counts.keys(), pathway_counts.values(), color=colors, alpha=0.7)
                
                ax.set_ylabel('Number of Essential Genes', fontsize=12)
                ax.set_title('Metabolic Pathway Vulnerability Analysis', fontsize=14, fontweight='bold')
                ax.tick_params(axis='x', rotation=45)
                ax.grid(True, alpha=0.3)
                
                # Add value labels
                for bar, count in zip(bars, pathway_counts.values()):
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height + max(pathway_counts.values())*0.01,
                           f'{count}', ha='center', va='bottom', fontweight='bold')
                
                plt.tight_layout()
                vulnerability_file = os.path.join(OUTPUT_DIR, "metabolic_pathway_vulnerability.png")
                plt.savefig(vulnerability_file, dpi=DPI, bbox_inches='tight')
                plt.close()
                additional_plots.append(vulnerability_file)
                print(f"✓ Metabolic pathway vulnerability plot saved: {vulnerability_file}")
            else:
                print("⚠️ No pathway data available for vulnerability analysis")
        
    except Exception as e:
        print(f"⚠️ Error generating additional gene deletion visualizations: {e}")
        import traceback
        traceback.print_exc()
    
    return additional_plots

def main():
    """Main function to run the complete gene deletion analysis"""
    print("=" * 80)
    print(f"GENE DELETION ANALYSIS - {MODEL_NAME} Model")
    print("=" * 80)
    
    try:
        # Step 0: Clear and initialize ExperimentResult.txt
        clear_experiment_result()
        
        # Step 1: Create output directory
        create_output_directory()
        
        # Step 2: Load model
        model = load_local_model()
        if model is None:
            print("❌ Model loading failed. Exiting.")
            return
        
        # Step 3: Configure medium (NEW - CRITICAL)
        configure_medium(model)
        
        # Step 4: Calculate wild type baseline (NEW - CRITICAL)
        if CALCULATE_WILDTYPE_BASELINE or BASELINE_GROWTH_RATE is None:
            wt_growth_rate = calculate_wildtype_baseline(model)
        else:
            wt_growth_rate = BASELINE_GROWTH_RATE
            print(f"\nUsing provided baseline growth rate: {wt_growth_rate:.6f} h⁻¹")
        
        if wt_growth_rate <= 0:
            print("❌ Wild type growth is zero or negative. Check medium configuration.")
            print("   Cannot proceed with gene knockout analysis.")
            return
        
        # Step 5: Perform gene knockout analysis (UPDATED)
        knockout_results = perform_basic_gene_analysis(model, wt_growth_rate)
        
        if knockout_results is None or len(knockout_results) == 0:
            print("❌ Gene analysis failed. Exiting.")
            return
        
        # Step 6: Perform product optimization analysis (OPTIONAL)
        if TARGET_PRODUCTS and len(TARGET_PRODUCTS) > 0:
            print("\n" + "=" * 60)
            print("PRODUCT OPTIMIZATION ANALYSIS")
            print("=" * 60)
            product_results = perform_product_optimization_analysis(model)
        else:
            print("\n⚠️  Skipping product optimization (TARGET_PRODUCTS is empty)")
            product_results = None
        
        # Step 7: Generate visualizations
        generate_visualizations(knockout_results, product_results)
        
        # Step 8: Write final summary to ExperimentResult.txt
        final_summary = f"""
# =============================================================================
# GENE DELETION ANALYSIS COMPLETION SUMMARY
# =============================================================================
# Analysis completed successfully on {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
# All results have been saved to both output directory and ExperimentResult.txt
# =============================================================================

OUTPUT DIRECTORY: {OUTPUT_DIR}
EXPERIMENT RESULT FILE: {os.path.join(SLOT_BASETEXT_DIR, "ExperimentResult.txt")}

ANALYSIS COMPONENTS COMPLETED:
✓ Basic gene deletion analysis with effect classification
✓ Product optimization analysis for {len(TARGET_PRODUCTS)} target products
✓ Comprehensive visualization generation
✓ Results documentation in ExperimentResult.txt

FILES GENERATED:
- gene_knockout_results.csv: Complete gene knockout analysis results
- product_optimization_*.csv: Product-specific optimization results
- gene_deletion_analysis_results.png: Main comprehensive visualization
- product_optimization_heatmap.png: Product optimization heatmap visualization
"""
        write_to_experiment_result(final_summary)
        
        print("\n" + "=" * 60)
        print("Gene Deletion Analysis Completed Successfully!")
        print(f"Results saved in: {OUTPUT_DIR}")
        print(f"Experiment results documented in: {os.path.join(SLOT_BASETEXT_DIR, 'ExperimentResult.txt')}")
        print("=" * 60)
        
    except Exception as e:
        print(f"Error during gene deletion analysis: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
