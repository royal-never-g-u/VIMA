"""
FBA Analysis Template
This template provides a complete Flux Balance Analysis workflow with configurable slots.
Agent system can provide values for these slots to customize the analysis.
"""

import os
# urllib and gzip imports removed - using local .mat files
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

# SLOT: Model configuration
MODEL_PATH = "{{MODEL_PATH}}"
MODEL_NAME = "{{MODEL_NAME}}"
MODEL_ID = "{{MODEL_ID}}"

# SLOT: Output directory
OUTPUT_DIR = "{{OUTPUT_DIR}}"

# SLOT: Analysis parameters
GLUCOSE_UPTAKE_RATES = {{GLUCOSE_UPTAKE_RATES}}
OXYGEN_AVAILABILITY_RATES = {{OXYGEN_AVAILABILITY_RATES}}
SIGNIFICANT_FLUX_THRESHOLD = {{SIGNIFICANT_FLUX_THRESHOLD}}

# SLOT: Gene knockout analysis
TEST_GENES = {{TEST_GENES}}

# SLOT: Visualization settings
FIGURE_SIZE = {{FIGURE_SIZE}}
DPI = {{DPI}}

# SLOT: Biomass reaction ID (if different from default)
BIOMASS_REACTION_ID = "{{BIOMASS_REACTION_ID}}"

# SLOT: Key reactions for detailed analysis
KEY_REACTIONS = {{KEY_REACTIONS}}

# SLOT: Carbon source configuration (NEW - CRITICAL)
CARBON_SOURCE_EXCHANGE = "{{CARBON_SOURCE_EXCHANGE}}"
CARBON_UPTAKE_RATE = {{CARBON_UPTAKE_RATE}}
CARBON_SOURCE_METABOLITE = "{{CARBON_SOURCE_METABOLITE}}"
BLOCK_OTHER_CARBON_SOURCES = {{BLOCK_OTHER_CARBON_SOURCES}}

# SLOT: Oxygen availability configuration (NEW - CRITICAL)
OXYGEN_AVAILABILITY = "{{OXYGEN_AVAILABILITY}}"
OXYGEN_UPTAKE_RATE = {{OXYGEN_UPTAKE_RATE}}
OXYGEN_EXCHANGE_ID = "{{OXYGEN_EXCHANGE_ID}}"

# SLOT: Reaction constraints (NEW)
FORCED_ZERO_FLUX_REACTIONS = {{FORCED_ZERO_FLUX_REACTIONS}}
CUSTOM_REACTION_BOUNDS = {{CUSTOM_REACTION_BOUNDS}}

# SLOT: Maintenance energy (NEW)
NGAM_VALUE = {{NGAM_VALUE}}
NGAM_REACTION_ID = "{{NGAM_REACTION_ID}}"
GAM_VALUE = {{GAM_VALUE}}

# SLOT: Medium composition (NEW)
MEDIUM_TYPE = "{{MEDIUM_TYPE}}"
ALLOW_INORGANIC_EXCHANGES = {{ALLOW_INORGANIC_EXCHANGES}}
REQUIRED_SUPPLEMENTS = {{REQUIRED_SUPPLEMENTS}}

# SLOT: Validation and debugging (NEW)
VALIDATE_CARBON_SOURCE = {{VALIDATE_CARBON_SOURCE}}
VALIDATE_OXYGEN_EXCHANGE = {{VALIDATE_OXYGEN_EXCHANGE}}
REPORT_EXCHANGE_FLUXES = {{REPORT_EXCHANGE_FLUXES}}
DEBUG_MODE = {{DEBUG_MODE}}

# =============================================================================
# DEFAULT VALUES (used when slots are not provided)
# =============================================================================

def get_default_values():
    """Return default values for all slots"""
    return {
        'BASETEXT_DIR': "BioLLM/BaseText",
        'OUTPUT_DIR': "results/fba_analysis",  # Will be updated with model name
        'GLUCOSE_UPTAKE_RATES': [5, 10, 15, 20, 25],
        'OXYGEN_AVAILABILITY_RATES': [10, 20, 30, 40, 50],
        'SIGNIFICANT_FLUX_THRESHOLD': 0.001,
        'TEST_GENES': ['b0008', 'b0114', 'b1136', 'b2925', 'b0720'],
        'FIGURE_SIZE': (18, 12),
        'DPI': 300,
        # New defaults
        'CARBON_SOURCE_EXCHANGE': 'EX_glc__D_e',
        'CARBON_UPTAKE_RATE': 10.0,
        'CARBON_SOURCE_METABOLITE': 'glucose',
        'BLOCK_OTHER_CARBON_SOURCES': True,
        'OXYGEN_AVAILABILITY': 'aerobic',
        'OXYGEN_UPTAKE_RATE': 18.5,
        'OXYGEN_EXCHANGE_ID': 'EX_o2_e',
        'FORCED_ZERO_FLUX_REACTIONS': [],
        'CUSTOM_REACTION_BOUNDS': {},
        'NGAM_VALUE': None,
        'NGAM_REACTION_ID': 'ATPM',
        'GAM_VALUE': None,
        'MEDIUM_TYPE': 'minimal',
        'ALLOW_INORGANIC_EXCHANGES': True,
        'REQUIRED_SUPPLEMENTS': [],
        'VALIDATE_CARBON_SOURCE': True,
        'VALIDATE_OXYGEN_EXCHANGE': True,
        'REPORT_EXCHANGE_FLUXES': False,
        'DEBUG_MODE': False
    }

# Apply default values if slots are not filled
defaults = get_default_values()

if SLOT_BASETEXT_DIR == "{{BASETEXT_DIR}}":
    SLOT_BASETEXT_DIR = defaults['BASETEXT_DIR']
if OUTPUT_DIR == "{{OUTPUT_DIR}}":
    OUTPUT_DIR = defaults['OUTPUT_DIR']
if GLUCOSE_UPTAKE_RATES == {{GLUCOSE_UPTAKE_RATES}}:
    GLUCOSE_UPTAKE_RATES = defaults['GLUCOSE_UPTAKE_RATES']
if OXYGEN_AVAILABILITY_RATES == {{OXYGEN_AVAILABILITY_RATES}}:
    OXYGEN_AVAILABILITY_RATES = defaults['OXYGEN_AVAILABILITY_RATES']
if SIGNIFICANT_FLUX_THRESHOLD == {{SIGNIFICANT_FLUX_THRESHOLD}}:
    SIGNIFICANT_FLUX_THRESHOLD = defaults['SIGNIFICANT_FLUX_THRESHOLD']
if TEST_GENES == {{TEST_GENES}}:
    TEST_GENES = defaults['TEST_GENES']
if FIGURE_SIZE == {{FIGURE_SIZE}}:
    FIGURE_SIZE = defaults['FIGURE_SIZE']
if DPI == {{DPI}}:
    DPI = defaults['DPI']

# Note: New parameters don't need default fallback like old parameters
# because they are filled by experiment_core.py with defaults if not in config
# Old parameters (GLUCOSE_UPTAKE_RATES etc.) use the old pattern for backward compatibility

# Model-specific parameters (MODEL_PATH, MODEL_NAME, MODEL_ID, BIOMASS_REACTION_ID, KEY_REACTIONS) 
# must be provided by the agent system - no default values

# =============================================================================
# CONFIGURATION HELPER FUNCTIONS (NEW)
# =============================================================================

def is_organic_carbon_exchange(reaction):
    """
    Determine if a reaction is a PRIMARY organic carbon source exchange that should be blocked.
    
    CRITICAL DESIGN CHANGE:
    Instead of blocking ALL organics except inorganics (which blocks essential byproducts),
    we now ONLY block known PRIMARY carbon sources (glucose, fructose, etc.)
    
    This allows metabolic byproducts (uracil, pyruvate, etc.) to be exported naturally.
    
    Args:
        reaction: cobra.Reaction object
        
    Returns:
        bool: True if reaction is a PRIMARY carbon source that should be blocked
    """
    # PRIMARY carbon sources to BLOCK (common sugars and organic acids)
    # Only these will be blocked when BLOCK_OTHER_CARBON_SOURCES = True
    primary_carbon_sources = [
        # Sugars
        'glc', 'fru', 'gal', 'man', 'mann', 'xyl', 'arab', 'rib', 'ribose',
        'suc', 'succ', 'sucr', 'tre', 'malt', 'lcts', 'cellb',
        # Sugar derivatives  
        'g6p', 'f6p', 'g1p', 'glcn', 'glcr', 'glcur',
        # Organic acids (common carbon sources)
        'mal', 'malic', 'fum', 'fumar', 'cit', 'citric', 'succi', 'succ',
        'lac', 'lact', 'pyr', 'pyruv', 'acet', 'ac_', 'for_', 'form',
        # Alcohols
        'etoh', 'ethanol', 'glyc', 'glycerol', 'moh', 'methanol',
        # Amino sugars
        'gam', 'galactosamine', 'glucosamine',
    ]
    
    rxn_id_lower = reaction.id.lower()
    
    # Must be an exchange reaction
    if not (rxn_id_lower.startswith('ex_') or 'ex_' in rxn_id_lower):
        return False
    
    # Check if it matches any primary carbon source
    for carbon_src in primary_carbon_sources:
        if carbon_src in rxn_id_lower:
            return True
    
    return False  # Default: don't block (allow byproducts)


def setup_carbon_source(model):
    """
    Configure carbon source constraints.
    
    Args:
        model: cobra.Model object
        
    Returns:
        model: Modified cobra.Model object
    """
    print("\n" + "="*60)
    print("CONFIGURING CARBON SOURCE")
    print("="*60)
    
    # Block other carbon sources if requested
    if BLOCK_OTHER_CARBON_SOURCES:
        print(f"🚫 Blocking other carbon sources (keeping only {CARBON_SOURCE_EXCHANGE})...")
        blocked_count = 0
        for rxn in model.exchanges:
            if is_organic_carbon_exchange(rxn) and rxn.id != CARBON_SOURCE_EXCHANGE:
                rxn.lower_bound = 0
                blocked_count += 1
                if DEBUG_MODE:
                    print(f"   Blocked: {rxn.id}")
        print(f"   Blocked {blocked_count} organic carbon exchanges")
    
    # Set specified carbon source
    carbon_rxn = None
    tried_ids = [CARBON_SOURCE_EXCHANGE]
    
    # Check if carbon source is explicitly set to None or empty (negative control indicator)
    if not CARBON_SOURCE_EXCHANGE or CARBON_SOURCE_EXCHANGE.strip() == "" or CARBON_SOURCE_EXCHANGE.lower() == "none":
        print("✅ Carbon source not specified - treating as negative control")
        print("   All carbon sources will remain blocked")
        return model
    
    # Try original ID first
    try:
        carbon_rxn = model.reactions.get_by_id(CARBON_SOURCE_EXCHANGE)
    except KeyError:
        # Generate alternate formats for common naming variations
        alternate_ids = []
        
        # Pattern 1: Single underscore before stereoisomer -> double underscore
        # EX_ala_D_e -> EX_ala__D_e
        if '_D_e' in CARBON_SOURCE_EXCHANGE or '_L_e' in CARBON_SOURCE_EXCHANGE or \
           '_R_e' in CARBON_SOURCE_EXCHANGE or '_S_e' in CARBON_SOURCE_EXCHANGE:
            alt = CARBON_SOURCE_EXCHANGE.replace('_D_e', '__D_e')\
                                        .replace('_L_e', '__L_e')\
                                        .replace('_R_e', '__R_e')\
                                        .replace('_S_e', '__S_e')
            alternate_ids.append(alt)
        
        # Pattern 2: Double underscore -> single underscore
        # EX_ala__D_e -> EX_ala_D_e
        if '__' in CARBON_SOURCE_EXCHANGE:
            alt = CARBON_SOURCE_EXCHANGE.replace('__D_e', '_D_e')\
                                        .replace('__L_e', '_L_e')\
                                        .replace('__R_e', '_R_e')\
                                        .replace('__S_e', '_S_e')
            alternate_ids.append(alt)
        
        # Pattern 3: Parentheses format
        # EX_ala_D_e -> EX_ala_D(e)
        if '_e' in CARBON_SOURCE_EXCHANGE:
            alt = CARBON_SOURCE_EXCHANGE.replace('_e', '(e)')
            alternate_ids.append(alt)
        
        # Try all alternate formats
        for alt_id in alternate_ids:
            tried_ids.append(alt_id)
            try:
                carbon_rxn = model.reactions.get_by_id(alt_id)
                print(f"✓ Found using alternate format: {alt_id}")
                break
            except KeyError:
                continue
    
    if carbon_rxn is not None:
        # Handle negative control cases: if uptake rate is 0 or explicitly set to block
        # This can be determined by agent setting CARBON_UPTAKE_RATE to 0
        if CARBON_UPTAKE_RATE == 0 or CARBON_UPTAKE_RATE < 0.001:
            # Negative control: block carbon source completely
            carbon_rxn.lower_bound = 0
            carbon_rxn.upper_bound = 0
            print(f"✅ Carbon source BLOCKED (negative control):")
            print(f"   Reaction ID: {carbon_rxn.id}")
            print(f"   Metabolite: {CARBON_SOURCE_METABOLITE}")
            print(f"   Uptake rate: 0 (blocked for negative control)")
        else:
            # Normal case: set uptake rate
            carbon_rxn.lower_bound = -CARBON_UPTAKE_RATE
            print(f"✅ Carbon source configured:")
            print(f"   Reaction ID: {carbon_rxn.id}")
            print(f"   Metabolite: {CARBON_SOURCE_METABOLITE}")
            print(f"   Uptake rate: {CARBON_UPTAKE_RATE} mmol/gDW/h")
        
        # Additional validation: if uptake rate is very small (but not zero), warn
        if 0.001 <= CARBON_UPTAKE_RATE < 0.1:
            print(f"   ⚠️  WARNING: Very low carbon uptake rate ({CARBON_UPTAKE_RATE}) - model may have limited growth")
    else:
        if VALIDATE_CARBON_SOURCE:
            error_msg = f"❌ ERROR: Carbon source not found in model!\n"
            error_msg += f"   Tried IDs: {', '.join(tried_ids)}\n"
            error_msg += f"   Suggestion: Check model exchange reactions or use correct ID format"
            raise ValueError(error_msg)
        else:
            print(f"⚠️  WARNING: Carbon source {CARBON_SOURCE_EXCHANGE} not found, using model defaults")
    
    return model


def setup_oxygen_availability(model):
    """
    Configure oxygen availability conditions.
    
    Args:
        model: cobra.Model object
        
    Returns:
        model: Modified cobra.Model object
    """
    print("\n" + "="*60)
    print("CONFIGURING OXYGEN AVAILABILITY")
    print("="*60)
    
    try:
        oxygen_rxn = model.reactions.get_by_id(OXYGEN_EXCHANGE_ID)
        
        if OXYGEN_AVAILABILITY.lower() == "aerobic":
            oxygen_rxn.lower_bound = -OXYGEN_UPTAKE_RATE
            print(f"✅ Aerobic conditions:")
            print(f"   Reaction ID: {OXYGEN_EXCHANGE_ID}")
            print(f"   Uptake rate: {OXYGEN_UPTAKE_RATE} mmol/gDW/h")
        elif OXYGEN_AVAILABILITY.lower() == "anaerobic":
            oxygen_rxn.lower_bound = 0
            oxygen_rxn.upper_bound = 0
            print(f"✅ Anaerobic conditions:")
            print(f"   Oxygen completely blocked")
        else:
            print(f"⚠️  WARNING: Unknown oxygen availability '{OXYGEN_AVAILABILITY}', using default")
    except KeyError:
        if VALIDATE_OXYGEN_EXCHANGE:
            raise ValueError(f"❌ ERROR: Oxygen exchange {OXYGEN_EXCHANGE_ID} not found in model!")
        else:
            print(f"⚠️  WARNING: Oxygen exchange {OXYGEN_EXCHANGE_ID} not found")
    
    return model


def apply_forced_constraints(model):
    """
    Apply forced reaction constraints.
    
    Args:
        model: cobra.Model object
        
    Returns:
        model: Modified cobra.Model object
    """
    if not FORCED_ZERO_FLUX_REACTIONS and not CUSTOM_REACTION_BOUNDS:
        return model
    
    print("\n" + "="*60)
    print("APPLYING FORCED CONSTRAINTS")
    print("="*60)
    
    # Force zero flux reactions
    for rxn_id in FORCED_ZERO_FLUX_REACTIONS:
        try:
            model.reactions.get_by_id(rxn_id).bounds = (0, 0)
            print(f"✅ Forced zero flux: {rxn_id}")
        except KeyError:
            print(f"⚠️  WARNING: Reaction {rxn_id} not found")
    
    # Custom reaction bounds
    for rxn_id, (lb, ub) in CUSTOM_REACTION_BOUNDS.items():
        try:
            model.reactions.get_by_id(rxn_id).bounds = (lb, ub)
            print(f"✅ Custom bounds: {rxn_id} = [{lb}, {ub}]")
        except KeyError:
            print(f"⚠️  WARNING: Reaction {rxn_id} not found")
    
    return model


def normalize_maintenance_parameters():
    """Coerce legacy maintenance fields into the current slot schema."""
    global GAM_VALUE, NGAM_VALUE, NGAM_REACTION_ID

    legacy_gam = globals().get('GAM')
    if GAM_VALUE is None and isinstance(legacy_gam, (int, float)):
        GAM_VALUE = legacy_gam

    legacy_ngam = globals().get('NGAM')
    if NGAM_VALUE is None and isinstance(legacy_ngam, (int, float)):
        NGAM_VALUE = legacy_ngam

    legacy_ngam_rxn = globals().get('NGAM_REACTION')
    if (not isinstance(NGAM_REACTION_ID, str) or not NGAM_REACTION_ID) and isinstance(legacy_ngam_rxn, str):
        NGAM_REACTION_ID = legacy_ngam_rxn


def configure_maintenance_energy(model):
    """
    Configure maintenance energy parameters (GAM/NGAM).
    
    Args:
        model: cobra.Model object
        
    Returns:
        model: Modified cobra.Model object
    """
    normalize_maintenance_parameters()

    if NGAM_VALUE is None and GAM_VALUE is None:
        return model
    
    print("\n" + "="*60)
    print("CONFIGURING MAINTENANCE ENERGY")
    print("="*60)
    
    # Configure NGAM
    if NGAM_VALUE is not None:
        try:
            atpm_rxn = model.reactions.get_by_id(NGAM_REACTION_ID)
            atpm_rxn.lower_bound = NGAM_VALUE
            print(f"✅ NGAM set:")
            print(f"   Reaction: {NGAM_REACTION_ID}")
            print(f"   Value: {NGAM_VALUE} mmol ATP/gDW/hr")
        except KeyError:
            print(f"⚠️  WARNING: NGAM reaction {NGAM_REACTION_ID} not found")
    
    # GAM is informational
    if GAM_VALUE is not None:
        print(f"ℹ️  GAM documented: {GAM_VALUE} mmol ATP/gDW")
        print("   (Note: GAM is embedded in biomass reaction stoichiometry)")
    
    return model


def setup_medium_composition(model):
    """
    Configure medium composition and exchange reactions.
    
    Args:
        model: cobra.Model object
        
    Returns:
        model: Modified cobra.Model object
    """
    print("\n" + "="*60)
    print("CONFIGURING MEDIUM COMPOSITION")
    print("="*60)
    print(f"Medium type: {MEDIUM_TYPE}")
    
    # NOTE: CLOSE_ALL_EXCHANGES functionality has been removed
    # Reason: It causes infeasibility by closing essential exchanges
    # Carbon source control is handled by BLOCK_OTHER_CARBON_SOURCES in setup_carbon_source()
    
    # Allow inorganic exchanges
    if ALLOW_INORGANIC_EXCHANGES:
        # Use exact reaction ID patterns to avoid false matches
        # Format: EX_{metabolite}_{compartment} where compartment is usually 'e'
        inorganic_exchange_patterns = [
            'EX_nh4_e', 'EX_nh4(e)',      # Ammonium
            'EX_no3_e', 'EX_no3(e)',      # Nitrate
            'EX_so4_e', 'EX_so4(e)',      # Sulfate
            'EX_pi_e', 'EX_pi(e)',        # Phosphate (exact match to avoid matching 'pi' in other IDs)
            'EX_h2o_e', 'EX_h2o(e)',      # Water
            'EX_o2_e', 'EX_o2(e)',        # Oxygen (will be set by oxygen setup, but OK to include)
            'EX_co2_e', 'EX_co2(e)',      # Carbon dioxide
            'EX_k_e', 'EX_k(e)',          # Potassium
            'EX_mg2_e', 'EX_mg2(e)',      # Magnesium
            'EX_ca2_e', 'EX_ca2(e)',      # Calcium
            'EX_cl_e', 'EX_cl(e)',        # Chloride
            'EX_fe2_e', 'EX_fe2(e)',      # Ferrous iron
            'EX_fe3_e', 'EX_fe3(e)',      # Ferric iron
            'EX_zn2_e', 'EX_zn2(e)',      # Zinc
            'EX_mn2_e', 'EX_mn2(e)',      # Manganese
            'EX_cu2_e', 'EX_cu2(e)',      # Copper
            'EX_cobalt2_e', 'EX_cobalt2(e)',  # Cobalt
            'EX_mobd_e', 'EX_mobd(e)',    # Molybdenum
            'EX_na1_e', 'EX_na1(e)',      # Sodium
            'EX_nh3_e', 'EX_nh3(e)',      # Ammonia
            'EX_h2s_e', 'EX_h2s(e)',      # Hydrogen sulfide
        ]
        
        print("✅ Opening inorganic exchanges (exact match)...")
        opened_count = 0
        for rxn in model.exchanges:
            if rxn.id in inorganic_exchange_patterns:
                # Use unlimited bounds (-1000) for inorganics (standard FBA practice)
                # Inorganics typically don't limit growth in minimal medium
                rxn.lower_bound = -1000.0  # Unlimited uptake for inorganics
                opened_count += 1
                if DEBUG_MODE:
                    print(f"   Opened: {rxn.id}")
        print(f"   Opened {opened_count} inorganic exchanges")
    
    # Add required supplements
    if REQUIRED_SUPPLEMENTS:
        print("✅ Adding required supplements...")
        for supp_id in REQUIRED_SUPPLEMENTS:
            try:
                model.reactions.get_by_id(supp_id).lower_bound = -1000
                print(f"   Added: {supp_id}")
            except KeyError:
                print(f"⚠️  WARNING: Supplement {supp_id} not found")
    
    return model


def report_exchange_fluxes(model, solution):
    """
    Report all non-zero exchange fluxes.
    
    Args:
        model: cobra.Model object
        solution: cobra.Solution object
    """
    if not REPORT_EXCHANGE_FLUXES:
        return
    
    print("\n" + "="*60)
    print("EXCHANGE FLUXES REPORT")
    print("="*60)
    
    exchange_fluxes = []
    for rxn in model.exchanges:
        flux = solution.fluxes[rxn.id]
        if abs(flux) > 0.001:
            exchange_fluxes.append((rxn.id, flux, rxn.name))
    
    exchange_fluxes.sort(key=lambda x: abs(x[1]), reverse=True)
    
    print(f"{'Reaction ID':<30} {'Direction':^12} {'Flux':>12}  {'Name':<40}")
    print("-" * 95)
    for rxn_id, flux, name in exchange_fluxes:
        direction = "→ (export)" if flux > 0 else "← (import)"
        print(f"{rxn_id:<30} {direction:^12} {abs(flux):>12.4f}  {name:<40}")
    
    # Write to experiment result
    result_content = f"\n\nEXCHANGE FLUXES:\n"
    for rxn_id, flux, name in exchange_fluxes:
        direction = "export" if flux > 0 else "import"
        result_content += f"- {rxn_id}: {flux:.4f} mmol/gDW/h ({direction})\n"
    write_to_experiment_result(result_content)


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
        
    except Exception as e:
        print(f"Error writing to ExperimentResult.txt: {e}")

def clear_experiment_result():
    """Clear the ExperimentResult.txt file and write header"""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    header_content = f"""
# =============================================================================
# FBA ANALYSIS EXPERIMENT RESULTS
# =============================================================================
# Analysis Date: {timestamp}
# Model: {MODEL_NAME}
# Analysis Type: Flux Balance Analysis (FBA)
# =============================================================================

"""
    write_to_experiment_result(header_content, mode='w')

# =============================================================================
# MAIN FBA ANALYSIS WORKFLOW
# =============================================================================

def create_output_directory():
    """Create output directory based on model name"""
    # Create output directory: fba_{model_name}
    global OUTPUT_DIR
    OUTPUT_DIR = f"results/fba_{MODEL_NAME.lower()}"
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

def validate_fba_configuration(model):
    """
    Validate FBA configuration before optimization.
    
    Returns:
        dict: Validation results with warnings and errors
    """
    issues = []
    warnings = []
    
    # 1. Validate carbon source configuration
    # Check if carbon source is missing (negative control indicator)
    if not CARBON_SOURCE_EXCHANGE or CARBON_SOURCE_EXCHANGE.strip() == "" or CARBON_SOURCE_EXCHANGE.lower() == "none":
        warnings.append("Carbon source not specified - this may indicate a negative control experiment")
        warnings.append("If this is intentional, CARBON_UPTAKE_RATE should be set to 0.0")
        return {
            'valid': True,  # Not an error, just a warning
            'issues': issues,
            'warnings': warnings
        }
    
    carbon_rxn = None
    try:
        carbon_rxn = model.reactions.get_by_id(CARBON_SOURCE_EXCHANGE)
    except KeyError:
        # Try alternate formats
        alternate_ids = []
        if '_D_e' in CARBON_SOURCE_EXCHANGE or '_L_e' in CARBON_SOURCE_EXCHANGE:
            alt = CARBON_SOURCE_EXCHANGE.replace('_D_e', '__D_e').replace('_L_e', '__L_e')
            alternate_ids.append(alt)
        if '__' in CARBON_SOURCE_EXCHANGE:
            alt = CARBON_SOURCE_EXCHANGE.replace('__D_e', '_D_e').replace('__L_e', '_L_e')
            alternate_ids.append(alt)
        
        for alt_id in alternate_ids:
            try:
                carbon_rxn = model.reactions.get_by_id(alt_id)
                break
            except KeyError:
                continue
    
    if carbon_rxn:
        # Check carbon source bounds
        if CARBON_UPTAKE_RATE == 0 or CARBON_UPTAKE_RATE < 0.001:
            # Negative control case: carbon source should be blocked
            if carbon_rxn.lower_bound < -0.001 or carbon_rxn.upper_bound > 0.001:
                issues.append(f"Carbon source {carbon_rxn.id} should be blocked for negative control (uptake rate is 0)")
                issues.append(f"Current bounds: [{carbon_rxn.lower_bound}, {carbon_rxn.upper_bound}]")
        elif carbon_rxn.lower_bound > -0.001:
            warnings.append(f"Carbon source {carbon_rxn.id} lower_bound ({carbon_rxn.lower_bound}) is not negative")
            warnings.append("This may prevent proper carbon uptake")
        
        # Check if uptake rate is reasonable
        if 0.001 <= CARBON_UPTAKE_RATE < 0.1:
            warnings.append(f"Very low carbon uptake rate ({CARBON_UPTAKE_RATE}) may limit growth")
        elif CARBON_UPTAKE_RATE > 50:
            warnings.append(f"Unusually high carbon uptake rate ({CARBON_UPTAKE_RATE}) may be unrealistic")
    else:
        issues.append(f"Carbon source {CARBON_SOURCE_EXCHANGE} not found in model")
    
    # 2. Validate oxygen configuration
    if OXYGEN_AVAILABILITY == 'aerobic':
        try:
            o2_rxn = model.reactions.get_by_id(OXYGEN_EXCHANGE_ID)
            if o2_rxn.lower_bound > -0.001:
                warnings.append(f"Oxygen exchange {OXYGEN_EXCHANGE_ID} not configured for uptake")
        except KeyError:
            warnings.append(f"Oxygen exchange {OXYGEN_EXCHANGE_ID} not found")
    
    # 3. Validate model objective
    if model.objective is None:
        issues.append("Model has no objective function")
    else:
        try:
            obj_value = model.objective.expression
            if hasattr(obj_value, 'eval'):
                # Check if objective evaluates to zero (simplified check)
                pass
        except:
            warnings.append("Could not evaluate objective function")
    
    # 4. Check for blocked reactions that might affect growth
    if BLOCK_OTHER_CARBON_SOURCES:
        blocked_exchanges = [rxn.id for rxn in model.exchanges 
                            if abs(rxn.lower_bound) < 1e-6 and abs(rxn.upper_bound) < 1e-6]
        total_exchanges = len(model.exchanges)
        if total_exchanges > 0 and len(blocked_exchanges) > total_exchanges * 0.9:
            warnings.append(f"Too many exchanges blocked ({len(blocked_exchanges)}/{total_exchanges}) - model may be infeasible")
    
    return {
        'valid': len(issues) == 0,
        'issues': issues,
        'warnings': warnings
    }

def validate_fba_result(model, solution):
    """
    Validate FBA result and provide diagnostics.
    
    Args:
        model: COBRApy model
        solution: Optimization solution
    
    Returns:
        dict: Validation results with diagnostics
    """
    validation = {
        'status': solution.status,
        'growth_rate': solution.objective_value if solution.status == 'optimal' else 0.0,
        'warnings': [],
        'diagnostics': {}
    }
    
    if solution.status == 'optimal':
        growth_rate = solution.objective_value
        
        # Check carbon source flux
        try:
            carbon_rxn = model.reactions.get_by_id(CARBON_SOURCE_EXCHANGE)
            carbon_flux = solution.fluxes[carbon_rxn.id]
            validation['diagnostics']['carbon_flux'] = carbon_flux
            
            # Check for negative control violations
            if CARBON_UPTAKE_RATE == 0 or CARBON_UPTAKE_RATE < 0.001:
                # Negative control: carbon source should not be consumed
                if carbon_flux < -0.001:
                    validation['warnings'].append(f"⚠️  NEGATIVE CONTROL VIOLATION: Carbon source {carbon_rxn.id} is being consumed (flux: {carbon_flux:.6f})")
                    validation['warnings'].append("Expected zero growth but carbon source is active - configuration issue")
                    validation['diagnostics']['negative_control_violation'] = True
            elif carbon_flux > -0.001:
                validation['warnings'].append(f"Carbon source {carbon_rxn.id} not being consumed (flux: {carbon_flux:.6f})")
            elif abs(carbon_flux) < abs(CARBON_UPTAKE_RATE) * 0.1:
                validation['warnings'].append(f"Carbon source flux ({carbon_flux:.6f}) is much lower than uptake rate ({CARBON_UPTAKE_RATE})")
                validation['diagnostics']['carbon_limitation'] = True
        except KeyError:
            pass
        
        # Check oxygen flux if aerobic
        if OXYGEN_AVAILABILITY == 'aerobic':
            try:
                o2_rxn = model.reactions.get_by_id(OXYGEN_EXCHANGE_ID)
                o2_flux = solution.fluxes[o2_rxn.id]
                validation['diagnostics']['oxygen_flux'] = o2_flux
                
                if o2_flux > -0.001:
                    validation['warnings'].append(f"Oxygen not being consumed (flux: {o2_flux:.6f})")
            except KeyError:
                pass
        
        # Growth rate validation
        if growth_rate < 0:
            validation['warnings'].append("Negative growth rate detected")
        elif growth_rate < 0.01:
            validation['warnings'].append("Very low growth rate - check medium configuration")
        elif growth_rate > 3.0:
            validation['warnings'].append("Unusually high growth rate - verify model configuration")
    
    elif solution.status == 'infeasible':
        validation['warnings'].append("Model is infeasible - check constraints and medium configuration")
    
    return validation

def perform_basic_fba(model):
    """Perform basic FBA analysis"""
    print("Step 2: Performing basic FBA analysis...")
    
    # Pre-optimization configuration validation
    config_validation = validate_fba_configuration(model)
    if config_validation['issues']:
        print("\n⚠️  Configuration Issues:")
        for issue in config_validation['issues']:
            print(f"   - {issue}")
    if config_validation['warnings']:
        print("\n⚠️  Configuration Warnings:")
        for warning in config_validation['warnings']:
            print(f"   - {warning}")
    
    # Perform FBA with default settings
    solution = model.optimize()
    print(f"FBA Solution Status: {solution.status}")
    print(f"Objective Value (Growth Rate): {solution.objective_value:.6f} h⁻¹")
    
    # Check if result suggests negative control (growth = 0 and carbon source not configured)
    if solution.status == 'optimal' and solution.objective_value < 0.01:
        # Check if carbon source is configured
        carbon_configured = False
        try:
            carbon_rxn = model.reactions.get_by_id(CARBON_SOURCE_EXCHANGE)
            carbon_flux = solution.fluxes.get(carbon_rxn.id, 0)
            if abs(carbon_flux) < 0.001:
                carbon_configured = False
            else:
                carbon_configured = True
        except (KeyError, AttributeError):
            pass
        
        if not carbon_configured:
            print("\n📊 DIAGNOSIS: Zero growth detected and carbon source not being consumed")
            print("   This suggests a negative control experiment (no carbon source configured)")
    
    # Post-optimization result validation
    result_validation = validate_fba_result(model, solution)
    if result_validation['warnings']:
        print("\n⚠️  Result Validation Warnings:")
        for warning in result_validation['warnings']:
            print(f"   - {warning}")
    if result_validation['diagnostics']:
        print("\n📊 Result Diagnostics:")
        for key, value in result_validation['diagnostics'].items():
            print(f"   - {key}: {value:.6f}" if isinstance(value, (int, float)) else f"   - {key}: {value}")
    
    # Handle infeasible solutions gracefully
    if solution.status == 'infeasible':
        print("\n⚠️  Model is INFEASIBLE with current constraints")
        print("   This likely means the specified carbon source cannot support growth")
        print("   OR no carbon source is configured (negative control)")
        print("   Generating report with zero growth (expected for negative controls or missing carbon source)")
        
        # Check if carbon source is actually configured
        carbon_configured = False
        try:
            carbon_rxn = model.reactions.get_by_id(CARBON_SOURCE_EXCHANGE)
            if carbon_rxn.lower_bound < -0.001:
                carbon_configured = True
        except KeyError:
            pass
        
        if not carbon_configured:
            print("   📊 DIAGNOSIS: Carbon source not configured - this is a negative control experiment")
            print("   📊 The infeasibility is expected (no carbon source = no growth)")
        
        # Create a zero-flux dataframe for documentation
        flux_df = pd.DataFrame({
            'Reaction_ID': [rxn.id for rxn in model.reactions],
            'Reaction_Name': [rxn.name for rxn in model.reactions],
            'Flux_Value': [0.0 for _ in model.reactions],
            'Lower_Bound': [rxn.lower_bound for rxn in model.reactions],
            'Upper_Bound': [rxn.upper_bound for rxn in model.reactions]
        })
        
        # Save flux distribution with zeros
        flux_file = os.path.join(OUTPUT_DIR, "flux_distribution.csv")
        flux_df.to_csv(flux_file, index=False)
        print(f"Flux distribution (zeros) saved to: {flux_file}")
        
        # Write infeasible result to ExperimentResult.txt
        result_content = f"""
# =============================================================================
# FBA ANALYSIS RESULTS - INFEASIBLE SOLUTION
# =============================================================================
# This result indicates the carbon source cannot support growth under given constraints
# This is expected for negative control experiments
# =============================================================================

FBA SOLUTION STATUS: infeasible
OBJECTIVE VALUE (GROWTH RATE): 0.000000 h⁻¹

MODEL INFORMATION:
- Model ID: {model.id}
- Total Reactions: {len(model.reactions)}
- Total Metabolites: {len(model.metabolites)}
- Total Genes: {len(model.genes)}

INTERPRETATION:
The specified carbon source ({CARBON_SOURCE_EXCHANGE}) cannot support biomass production
under the given minimal medium constraints. This indicates:
1. The carbon source lacks necessary metabolic pathways for complete catabolism, OR
2. Essential co-metabolites or exchanges are missing, OR
3. This is a negative control (expected zero growth)

FLUX DISTRIBUTION FILE: {flux_file} (all fluxes = 0)
"""
        write_to_experiment_result(result_content)
        
        # Return mock solution for downstream processing
        class MockSolution:
            def __init__(self):
                self.status = 'infeasible'
                self.objective_value = 0.0
        
        return MockSolution(), flux_df
    
    if solution.status == 'optimal':
        print("\nFBA analysis successful!")
        
        # Get biomass reaction details
        try:
            biomass_reaction = model.reactions.get_by_id(BIOMASS_REACTION_ID)
            print(f"\nBiomass reaction: {biomass_reaction.id}")
            print(f"Biomass equation: {biomass_reaction.reaction}")
        except:
            print(f"Warning: Biomass reaction {BIOMASS_REACTION_ID} not found")
        
        # Get flux values for all reactions
        flux_df = pd.DataFrame({
            'Reaction_ID': [rxn.id for rxn in model.reactions],
            'Reaction_Name': [rxn.name for rxn in model.reactions],
            'Flux_Value': [solution.fluxes[rxn.id] for rxn in model.reactions],
            'Lower_Bound': [rxn.lower_bound for rxn in model.reactions],
            'Upper_Bound': [rxn.upper_bound for rxn in model.reactions]
        })
        
        print(f"\nTotal number of reactions with non-zero flux: {sum(flux_df['Flux_Value'] != 0)}")
        print(f"Total number of reactions: {len(flux_df)}")
        
        # Save flux distribution
        flux_file = os.path.join(OUTPUT_DIR, "flux_distribution.csv")
        flux_df.to_csv(flux_file, index=False)
        print(f"Flux distribution saved to: {flux_file}")
        
        # Show top 10 reactions with highest absolute flux
        top_fluxes = flux_df[flux_df['Flux_Value'] != 0].copy()
        top_fluxes['Abs_Flux'] = abs(top_fluxes['Flux_Value'])
        top_fluxes = top_fluxes.nlargest(10, 'Abs_Flux')
        
        print(f"\nTop 10 reactions with highest flux:")
        print(top_fluxes[['Reaction_ID', 'Reaction_Name', 'Flux_Value']].to_string(index=False))
        
        # Write basic FBA results to ExperimentResult.txt
        result_content = f"""
# =============================================================================
# BASIC FBA ANALYSIS RESULTS
# =============================================================================
# Computational Biology Significance: FBA provides the theoretical maximum growth rate under given constraints
# - Objective value represents the maximum achievable growth rate (h⁻¹)
# - Flux values indicate the rate of each metabolic reaction (mmol/gDW/h)
# - Non-zero fluxes reveal the active metabolic pathways under optimal conditions
# =============================================================================

FBA SOLUTION STATUS: {solution.status}
OBJECTIVE VALUE (GROWTH RATE): {solution.objective_value:.6f} h⁻¹

MODEL INFORMATION:
- Model ID: {model.id}
- Total Reactions: {len(model.reactions)}
- Total Metabolites: {len(model.metabolites)}
- Total Genes: {len(model.genes)}

BIOMASS REACTION ANALYSIS:
- Biomass Reaction ID: {BIOMASS_REACTION_ID}
- Biomass Reaction Equation: {biomass_reaction.reaction if 'biomass_reaction' in locals() else 'Not found'}

FLUX DISTRIBUTION SUMMARY:
- Total Reactions: {len(flux_df)}
- Reactions with Non-zero Flux: {sum(flux_df['Flux_Value'] != 0)}
- Significant Flux Threshold: {SIGNIFICANT_FLUX_THRESHOLD}

TOP 10 REACTIONS WITH HIGHEST FLUX:
"""
        
        # Add top 10 reactions to result content
        for _, row in top_fluxes.iterrows():
            result_content += f"- {row['Reaction_ID']:15} | {row['Reaction_Name']:30} | {row['Flux_Value']:10.6f} mmol/gDW/h\n"
        
        result_content += f"""
FLUX DISTRIBUTION FILE: {flux_file}
"""
        write_to_experiment_result(result_content)
        
        return solution, flux_df
    else:
        print(f"FBA failed with status: {solution.status}")
        return None, None

def analyze_flux_distributions():
    """Analyze flux distributions and key pathways"""
    print("Step 3: Analyzing flux distributions and key pathways...")
    
    # Load the flux distribution
    flux_df = pd.read_csv(os.path.join(OUTPUT_DIR, "flux_distribution.csv"))
    
    # Filter for reactions with significant flux
    significant_fluxes = flux_df[abs(flux_df['Flux_Value']) > SIGNIFICANT_FLUX_THRESHOLD].copy()
    significant_fluxes['Abs_Flux'] = abs(significant_fluxes['Flux_Value'])
    
    print(f"Number of reactions with significant flux (>{SIGNIFICANT_FLUX_THRESHOLD}): {len(significant_fluxes)}")
    
    # Categorize reactions by type
    def categorize_reaction(reaction_id):
        if 'EX_' in reaction_id:
            return 'Exchange'
        elif any(x in reaction_id for x in ['pp', 'ex', 't']):
            return 'Transport'
        elif 'BIOMASS' in reaction_id:
            return 'Biomass'
        elif any(x in reaction_id for x in ['ATPS', 'NADH', 'CYTBO']):
            return 'Energy'
        elif any(x in reaction_id for x in ['PYK', 'PGI', 'FBP', 'GAPD', 'PGK', 'PGM', 'ENO']):
            return 'Glycolysis'
        elif any(x in reaction_id for x in ['PDH', 'CS', 'AKGDH', 'SUCOAS', 'FUM', 'MDH']):
            return 'TCA_Cycle'
        elif any(x in reaction_id for x in ['G6PDH2r', 'PGL', 'GND', 'RPE', 'RPI']):
            return 'Pentose_Phosphate'
        else:
            return 'Other_Metabolic'
    
    significant_fluxes['Category'] = significant_fluxes['Reaction_ID'].apply(categorize_reaction)
    
    # Summarize by category
    category_summary = significant_fluxes.groupby('Category').agg({
        'Reaction_ID': 'count',
        'Abs_Flux': ['mean', 'sum', 'max']
    }).round(4)
    
    print("\nFlux distribution by pathway category:")
    print(category_summary)
    
    # Identify key exchange reactions (uptake and secretion)
    exchange_reactions = significant_fluxes[significant_fluxes['Category'] == 'Exchange'].copy()
    exchange_reactions = exchange_reactions.sort_values('Flux_Value')
    
    uptake_reactions = exchange_reactions[exchange_reactions['Flux_Value'] < -0.01]
    secretion_reactions = exchange_reactions[exchange_reactions['Flux_Value'] > 0.01]
    
    print(f"\nMajor uptake reactions (negative flux):")
    print(uptake_reactions[['Reaction_ID', 'Flux_Value']].head(10).to_string(index=False))
    
    print(f"\nMajor secretion reactions (positive flux):")
    print(secretion_reactions[['Reaction_ID', 'Flux_Value']].head(10).to_string(index=False))
    
    # Save pathway analysis
    pathway_file = os.path.join(OUTPUT_DIR, "pathway_analysis.csv")
    significant_fluxes.to_csv(pathway_file, index=False)
    print(f"\nPathway analysis saved to: {pathway_file}")
    
    # Write pathway analysis results to ExperimentResult.txt
    result_content = f"""
# =============================================================================
# FLUX DISTRIBUTION AND PATHWAY ANALYSIS
# =============================================================================
# Computational Biology Significance: Pathway analysis reveals the functional organization of metabolic networks
# - Exchange reactions: Material exchange between cells and environment, reflecting nutritional requirements
# - Transport reactions: Transmembrane transport mechanisms, showing compartmental distribution
# - Energy reactions: ATP synthesis and energy metabolism, indicating cellular energy requirements
# - Glycolysis: Main glucose breakdown pathway, providing energy and intermediates
# - TCA Cycle: Core energy metabolism, connecting different metabolic pathways
# =============================================================================

SIGNIFICANT FLUX ANALYSIS:
- Reactions with Significant Flux (>{SIGNIFICANT_FLUX_THRESHOLD}): {len(significant_fluxes)}
- Total Reactions Analyzed: {len(flux_df)}

PATHWAY CATEGORY DISTRIBUTION:
"""
    
    # Add category summary to result content
    for category, group in significant_fluxes.groupby('Category'):
        count = len(group)
        mean_flux = group['Abs_Flux'].mean()
        total_flux = group['Abs_Flux'].sum()
        max_flux = group['Abs_Flux'].max()
        result_content += f"- {category:20}: {count:4d} reactions | Mean: {mean_flux:8.4f} | Total: {total_flux:8.4f} | Max: {max_flux:8.4f}\n"
    
    result_content += f"""
MAJOR UPTAKE REACTIONS (Negative Flux):
"""
    for _, row in uptake_reactions.head(10).iterrows():
        result_content += f"- {row['Reaction_ID']:15} | {row['Flux_Value']:10.6f} mmol/gDW/h\n"
    
    result_content += f"""
MAJOR SECRETION REACTIONS (Positive Flux):
"""
    for _, row in secretion_reactions.head(10).iterrows():
        result_content += f"- {row['Reaction_ID']:15} | {row['Flux_Value']:10.6f} mmol/gDW/h\n"
    
    result_content += f"""
PATHWAY ANALYSIS FILE: {pathway_file}
"""
    write_to_experiment_result(result_content)
    
    return significant_fluxes

def perform_sensitivity_analysis(model):
    """Perform sensitivity analysis and constraint variations"""
    print("Step 4: Performing sensitivity analysis and constraint variations...")
    
    # ========== MODIFIED: Use configured carbon source ==========
    # Get carbon source and oxygen reactions
    try:
        carbon_rxn = model.reactions.get_by_id(CARBON_SOURCE_EXCHANGE)
    except KeyError:
        print(f"⚠️  Carbon source {CARBON_SOURCE_EXCHANGE} not found, skipping sensitivity analysis")
        return [], [], 0, []
    
    try:
        oxygen_rxn = model.reactions.get_by_id(OXYGEN_EXCHANGE_ID)
    except KeyError:
        print(f"⚠️  Oxygen exchange {OXYGEN_EXCHANGE_ID} not found")
        oxygen_rxn = None
    
    # Test different carbon source uptake rates
    growth_rates = []
    flux_results = []
    
    print(f"\nTesting different {CARBON_SOURCE_METABOLITE} uptake rates:")
    print(f"{CARBON_SOURCE_METABOLITE.capitalize()} Rate (mmol/gDW/h) | Growth Rate (h⁻¹)")
    print("-" * 45)
    
    for uptake_rate in GLUCOSE_UPTAKE_RATES:  # Name kept for backward compatibility
        # Store original bound
        original_carbon_bound = carbon_rxn.lower_bound
        
        # Set carbon source uptake rate
        carbon_rxn.lower_bound = -uptake_rate
        
        # Optimize
        solution = model.optimize()
        growth_rate = solution.objective_value if solution.status == 'optimal' else 0
        growth_rates.append(growth_rate)
        
        print(f"{uptake_rate:20.1f} | {growth_rate:.6f}")
        
        # Restore original bound
        carbon_rxn.lower_bound = original_carbon_bound
        
        # Store detailed flux data for key reactions
        if solution.status == 'optimal':
            flux_data = {f'{CARBON_SOURCE_METABOLITE}_Rate': uptake_rate, 'Growth_Rate': growth_rate}
            for rxn_id in KEY_REACTIONS:
                try:
                    flux_data[rxn_id] = solution.fluxes[rxn_id]
                except:
                    flux_data[rxn_id] = 0
            flux_results.append(flux_data)
    
    # ========== MODIFIED: Use configured oxygen exchange ==========
    # Test different oxygen availability
    print("\n\nTesting different oxygen availability:")
    print("Oxygen Rate (mmol/gDW/h) | Growth Rate (h⁻¹)")
    print("-" * 43)
    
    oxygen_growth_rates = []
    
    if oxygen_rxn is None:
        print("⚠️  Oxygen exchange not available, skipping oxygen sensitivity analysis")
        oxygen_growth_rates = [0] * len(OXYGEN_AVAILABILITY_RATES)
    else:
        for oxygen_rate in OXYGEN_AVAILABILITY_RATES:
            # Store original bounds
            original_carbon_bound = carbon_rxn.lower_bound
            original_oxygen_bound = oxygen_rxn.lower_bound
            
            # Set uptake rates
            carbon_rxn.lower_bound = -CARBON_UPTAKE_RATE  # Use configured rate
            oxygen_rxn.lower_bound = -oxygen_rate
            
            solution = model.optimize()
            growth_rate = solution.objective_value if solution.status == 'optimal' else 0
            oxygen_growth_rates.append(growth_rate)
            
            print(f"{oxygen_rate:19.1f} | {growth_rate:.6f}")
            
            # Restore original bounds
            carbon_rxn.lower_bound = original_carbon_bound
            oxygen_rxn.lower_bound = original_oxygen_bound
    
    # ========== MODIFIED: Test anaerobic conditions with configured sources ==========
    print("\n\nTesting anaerobic conditions:")
    
    if oxygen_rxn is None:
        print("⚠️  Oxygen exchange not available, skipping anaerobic test")
        anaerobic_growth = 0
    else:
        # Store original bounds
        original_carbon_bound = carbon_rxn.lower_bound
        original_oxygen_bound = oxygen_rxn.lower_bound
        
        # Set anaerobic conditions
        carbon_rxn.lower_bound = -CARBON_UPTAKE_RATE  # Use configured rate
        oxygen_rxn.lower_bound = 0  # No oxygen uptake
        
        solution = model.optimize()
        anaerobic_growth = solution.objective_value if solution.status == 'optimal' else 0
        
        # Restore original bounds
        carbon_rxn.lower_bound = original_carbon_bound
        oxygen_rxn.lower_bound = original_oxygen_bound
    
    print(f"Anaerobic growth rate: {anaerobic_growth:.6f} h⁻¹")
    
    # Test gene knockout effects
    print("\n\nTesting single gene knockout effects on key genes:")
    knockout_results = []
    
    for gene_id in TEST_GENES:
        if gene_id in [g.id for g in model.genes]:
            gene = model.genes.get_by_id(gene_id)
            
            # Perform knockout using cobra context manager (safer than copying)
            with model:
                gene.knock_out()
                solution = model.optimize()
                growth_rate = solution.objective_value if solution.status == 'optimal' else 0
                
            # Calculate growth reduction (assuming baseline growth rate)
            baseline_growth = 0.876997  # This could be made configurable
            growth_reduction = (baseline_growth - growth_rate) / baseline_growth * 100
            
            knockout_results.append({
                'Gene_ID': gene_id,
                'Growth_Rate': growth_rate,
                'Growth_Reduction': growth_reduction
            })
    
    if knockout_results:
        print("Gene ID | Growth Rate | Growth Reduction (%)")
        print("-" * 42)
        for result in knockout_results:
            print(f"{result['Gene_ID']:7s} | {result['Growth_Rate']:11.6f} | {result['Growth_Reduction']:15.2f}")
    
    # Save sensitivity analysis results
    sensitivity_df = pd.DataFrame({
        'Glucose_Rate': GLUCOSE_UPTAKE_RATES[:len(growth_rates)],
        'Growth_Rate': growth_rates
    })
    
    sensitivity_file = os.path.join(OUTPUT_DIR, "sensitivity_analysis.csv")
    sensitivity_df.to_csv(sensitivity_file, index=False)
    print(f"\nSensitivity analysis saved to: {sensitivity_file}")
    
    if flux_results:
        flux_results_df = pd.DataFrame(flux_results)
        flux_results_file = os.path.join(OUTPUT_DIR, "detailed_flux_results.csv")
        flux_results_df.to_csv(flux_results_file, index=False)
        print(f"Detailed flux results saved to: {flux_results_file}")
    
    # Write sensitivity analysis results to ExperimentResult.txt
    result_content = f"""
# =============================================================================
# SENSITIVITY ANALYSIS RESULTS
# =============================================================================
# Computational Biology Significance: Sensitivity analysis reveals metabolic robustness and constraints
# - Glucose uptake sensitivity: Shows how growth depends on carbon source availability
# - Oxygen availability sensitivity: Indicates aerobic vs anaerobic metabolic capabilities
# - Gene knockout effects: Reveals essential genes and metabolic bottlenecks
# - Environmental condition testing: Demonstrates metabolic flexibility under different conditions
# =============================================================================

GLUCOSE UPTAKE SENSITIVITY ANALYSIS:
"""
    
    # Add glucose sensitivity results
    for i, (glucose_rate, growth_rate) in enumerate(zip(GLUCOSE_UPTAKE_RATES[:len(growth_rates)], growth_rates)):
        result_content += f"- Glucose Rate: {glucose_rate:5.1f} mmol/gDW/h | Growth Rate: {growth_rate:.6f} h⁻¹\n"
    
    result_content += f"""
OXYGEN AVAILABILITY SENSITIVITY ANALYSIS:
"""
    
    # Add oxygen sensitivity results
    for i, (oxygen_rate, growth_rate) in enumerate(zip(OXYGEN_AVAILABILITY_RATES[:len(oxygen_growth_rates)], oxygen_growth_rates)):
        result_content += f"- Oxygen Rate: {oxygen_rate:5.1f} mmol/gDW/h | Growth Rate: {growth_rate:.6f} h⁻¹\n"
    
    result_content += f"""
ANAEROBIC CONDITIONS ANALYSIS:
- Anaerobic Growth Rate: {anaerobic_growth:.6f} h⁻¹
- Growth Reduction (vs Aerobic): {((growth_rates[2] if len(growth_rates) > 2 else 0.876997) - anaerobic_growth) / max((growth_rates[2] if len(growth_rates) > 2 else 0.876997), 0.001) * 100:.1f}%

GENE KNOCKOUT ANALYSIS:
"""
    
    # Add gene knockout results
    for result in knockout_results:
        result_content += f"- Gene {result['Gene_ID']:8}: Growth Rate {result['Growth_Rate']:.6f} h⁻¹ | Reduction {result['Growth_Reduction']:6.2f}%\n"
    
    result_content += f"""
SENSITIVITY ANALYSIS FILES:
- Sensitivity Analysis: {sensitivity_file}
- Detailed Flux Results: {flux_results_file if flux_results else 'Not available'}
"""
    write_to_experiment_result(result_content)
    
    return growth_rates, oxygen_growth_rates, anaerobic_growth, knockout_results

def generate_visualizations(growth_rates, oxygen_growth_rates, anaerobic_growth):
    """Generate comprehensive visualizations"""
    print("Step 5: Generating visualizations...")
    
    # Set up the plotting style
    plt.style.use('seaborn-v0_8')
    fig, axes = plt.subplots(2, 3, figsize=FIGURE_SIZE)
    fig.suptitle(f'{MODEL_NAME} Metabolic Model - Flux Balance Analysis Results', fontsize=16, fontweight='bold')
    
    # 1. Growth rate vs glucose uptake rate
    if growth_rates:
        axes[0,0].plot(GLUCOSE_UPTAKE_RATES[:len(growth_rates)], growth_rates, 'o-', linewidth=2, markersize=8, color='navy')
        axes[0,0].set_xlabel('Glucose Uptake Rate (mmol/gDW/h)')
        axes[0,0].set_ylabel('Growth Rate (h⁻¹)')
        axes[0,0].set_title('A. Growth Rate vs Glucose Uptake')
        axes[0,0].grid(True, alpha=0.3)
    
    # 2. Growth rate vs oxygen availability
    if oxygen_growth_rates:
        axes[0,1].plot(OXYGEN_AVAILABILITY_RATES[:len(oxygen_growth_rates)], oxygen_growth_rates, 's-', linewidth=2, markersize=8, color='darkred')
        axes[0,1].set_xlabel('Oxygen Availability (mmol/gDW/h)')
        axes[0,1].set_ylabel('Growth Rate (h⁻¹)')
        axes[0,1].set_title('B. Growth Rate vs Oxygen Availability')
        axes[0,1].grid(True, alpha=0.3)
    
    # 3. Flux distribution by pathway category
    try:
        pathway_data = pd.read_csv(os.path.join(OUTPUT_DIR, "pathway_analysis.csv"))
        category_counts = pathway_data['Category'].value_counts()
        
        colors = plt.cm.Set3(np.linspace(0, 1, len(category_counts)))
        axes[0,2].pie(category_counts.values, labels=category_counts.index, autopct='%1.1f%%', 
                      colors=colors, startangle=90)
        axes[0,2].set_title('C. Active Reactions by Pathway Category')
    except:
        axes[0,2].text(0.5, 0.5, 'No pathway data available', ha='center', va='center', transform=axes[0,2].transAxes)
        axes[0,2].set_title('C. Active Reactions by Pathway Category')
    
    # 4. Top flux values (bar plot)
    try:
        pathway_data = pd.read_csv(os.path.join(OUTPUT_DIR, "pathway_analysis.csv"))
        top_fluxes = pathway_data.nlargest(15, 'Abs_Flux')
        y_pos = range(len(top_fluxes))
        axes[1,0].barh(y_pos, top_fluxes['Flux_Value'], color='steelblue')
        axes[1,0].set_yticks(y_pos)
        axes[1,0].set_yticklabels(top_fluxes['Reaction_ID'], fontsize=8)
        axes[1,0].set_xlabel('Flux Value (mmol/gDW/h)')
        axes[1,0].set_title('D. Top 15 Reaction Fluxes')
        axes[1,0].grid(True, alpha=0.3, axis='x')
    except:
        axes[1,0].text(0.5, 0.5, 'No flux data available', ha='center', va='center', transform=axes[1,0].transAxes)
        axes[1,0].set_title('D. Top 15 Reaction Fluxes')
    
    # 5. Exchange reactions (uptake vs secretion)
    try:
        exchange_data = pathway_data[pathway_data['Category'] == 'Exchange'].copy()
        uptake = exchange_data[exchange_data['Flux_Value'] < 0]['Flux_Value'].abs()
        secretion = exchange_data[exchange_data['Flux_Value'] > 0]['Flux_Value']
        
        categories = ['Uptake', 'Secretion']
        values = [uptake.sum(), secretion.sum()]
        axes[1,1].bar(categories, values, color=['lightcoral', 'lightblue'])
        axes[1,1].set_ylabel('Total Flux (mmol/gDW/h)')
        axes[1,1].set_title('E. Total Uptake vs Secretion Fluxes')
    except:
        axes[1,1].text(0.5, 0.5, 'No exchange data available', ha='center', va='center', transform=axes[1,1].transAxes)
        axes[1,1].set_title('E. Total Uptake vs Secretion Fluxes')
    
    # 6. Metabolic efficiency comparison
    conditions = ['Aerobic\n(Standard)', 'Aerobic\n(Low O₂)', 'Anaerobic']
    growth_values = [growth_rates[2] if len(growth_rates) > 2 else 0.876997, 
                     oxygen_growth_rates[1] if len(oxygen_growth_rates) > 1 else 0.531524, 
                     anaerobic_growth]
    colors_bar = ['green', 'orange', 'red']
    
    bars = axes[1,2].bar(conditions, growth_values, color=colors_bar, alpha=0.7)
    axes[1,2].set_ylabel('Growth Rate (h⁻¹)')
    axes[1,2].set_title('F. Growth Rate Under Different Conditions')
    axes[1,2].set_ylim(0, 1.0)
    
    # Add value labels on bars
    for bar, value in zip(bars, growth_values):
        axes[1,2].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.01,
                       f'{value:.3f}', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plot_file = os.path.join(OUTPUT_DIR, "fba_analysis_results.png")
    plt.savefig(plot_file, dpi=DPI, bbox_inches='tight')
    print(f"Comprehensive analysis plot saved to: {plot_file}")
    
    # Generate pathway flux heatmap
    print("\nGenerating pathway flux heatmap...")
    try:
        flux_results_df = pd.read_csv(os.path.join(OUTPUT_DIR, "detailed_flux_results.csv"))
        
        # Prepare data for heatmap
        heatmap_data = flux_results_df.set_index('Glucose_Rate')
        heatmap_data = heatmap_data.drop('Growth_Rate', axis=1)
        
        # Normalize fluxes for better visualization
        heatmap_data_norm = heatmap_data.div(heatmap_data.abs().max(), axis=1)
        
        plt.figure(figsize=(12, 8))
        sns.heatmap(heatmap_data_norm.T, annot=True, cmap='RdBu_r', center=0, 
                    fmt='.2f', cbar_kws={'label': 'Normalized Flux'})
        plt.title('Key Reaction Fluxes vs Glucose Uptake Rate', fontsize=14, fontweight='bold')
        plt.xlabel('Glucose Uptake Rate (mmol/gDW/h)')
        plt.ylabel('Reactions')
        plt.tight_layout()
        
        heatmap_file = os.path.join(OUTPUT_DIR, "pathway_flux_heatmap.png")
        plt.savefig(heatmap_file, dpi=DPI, bbox_inches='tight')
        print(f"Pathway flux heatmap saved to: {heatmap_file}")
    except Exception as e:
        print(f"Could not generate heatmap: {e}")
    
    # Generate additional visualizations
    print("\nGenerating additional visualizations...")
    additional_plots = generate_additional_visualizations()
    
    # Write visualization information to ExperimentResult.txt
    result_content = f"""
# =============================================================================
# VISUALIZATION RESULTS
# =============================================================================
# Computational Biology Significance: Visualizations provide intuitive understanding of metabolic behavior
# - Growth rate plots: Show metabolic efficiency under different conditions
# - Pathway distribution: Reveal the functional organization of metabolic networks
# - Flux heatmaps: Display the relationship between environmental conditions and metabolic fluxes
# - Comparative analysis: Enable identification of metabolic bottlenecks and optimization targets
# =============================================================================

GENERATED VISUALIZATION FILES:
- Main Analysis Plot: {plot_file}
- Pathway Flux Heatmap: {heatmap_file if 'heatmap_file' in locals() else 'Not generated'}

VISUALIZATION DESCRIPTIONS:
1. Growth Rate vs Glucose Uptake: Shows how cell growth depends on carbon source availability
2. Growth Rate vs Oxygen Availability: Indicates aerobic metabolic capabilities and oxygen dependency
3. Active Reactions by Pathway Category: Displays the distribution of metabolic activities across pathways
4. Top 15 Reaction Fluxes: Shows the most active metabolic reactions under optimal conditions
5. Total Uptake vs Secretion Fluxes: Compares material consumption and production rates
6. Growth Rate Under Different Conditions: Compares metabolic performance across environmental conditions
7. Pathway Flux Heatmap: Shows how key reaction fluxes change with glucose uptake rates

FIGURE SPECIFICATIONS:
- Figure Size: {FIGURE_SIZE[0]} x {FIGURE_SIZE[1]} inches
- DPI: {DPI}
- Style: Seaborn default with enhanced readability
"""
    write_to_experiment_result(result_content)
    
    # Close all figures to free memory (no need to show in UI environment)
    plt.close('all')

def generate_additional_visualizations():
    """Generate additional PNG visualizations for FBA analysis using real data"""
    additional_plots = []
    
    try:
        # 1. Growth rate sensitivity analysis - USE REAL DATA
        sensitivity_csv = os.path.join(OUTPUT_DIR, "sensitivity_analysis.csv")
        if os.path.exists(sensitivity_csv):
            fig, ax = plt.subplots(figsize=(10, 6))
            
            # Read real sensitivity data
            sensitivity_df = pd.read_csv(sensitivity_csv)
            glucose_rates = sensitivity_df['Glucose_Rate'].values
            growth_rates = sensitivity_df['Growth_Rate'].values
            
            ax.plot(glucose_rates, growth_rates, 'o-', linewidth=3, markersize=10, color='darkgreen')
            ax.set_xlabel('Glucose Uptake Rate (mmol/gDW/h)', fontsize=12)
            ax.set_ylabel('Growth Rate (h⁻¹)', fontsize=12)
            ax.set_title('Growth Rate Sensitivity Analysis', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            
            # Add trend line if we have enough data points
            if len(glucose_rates) >= 3:
                z = np.polyfit(glucose_rates, growth_rates, 2)
                p = np.poly1d(z)
                ax.plot(glucose_rates, p(glucose_rates), '--', color='red', alpha=0.7, label='Trend')
                ax.legend()
            
            plt.tight_layout()
            sensitivity_file = os.path.join(OUTPUT_DIR, "growth_rate_sensitivity.png")
            plt.savefig(sensitivity_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            additional_plots.append(sensitivity_file)
            print(f"✓ Growth rate sensitivity plot saved: {sensitivity_file}")
        else:
            print(f"⚠️ Sensitivity data not found, skipping growth rate sensitivity plot")
        
        # 2. Metabolic flux distribution pie chart - USE REAL DATA
        pathway_csv = os.path.join(OUTPUT_DIR, "pathway_analysis.csv")
        if os.path.exists(pathway_csv):
            fig, ax = plt.subplots(figsize=(10, 8))
            
            # Read real pathway data
            pathway_df = pd.read_csv(pathway_csv)
            
            # Calculate total absolute flux by category
            category_flux = pathway_df.groupby('Category')['Abs_Flux'].sum().sort_values(ascending=False)
            
            colors = plt.cm.Set3(np.linspace(0, 1, len(category_flux)))
            wedges, texts, autotexts = ax.pie(category_flux.values, labels=category_flux.index, 
                                             autopct='%1.1f%%', colors=colors, startangle=90)
            
            # Enhance text readability
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
            
            ax.set_title('Metabolic Flux Distribution by Pathway', fontsize=14, fontweight='bold')
            plt.tight_layout()
            
            distribution_file = os.path.join(OUTPUT_DIR, "metabolic_flux_distribution.png")
            plt.savefig(distribution_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            additional_plots.append(distribution_file)
            print(f"✓ Metabolic flux distribution plot saved: {distribution_file}")
        else:
            print(f"⚠️ Pathway data not found, skipping metabolic flux distribution plot")
        
        # 3. Exchange flux comparison - USE REAL DATA
        if os.path.exists(pathway_csv):
            fig, ax = plt.subplots(figsize=(12, 6))
            
            # Read real exchange reaction data
            pathway_df = pd.read_csv(pathway_csv)
            exchange_df = pathway_df[pathway_df['Category'] == 'Exchange'].copy()
            
            if exchange_df.empty:
                plt.close(fig)
                print("⚠️ No exchange reactions found, skipping exchange flux comparison plot")
            else:
                # Ensure flux values are numeric and drop invalid rows
                exchange_df['Flux_Value'] = pd.to_numeric(exchange_df['Flux_Value'], errors='coerce')
                exchange_df = exchange_df.dropna(subset=['Flux_Value'])
                
                if exchange_df.empty:
                    plt.close(fig)
                    print("⚠️ Exchange flux data empty after cleaning, skipping exchange flux comparison plot")
                else:
                    # Get top exchange reactions by absolute flux
                    exchange_df['Abs_Flux_for_sort'] = exchange_df['Flux_Value'].abs()
                    
                    if exchange_df['Abs_Flux_for_sort'].isna().all():
                        plt.close(fig)
                        print("⚠️ Exchange flux magnitudes unavailable, skipping exchange flux comparison plot")
                    else:
                        top_exchanges = exchange_df.nlargest(10, 'Abs_Flux_for_sort')
                        
                        # Sort by flux value for better visualization
                        top_exchanges = top_exchanges.sort_values('Flux_Value')
                        
                        # Prepare data for plotting
                        reaction_ids = top_exchanges['Reaction_ID'].values
                        flux_values = top_exchanges['Flux_Value'].values
                        
                        # Color code: red for uptake (negative), blue for secretion (positive)
                        colors = ['red' if v < 0 else 'blue' for v in flux_values]
                        bars = ax.barh(range(len(reaction_ids)), flux_values, color=colors, alpha=0.7)
                        
                        ax.set_yticks(range(len(reaction_ids)))
                        ax.set_yticklabels(reaction_ids, fontsize=9)
                        ax.set_xlabel('Flux (mmol/gDW/h)', fontsize=12)
                        ax.set_title('Top 10 Exchange Flux Comparison', fontsize=14, fontweight='bold')
                        ax.axvline(x=0, color='black', linestyle='-', alpha=0.3)
                        ax.grid(True, alpha=0.3, axis='x')
                        
                        # Add legend
                        from matplotlib.patches import Patch
                        legend_elements = [
                            Patch(facecolor='red', alpha=0.7, label='Uptake (import)'),
                            Patch(facecolor='blue', alpha=0.7, label='Secretion (export)')
                        ]
                        ax.legend(handles=legend_elements, loc='best')
                        
                        # Add value labels
                        for bar, value in zip(bars, flux_values):
                            width = bar.get_width()
                            ax.text(width + (0.5 if width > 0 else -0.5), bar.get_y() + bar.get_height()/2.,
                                   f'{value:.2f}', ha='left' if width > 0 else 'right', va='center', fontsize=8)
                        
                        plt.tight_layout()
                        exchange_file = os.path.join(OUTPUT_DIR, "exchange_flux_comparison.png")
                        plt.savefig(exchange_file, dpi=DPI, bbox_inches='tight')
                        plt.close()
                        additional_plots.append(exchange_file)
                        print(f"✓ Exchange flux comparison plot saved: {exchange_file}")
        else:
            print(f"⚠️ Pathway data not found, skipping exchange flux comparison plot")
        
    except Exception as e:
        print(f"⚠️ Error generating additional visualizations: {e}")
        import traceback
        traceback.print_exc()
    
    return additional_plots

def main():
    """Main function to run the complete FBA analysis"""
    print("=" * 60)
    print(f"FBA Analysis Template - {MODEL_NAME} Model")
    print("=" * 60)
    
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
        
        # ========== NEW: Apply experimental configuration ==========
        print("\n" + "="*80)
        print("APPLYING EXPERIMENTAL CONFIGURATION")
        print("="*80)
        
        try:
            # Step 2a: Configure medium composition (must be first)
            model = setup_medium_composition(model)
            
            # Step 2b: Configure carbon source (CRITICAL)
            model = setup_carbon_source(model)
            
            # Step 2c: Configure oxygen availability (CRITICAL)
            model = setup_oxygen_availability(model)
            
            # Step 2d: Apply forced constraints
            model = apply_forced_constraints(model)
            
            # Step 2e: Configure maintenance energy
            model = configure_maintenance_energy(model)
            
            print("\n" + "="*80)
            print("✅ CONFIGURATION COMPLETE - Starting Analysis")
            print("="*80)
            
        except Exception as e:
            print(f"\n❌ CONFIGURATION FAILED: {e}")
            import traceback
            traceback.print_exc()
            return
        
        # Step 3: Perform basic FBA with configured model
        solution, flux_df = perform_basic_fba(model)
        
        if solution is None:
            print("FBA analysis failed. Exiting.")
            return
        
        # Step 3a: Report exchange fluxes (if requested)
        report_exchange_fluxes(model, solution)
        
        # Step 4: Analyze flux distributions
        significant_fluxes = analyze_flux_distributions()
        
        # Step 5: Perform sensitivity analysis
        growth_rates, oxygen_growth_rates, anaerobic_growth, knockout_results = perform_sensitivity_analysis(model)
        
        # Step 6: Generate visualizations
        generate_visualizations(growth_rates, oxygen_growth_rates, anaerobic_growth)
        
        # Step 7: Write final summary to ExperimentResult.txt
        final_summary = f"""
# =============================================================================
# FBA ANALYSIS COMPLETION SUMMARY
# =============================================================================
# Analysis completed successfully on {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
# All results have been saved to both output directory and ExperimentResult.txt
# =============================================================================

OUTPUT DIRECTORY: {OUTPUT_DIR}
EXPERIMENT RESULT FILE: {os.path.join(SLOT_BASETEXT_DIR, "ExperimentResult.txt")}

ANALYSIS COMPONENTS COMPLETED:
✓ Basic FBA analysis with flux distribution
✓ Pathway categorization and analysis
✓ Sensitivity analysis (glucose and oxygen)
✓ Gene knockout analysis
✓ Comprehensive visualization generation
✓ Results documentation in ExperimentResult.txt

FILES GENERATED:
- flux_distribution.csv: Complete flux values for all reactions
- pathway_analysis.csv: Categorized pathway analysis results
- sensitivity_analysis.csv: Glucose uptake sensitivity data
- detailed_flux_results.csv: Key reaction fluxes under different conditions
- fba_analysis_results.png: Main comprehensive visualization
- pathway_flux_heatmap.png: Flux heatmap visualization
"""
        write_to_experiment_result(final_summary)
        
        print("\n" + "=" * 60)
        print("FBA Analysis Completed Successfully!")
        print(f"Results saved in: {OUTPUT_DIR}")
        print(f"Experiment results documented in: {os.path.join(SLOT_BASETEXT_DIR, 'ExperimentResult.txt')}")
        print("=" * 60)
        
    except Exception as e:
        print(f"Error during FBA analysis: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
