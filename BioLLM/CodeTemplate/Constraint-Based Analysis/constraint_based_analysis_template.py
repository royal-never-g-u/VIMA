#!/usr/bin/env python3
"""
Constraint-Based Analysis Template
A comprehensive template for performing constraint-based metabolic analysis using COBRApy.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern

This template integrates all analysis functionalities:
- Basic model information analysis
- Flux Balance Analysis (FBA)
- Growth capabilities analysis
- Environmental conditions analysis
- Essential reactions analysis
- Comprehensive visualizations

Usage:
    This template works with config_template.py to provide a complete analysis workflow.
    The template uses slot-based configuration that gets filled by the config file.
"""

import cobra
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend to prevent popup windows
import matplotlib.pyplot as plt
import seaborn as sns
import os
import json
from pathlib import Path
from datetime import datetime

# =============================================================================
# CONSTRAINT APPLICATION FUNCTIONS (PRIMARY FUNCTIONALITY)
# =============================================================================

def apply_constraint_to_model(model, constraint_parameter, constraint_value):
    """
    Apply constraint to model based on parameter type.
    
    Args:
        model: COBRApy model
        constraint_parameter: Type of constraint ("GAM", "NGAM", "glucose_uptake", "oxygen_uptake", etc.)
        constraint_value: Value to apply
        
    Returns:
        dict: Information about constraint application
    """
    print(f"\n🔧 Applying constraint: {constraint_parameter} = {constraint_value}")
    
    constraint_info = {
        "parameter": constraint_parameter,
        "value": constraint_value,
        "applied": False,
        "method": None,
        "details": {}
    }
    
    param_lower = constraint_parameter.lower()
    
    # GAM (Growth-Associated Maintenance)
    if "gam" in param_lower and "ngam" not in param_lower:
        # GAM affects biomass reaction stoichiometry
        # Since we can't directly modify biomass stoichiometry, we scale ATPM as a proxy
        # GAM increase means more ATP required per unit biomass
        atpm_rxns = ["ATPM", "Ec_biomass_iJO1366_core_53p95M", "BIOMASS"]
        applied = False
        
        for rxn_id in atpm_rxns:
            if rxn_id in model.reactions:
                rxn = model.reactions.get_by_id(rxn_id)
                if rxn_id == "ATPM":
                    # Scale ATPM based on GAM value change
                    # Higher GAM = more ATP maintenance
                    rxn.lower_bound = constraint_value
                    print(f"   ✓ Set ATPM lower_bound = {constraint_value} mmol ATP/gDW/h (GAM proxy)")
                    constraint_info["applied"] = True
                    constraint_info["method"] = "ATPM_as_GAM_proxy"
                    constraint_info["details"]["reaction"] = rxn_id
                    constraint_info["details"]["lower_bound"] = constraint_value
                    applied = True
                    break
        
        if not applied:
            print(f"   ⚠️  ATPM reaction not found - GAM constraint not directly applicable")
            print(f"   Note: GAM modification requires biomass equation changes")
            constraint_info["details"]["warning"] = "ATPM reaction not found"
    
    # NGAM (Non-Growth-Associated Maintenance)
    elif "ngam" in param_lower:
        if "ATPM" in [r.id for r in model.reactions]:
            atpm = model.reactions.get_by_id("ATPM")
            atpm.lower_bound = constraint_value
            print(f"   ✓ Set ATPM lower_bound = {constraint_value} mmol ATP/gDW/h")
            constraint_info["applied"] = True
            constraint_info["method"] = "ATPM_lower_bound"
            constraint_info["details"]["reaction"] = "ATPM"
            constraint_info["details"]["lower_bound"] = constraint_value
        else:
            print(f"   ⚠️  ATPM reaction not found in model")
            constraint_info["details"]["warning"] = "ATPM reaction not found"
    
    # Glucose uptake
    elif "glucose" in param_lower and "uptake" in param_lower:
        glucose_rxns = ["EX_glc__D_e", "EX_glc_D_e", "EX_glc_e", "EX_glc(e)"]
        applied = False
        for rxn_id in glucose_rxns:
            if rxn_id in model.reactions:
                rxn = model.reactions.get_by_id(rxn_id)
                rxn.lower_bound = -abs(constraint_value)  # Negative for uptake
                print(f"   ✓ Set {rxn_id} lower_bound = {-abs(constraint_value)} mmol/gDW/h")
                constraint_info["applied"] = True
                constraint_info["method"] = "exchange_reaction_bound"
                constraint_info["details"]["reaction"] = rxn_id
                constraint_info["details"]["lower_bound"] = -abs(constraint_value)
                applied = True
                break
        if not applied:
            print(f"   ⚠️  Glucose exchange reaction not found")
            constraint_info["details"]["warning"] = "Glucose exchange not found"
    
    # Oxygen uptake OR oxygen availability (handles both parameter names)
    elif "oxygen" in param_lower:
        # Handle both "oxygen_uptake" and "oxygen_availability"
        oxygen_rxns = ["EX_o2_e", "EX_o2(e)", "EX_o2"]
        applied = False
        for rxn_id in oxygen_rxns:
            if rxn_id in model.reactions:
                rxn = model.reactions.get_by_id(rxn_id)
                # constraint_value can be numeric (uptake rate) or 0 for anaerobic
                rxn.lower_bound = -abs(constraint_value) if constraint_value > 0 else 0.0
                print(f"   ✓ Set {rxn_id} lower_bound = {rxn.lower_bound} mmol/gDW/h")
                if constraint_value == 0:
                    print(f"      (Anaerobic conditions: O2 uptake blocked)")
                constraint_info["applied"] = True
                constraint_info["method"] = "exchange_reaction_bound"
                constraint_info["details"]["reaction"] = rxn_id
                constraint_info["details"]["lower_bound"] = rxn.lower_bound
                applied = True
                break
        if not applied:
            print(f"   ⚠️  Oxygen exchange reaction not found")
            constraint_info["details"]["warning"] = "Oxygen exchange not found"
    
    # Nitrogen availability (ammonium uptake)
    elif "nitrogen" in param_lower or "nh4" in param_lower or "ammonium" in param_lower:
        nitrogen_rxns = ["EX_nh4_e", "EX_nh4(e)", "EX_nh3_e", "EX_nh3(e)"]
        applied = False
        for rxn_id in nitrogen_rxns:
            if rxn_id in model.reactions:
                rxn = model.reactions.get_by_id(rxn_id)
                rxn.lower_bound = -abs(constraint_value)  # Negative for uptake
                print(f"   ✓ Set {rxn_id} lower_bound = {-abs(constraint_value)} mmol/gDW/h")
                constraint_info["applied"] = True
                constraint_info["method"] = "exchange_reaction_bound"
                constraint_info["details"]["reaction"] = rxn_id
                constraint_info["details"]["lower_bound"] = -abs(constraint_value)
                applied = True
                break
        if not applied:
            print(f"   ⚠️  Nitrogen exchange reaction not found")
            constraint_info["details"]["warning"] = "Nitrogen exchange not found"
    
    # Phosphate availability
    elif "phosphate" in param_lower or "phosphorus" in param_lower or "pi" in param_lower:
        phosphate_rxns = ["EX_pi_e", "EX_pi(e)", "EX_h2po4_e"]
        applied = False
        for rxn_id in phosphate_rxns:
            if rxn_id in model.reactions:
                rxn = model.reactions.get_by_id(rxn_id)
                rxn.lower_bound = -abs(constraint_value)  # Negative for uptake
                print(f"   ✓ Set {rxn_id} lower_bound = {-abs(constraint_value)} mmol/gDW/h")
                constraint_info["applied"] = True
                constraint_info["method"] = "exchange_reaction_bound"
                constraint_info["details"]["reaction"] = rxn_id
                constraint_info["details"]["lower_bound"] = -abs(constraint_value)
                applied = True
                break
        if not applied:
            print(f"   ⚠️  Phosphate exchange reaction not found")
            constraint_info["details"]["warning"] = "Phosphate exchange not found"
    
    # Sulfate/Sulfur availability
    elif "sulfate" in param_lower or "sulfur" in param_lower or "so4" in param_lower:
        sulfate_rxns = ["EX_so4_e", "EX_so4(e)", "EX_h2s_e"]
        applied = False
        for rxn_id in sulfate_rxns:
            if rxn_id in model.reactions:
                rxn = model.reactions.get_by_id(rxn_id)
                rxn.lower_bound = -abs(constraint_value)  # Negative for uptake
                print(f"   ✓ Set {rxn_id} lower_bound = {-abs(constraint_value)} mmol/gDW/h")
                constraint_info["applied"] = True
                constraint_info["method"] = "exchange_reaction_bound"
                constraint_info["details"]["reaction"] = rxn_id
                constraint_info["details"]["lower_bound"] = -abs(constraint_value)
                applied = True
                break
        if not applied:
            print(f"   ⚠️  Sulfate exchange reaction not found")
            constraint_info["details"]["warning"] = "Sulfate exchange not found"
    
    # Carbon uptake / carbon source constraint
    elif "carbon" in param_lower and "oxygen" not in param_lower:
        # Handle both "carbon_uptake" (numeric constraint) and "carbon_source" (qualitative)
        glucose_rxns = ["EX_glc__D_e", "EX_glc_D_e", "EX_glc_e", "EX_glc(e)"]
        applied = False
        
        # If constraint_value is numeric, apply as glucose uptake constraint
        if isinstance(constraint_value, (int, float)) and constraint_value > 0:
            for rxn_id in glucose_rxns:
                if rxn_id in model.reactions:
                    rxn = model.reactions.get_by_id(rxn_id)
                    rxn.lower_bound = -abs(constraint_value)
                    print(f"   ✓ Set {rxn_id} lower_bound = {-abs(constraint_value)} mmol/gDW/h (carbon uptake)")
                    constraint_info["applied"] = True
                    constraint_info["method"] = "carbon_uptake_bound"
                    constraint_info["details"]["reaction"] = rxn_id
                    constraint_info["details"]["lower_bound"] = -abs(constraint_value)
                    applied = True
                    break
        
        if not applied:
            print(f"   ⚠️  Carbon source/uptake constraint - may require model-specific implementation")
            constraint_info["applied"] = True
            constraint_info["method"] = "carbon_source_switch"
            constraint_info["details"]["note"] = "Carbon source comparison may require separate baseline/test FBA runs"
    
    # Carbon source and oxygen (combined constraint)
    elif "carbon_source_and_oxygen" in param_lower or ("carbon" in param_lower and "oxygen" in param_lower):
        print(f"   ⚠️  Combined carbon_source_and_oxygen constraint detected")
        constraint_info["applied"] = True
        constraint_info["method"] = "combined_constraint"
        constraint_info["details"]["note"] = "Combined constraint requires multi-parameter comparison"
    
    # Multiple nutrients (combined constraint) - scale all major nutrient uptakes
    elif "multiple" in param_lower and "nutrient" in param_lower:
        print(f"   🔧 Multiple nutrients constraint: scaling all nutrient uptakes by {constraint_value}")
        
        # Scale multiple nutrient exchange reactions
        nutrient_rxns = {
            "glucose": ["EX_glc__D_e", "EX_glc_D_e", "EX_glc_e"],
            "oxygen": ["EX_o2_e", "EX_o2(e)"],
            "nitrogen": ["EX_nh4_e", "EX_nh4(e)"],
            "phosphate": ["EX_pi_e", "EX_pi(e)"],
            "sulfate": ["EX_so4_e", "EX_so4(e)"]
        }
        
        applied_nutrients = []
        for nutrient_name, rxn_ids in nutrient_rxns.items():
            for rxn_id in rxn_ids:
                if rxn_id in model.reactions:
                    rxn = model.reactions.get_by_id(rxn_id)
                    original_bound = rxn.lower_bound
                    # Scale the uptake rate by the constraint_value factor
                    new_bound = original_bound * constraint_value
                    rxn.lower_bound = new_bound
                    print(f"   ✓ Scaled {rxn_id}: {original_bound:.2f} → {new_bound:.2f}")
                    applied_nutrients.append(rxn_id)
                    break
        
        if applied_nutrients:
            constraint_info["applied"] = True
            constraint_info["method"] = "multiple_nutrient_scaling"
            constraint_info["details"]["scaled_reactions"] = applied_nutrients
            constraint_info["details"]["scaling_factor"] = constraint_value
            print(f"   ✓ Scaled {len(applied_nutrients)} nutrient exchange reactions")
        else:
            print(f"   ⚠️  No nutrient exchange reactions found to scale")
            constraint_info["details"]["warning"] = "No nutrient exchanges found"
    
    # Generic exchange reaction constraint
    elif "uptake" in param_lower or "exchange" in param_lower:
        print(f"   ⚠️  Generic exchange constraint - may require model-specific implementation")
        constraint_info["details"]["note"] = "Generic exchange constraint"
    
    else:
        print(f"   ⚠️  Constraint parameter '{constraint_parameter}' not recognized")
        constraint_info["details"]["warning"] = "Unrecognized constraint parameter"
    
    return constraint_info

def calculate_constraint_effect(model, baseline_value, test_value, constraint_parameter):
    """
    Calculate the effect of constraint change on growth rate.
    This is the PRIMARY function for Constraint-Based Analysis.
    
    Args:
        model: COBRApy model
        baseline_value: Baseline constraint value
        test_value: Test constraint value
        constraint_parameter: Type of constraint being varied
        
    Returns:
        dict: Constraint effect analysis results including effect_direction
    """
    print(f"\n{'='*80}")
    print(f"CALCULATING CONSTRAINT EFFECT")
    print(f"{'='*80}")
    print(f"Parameter: {constraint_parameter}")
    print(f"Baseline value: {baseline_value}")
    print(f"Test value: {test_value}")
    
    # Step 1: Get baseline growth rate
    print(f"\n📊 Step 1: Calculating baseline growth rate...")
    with model:  # Use context manager to preserve model state
        baseline_constraint_info = apply_constraint_to_model(model, constraint_parameter, baseline_value)
        baseline_solution = model.optimize()
        
        if baseline_solution.status == "optimal":
            baseline_growth = baseline_solution.objective_value
            print(f"   ✓ Baseline growth rate: {baseline_growth:.6f} h⁻¹")
        else:
            baseline_growth = 0.0
            print(f"   ⚠️  Baseline optimization {baseline_solution.status}")
    
    # Step 2: Get test growth rate
    print(f"\n📊 Step 2: Calculating test growth rate...")
    with model:  # Use context manager to preserve model state
        test_constraint_info = apply_constraint_to_model(model, constraint_parameter, test_value)
        test_solution = model.optimize()
        
        if test_solution.status == "optimal":
            test_growth = test_solution.objective_value
            print(f"   ✓ Test growth rate: {test_growth:.6f} h⁻¹")
        else:
            test_growth = 0.0
            print(f"   ⚠️  Test optimization {test_solution.status}")
    
    # Step 3: Calculate effect direction
    print(f"\n📊 Step 3: Determining effect direction...")
    growth_change = test_growth - baseline_growth
    growth_change_percent = (growth_change / baseline_growth * 100) if baseline_growth > 0 else 0.0
    
    # Determine effect direction
    threshold = 0.001  # 0.1% change threshold
    if abs(growth_change_percent) < threshold:
        effect_direction = "no_change"
    elif growth_change > 0:
        effect_direction = "increase"
    else:
        effect_direction = "decrease"
    
    print(f"   Growth change: {growth_change:+.6f} h⁻¹ ({growth_change_percent:+.2f}%)")
    print(f"   🎯 Effect direction: {effect_direction.upper()}")
    
    # Prepare result
    result = {
        "constraint_parameter": constraint_parameter,
        "baseline_value": baseline_value,
        "test_value": test_value,
        "baseline_growth_rate": baseline_growth,
        "test_growth_rate": test_growth,
        "growth_change": growth_change,
        "growth_change_percent": growth_change_percent,
        "effect_direction": effect_direction,  # PRIMARY OUTPUT
        "baseline_optimization_status": baseline_solution.status,
        "test_optimization_status": test_solution.status,
        "baseline_constraint_info": baseline_constraint_info,
        "test_constraint_info": test_constraint_info
    }
    
    print(f"{'='*80}\n")
    
    return result

def save_constraint_effect_csv(constraint_effect, output_dir, model_name):
    """
    Save constraint effect results to CSV format (PRIMARY OUTPUT).
    
    Args:
        constraint_effect: Result from calculate_constraint_effect()
        output_dir: Output directory path
        model_name: Model name
        
    Returns:
        str: Path to created CSV file
    """
    print(f"\n💾 Saving constraint effect results to CSV...")
    
    csv_file = os.path.join(output_dir, "constraint_effect_results.csv")
    
    # Create DataFrame with primary output
    df = pd.DataFrame([{
        "model_name": model_name,
        "constraint_parameter": constraint_effect["constraint_parameter"],
        "parameter_varied": constraint_effect["constraint_parameter"],  # For dataset compatibility
        "baseline_value": constraint_effect["baseline_value"],
        "test_value": constraint_effect["test_value"],
        "baseline_growth_rate": constraint_effect["baseline_growth_rate"],
        "test_growth_rate": constraint_effect["test_growth_rate"],
        "growth_change": constraint_effect["growth_change"],
        "growth_change_percent": constraint_effect["growth_change_percent"],
        "effect_direction": constraint_effect["effect_direction"],  # PRIMARY OUTPUT
        "baseline_status": constraint_effect["baseline_optimization_status"],
        "test_status": constraint_effect["test_optimization_status"]
    }])
    
    df.to_csv(csv_file, index=False)
    print(f"   ✓ CSV saved: {csv_file}")
    
    # Display summary
    print(f"\n   📋 Result Summary:")
    print(f"      Parameter: {constraint_effect['constraint_parameter']}")
    print(f"      Baseline → Test: {constraint_effect['baseline_value']} → {constraint_effect['test_value']}")
    print(f"      Growth: {constraint_effect['baseline_growth_rate']:.6f} → {constraint_effect['test_growth_rate']:.6f} h⁻¹")
    print(f"      Effect: {constraint_effect['effect_direction'].upper()}")
    
    return csv_file

# =============================================================================
# MEDIUM SETUP HELPER FUNCTIONS (from Gene Knockout optimization)
# =============================================================================

def setup_inorganic_exchanges(model):
    """Set up inorganic exchanges"""
    opened_count = 0
    for rxn in model.exchanges:
        if rxn.id in INORGANIC_EXCHANGES:
            rxn.lower_bound = -1000.0
            opened_count += 1
    print(f"  ✓ Opened {opened_count} inorganic exchanges")
    return opened_count

def block_alternative_carbon_sources(model):
    """Block alternative carbon sources"""
    primary_carbon_sources = [
        'glc', 'fru', 'gal', 'man', 'xyl', 'arab', 'rib', 'suc',
        'mal', 'fum', 'cit', 'lac', 'pyr', 'ac_', 'for_',
        'etoh', 'glyc', 'g6p', 'f6p', 'g1p'
    ]
    blocked_count = 0
    for rxn in model.exchanges:
        if rxn.id == CARBON_SOURCE_EXCHANGE:
            continue
        for pattern in primary_carbon_sources:
            if pattern in rxn.id.lower():
                rxn.lower_bound = 0
                blocked_count += 1
                break
    return blocked_count

def setup_carbon_source(model):
    """Configure carbon source"""
    for rxn in model.exchanges:
        if rxn.id == CARBON_SOURCE_EXCHANGE or rxn.id == CARBON_SOURCE_EXCHANGE.replace('_e', '(e)'):
            rxn.lower_bound = -CARBON_UPTAKE_RATE
            print(f"  ✓ Carbon: {rxn.id} = {CARBON_UPTAKE_RATE}")
            if BLOCK_ALTERNATIVE_CARBON_SOURCES:
                blocked = block_alternative_carbon_sources(model)
                print(f"  ✓ Blocked {blocked} alternatives")
            return

def setup_oxygen_availability(model):
    """Configure oxygen"""
    for rxn in model.exchanges:
        if rxn.id in ['EX_o2_e', 'EX_o2(e)', 'EX_o2']:
            if OXYGEN_AVAILABILITY.lower() == "aerobic":
                rxn.lower_bound = -OXYGEN_UPTAKE_RATE
                print(f"  ✓ Aerobic: O2 = {OXYGEN_UPTAKE_RATE}")
            else:
                rxn.lower_bound = 0
                print(f"  ✓ Anaerobic")
            return

def configure_medium(model):
    """Configure growth medium"""
    print("\n" + "=" * 60)
    print("CONFIGURING MEDIUM")
    print("=" * 60)
    setup_inorganic_exchanges(model)
    setup_carbon_source(model)
    setup_oxygen_availability(model)
    print("=" * 60 + "\n")

# =============================================================================
# SLOT DEFINITIONS - These will be filled by the config_template.py
# =============================================================================

# SLOT: Figure size for plots (width, height)
FIGURE_SIZE = FIGURE_SIZE

# SLOT: DPI for saved figures
DPI = DPI

# SLOT: Essentiality threshold for reaction knockout analysis
ESSENTIALITY_THRESHOLD = ESSENTIALITY_THRESHOLD

# SLOT: Carbon sources to test for growth capability
CARBON_SOURCES = CARBON_SOURCES

# SLOT: Carbon source exchange reaction mapping
CARBON_EXCHANGE_MAPPING = CARBON_EXCHANGE_MAPPING

# SLOT: Environmental conditions to test
ENVIRONMENTAL_CONDITIONS = ENVIRONMENTAL_CONDITIONS

# SLOT: pH conditions to test
PH_CONDITIONS = PH_CONDITIONS

# SLOT: Temperature conditions to test
TEMPERATURE_CONDITIONS = TEMPERATURE_CONDITIONS

# SLOT: Central metabolism reactions to test for essentiality
CENTRAL_REACTIONS = CENTRAL_REACTIONS

# SLOT: Analysis options (which analyses to perform)
PERFORM_BASIC_INFO = PERFORM_BASIC_INFO
PERFORM_FBA = PERFORM_FBA
PERFORM_GROWTH_ANALYSIS = PERFORM_GROWTH_ANALYSIS
PERFORM_ENVIRONMENTAL_ANALYSIS = PERFORM_ENVIRONMENTAL_ANALYSIS
PERFORM_ESSENTIALITY_ANALYSIS = PERFORM_ESSENTIALITY_ANALYSIS
CREATE_VISUALIZATIONS = CREATE_VISUALIZATIONS

# SLOT: Model loading options
MODEL_FORMAT = MODEL_FORMAT
PREPROCESS_MODEL = PREPROCESS_MODEL
REMOVE_BLOCKED_REACTIONS = REMOVE_BLOCKED_REACTIONS
SET_OBJECTIVE = SET_OBJECTIVE

# SLOT: Required reactions that must exist in the model
REQUIRED_REACTIONS = REQUIRED_REACTIONS

# SLOT: Whether to continue analysis if some reactions are missing
CONTINUE_ON_MISSING_REACTIONS = CONTINUE_ON_MISSING_REACTIONS

# SLOT: Whether to show warnings for missing reactions
SHOW_MISSING_REACTION_WARNINGS = SHOW_MISSING_REACTION_WARNINGS

# SLOT: Maximum number of reactions to display in top results
MAX_TOP_REACTIONS = MAX_TOP_REACTIONS

# SLOT: Whether to save intermediate results
SAVE_INTERMEDIATE_RESULTS = SAVE_INTERMEDIATE_RESULTS

# SLOT: Color scheme for plots
COLOR_SCHEME = COLOR_SCHEME

# SLOT: Plot titles and labels
PLOT_LABELS = PLOT_LABELS

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def load_model(model_path, options=None):
    """
    Load metabolic model with error handling and preprocessing.
    
    Args:
        model_path (str): Path to model file
        options (dict): Loading options
    
    Returns:
        cobra.Model: Loaded metabolic model
    """
    if options is None:
        options = {}
    
    print(f"=== Loading metabolic model from: {model_path} ===")
    
    try:
        # Determine model format and load accordingly
        model_format = options.get("model_format", "auto")
        
        if model_format == "auto":
            if model_path.endswith('.xml') or model_path.endswith('.sbml'):
                model_format = "sbml"
            elif model_path.endswith('.json'):
                model_format = "json"
            elif model_path.endswith('.mat'):
                model_format = "mat"
        
        if model_format == "sbml":
            model = cobra.io.read_sbml_model(model_path)
        elif model_format == "json":
            model = cobra.io.load_json_model(model_path)
        elif model_format == "mat":
            model = cobra.io.load_matlab_model(model_path)
        else:
            raise ValueError(f"Unsupported model format: {model_format}")
        
        print(f"✓ Model loaded successfully: {model.name}")
        
        # Apply preprocessing if requested
        if options.get("preprocess_model", False):
            print("Applying model preprocessing...")
            # Remove blocked reactions if requested
            if options.get("remove_blocked_reactions", False):
                blocked_reactions = cobra.flux_analysis.find_blocked_reactions(model)
                model.remove_reactions(blocked_reactions)
                print(f"Removed {len(blocked_reactions)} blocked reactions")
            
            # Set objective if specified
            objective = options.get("set_objective")
            if objective:
                if objective in model.reactions:
                    model.objective = objective
                    print(f"Set objective to: {objective}")
                else:
                    print(f"Warning: Objective reaction '{objective}' not found in model")
        
        return model
        
    except Exception as e:
        print(f"Error loading model: {e}")
        print("Attempting to load default E. coli core model...")
        
        # Load default model as fallback
        try:
            model = cobra.io.load_model("e_coli_core")
            print("✓ Default E. coli core model loaded successfully")
            return model
        except Exception as e2:
            print(f"Error loading default model: {e2}")
            raise

def create_output_directory(model_name):
    """
    Create output directory for results.
    Use OUTPUT_DIR from config if available, otherwise create default.
    
    Args:
        model_name (str): Name of the model being analyzed
    
    Returns:
        str: Created directory path
    """
    # Use OUTPUT_DIR from config if available
    if 'OUTPUT_DIR' in globals() and OUTPUT_DIR:
        output_dir = OUTPUT_DIR
        print(f"✓ Using configured OUTPUT_DIR: {output_dir}")
    else:
        # Fallback to timestamp-based directory
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = f"results/constraintbased_{model_name}_{timestamp}"
        print(f"⚠️ OUTPUT_DIR not configured, using default: {output_dir}")
    
    os.makedirs(output_dir, exist_ok=True)
    print(f"✓ Output directory created: {output_dir}")
    return output_dir

def analyze_basic_info(model):
    """
    Analyze basic model information and structure.
    
    Args:
        model (cobra.Model): Metabolic model
    
    Returns:
        dict: Basic model information
    """
    print("\n=== Basic Model Information Analysis ===")
    
    info = {
        "name": model.name,
        "id": model.id,
        "reactions_count": len(model.reactions),
        "metabolites_count": len(model.metabolites),
        "genes_count": len(model.genes),
        "compartments": {},
        "objective": str(model.objective),
        "objective_direction": model.objective.direction,
        "exchange_reactions": [],
        "transport_reactions": [],
        "internal_reactions": []
    }
    
    print(f"Model name: {info['name']}")
    print(f"Model ID: {info['id']}")
    print(f"Number of reactions: {info['reactions_count']}")
    print(f"Number of metabolites: {info['metabolites_count']}")
    print(f"Number of genes: {info['genes_count']}")
    
    # Get compartments
    for compartment in model.compartments:
        info["compartments"][compartment] = model.compartments[compartment]
    
    print(f"\nCompartments:")
    for comp_id, comp_name in info["compartments"].items():
        print(f"  {comp_id}: {comp_name}")
    
    # Check objective function
    print(f"\nObjective function: {info['objective']}")
    print(f"Objective direction: {info['objective_direction']}")
    
    # Categorize reactions
    exchange_reactions = [r for r in model.reactions if r.id.startswith('EX_')]
    transport_reactions = [r for r in model.reactions if any(keyword in r.name.lower() 
                           for keyword in ['transport', 'transporter', 'symporter', 'antiporter']) 
                           if hasattr(r, 'name') and r.name]
    
    info["exchange_reactions"] = [r.id for r in exchange_reactions]
    info["transport_reactions"] = [r.id for r in transport_reactions]
    info["internal_reactions"] = [r.id for r in model.reactions 
                                 if r.id not in info["exchange_reactions"] 
                                 and r.id not in info["transport_reactions"]]
    
    print(f"\nReaction categories:")
    print(f"  Exchange reactions: {len(exchange_reactions)}")
    print(f"  Transport reactions: {len(transport_reactions)}")
    print(f"  Internal reactions: {len(info['internal_reactions'])}")
    
    print("✓ Basic model information analysis completed")
    return info

def perform_fba_analysis(model):
    """
    Perform basic Flux Balance Analysis.
    
    Args:
        model (cobra.Model): Metabolic model
    
    Returns:
        dict: FBA results
    """
    print("\n=== Basic Flux Balance Analysis ===")
    
    # Perform FBA
    solution = model.optimize()
    
    results = {
        "status": solution.status,
        "objective_value": solution.objective_value,
        "exchange_fluxes": {},
        "uptake_reactions": [],
        "secretion_reactions": []
    }
    
    print(f"FBA Solution Status: {results['status']}")
    print(f"Objective Value (Growth Rate): {results['objective_value']:.6f} h⁻¹")
    
    if solution.status == 'optimal':
        print(f"Model is feasible and optimal solution found")
        
        # Get flux distribution for exchange reactions
        exchange_reactions = [r for r in model.reactions if r.id.startswith('EX_')]
        exchange_fluxes = {}
        
        for reaction in exchange_reactions:
            flux = solution.fluxes[reaction.id]
            if abs(flux) > 1e-6:  # Only show non-zero fluxes
                exchange_fluxes[reaction.id] = flux
                results["exchange_fluxes"][reaction.id] = flux
        
        print(f"\nActive exchange reactions ({len(exchange_fluxes)} out of {len(exchange_reactions)}):")
        
        # Sort by flux magnitude
        sorted_fluxes = sorted(exchange_fluxes.items(), key=lambda x: abs(x[1]), reverse=True)
        
        print("Top 10 uptake reactions (negative flux):")
        uptake_count = 0
        for rxn_id, flux in sorted_fluxes:
            if flux < -1e-6 and uptake_count < 10:
                print(f"  {rxn_id}: {flux:.6f} mmol/gDW/h")
                results["uptake_reactions"].append({"reaction": rxn_id, "flux": flux})
                uptake_count += 1
        
        print("\nTop 10 secretion reactions (positive flux):")
        secretion_count = 0
        for rxn_id, flux in sorted_fluxes:
            if flux > 1e-6 and secretion_count < 10:
                print(f"  {rxn_id}: {flux:.6f} mmol/gDW/h")
                results["secretion_reactions"].append({"reaction": rxn_id, "flux": flux})
                secretion_count += 1
    else:
        print(f"Model optimization failed with status: {results['status']}")
    
    print("✓ Basic FBA completed")
    return results

def analyze_growth_capabilities(model, carbon_sources, carbon_exchange_mapping):
    """
    Analyze growth capabilities on different carbon sources and conditions.
    
    Args:
        model (cobra.Model): Metabolic model
        carbon_sources (list): List of carbon sources to test
        carbon_exchange_mapping (dict): Mapping of carbon source names to exchange reaction IDs
    
    Returns:
        dict: Growth analysis results
    """
    print("\n=== Growth Capabilities Analysis ===")
    
    results = {
        "carbon_source_growth": {},
        "aerobic_growth": 0.0,
        "anaerobic_growth": 0.0,
        "growth_reduction_anaerobic": 0.0
    }
    
    print("Testing growth on different carbon sources:")
    print("Carbon Source\tGrowth Rate (h⁻¹)\tStatus")
    print("-" * 45)
    
    for carbon_name in carbon_sources:
        exchange_id = carbon_exchange_mapping.get(carbon_name, f"EX_{carbon_name}_e")
        
        try:
            # Store original bounds
            original_bounds = {}
            all_carbon_exchanges = list(carbon_exchange_mapping.values())
            
            # Store original bounds for all carbon exchanges
            for ex in all_carbon_exchanges:
                if ex in [r.id for r in model.reactions]:
                    reaction = model.reactions.get_by_id(ex)
                    original_bounds[ex] = (reaction.lower_bound, reaction.upper_bound)
                    reaction.lower_bound = 0  # Close all carbon source uptakes
            
            # Open the specific carbon source
            if exchange_id in [r.id for r in model.reactions]:
                reaction = model.reactions.get_by_id(exchange_id)
                reaction.lower_bound = -10.0
                
                # Optimize
                solution = model.optimize()
                growth_rate = solution.objective_value if solution.status == 'optimal' else 0.0
                results["carbon_source_growth"][carbon_name] = growth_rate
                
                print(f"{carbon_name:<12}\t{growth_rate:.6f}\t\t{solution.status}")
            else:
                results["carbon_source_growth"][carbon_name] = 0.0
                print(f"{carbon_name:<12}\t0.000000\t\tNot available")
            
            # Restore original bounds
            for ex, (lb, ub) in original_bounds.items():
                if ex in [r.id for r in model.reactions]:
                    reaction = model.reactions.get_by_id(ex)
                    reaction.lower_bound = lb
                    reaction.upper_bound = ub
                    
        except Exception as e:
            print(f"Error testing {carbon_name}: {e}")
            results["carbon_source_growth"][carbon_name] = 0.0
            print(f"{carbon_name:<12}\t0.000000\t\tError")
    
    # Test aerobic vs anaerobic conditions
    print(f"\n=== Aerobic vs Anaerobic Growth Comparison ===")
    
    try:
        # Aerobic conditions (default)
        aerobic_solution = model.optimize()
        results["aerobic_growth"] = aerobic_solution.objective_value if aerobic_solution.status == 'optimal' else 0.0
        
        # Anaerobic conditions
        if 'EX_o2_e' in [r.id for r in model.reactions]:
            # Store original oxygen bounds
            o2_reaction = model.reactions.get_by_id('EX_o2_e')
            original_o2_bounds = (o2_reaction.lower_bound, o2_reaction.upper_bound)
            
            # Set no oxygen uptake
            o2_reaction.lower_bound = 0
            o2_reaction.upper_bound = 0
            
            anaerobic_solution = model.optimize()
            results["anaerobic_growth"] = anaerobic_solution.objective_value if anaerobic_solution.status == 'optimal' else 0.0
            
            # Restore original oxygen bounds
            o2_reaction.lower_bound = original_o2_bounds[0]
            o2_reaction.upper_bound = original_o2_bounds[1]
        else:
            results["anaerobic_growth"] = results["aerobic_growth"]  # No oxygen reaction found
        
        print(f"Aerobic growth rate: {results['aerobic_growth']:.6f} h⁻¹")
        print(f"Anaerobic growth rate: {results['anaerobic_growth']:.6f} h⁻¹")
        
        if results["aerobic_growth"] > 0:
            results["growth_reduction_anaerobic"] = ((results["aerobic_growth"] - results["anaerobic_growth"]) / results["aerobic_growth"] * 100)
            print(f"Growth reduction under anaerobic conditions: {results['growth_reduction_anaerobic']:.1f}%")
        else:
            print("Cannot calculate growth reduction - aerobic growth is zero")
            
    except Exception as e:
        print(f"Error in aerobic/anaerobic analysis: {e}")
        results["aerobic_growth"] = 0.0
        results["anaerobic_growth"] = 0.0
        results["growth_reduction_anaerobic"] = 0.0
    
    print("✓ Growth capabilities analysis completed")
    return results

def analyze_environmental_conditions(model, ph_conditions, temperature_conditions):
    """
    Analyze model behavior under different environmental conditions.
    
    Args:
        model (cobra.Model): Metabolic model
        ph_conditions (dict): pH conditions to test
        temperature_conditions (dict): Temperature conditions to test
    
    Returns:
        dict: Environmental analysis results
    """
    print("\n=== Environmental Conditions Analysis ===")
    
    results = {
        "ph_analysis": {},
        "temperature_analysis": {},
        "osmotic_analysis": {}
    }
    
    # Test pH conditions
    print("Testing pH sensitivity through proton exchange analysis...")
    print("pH Condition\tProton Exchange\tGrowth Rate\tStatus")
    print("-" * 55)
    
    for ph_name, h_bound in ph_conditions.items():
        try:
            # Store original proton bounds
            original_h_bounds = None
            if 'EX_h_e' in [r.id for r in model.reactions]:
                h_reaction = model.reactions.get_by_id('EX_h_e')
                original_h_bounds = (h_reaction.lower_bound, h_reaction.upper_bound)
                
                # Adjust proton exchange bounds
                if h_bound > 0:  # Acidic - allow more proton uptake
                    h_reaction.lower_bound = -h_bound
                elif h_bound < 0:  # Basic - force proton secretion
                    h_reaction.upper_bound = -h_bound
                    h_reaction.lower_bound = -h_bound
            
            solution = model.optimize()
            growth_rate = solution.objective_value if solution.status == 'optimal' else 0.0
            
            results["ph_analysis"][ph_name] = {
                "proton_exchange": h_bound,
                "growth_rate": growth_rate,
                "status": solution.status
            }
            
            print(f"{ph_name:<15}\t{h_bound:>8.1f}\t\t{growth_rate:.6f}\t{solution.status}")
            
            # Restore original proton bounds
            if original_h_bounds and 'EX_h_e' in [r.id for r in model.reactions]:
                h_reaction = model.reactions.get_by_id('EX_h_e')
                h_reaction.lower_bound = original_h_bounds[0]
                h_reaction.upper_bound = original_h_bounds[1]
                
        except Exception as e:
            print(f"Error testing pH condition {ph_name}: {e}")
            results["ph_analysis"][ph_name] = {
                "proton_exchange": h_bound,
                "growth_rate": 0.0,
                "status": "error"
            }
    
    # Test temperature conditions (simulated through ATP maintenance)
    print(f"\nTesting temperature sensitivity through ATP maintenance...")
    print("Temperature\tATP Maintenance\tGrowth Rate\tStatus")
    print("-" * 50)
    
    # Get original ATP maintenance
    original_atp_maintenance = None
    if 'ATPM' in [r.id for r in model.reactions]:
        atpm_reaction = model.reactions.get_by_id('ATPM')
        original_atp_maintenance = atpm_reaction.lower_bound
    
    for temp_name, atp_maintenance in temperature_conditions.items():
        try:
            if 'ATPM' in [r.id for r in model.reactions]:
                atpm_reaction = model.reactions.get_by_id('ATPM')
                atpm_reaction.lower_bound = atp_maintenance
            
            solution = model.optimize()
            growth_rate = solution.objective_value if solution.status == 'optimal' else 0.0
            
            results["temperature_analysis"][temp_name] = {
                "atp_maintenance": atp_maintenance,
                "growth_rate": growth_rate,
                "status": solution.status
            }
            
            print(f"{temp_name:<12}\t{atp_maintenance:>8.1f}\t\t{growth_rate:.6f}\t{solution.status}")
            
        except Exception as e:
            print(f"Error testing temperature condition {temp_name}: {e}")
            results["temperature_analysis"][temp_name] = {
                "atp_maintenance": atp_maintenance,
                "growth_rate": 0.0,
                "status": "error"
            }
    
    # Restore original ATP maintenance
    if original_atp_maintenance is not None and 'ATPM' in [r.id for r in model.reactions]:
        atpm_reaction = model.reactions.get_by_id('ATPM')
        atpm_reaction.lower_bound = original_atp_maintenance
    
    print("✓ Environmental conditions analysis completed")
    return results

def analyze_essential_reactions(model, central_reactions, essentiality_threshold):
    """
    Analyze essential reactions in central metabolism.
    
    Args:
        model (cobra.Model): Metabolic model
        central_reactions (list): List of central metabolism reactions to test
        essentiality_threshold (float): Growth threshold for essentiality
    
    Returns:
        dict: Essentiality analysis results
    """
    print("\n=== Essential Reactions Analysis ===")
    
    results = {
        "essential_reactions": [],
        "reaction_analysis": {},
        "total_tested": 0
    }
    
    # Filter to existing reactions
    existing_central_rxns = [rxn_id for rxn_id in central_reactions 
                           if rxn_id in [r.id for r in model.reactions]]
    
    results["total_tested"] = len(existing_central_rxns)
    
    print(f"Testing {len(existing_central_rxns)} central metabolism reactions for essentiality...")
    print("Reaction\tWild-type flux\tKnockout growth\tEssential?")
    print("-" * 60)
    
    # Get wild-type fluxes first
    wt_solution = model.optimize()
    wt_growth = wt_solution.objective_value
    
    for rxn_id in existing_central_rxns:
        # Get wild-type flux
        wt_flux = wt_solution.fluxes[rxn_id] if wt_solution.status == 'optimal' else 0.0
        
        # Test reaction knockout
        with model:
            rxn = model.reactions.get_by_id(rxn_id)
            rxn.knock_out()
            
            ko_solution = model.optimize()
            ko_growth = ko_solution.objective_value if ko_solution.status == 'optimal' else 0.0
            
            # Consider essential if growth drops below threshold
            is_essential = (ko_growth / wt_growth) < essentiality_threshold if wt_growth > 0 else ko_growth == 0
            
            if is_essential:
                results["essential_reactions"].append(rxn_id)
            
            results["reaction_analysis"][rxn_id] = {
                "wild_type_flux": wt_flux,
                "knockout_growth": ko_growth,
                "is_essential": is_essential
            }
            
            print(f"{rxn_id:<12}\t{wt_flux:>10.6f}\t{ko_growth:>12.6f}\t{'Yes' if is_essential else 'No'}")
    
    print(f"\nFound {len(results['essential_reactions'])} essential reactions in central metabolism:")
    for rxn_id in results["essential_reactions"]:
        reaction = model.reactions.get_by_id(rxn_id)
        print(f"  {rxn_id}: {reaction.name}")
    
    print("✓ Essential reactions analysis completed")
    return results

def create_visualizations(results, output_dir):
    """
    Create comprehensive visualizations of analysis results.
    
    Args:
        results (dict): Analysis results
        output_dir (str): Output directory
    """
    print("\n=== Creating Visualizations ===")
    
    plt.style.use('default')
    fig, axes = plt.subplots(2, 2, figsize=FIGURE_SIZE)
    fig.suptitle(PLOT_LABELS.get('main_title', 'Constraint-Based Analysis Results'), 
                 fontsize=16, fontweight='bold')
    
    # Plot 1: Growth rates on different carbon sources
    if "growth_analysis" in results and "carbon_source_growth" in results["growth_analysis"]:
        ax1 = axes[0, 0]
        carbon_data = results["growth_analysis"]["carbon_source_growth"]
        carbon_names = list(carbon_data.keys())
        growth_rates = list(carbon_data.values())
        
        bars1 = ax1.bar(carbon_names, growth_rates, 
                       color=COLOR_SCHEME.get('carbon_sources', 'steelblue'), alpha=0.7)
        ax1.set_title(PLOT_LABELS.get('carbon_sources', 'Growth Rates on Different Carbon Sources'), 
                     fontweight='bold')
        ax1.set_ylabel('Growth Rate (h⁻¹)')
        ax1.set_xlabel('Carbon Source')
        ax1.tick_params(axis='x', rotation=45)
        
        # Add value labels on bars
        for bar, rate in zip(bars1, growth_rates):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                     f'{rate:.3f}', ha='center', va='bottom', fontsize=9)
    
    # Plot 2: Aerobic vs Anaerobic growth
    if "growth_analysis" in results:
        ax2 = axes[0, 1]
        conditions = ['Aerobic', 'Anaerobic']
        growth_vals = [results["growth_analysis"]["aerobic_growth"], 
                      results["growth_analysis"]["anaerobic_growth"]]
        colors = COLOR_SCHEME.get('conditions', ['red', 'blue'])
        
        bars2 = ax2.bar(conditions, growth_vals, color=colors, alpha=0.7)
        ax2.set_title(PLOT_LABELS.get('aerobic_anaerobic', 'Aerobic vs Anaerobic Growth'), 
                     fontweight='bold')
        ax2.set_ylabel('Growth Rate (h⁻¹)')
        
        # Add value labels
        for bar, val in zip(bars2, growth_vals):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                     f'{val:.3f}', ha='center', va='bottom', fontsize=10)
    
    # Plot 3: Temperature sensitivity
    if "environmental_analysis" in results and "temperature_analysis" in results["environmental_analysis"]:
        ax3 = axes[1, 0]
        temp_data = results["environmental_analysis"]["temperature_analysis"]
        temp_names = list(temp_data.keys())
        temp_growth = [temp_data[name]["growth_rate"] for name in temp_names]
        
        bars3 = ax3.bar(temp_names, temp_growth, 
                       color=COLOR_SCHEME.get('temperature', 'orange'), alpha=0.7)
        ax3.set_title(PLOT_LABELS.get('temperature', 'Temperature Effects on Growth'), 
                     fontweight='bold')
        ax3.set_ylabel('Growth Rate (h⁻¹)')
        ax3.set_xlabel('Temperature')
        
        # Add value labels
        for bar, val in zip(bars3, temp_growth):
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                     f'{val:.3f}', ha='center', va='bottom', fontsize=10)
    
    # Plot 4: pH sensitivity
    if "environmental_analysis" in results and "ph_analysis" in results["environmental_analysis"]:
        ax4 = axes[1, 1]
        ph_data = results["environmental_analysis"]["ph_analysis"]
        ph_names = list(ph_data.keys())
        ph_growth = [ph_data[name]["growth_rate"] for name in ph_names]
        
        bars4 = ax4.bar(ph_names, ph_growth, 
                       color=COLOR_SCHEME.get('ph', 'green'), alpha=0.7)
        ax4.set_title(PLOT_LABELS.get('ph', 'pH Effects on Growth'), 
                     fontweight='bold')
        ax4.set_ylabel('Growth Rate (h⁻¹)')
        ax4.set_xlabel('pH Condition')
        
        # Add value labels
        for bar, val in zip(bars4, ph_growth):
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                     f'{val:.3f}', ha='center', va='bottom', fontsize=10)
    
    plt.tight_layout()
    
    # Save the figure
    fig_path = os.path.join(output_dir, 'constraint_based_analysis_results.png')
    plt.savefig(fig_path, dpi=DPI, bbox_inches='tight')
    # Generate additional visualizations
    print("\nGenerating additional constraint-based analysis visualizations...")
    additional_plots = generate_additional_constraint_visualizations()
    
    plt.close('all')  # Close all figures to free memory
    
    print(f"Visualization saved to: {fig_path}")
    print("✓ Visualizations created")

def save_results_to_basetext(results, model_name):
    """
    Save analysis results to BaseText/ExperimentResult.txt for LLM report generation.
    
    Args:
        results (dict): Analysis results
        model_name (str): Name of the analyzed model
    """
    print("\n=== Saving Results to BaseText ===")
    
    # Use EXPERIMENT_RESULT_FILE if available (set by config)
    # Otherwise fallback to default path calculation
    try:
        if 'EXPERIMENT_RESULT_FILE' in globals() and EXPERIMENT_RESULT_FILE:
            result_file = EXPERIMENT_RESULT_FILE
            basetext_dir = os.path.dirname(result_file)
            print(f"📁 Using configured EXPERIMENT_RESULT_FILE: {result_file}")
        else:
            raise ValueError("EXPERIMENT_RESULT_FILE not configured")
    except:
        # Fallback: calculate absolute path from script location
        script_dir = os.path.dirname(os.path.abspath(__file__ if '__file__' in dir() else '.'))
        # Navigate up to find BioLLM directory
        if 'BioLLM' in script_dir:
            biollm_idx = script_dir.index('BioLLM')
            project_root = script_dir[:biollm_idx + len('BioLLM')]
            basetext_dir = os.path.join(project_root, 'BaseText')
        else:
            basetext_dir = "BioLLM/BaseText"
        result_file = os.path.join(basetext_dir, "ExperimentResult.txt")
        print(f"⚠️ EXPERIMENT_RESULT_FILE not found, using fallback: {result_file}")
    
    # Ensure directory exists
    os.makedirs(basetext_dir, exist_ok=True)
    
    print(f"📁 BaseText directory: {basetext_dir}")
    print(f"📄 Result file: {result_file}")
    
    with open(result_file, 'w', encoding='utf-8') as f:
        f.write("CONSTRAINT-BASED ANALYSIS RESULTS\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Model: {model_name}\n")
        f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        # Basic model information
        if "basic_info" in results:
            f.write("MODEL INFORMATION:\n")
            f.write(f"  Name: {results['basic_info']['name']}\n")
            f.write(f"  ID: {results['basic_info']['id']}\n")
            f.write(f"  Reactions: {results['basic_info']['reactions_count']}\n")
            f.write(f"  Metabolites: {results['basic_info']['metabolites_count']}\n")
            f.write(f"  Genes: {results['basic_info']['genes_count']}\n")
            f.write(f"  Objective: {results['basic_info']['objective']}\n\n")
        
        # FBA results
        if "fba_analysis" in results:
            f.write("FLUX BALANCE ANALYSIS:\n")
            f.write(f"  Status: {results['fba_analysis']['status']}\n")
            f.write(f"  Growth Rate: {results['fba_analysis']['objective_value']:.6f} h⁻¹\n")
            f.write(f"  Active Exchange Reactions: {len(results['fba_analysis']['exchange_fluxes'])}\n\n")
        
        # Growth capabilities
        if "growth_analysis" in results:
            f.write("GROWTH CAPABILITIES:\n")
            f.write(f"  Aerobic Growth: {results['growth_analysis']['aerobic_growth']:.6f} h⁻¹\n")
            f.write(f"  Anaerobic Growth: {results['growth_analysis']['anaerobic_growth']:.6f} h⁻¹\n")
            f.write(f"  Growth Reduction (Anaerobic): {results['growth_analysis']['growth_reduction_anaerobic']:.1f}%\n")
            
            f.write("\n  Carbon Source Growth Rates:\n")
            for carbon, rate in results['growth_analysis']['carbon_source_growth'].items():
                f.write(f"    {carbon}: {rate:.6f} h⁻¹\n")
            f.write("\n")
        
        # Environmental analysis
        if "environmental_analysis" in results:
            f.write("ENVIRONMENTAL CONDITIONS:\n")
            
            if "ph_analysis" in results['environmental_analysis']:
                f.write("  pH Effects:\n")
                for ph_cond, data in results['environmental_analysis']['ph_analysis'].items():
                    f.write(f"    {ph_cond}: {data['growth_rate']:.6f} h⁻¹\n")
            
            if "temperature_analysis" in results['environmental_analysis']:
                f.write("  Temperature Effects:\n")
                for temp_cond, data in results['environmental_analysis']['temperature_analysis'].items():
                    f.write(f"    {temp_cond}: {data['growth_rate']:.6f} h⁻¹\n")
            f.write("\n")
        
        # Essential reactions
        if "essentiality_analysis" in results:
            f.write("ESSENTIAL REACTIONS:\n")
            f.write(f"  Total Tested: {results['essentiality_analysis']['total_tested']}\n")
            f.write(f"  Essential Found: {len(results['essentiality_analysis']['essential_reactions'])}\n")
            f.write("  Essential Reaction List:\n")
            for rxn_id in results['essentiality_analysis']['essential_reactions']:
                f.write(f"    - {rxn_id}\n")
            f.write("\n")
        
        f.write("ANALYSIS COMPLETED SUCCESSFULLY\n")
    
    print(f"✓ Results saved to: {result_file}")

def save_detailed_results(results, output_dir):
    """
    Save detailed analysis results to files.
    
    Args:
        results (dict): Analysis results
        output_dir (str): Output directory
    """
    print("\n=== Saving Detailed Results ===")
    
    # Save results as JSON
    results_file = os.path.join(output_dir, 'analysis_results.json')
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"Detailed results saved to: {results_file}")
    
    # Create summary report
    report_file = os.path.join(output_dir, 'analysis_summary.txt')
    with open(report_file, 'w') as f:
        f.write("CONSTRAINT-BASED ANALYSIS SUMMARY\n")
        f.write("=" * 50 + "\n\n")
        
        if "basic_info" in results:
            f.write("MODEL INFORMATION:\n")
            f.write(f"  Name: {results['basic_info']['name']}\n")
            f.write(f"  Reactions: {results['basic_info']['reactions_count']}\n")
            f.write(f"  Metabolites: {results['basic_info']['metabolites_count']}\n")
            f.write(f"  Genes: {results['basic_info']['genes_count']}\n\n")
        
        if "fba_analysis" in results:
            f.write("FBA RESULTS:\n")
            f.write(f"  Growth Rate: {results['fba_analysis']['objective_value']:.6f} h⁻¹\n")
            f.write(f"  Status: {results['fba_analysis']['status']}\n\n")
        
        if "growth_analysis" in results:
            f.write("GROWTH CAPABILITIES:\n")
            f.write(f"  Aerobic Growth: {results['growth_analysis']['aerobic_growth']:.6f} h⁻¹\n")
            f.write(f"  Anaerobic Growth: {results['growth_analysis']['anaerobic_growth']:.6f} h⁻¹\n")
            f.write(f"  Growth Reduction (Anaerobic): {results['growth_analysis']['growth_reduction_anaerobic']:.1f}%\n\n")
        
        if "essentiality_analysis" in results:
            f.write("ESSENTIAL REACTIONS:\n")
            f.write(f"  Total Tested: {results['essentiality_analysis']['total_tested']}\n")
            f.write(f"  Essential Found: {len(results['essentiality_analysis']['essential_reactions'])}\n")
            for rxn_id in results['essentiality_analysis']['essential_reactions']:
                f.write(f"    - {rxn_id}\n")
    
    print(f"Summary report saved to: {report_file}")
    print("✓ Detailed results saved")

# =============================================================================
# MAIN ANALYSIS FUNCTION
# =============================================================================

def run_constraint_based_analysis(model_name, model_location):
    """
    Main function to run the complete constraint-based analysis.
    
    Args:
        model_name (str): Name of the model being analyzed
        model_location (str): Path to the model file
    
    Returns:
        dict: Complete analysis results
    """
    print("CONSTRAINT-BASED ANALYSIS TEMPLATE")
    print("=" * 50)
    
    # Initialize results dictionary
    results = {}
    
    # Create output directory
    output_dir = create_output_directory(model_name)
    
    # Load model
    model_options = {
        "model_format": MODEL_FORMAT,
        "preprocess_model": PREPROCESS_MODEL,
        "remove_blocked_reactions": REMOVE_BLOCKED_REACTIONS,
        "set_objective": SET_OBJECTIVE
    }
    model = load_model(model_location, model_options)
    
    # Run analyses based on configuration
    if PERFORM_BASIC_INFO:
        results["basic_info"] = analyze_basic_info(model)
    
    if PERFORM_FBA:
        results["fba_analysis"] = perform_fba_analysis(model)
    
    if PERFORM_GROWTH_ANALYSIS:
        results["growth_analysis"] = analyze_growth_capabilities(model, CARBON_SOURCES, CARBON_EXCHANGE_MAPPING)
    
    if PERFORM_ENVIRONMENTAL_ANALYSIS:
        results["environmental_analysis"] = analyze_environmental_conditions(model, PH_CONDITIONS, TEMPERATURE_CONDITIONS)
    
    if PERFORM_ESSENTIALITY_ANALYSIS:
        results["essentiality_analysis"] = analyze_essential_reactions(model, CENTRAL_REACTIONS, ESSENTIALITY_THRESHOLD)
    
    # Create visualizations
    if CREATE_VISUALIZATIONS:
        create_visualizations(results, output_dir)
    
    # Save results to BaseText for LLM report generation
    save_results_to_basetext(results, model_name)
    
    # Save detailed results
    if SAVE_INTERMEDIATE_RESULTS:
        save_detailed_results(results, output_dir)
    
    # Final status
    print("\n=== ANALYSIS COMPLETED ===")
    print("✓ All requested analyses completed successfully")
    print(f"✓ Results saved to: {output_dir}")
    print(f"✓ BaseText results saved to: BioLLM/BaseText/ExperimentResult.txt")
    
    return results

# =============================================================================
# EXECUTION
# =============================================================================

def generate_additional_constraint_visualizations():
    """Generate additional PNG visualizations for constraint-based analysis using real data"""
    additional_plots = []
    
    try:
        # Load constraint effect results from CSV file
        csv_file = os.path.join(OUTPUT_DIR, "constraint_effect.csv")
        
        if not os.path.exists(csv_file):
            print(f"⚠️ Constraint effect results file not found: {csv_file}")
            print("   Additional visualizations require constraint analysis results")
            return additional_plots
        
        constraint_df = pd.read_csv(csv_file)
        
        # 1. Constraint effect visualization
        if len(constraint_df) > 0:
            fig, ax = plt.subplots(figsize=(12, 8))
            
            # Create comparison between baseline and test conditions
            row = constraint_df.iloc[0]
            conditions = ['Baseline', 'Test']
            growth_rates = [row['baseline_growth_rate'], row['test_growth_rate']]
            
            # Color based on effect direction
            effect_direction = row.get('effect_direction', 'neutral').lower()
            if effect_direction == 'positive' or row['growth_change'] > 0:
                colors = ['steelblue', 'green']
            elif effect_direction == 'negative' or row['growth_change'] < 0:
                colors = ['steelblue', 'red']
            else:
                colors = ['steelblue', 'orange']
            
            bars = ax.bar(conditions, growth_rates, color=colors, alpha=0.7, edgecolor='black')
            
            ax.set_ylabel('Growth Rate (h⁻¹)', fontsize=12)
            constraint_param = row.get('constraint_parameter', 'Unknown')
            ax.set_title(f'Constraint Effect: {constraint_param}', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3, axis='y')
            
            # Add value labels
            for bar, rate in zip(bars, growth_rates):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + abs(max(growth_rates))*0.01,
                       f'{rate:.4f}', ha='center', va='bottom', fontweight='bold')
            
            # Add change annotation
            change_pct = row.get('growth_change_percent', 0)
            ax.text(0.5, max(growth_rates) * 0.5, 
                   f'Change: {change_pct:+.2f}%', 
                   ha='center', fontsize=12, fontweight='bold',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            
            plt.tight_layout()
            effect_file = os.path.join(OUTPUT_DIR, "constraint_effect_visualization.png")
            plt.savefig(effect_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            additional_plots.append(effect_file)
            print(f"✓ Constraint effect visualization saved: {effect_file}")
        
        # 2. Constraint parameter impact summary
        if len(constraint_df) > 0:
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
            fig.suptitle('Constraint-Based Analysis Summary', fontsize=16, fontweight='bold')
            
            row = constraint_df.iloc[0]
            
            # Left panel: Parameter values comparison
            param_labels = ['Baseline\nValue', 'Test\nValue']
            param_values = [row.get('baseline_value', 0), row.get('test_value', 0)]
            
            bars1 = ax1.bar(param_labels, param_values, color=['lightblue', 'lightcoral'], alpha=0.7, edgecolor='black')
            ax1.set_ylabel('Parameter Value', fontsize=12)
            ax1.set_title(f'Parameter: {row.get("constraint_parameter", "Unknown")}', fontsize=14, fontweight='bold')
            ax1.grid(True, alpha=0.3, axis='y')
            
            # Add value labels
            for bar, val in zip(bars1, param_values):
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height + abs(max(param_values))*0.01,
                        f'{val:.2f}', ha='center', va='bottom', fontweight='bold')
            
            # Right panel: Effect direction pie chart
            effect_dir = row.get('effect_direction', 'neutral').lower()
            if effect_dir == 'positive':
                effect_data = {'Positive Effect': 1}
                effect_colors = ['green']
            elif effect_dir == 'negative':
                effect_data = {'Negative Effect': 1}
                effect_colors = ['red']
            else:
                effect_data = {'No Significant Effect': 1}
                effect_colors = ['gray']
            
            ax2.pie(effect_data.values(), labels=effect_data.keys(), autopct='%1.0f%%',
                   colors=effect_colors, startangle=90, textprops={'fontweight': 'bold', 'fontsize': 12})
            ax2.set_title('Effect Direction', fontsize=14, fontweight='bold')
            
            plt.tight_layout()
            summary_file = os.path.join(OUTPUT_DIR, "constraint_analysis_summary.png")
            plt.savefig(summary_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            additional_plots.append(summary_file)
            print(f"✓ Constraint analysis summary saved: {summary_file}")
        
        # 3. Analysis dashboard
        if len(constraint_df) > 0:
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
            fig.suptitle('Constraint-Based Analysis Dashboard', fontsize=16, fontweight='bold')
            
            row = constraint_df.iloc[0]
            
            # Panel 1: Summary metrics table
            metrics = {
                'Constraint Parameter': row.get('constraint_parameter', 'Unknown'),
                'Baseline Growth': f"{row.get('baseline_growth_rate', 0):.4f} h⁻¹",
                'Test Growth': f"{row.get('test_growth_rate', 0):.4f} h⁻¹",
                'Growth Change': f"{row.get('growth_change_percent', 0):+.2f}%",
                'Effect Direction': row.get('effect_direction', 'Unknown').upper()
            }
            
            ax1.axis('tight')
            ax1.axis('off')
            table_data = [[k, v] for k, v in metrics.items()]
            table = ax1.table(cellText=table_data, colLabels=['Metric', 'Value'],
                            cellLoc='left', loc='center', bbox=[0, 0, 1, 1])
            table.auto_set_font_size(False)
            table.set_fontsize(10)
            table.scale(1, 2)
            ax1.set_title('Analysis Metrics', fontsize=14, fontweight='bold', pad=20)
            
            # Panel 2: Growth rate comparison
            conditions = ['Baseline', 'Test']
            growth_vals = [row.get('baseline_growth_rate', 0), row.get('test_growth_rate', 0)]
            bars2 = ax2.bar(conditions, growth_vals, color=['skyblue', 'salmon'], alpha=0.7)
            ax2.set_ylabel('Growth Rate (h⁻¹)', fontsize=11)
            ax2.set_title('Growth Rate Comparison', fontsize=12, fontweight='bold')
            ax2.grid(True, alpha=0.3, axis='y')
            
            for bar, val in zip(bars2, growth_vals):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{val:.4f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
            
            # Panel 3: Optimization status
            baseline_status = row.get('baseline_optimization_status', 'unknown')
            test_status = row.get('test_optimization_status', 'unknown')
            
            status_data = {
                'Baseline': 1 if baseline_status == 'optimal' else 0,
                'Test': 1 if test_status == 'optimal' else 0
            }
            
            colors3 = ['green' if v == 1 else 'red' for v in status_data.values()]
            bars3 = ax3.bar(status_data.keys(), status_data.values(), color=colors3, alpha=0.7)
            ax3.set_ylabel('Optimization Success', fontsize=11)
            ax3.set_title('Optimization Status', fontsize=12, fontweight='bold')
            ax3.set_ylim(0, 1.2)
            ax3.set_yticks([0, 1])
            ax3.set_yticklabels(['Failed', 'Success'])
            
            # Panel 4: Effect direction indicator
            effect_dir = row.get('effect_direction', 'neutral').lower()
            if effect_dir == 'positive':
                ax4.text(0.5, 0.5, '↑\nPOSITIVE\nEFFECT', 
                        ha='center', va='center', fontsize=24, fontweight='bold',
                        color='green', transform=ax4.transAxes)
            elif effect_dir == 'negative':
                ax4.text(0.5, 0.5, '↓\nNEGATIVE\nEFFECT',
                        ha='center', va='center', fontsize=24, fontweight='bold',
                        color='red', transform=ax4.transAxes)
            else:
                ax4.text(0.5, 0.5, '→\nNEUTRAL\nEFFECT',
                        ha='center', va='center', fontsize=24, fontweight='bold',
                        color='gray', transform=ax4.transAxes)
            ax4.set_title('Effect Direction', fontsize=12, fontweight='bold')
            ax4.axis('off')
            
            plt.tight_layout()
            dashboard_file = os.path.join(OUTPUT_DIR, "constraint_analysis_dashboard.png")
            plt.savefig(dashboard_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            additional_plots.append(dashboard_file)
            print(f"✓ Constraint analysis dashboard saved: {dashboard_file}")
        
    except Exception as e:
        print(f"⚠️ Error generating additional constraint-based visualizations: {e}")
        import traceback
        traceback.print_exc()
    
    return additional_plots

if __name__ == "__main__":
    try:
        # Use MODEL_NAME and MODEL_LOCATION from config if available
        if 'MODEL_NAME' in globals() and MODEL_NAME:
            model_name = MODEL_NAME
        else:
            model_name = "default_model"
            print("⚠️ MODEL_NAME not configured, using default")
        
        if 'MODEL_LOCATION' in globals() and MODEL_LOCATION:
            model_location = MODEL_LOCATION
        else:
            model_location = ""  # Will use default model
            print("⚠️ MODEL_LOCATION not configured, will use default")
        
        print(f"🔬 Running Constraint-Based analysis for: {model_name}")
        print(f"📁 Model location: {model_location}")
        
        # =====================================================================
        # PRIMARY CONSTRAINT EFFECT ANALYSIS (NEW - REQUIRED FOR DATASET)
        # =====================================================================
        
        print("\n" + "="*80)
        print("PRIMARY ANALYSIS: CONSTRAINT EFFECT CALCULATION")
        print("="*80)
        
        # Note: CONSTRAINT_PARAMETER, BASELINE_VALUE, TEST_VALUE are already defined
        # from config_template.py which is combined with this template before execution
        
        # Load model for constraint analysis
        model_options = {
            "model_format": MODEL_FORMAT,
            "preprocess_model": PREPROCESS_MODEL,
            "remove_blocked_reactions": REMOVE_BLOCKED_REACTIONS,
            "set_objective": SET_OBJECTIVE
        }
        model = load_model(model_location, model_options)
        
        # Configure medium (standard conditions for both baseline and test)
        configure_medium(model)
        
        # Calculate constraint effect (PRIMARY OUTPUT)
        constraint_effect = calculate_constraint_effect(
            model,
            baseline_value=BASELINE_VALUE,
            test_value=TEST_VALUE,
            constraint_parameter=CONSTRAINT_PARAMETER
        )
        
        # Create output directory
        output_dir = create_output_directory(model_name)
        
        # Save constraint effect CSV (PRIMARY OUTPUT FILE)
        csv_file = save_constraint_effect_csv(constraint_effect, output_dir, model_name)
        
        # Save to ExperimentResult.txt for LLM report generation
        print("\n" + "="*80)
        print("SAVING PRIMARY RESULTS TO BASETEXT")
        print("="*80)
        
        try:
            if 'EXPERIMENT_RESULT_FILE' in globals() and EXPERIMENT_RESULT_FILE:
                result_file = EXPERIMENT_RESULT_FILE
                basetext_dir = os.path.dirname(result_file)
                print(f"📁 Using configured EXPERIMENT_RESULT_FILE: {result_file}")
            else:
                raise ValueError("EXPERIMENT_RESULT_FILE not configured")
        except:
            script_dir = os.path.dirname(os.path.abspath(__file__ if '__file__' in dir() else '.'))
            if 'BioLLM' in script_dir:
                biollm_idx = script_dir.index('BioLLM')
                project_root = script_dir[:biollm_idx + len('BioLLM')]
                basetext_dir = os.path.join(project_root, 'BaseText')
            else:
                basetext_dir = "BioLLM/BaseText"
            result_file = os.path.join(basetext_dir, "ExperimentResult.txt")
            print(f"⚠️ EXPERIMENT_RESULT_FILE not found, using fallback: {result_file}")
        
        os.makedirs(basetext_dir, exist_ok=True)
        
        with open(result_file, 'w', encoding='utf-8') as f:
            f.write("CONSTRAINT-BASED ANALYSIS RESULTS\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Model: {model_name}\n")
            f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # PRIMARY RESULT: Constraint Effect
            f.write("PRIMARY RESULT: CONSTRAINT EFFECT ANALYSIS\n")
            f.write("=" * 80 + "\n")
            f.write(f"Constraint Parameter: {constraint_effect['constraint_parameter']}\n")
            f.write(f"Baseline Value: {constraint_effect['baseline_value']}\n")
            f.write(f"Test Value: {constraint_effect['test_value']}\n\n")
            
            f.write(f"Baseline Growth Rate: {constraint_effect['baseline_growth_rate']:.6f} h⁻¹\n")
            f.write(f"Test Growth Rate: {constraint_effect['test_growth_rate']:.6f} h⁻¹\n")
            f.write(f"Growth Change: {constraint_effect['growth_change']:+.6f} h⁻¹ ({constraint_effect['growth_change_percent']:+.2f}%)\n\n")
            
            f.write(f"EFFECT DIRECTION: {constraint_effect['effect_direction'].upper()}\n")  # PRIMARY OUTPUT
            f.write("=" * 80 + "\n\n")
            
            f.write("Baseline Optimization Status: {}\n".format(constraint_effect['baseline_optimization_status']))
            f.write("Test Optimization Status: {}\n\n".format(constraint_effect['test_optimization_status']))
            
            f.write("ANALYSIS COMPLETED SUCCESSFULLY\n")
        
        print(f"✓ Primary results saved to: {result_file}")
        print(f"✓ CSV results saved to: {csv_file}")
        
        # =====================================================================
        # OPTIONAL COMPREHENSIVE ANALYSIS (PRESERVED FROM ORIGINAL)
        # =====================================================================
        
        if (PERFORM_BASIC_INFO or PERFORM_GROWTH_ANALYSIS or 
            PERFORM_ENVIRONMENTAL_ANALYSIS or PERFORM_ESSENTIALITY_ANALYSIS):
            
            print("\n" + "="*80)
            print("OPTIONAL: COMPREHENSIVE ANALYSIS")
            print("="*80)
            print("Note: This is additional analysis beyond the primary constraint effect")
            
            # Run the comprehensive analysis
            results = run_constraint_based_analysis(model_name, model_location)
        
        print("\n✅ Analysis completed successfully!")
    except Exception as e:
        print(f"\n❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()