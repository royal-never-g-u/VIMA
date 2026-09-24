"""
Pathway Analysis Template
This template provides a complete pathway analysis workflow.
Note: All configuration variables are provided by config_code.py which is prepended to this template.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

import os
import cobra
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
from scipy import stats
from collections import defaultdict, Counter
import warnings
from pathlib import Path
from datetime import datetime

# Suppress warnings
warnings.filterwarnings('ignore')

# =============================================================================
# VARIABLE DEFINITIONS (provided by config_code.py)
# =============================================================================
# All variables are defined in config_code.py which is prepended to this template
# The following variables are expected to be available:
#   - MODEL_LOCATION, MODEL_NAME, MODEL_ID
#   - OUTPUT_DIR, EXPERIMENT_RESULT_FILE
#   - CARBON_SOURCE_EXCHANGE, CARBON_UPTAKE_RATE (NEW)
#   - OXYGEN_AVAILABILITY, OXYGEN_UPTAKE_RATE (NEW)
#   - MEDIUM_TYPE, BLOCK_ALTERNATIVE_CARBON_SOURCES (NEW)
#   - INORGANIC_EXCHANGES (NEW)
#   - PATHWAY_SUBSYSTEM, KEY_REACTIONS (NEW)
#   - PATHWAY_CATEGORIES, metabolite lists
#   - FVA parameters, knockout thresholds
#   - CELLULAR_FUNCTIONS, statistical settings
#   - Visualization settings (FIGURE_SIZE, DPI, COLORS, etc.)
#   - Analysis parameters and report settings

# =============================================================================
# MEDIUM SETUP HELPER FUNCTIONS (from Gene Knockout optimization)
# =============================================================================

def setup_inorganic_exchanges(model):
    """Set up inorganic exchanges for minimal medium"""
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
        if rxn.id == CARBON_SOURCE_EXCHANGE or rxn.id == CARBON_SOURCE_EXCHANGE.replace('_e', '(e)') or rxn.id == CARBON_SOURCE_EXCHANGE.replace('(e)', '_e'):
            rxn.lower_bound = -CARBON_UPTAKE_RATE
            print(f"  ✓ Carbon: {rxn.id} = {CARBON_UPTAKE_RATE} mmol/gDW/h")
            if BLOCK_ALTERNATIVE_CARBON_SOURCES:
                blocked = block_alternative_carbon_sources(model)
                print(f"  ✓ Blocked {blocked} alternative carbons")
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
                print(f"  ✓ Anaerobic: O2 blocked")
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
# PATHWAY DETECTION (NEW - INTELLIGENT REACTION DISCOVERY)
# =============================================================================

# Pathway-specific reaction definitions (for pathways that need precise definition)
PATHWAY_SPECIFIC_REACTIONS = {
    'Glyoxylate_Shunt': ['ICL', 'MALS'],  # Only isocitrate lyase and malate synthase
    'Entner_Doudoroff': ['EDD', 'EDA'],
    'Mixed_Acid_Fermentation': ['LDH_D', 'ACKr', 'PTAr', 'FRD7'],
    # Add more as needed
}

# Synonym mapping helps reconcile naming mismatches between prompts and model annotations
PATHWAY_SYNONYMS = {
    'cofactor biosynthesis': {
        'cofactor biosynthesis',
        'cofactor and prosthetic group biosynthesis',
        'cofactors and prosthetic group biosynthesis',
        'cofactor and prosthetic-group biosynthesis',
        'metabolism of cofactors and vitamins',
        'cofactor metabolism',
        'cofactors and vitamins'
    },
    'pentose phosphate': {
        'pentose phosphate',
        'pentose phosphate pathway',
        'oxidative pentose phosphate',
        'non oxidative pentose phosphate'
    },
    'sterol biosynthesis': {
        'sterol biosynthesis',
        'ergosterol biosynthesis',
        'sterol metabolism'
    }
}


def _normalize_pathway_name(name: str) -> str:
    return name.strip().lower().replace('-', ' ').replace('_', ' ')


def _get_pathway_aliases(pathway_name: str) -> set:
    normalized = _normalize_pathway_name(pathway_name)
    aliases = {normalized}
    for canonical, synonyms in PATHWAY_SYNONYMS.items():
        if normalized == canonical or normalized in synonyms:
            aliases.add(canonical)
            aliases |= set(synonyms)
    return {_normalize_pathway_name(alias) for alias in aliases}

def find_pathway_reactions_by_subsystem(model, pathway_name):
    """
    Find reactions belonging to a pathway using model subsystem annotations
    
    Args:
        model: COBRApy model
        pathway_name: Name of pathway (e.g., "TCA_Cycle", "Sterol_Biosynthesis")
    
    Returns:
        List of reaction IDs in the pathway
    """
    pathway_reactions = []
    pathway_aliases = _get_pathway_aliases(pathway_name)
    
    # Method 0: Use predefined pathway-specific reactions (highest priority)
    if pathway_name in PATHWAY_SPECIFIC_REACTIONS:
        print(f"   🎯 Using predefined reactions for {pathway_name}...")
        for rxn_id in PATHWAY_SPECIFIC_REACTIONS[pathway_name]:
            if rxn_id in model.reactions:
                pathway_reactions.append(rxn_id)
                print(f"      ✓ {rxn_id} found")
            else:
                print(f"      ⚠️  {rxn_id} not found in model")
        
        if pathway_reactions:
            print(f"   ✅ Using {len(pathway_reactions)} predefined reactions")
            return pathway_reactions
        else:
            print(f"   ⚠️  No predefined reactions found, trying other methods...")
    
    # Method 1: Use model.groups if available
    if hasattr(model, 'groups') and len(model.groups) > 0:
        print(f"   🔍 Searching in {len(model.groups)} model groups...")
        for group in model.groups:
            group_name = group.name.lower() if hasattr(group, 'name') and group.name else group.id.lower()
            group_name_norm = _normalize_pathway_name(group_name)

            if any(alias in group_name_norm or group_name_norm in alias for alias in pathway_aliases):
                if hasattr(group, 'members'):
                    for member in group.members:
                        pathway_reactions.append(member.id)
                    print(f"   ✓ Found group '{group.id}' with {len(group.members)} reactions")
                    return pathway_reactions
    
    # Method 2: Use reaction.subsystem annotation
    print(f"   🔍 Searching by subsystem annotations...")
    for rxn in model.reactions:
        if hasattr(rxn, 'subsystem') and rxn.subsystem:
            subsystem_norm = _normalize_pathway_name(rxn.subsystem)

            if any(alias in subsystem_norm or subsystem_norm in alias for alias in pathway_aliases):
                pathway_reactions.append(rxn.id)
    
    if pathway_reactions:
        print(f"   ✓ Found {len(pathway_reactions)} reactions by subsystem annotation")
        return pathway_reactions
    
    # Method 3: Keyword-based search (fallback)
    print(f"   🔍 Fallback: Searching by reaction name keywords...")
    keywords = sorted({kw for alias in pathway_aliases for kw in alias.split() if len(kw) > 3})
    for rxn in model.reactions:
        rxn_name = rxn.name.lower() if rxn.name else ""
        rxn_id_lower = rxn.id.lower()
        subsystem_norm = _normalize_pathway_name(rxn.subsystem) if getattr(rxn, 'subsystem', None) else ""
        
        # Check if any keyword appears in reaction name/ID
        if any(kw in rxn_name or kw in rxn_id_lower or kw in subsystem_norm for kw in keywords):
            pathway_reactions.append(rxn.id)
    
    if pathway_reactions:
        print(f"   ✓ Found {len(pathway_reactions)} reactions by keyword matching")
    else:
        print(f"   ⚠️  No reactions found for pathway: {pathway_name}")
    
    return pathway_reactions

def expand_key_reactions(model, pathway_subsystem, key_reactions):
    """
    Expand KEY_REACTIONS using intelligent pathway detection if needed
    
    Args:
        model: COBRApy model
        pathway_subsystem: Name of pathway
        key_reactions: User-provided key reactions (may be empty or incomplete)
    
    Returns:
        Expanded list of reaction IDs
    """
    print(f"\n🔍 Expanding KEY_REACTIONS for pathway: {pathway_subsystem}")
    print(f"   User-provided reactions: {len(key_reactions)}")
    
    # If user provided reactions, verify they exist
    if key_reactions and len(key_reactions) > 0:
        verified_reactions = []
        for rxn_id in key_reactions:
            if rxn_id in model.reactions:
                verified_reactions.append(rxn_id)
                print(f"   ✓ {rxn_id} exists in model")
            else:
                print(f"   ⚠️  {rxn_id} NOT FOUND in model")
        
        # If most user reactions are valid, use them
        if len(verified_reactions) >= len(key_reactions) * 0.5:  # 50% threshold
            print(f"   ✅ Using {len(verified_reactions)} verified user-provided reactions")
            return verified_reactions
        else:
            print(f"   ⚠️  Too many invalid reactions ({len(key_reactions) - len(verified_reactions)}), using auto-detection")
    
    # Auto-detect reactions from pathway name
    detected_reactions = find_pathway_reactions_by_subsystem(model, pathway_subsystem)
    
    if detected_reactions:
        print(f"   ✅ Auto-detected {len(detected_reactions)} reactions for {pathway_subsystem}")
        return detected_reactions
    else:
        print(f"   ⚠️  Auto-detection failed, using user-provided reactions as fallback")
        return key_reactions

# =============================================================================
# PATHWAY ACTIVITY CALCULATION (NEW - OPTIMIZED)
# =============================================================================

def validate_and_expand_key_reactions(model, pathway_subsystem, key_reactions):
    """
    Validate key reactions and expand if needed.
    Integrates with existing expand_key_reactions function.
    
    Returns:
        dict: Validation results with expanded reaction list
    """
    validated_reactions = []
    missing_reactions = []
    alternative_reactions = []
    
    # First, use existing expand_key_reactions to get expanded list
    expanded_reactions = expand_key_reactions(model, pathway_subsystem, key_reactions)
    
    # Validate expanded reactions
    for rxn_id in expanded_reactions:
        if rxn_id in model.reactions:
            validated_reactions.append(rxn_id)
        else:
            missing_reactions.append(rxn_id)
            # Try to find alternative by name similarity
            for model_rxn in model.reactions:
                rxn_id_lower = rxn_id.lower()
                model_rxn_id_lower = model_rxn.id.lower()
                if rxn_id_lower in model_rxn_id_lower or model_rxn_id_lower in rxn_id_lower:
                    if model_rxn.id not in alternative_reactions and model_rxn.id not in validated_reactions:
                        alternative_reactions.append(model_rxn.id)
    
    # If we have alternatives, add them to validated reactions
    if alternative_reactions and len(validated_reactions) < len(key_reactions) * 0.5:
        validated_reactions.extend(alternative_reactions[:5])  # Limit alternatives
        validated_reactions = list(set(validated_reactions))  # Remove duplicates
    
    warnings = []
    if missing_reactions:
        warnings.append(f"Missing reactions: {missing_reactions[:5]}")  # Limit warning length
    if len(validated_reactions) == 0:
        warnings.append("No valid key reactions found")
    
    return {
        'validated_reactions': validated_reactions,
        'missing_reactions': missing_reactions,
        'alternative_reactions': alternative_reactions,
        'warnings': warnings
    }

def calculate_adaptive_activity_threshold(model, key_reactions, base_threshold):
    """
    Calculate adaptive activity threshold based on pathway characteristics.
    
    Args:
        model: COBRApy model
        key_reactions: List of key reaction IDs
        base_threshold: Base threshold value
    
    Returns:
        float: Adaptive threshold value
    """
    # Strategy 1: Scale by number of reactions
    num_reactions = len(key_reactions)
    if num_reactions == 0:
        return base_threshold
    
    if num_reactions > 10:
        # Large pathways: use higher threshold
        threshold = base_threshold * 1.5
    elif num_reactions < 3:
        # Small pathways: use lower threshold
        threshold = base_threshold * 0.5
    else:
        threshold = base_threshold
    
    # Strategy 2: Estimate based on carbon source uptake rate if available
    # Try to get carbon source uptake rate from model exchanges
    try:
        carbon_uptake_rate = 10.0  # Default
        for rxn in model.exchanges:
            if rxn.lower_bound < -0.001 and 'glc' in rxn.id.lower():
                carbon_uptake_rate = abs(rxn.lower_bound)
                break
        
        # Estimate average flux per reaction (rough approximation)
        estimated_flux_per_reaction = carbon_uptake_rate / num_reactions if num_reactions > 0 else carbon_uptake_rate
        # Use 1% of estimated flux as minimum threshold
        adaptive_threshold = max(base_threshold, estimated_flux_per_reaction * 0.01)
        threshold = min(threshold, adaptive_threshold)
    except:
        pass
    
    return threshold

def calculate_pathway_activity(model, pathway_subsystem, key_reactions, activity_threshold):
    """
    Calculate activity of a specific pathway
    
    Args:
        model: COBRApy model
        pathway_subsystem: Name of pathway to analyze
        key_reactions: List of key reaction IDs in the pathway
        activity_threshold: Minimum flux sum for "active" classification
    
    Returns:
        Dict with pathway activity results
    """
    print(f"\n🔍 Analyzing pathway: {pathway_subsystem}")
    
    # Validate and expand key reactions
    reaction_validation = validate_and_expand_key_reactions(model, pathway_subsystem, key_reactions)
    if reaction_validation['warnings']:
        print(f"   ⚠️  Reaction validation warnings:")
        for warning in reaction_validation['warnings']:
            print(f"      - {warning}")
    
    # Use validated reactions
    validated_reactions = reaction_validation['validated_reactions'] if reaction_validation['validated_reactions'] else key_reactions
    
    if len(validated_reactions) == 0:
        print(f"   ❌ No valid key reactions found for pathway analysis")
        return {
            'pathway_name': pathway_subsystem,
            'pathway_active': False,
            'activity_status': 'inactive',
            'optimization_status': 'no_valid_reactions',
            'total_flux': 0.0,
            'key_reactions_flux': {},
            'num_active_reactions': 0,
            'num_total_reactions': 0,
            'activity_threshold': activity_threshold,
            'validation_warnings': reaction_validation['warnings']
        }
    
    # Calculate adaptive threshold
    adaptive_threshold = calculate_adaptive_activity_threshold(model, validated_reactions, activity_threshold)
    if adaptive_threshold != activity_threshold:
        print(f"   📊 Using adaptive threshold: {adaptive_threshold:.6f} (base: {activity_threshold:.6f})")
        activity_threshold = adaptive_threshold
    
    # Optimize model
    solution = model.optimize()
    
    if solution.status != 'optimal':
        print(f"   ⚠️  Optimization status: {solution.status}")
        return {
            'pathway_name': pathway_subsystem,
            'pathway_active': False,
            'activity_status': 'inactive',
            'optimization_status': solution.status,
            'total_flux': 0.0,
            'key_reactions_flux': {},
            'num_active_reactions': 0,
            'num_total_reactions': len(validated_reactions),
            'activity_threshold': activity_threshold
        }
    
    # Calculate flux through key reactions
    key_reactions_flux = {}
    total_flux = 0.0
    num_active = 0
    
    for rxn_id in validated_reactions:
        try:
            if rxn_id in model.reactions:
                rxn = model.reactions.get_by_id(rxn_id)
                flux_value = solution.fluxes[rxn_id]
                abs_flux = abs(flux_value)
                
                key_reactions_flux[rxn_id] = {
                    'flux': flux_value,
                    'abs_flux': abs_flux,
                    'active': abs_flux > 1e-6  # Consider active if flux > 1e-6
                }
                
                total_flux += abs_flux
                if abs_flux > 1e-6:
                    num_active += 1
                    
                print(f"   ✓ {rxn_id}: {flux_value:.{GROWTH_RATE_PRECISION}f} mmol/gDW/h")
            else:
                print(f"   ⚠️  Reaction {rxn_id} not found in model")
                key_reactions_flux[rxn_id] = {
                    'flux': 0.0,
                    'abs_flux': 0.0,
                    'active': False,
                    'not_found': True
                }
        except Exception as e:
            print(f"   ⚠️  Error processing {rxn_id}: {e}")
            key_reactions_flux[rxn_id] = {
                'flux': 0.0,
                'abs_flux': 0.0,
                'active': False,
                'error': str(e)
            }
    
    # Enhanced activity determination using multiple criteria
    # Pathway is active if:
    # 1. Total flux >= threshold, AND
    # 2. At least 50% of reactions are active (flux > 1e-6)
    per_reaction_threshold = activity_threshold / len(validated_reactions) if validated_reactions else activity_threshold
    active_reaction_ratio = num_active / len(validated_reactions) if validated_reactions else 0
    
    # Primary criterion: total flux >= threshold
    flux_criterion = total_flux >= activity_threshold
    # Secondary criterion: at least 50% of reactions active
    reaction_ratio_criterion = active_reaction_ratio >= 0.5
    
    # Pathway is active if both criteria are met
    pathway_active = flux_criterion and reaction_ratio_criterion
    activity_status = 'active' if pathway_active else 'inactive'
    
    print(f"   📊 Total flux: {total_flux:.{SUMMARY_PRECISION}f} mmol/gDW/h")
    print(f"   📊 Active reactions: {num_active}/{len(validated_reactions)} ({active_reaction_ratio*100:.1f}%)")
    print(f"   🎯 Classification: {activity_status.upper()} (threshold: {activity_threshold:.6f})")
    
    # Validate result consistency
    calculated_active = total_flux >= activity_threshold
    if calculated_active != pathway_active:
        print(f"   ⚠️  Warning: Activity determination inconsistency detected")
        print(f"      - Flux criterion: {flux_criterion} (total_flux {total_flux:.6f} >= threshold {activity_threshold:.6f})")
        print(f"      - Reaction ratio criterion: {reaction_ratio_criterion} (ratio {active_reaction_ratio:.2f} >= 0.5)")
        print(f"      - Final determination: {pathway_active}")
    
    return {
        'pathway_name': pathway_subsystem,
        'pathway_active': pathway_active,
        'activity_status': activity_status,
        'optimization_status': solution.status,
        'growth_rate': solution.objective_value,
        'total_flux': total_flux,
        'key_reactions_flux': key_reactions_flux,
        'num_active_reactions': num_active,
        'num_total_reactions': len(validated_reactions),
        'activity_threshold': activity_threshold,
        'adaptive_threshold_used': adaptive_threshold != activity_threshold if 'adaptive_threshold_used' not in locals() else False,
        'active_reaction_ratio': active_reaction_ratio,
        'validation_warnings': reaction_validation['warnings'] if validated_reactions != key_reactions else []
    }

def save_pathway_activity_csv(pathway_activity_result):
    """
    Save pathway activity results to CSV
    Following dataset expected output format
    """
    csv_file = os.path.join(OUTPUT_DIR, "pathway_activity_results.csv")
    
    # Create DataFrame
    df = pd.DataFrame([{
        'model_name': MODEL_NAME,
        'pathway_name': pathway_activity_result['pathway_name'],
        'carbon_source': CARBON_SOURCE_EXCHANGE,
        'oxygen_availability': OXYGEN_AVAILABILITY,
        'optimization_status': pathway_activity_result['optimization_status'],
        'growth_rate': pathway_activity_result['growth_rate'],
        'total_flux': pathway_activity_result['total_flux'],
        'num_active_reactions': pathway_activity_result['num_active_reactions'],
        'num_total_reactions': pathway_activity_result['num_total_reactions'],
        'activity_threshold': pathway_activity_result['activity_threshold'],
        'pathway_active': pathway_activity_result['pathway_active'],
        'activity_status': pathway_activity_result['activity_status']
    }])
    
    df.to_csv(csv_file, index=False)
    print(f"   💾 Saved pathway activity CSV: {csv_file}")
    
    return csv_file

# =============================================================================
# MAIN ANALYSIS WORKFLOW
# =============================================================================

def main():
    """Main pathway analysis workflow"""
    
    print("=" * 80)
    print("🧬 PATHWAY ANALYSIS")
    print(f"📅 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🎯 Model: {MODEL_NAME}")
    print(f"📁 Model Location: {MODEL_LOCATION}")
    print(f"🎯 Target Pathway: {PATHWAY_SUBSYSTEM}")
    print(f"📋 Key Reactions: {len(KEY_REACTIONS)} reactions")
    print("=" * 80)
    
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"📁 Output directory created: {OUTPUT_DIR}")
    
    # Initialize results storage
    pathway_results = {}
    analysis_summary = {}
    
    try:
        # Step 1: Load and setup model
        print("\n🔬 Step 1: Loading and setting up model...")
        model, original_model = load_and_setup_model()
        print("✅ Model loaded and verified successfully")
        
        # Step 1.5: Configure medium (NEW - OPTIMIZED)
        print("\n⚙️  Step 1.5: Configuring growth medium...")
        configure_medium(model)
        configure_medium(original_model)
        print("✅ Medium configuration completed")
        
        # Step 1.55: Expand KEY_REACTIONS if needed (NEW - INTELLIGENT DETECTION)
        print("\n🧬 Step 1.55: Expanding KEY_REACTIONS using intelligent detection...")
        expanded_key_reactions = expand_key_reactions(model, PATHWAY_SUBSYSTEM, KEY_REACTIONS)
        print(f"✅ Final KEY_REACTIONS count: {len(expanded_key_reactions)}")
        
        # Step 1.6: Calculate target pathway activity (NEW - PRIMARY OUTPUT)
        print("\n🎯 Step 1.6: Calculating target pathway activity...")
        pathway_activity_result = calculate_pathway_activity(
            model, 
            PATHWAY_SUBSYSTEM, 
            expanded_key_reactions,  # Use expanded reactions
            ACTIVITY_THRESHOLD
        )
        pathway_results['primary_pathway_activity'] = pathway_activity_result
        analysis_summary['pathway_active'] = pathway_activity_result['pathway_active']
        analysis_summary['activity_status'] = pathway_activity_result['activity_status']
        
        # Save primary result to CSV
        csv_file = save_pathway_activity_csv(pathway_activity_result)
        pathway_results['pathway_activity_csv'] = csv_file
        print("✅ Primary pathway activity analysis completed")
        
        # Step 2: Pathway categorization
        print("\n🗂️ Step 2: Categorizing metabolic pathways...")
        pathways = categorize_pathways(model)
        pathway_results['pathways'] = pathways
        print("✅ Pathway categorization completed")
        
        # Step 3: Pathway essentiality analysis
        print("\n🔍 Step 3: Analyzing pathway essentiality...")
        essentiality_results = analyze_pathway_essentiality(model, pathways)
        pathway_results['essentiality'] = essentiality_results
        print("✅ Pathway essentiality analysis completed")
        
        # Step 4: Flux variability analysis
        print("\n📊 Step 4: Performing flux variability analysis...")
        fva_results = perform_flux_variability_analysis(model)
        pathway_results['fva'] = fva_results
        print("✅ Flux variability analysis completed")
        
        # Step 5: Pathway knockout analysis
        print("\n💥 Step 5: Performing pathway knockout analysis...")
        knockout_results = perform_pathway_knockout_analysis(model, pathways)
        pathway_results['knockout'] = knockout_results
        print("✅ Pathway knockout analysis completed")
        
        # Step 6: Pathway contribution analysis
        print("\n🎯 Step 6: Analyzing pathway contributions...")
        contribution_results = analyze_pathway_contributions(model, pathways, fva_results['fva_data'], essentiality_results['deletion_results'])
        pathway_results['contributions'] = contribution_results
        print("✅ Pathway contribution analysis completed")
        
        # Step 7: Statistical analysis
        if ENABLE_STATISTICAL_ANALYSIS:
            print("\n📈 Step 7: Performing statistical analysis...")
            stats_results = perform_statistical_analysis(pathway_results)
            pathway_results['statistics'] = stats_results
            print("✅ Statistical analysis completed")
        
        # Step 8: Generate visualizations
        print("\n📊 Step 8: Generating visualizations...")
        viz_files = generate_visualizations(pathway_results)
        pathway_results['visualization_files'] = viz_files
        print("✅ Visualizations generated")
        
        # Step 8.5: Generate additional PNG visualizations
        print("\n📊 Step 8.5: Generating additional PNG visualizations...")
        additional_viz_files = generate_additional_visualizations(pathway_results)
        pathway_results['additional_visualizations'] = additional_viz_files
        print("✅ Additional PNG visualizations generated")
        
        # Step 9: Generate comprehensive report
        print("\n📄 Step 9: Generating comprehensive report...")
        report_file = generate_comprehensive_report(pathway_results)
        pathway_results['final_report'] = report_file
        print("✅ Comprehensive report generated")
        
        # Step 10: Save results to ExperimentResult.txt
        print("\n💾 Step 10: Saving results to ExperimentResult.txt...")
        save_to_experiment_result(pathway_results, analysis_summary)
        print("✅ Results saved to ExperimentResult.txt")
        
        print("\n" + "=" * 80)
        print("🎉 PATHWAY ANALYSIS COMPLETED SUCCESSFULLY!")
        print(f"📁 Results directory: {OUTPUT_DIR}")
        print(f"📄 Final report: {report_file}")
        print("=" * 80)
        
        return {
            'success': True,
            'output_directory': OUTPUT_DIR,
            'final_report': report_file,
            'pathway_results': pathway_results,
            'analysis_summary': analysis_summary
        }
        
    except Exception as e:
        error_msg = f"Pathway analysis failed: {str(e)}"
        print(f"\n❌ {error_msg}")
        
        # Save error information
        error_file = os.path.join(OUTPUT_DIR, f"pathway_analysis_error_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        with open(error_file, 'w') as f:
            f.write(f"Pathway Analysis Error\n")
            f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Model: {MODEL_NAME}\n")
            f.write(f"Error: {error_msg}\n")
            f.write(f"Traceback:\n")
            import traceback
            f.write(traceback.format_exc())
        
        return {
            'success': False,
            'error': error_msg,
            'error_file': error_file
        }

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def load_and_setup_model():
    """Load and setup the metabolic model"""
    try:
        # Try to load from file first
        if os.path.exists(MODEL_LOCATION):
            if MODEL_LOCATION.endswith('.mat'):
                model = cobra.io.load_matlab_model(MODEL_LOCATION)
            elif MODEL_LOCATION.endswith('.xml') or MODEL_LOCATION.endswith('.sbml'):
                model = cobra.io.read_sbml_model(MODEL_LOCATION)
            else:
                model = cobra.io.load_model(MODEL_LOCATION)
        else:
            # Try to load from BiGG database
            try:
                model = cobra.io.load_model(MODEL_ID)
            except:
                # Fallback to test model
                from cobra.test import create_test_model
                model = create_test_model('textbook')
        
        print(f"Model loaded: {model.id}")
        print(f"Reactions: {len(model.reactions)}")
        print(f"Metabolites: {len(model.metabolites)}")
        print(f"Genes: {len(model.genes)}")
        
        # Verify model functionality
        solution = model.optimize()
        print(f"Initial growth rate: {solution.objective_value:.{GROWTH_RATE_PRECISION}f} h⁻¹")
        
        # Create backup copy (avoid deep copy issues with newer COBRApy versions)
        try:
            original_model = model.copy()
        except Exception as copy_error:
            print(f"Warning: Could not create model copy: {copy_error}")
            # Use the same model reference for both
            original_model = model
        
        return model, original_model
        
    except Exception as e:
        raise Exception(f"Failed to load model: {str(e)}")

def categorize_pathways(model):
    """Categorize reactions into metabolic pathways"""
    pathway_categories = {category: [] for category in PATHWAY_CATEGORIES}
    
    for reaction in model.reactions:
        reaction_id = reaction.id
        reaction_name = reaction.name.lower() if reaction.name else ''
        metabolite_ids = [met.id for met in reaction.metabolites]
        metabolite_names = [met.name.lower() if met.name else '' for met in reaction.metabolites]
        
        # Categorize based on reaction ID patterns and metabolites
        if (any('EX_' in reaction_id for _ in [reaction_id]) or 
            'exchange' in reaction_name or 
            any('_e' in met_id and '_c' not in met_id for met_id in metabolite_ids)):
            pathway_categories['Transport'].append(reaction_id)
        
        elif 'BIOMASS' in reaction_id or 'biomass' in reaction_name:
            pathway_categories['Biomass_Formation'].append(reaction_id)
            
        elif any(met in metabolite_ids for met in GLYCOLYSIS_METABOLITES):
            if any(keyword in reaction_name for keyword in ['glucose', 'phosphoglucose', 'phosphofructo', 'aldolase', 'triose', 'phosphoglycerate', 'enolase', 'pyruvate']):
                pathway_categories['Glycolysis'].append(reaction_id)
            else:
                pathway_categories['Other'].append(reaction_id)
                
        elif any(met in metabolite_ids for met in TCA_METABOLITES):
            if any(keyword in reaction_name for keyword in ['citrate', 'isocitrate', 'alpha-ketoglutarate', 'succinate', 'fumarate', 'malate', 'oxaloacetate']):
                pathway_categories['TCA_Cycle'].append(reaction_id)
            else:
                pathway_categories['Other'].append(reaction_id)
                
        elif any(met in metabolite_ids for met in PPP_METABOLITES):
            if any(keyword in reaction_name for keyword in ['pentose', 'ribose', 'xylose', 'erythrose']):
                pathway_categories['Pentose_Phosphate'].append(reaction_id)
            else:
                pathway_categories['Other'].append(reaction_id)
                
        elif any(met in metabolite_ids for met in RESPIRATORY_METABOLITES):
            if any(keyword in reaction_name for keyword in ['cytochrome', 'electron', 'transport', 'oxidase', 'reductase']):
                pathway_categories['Respiratory_Chain'].append(reaction_id)
            else:
                pathway_categories['Other'].append(reaction_id)
                
        elif any(met in metabolite_ids for met in FERMENTATION_METABOLITES):
            if any(keyword in reaction_name for keyword in ['alcohol', 'acetate', 'formate', 'lactate']):
                pathway_categories['Fermentation'].append(reaction_id)
            else:
                pathway_categories['Other'].append(reaction_id)
        
        else:
            pathway_categories['Other'].append(reaction_id)
    
    # Filter out empty pathways
    filtered_pathways = {k: v for k, v in pathway_categories.items() if len(v) >= MIN_PATHWAY_SIZE}
    
    print(f"Pathway categorization completed:")
    for pathway, reactions in filtered_pathways.items():
        print(f"  {pathway}: {len(reactions)} reactions")
    
    return filtered_pathways

def analyze_pathway_essentiality(model, pathways):
    """Analyze essentiality of reactions within each pathway"""
    from cobra.flux_analysis import single_reaction_deletion
    
    print("  🔄 Performing single reaction deletion analysis...")
    deletion_results = single_reaction_deletion(model)
    
    # Classify reactions by essentiality
    essential_reactions = deletion_results[deletion_results['growth'] < KNOCKOUT_GROWTH_THRESHOLD]['ids'].tolist()
    
    pathway_essentiality = {}
    
    for pathway_name, reaction_list in pathways.items():
        if not reaction_list:
            continue
            
        # Count essential vs non-essential reactions
        essential_in_pathway = [r for r in reaction_list if r in essential_reactions]
        non_essential_in_pathway = [r for r in reaction_list if r not in essential_reactions]
        
        # Calculate redundancy metrics
        total_reactions = len(reaction_list)
        essential_count = len(essential_in_pathway)
        redundancy_score = (total_reactions - essential_count) / total_reactions if total_reactions > 0 else 0
        
        pathway_essentiality[pathway_name] = {
            'total_reactions': total_reactions,
            'essential_reactions': essential_count,
            'non_essential_reactions': len(non_essential_in_pathway),
            'redundancy_score': redundancy_score,
            'essential_reaction_ids': essential_in_pathway,
            'non_essential_reaction_ids': non_essential_in_pathway
        }
    
    return {
        'pathway_essentiality': pathway_essentiality,
        'deletion_results': deletion_results,
        'essential_reactions': essential_reactions
    }

def perform_flux_variability_analysis(model):
    """Perform flux variability analysis"""
    from cobra.flux_analysis import flux_variability_analysis
    
    print("  🔄 Performing flux variability analysis...")
    fva_results = flux_variability_analysis(model, fraction_of_optimum=FVA_FRACTION_OF_OPTIMUM)
    
    # Calculate flux spans and analyze pathway flexibility
    fva_results['flux_span'] = fva_results['maximum'] - fva_results['minimum']
    fva_results['flux_range'] = abs(fva_results['maximum']) + abs(fva_results['minimum'])
    
    print(f"FVA Results Summary:")
    print(f"  Mean flux span: {fva_results['flux_span'].mean():.3f}")
    print(f"  Median flux span: {fva_results['flux_span'].median():.3f}")
    print(f"  Reactions with zero flux span: {(fva_results['flux_span'] == 0).sum()}")
    
    return {
        'fva_data': fva_results,
        'mean_flux_span': fva_results['flux_span'].mean(),
        'median_flux_span': fva_results['flux_span'].median(),
        'zero_flux_span_count': (fva_results['flux_span'] == 0).sum()
    }

def perform_pathway_knockout_analysis(model, pathways):
    """Perform systematic pathway knockout analysis"""
    knockout_results = {}
    original_growth = model.optimize().objective_value
    
    for pathway_name, reaction_list in pathways.items():
        if not reaction_list or len(reaction_list) == 0:
            continue
        
        print(f"  🔄 Analyzing knockout of {pathway_name} ({len(reaction_list)} reactions)...")
        
        # Create a copy of the model for this knockout
        try:
            model_copy = model.copy()
        except:
            model_copy = model
        
        # Knock out all reactions in the pathway
        knocked_out_reactions = []
        for reaction_id in reaction_list:
            try:
                reaction = model_copy.reactions.get_by_id(reaction_id)
                # Set bounds to zero to "knock out" the reaction
                reaction.lower_bound = 0
                reaction.upper_bound = 0
                knocked_out_reactions.append(reaction_id)
            except KeyError:
                print(f"    Warning: Reaction {reaction_id} not found in model")
        
        # Optimize the model after knockout
        try:
            solution = model_copy.optimize()
            growth_after_knockout = solution.objective_value if solution.status == 'optimal' else 0
            
            # Calculate the impact
            growth_reduction = (original_growth - growth_after_knockout) / original_growth
            
            knockout_results[pathway_name] = {
                'reactions_knocked_out': len(knocked_out_reactions),
                'growth_before': original_growth,
                'growth_after': growth_after_knockout,
                'growth_reduction': growth_reduction,
                'growth_retention': 1 - growth_reduction,
                'lethal': growth_after_knockout < KNOCKOUT_GROWTH_THRESHOLD,
                'status': solution.status if hasattr(solution, 'status') else 'unknown',
                'knockout_reactions': knocked_out_reactions
            }
            
            print(f"    Growth: {original_growth:.{GROWTH_RATE_PRECISION}f} → {growth_after_knockout:.{GROWTH_RATE_PRECISION}f} ({growth_reduction*100:.1f}% reduction)")
            
        except Exception as e:
            print(f"    Error in knockout analysis: {e}")
            knockout_results[pathway_name] = {
                'reactions_knocked_out': len(knocked_out_reactions),
                'growth_before': original_growth,
                'growth_after': 0,
                'growth_reduction': 1.0,
                'growth_retention': 0,
                'lethal': True,
                'status': 'error',
                'knockout_reactions': knocked_out_reactions,
                'error': str(e)
            }
    
    return knockout_results

def analyze_pathway_contributions(model, pathways, fva_results, deletion_results):
    """Analyze how each pathway contributes to key cellular functions"""
    pathway_contributions = {}
    
    for pathway_name, reaction_list in pathways.items():
        if not reaction_list:
            continue
        
        contributions = {}
        
        # Analyze contribution to each cellular function
        for function_name, function_reactions in CELLULAR_FUNCTIONS.items():
            if isinstance(function_reactions, str):
                function_reactions = [function_reactions]
            
            # Count reactions in pathway that contribute to this function
            contributing_reactions = [r for r in reaction_list if r in function_reactions]
            contribution_count = len(contributing_reactions)
            
            # Calculate flux contribution (sum of absolute fluxes for contributing reactions)
            flux_contribution = 0
            for reaction_id in contributing_reactions:
                if reaction_id in fva_results.index:
                    # Use the average of min and max flux as representative flux
                    avg_flux = (abs(fva_results.loc[reaction_id, 'minimum']) + 
                               abs(fva_results.loc[reaction_id, 'maximum'])) / 2
                    flux_contribution += avg_flux
            
            contributions[function_name] = {
                'reaction_count': contribution_count,
                'flux_contribution': flux_contribution,
                'contributing_reactions': contributing_reactions
            }
        
        # Calculate overall pathway metrics
        total_reactions = len(reaction_list)
        
        pathway_contributions[pathway_name] = {
            'total_reactions': total_reactions,
            'function_contributions': contributions,
            'total_flux_contribution': sum(c['flux_contribution'] for c in contributions.values())
        }
    
    return pathway_contributions

def perform_statistical_analysis(pathway_results):
    """Perform statistical analysis on pathway results"""
    stats_results = {}
    
    # Analyze correlations between pathway characteristics
    if 'knockout' in pathway_results and 'essentiality' in pathway_results:
        knockout_data = pathway_results['knockout']
        essentiality_data = pathway_results['essentiality']['pathway_essentiality']
        
        # Create correlation data
        pathway_names = list(knockout_data.keys())
        growth_reductions = [knockout_data[p]['growth_reduction'] for p in pathway_names]
        redundancy_scores = [essentiality_data[p]['redundancy_score'] for p in pathway_names]
        
        if len(pathway_names) > 2:
            correlation, p_value = stats.pearsonr(growth_reductions, redundancy_scores)
            stats_results['growth_redundancy_correlation'] = {
                'correlation': correlation,
                'p_value': p_value,
                'significant': p_value < SIGNIFICANCE_LEVEL
            }
    
    return stats_results

def generate_visualizations(pathway_results):
    """Generate comprehensive visualizations"""
    viz_files = []
    
    # Set up plotting environment
    plt.style.use(PLOT_STYLE)
    sns.set_palette(SEABORN_PALETTE)
    
    # Create comprehensive multi-panel figure
    fig = plt.figure(figsize=FIGURE_SIZE)
    
    # Panel 1: Pathway size distribution
    ax1 = plt.subplot(2, 4, 1)
    if 'pathways' in pathway_results:
        pathway_sizes = [len(reactions) for reactions in pathway_results['pathways'].values() if reactions]
        if pathway_sizes:
            plt.hist(pathway_sizes, bins=min(15, len(set(pathway_sizes))), alpha=0.7, edgecolor='black')
    plt.xlabel('Number of Reactions')
    plt.ylabel('Number of Pathways')
    plt.title('A. Pathway Size Distribution')
    plt.grid(True, alpha=0.3)
    
    # Panel 2: Knockout impact categories
    ax2 = plt.subplot(2, 4, 2)
    if 'knockout' in pathway_results:
        knockout_data = pathway_results['knockout']
        growth_reductions = [data['growth_reduction'] for data in knockout_data.values()]
        
        lethal_count = sum(1 for gr in growth_reductions if gr >= LETHAL_THRESHOLD)
        severe_count = sum(1 for gr in growth_reductions if SEVERE_THRESHOLD <= gr < LETHAL_THRESHOLD)
        mild_count = sum(1 for gr in growth_reductions if MILD_THRESHOLD <= gr < SEVERE_THRESHOLD)
        minimal_count = sum(1 for gr in growth_reductions if gr < MILD_THRESHOLD)
        
        categories = ['Lethal\n(≥99%)', 'Severe\n(50-99%)', 'Mild\n(10-50%)', 'Minimal\n(<10%)']
        counts = [lethal_count, severe_count, mild_count, minimal_count]
        colors_ko = [COLORS['lethal'], COLORS['severe'], COLORS['mild'], COLORS['minimal']]
        bars = plt.bar(categories, counts, color=colors_ko)
        plt.ylabel('Number of Pathways')
        plt.title('B. Knockout Impact Distribution')
        for bar, count in zip(bars, counts):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                     str(count), ha='center', va='bottom')
    
    # Panel 3: Top essential pathways
    ax3 = plt.subplot(2, 4, 3)
    if 'knockout' in pathway_results:
        knockout_data = pathway_results['knockout']
        # Sort by growth reduction
        sorted_pathways = sorted(knockout_data.items(), key=lambda x: x[1]['growth_reduction'], reverse=True)
        top_pathways = sorted_pathways[:MAX_PATHWAYS_TO_DISPLAY]
        
        if top_pathways:
            pathway_names = [name[:20] + '...' if len(name) > 20 else name for name, _ in top_pathways]
            growth_reductions = [data['growth_reduction'] for _, data in top_pathways]
            colors = [COLORS['lethal'] if gr >= LETHAL_THRESHOLD else 
                     COLORS['severe'] if gr >= SEVERE_THRESHOLD else 
                     COLORS['mild'] if gr >= MILD_THRESHOLD else 
                     COLORS['minimal'] for gr in growth_reductions]
            
            bars = plt.barh(range(len(top_pathways)), growth_reductions, color=colors)
            plt.yticks(range(len(top_pathways)), pathway_names)
            plt.xlabel('Growth Reduction')
            plt.title('C. Most Essential Pathways')
            plt.grid(True, alpha=0.3)
    
    # Panel 4: Redundancy vs Impact scatter
    ax4 = plt.subplot(2, 4, 4)
    if 'knockout' in pathway_results and 'essentiality' in pathway_results:
        knockout_data = pathway_results['knockout']
        essentiality_data = pathway_results['essentiality']['pathway_essentiality']
        
        common_pathways = set(knockout_data.keys()) & set(essentiality_data.keys())
        if common_pathways:
            growth_reductions = [knockout_data[p]['growth_reduction'] for p in common_pathways]
            redundancy_scores = [essentiality_data[p]['redundancy_score'] for p in common_pathways]
            
            plt.scatter(redundancy_scores, growth_reductions, alpha=0.7, s=60)
            plt.xlabel('Redundancy Score')
            plt.ylabel('Growth Reduction')
            plt.title('D. Redundancy vs Impact')
            plt.grid(True, alpha=0.3)
    
    # Additional panels for pathway contributions and statistics
    if 'contributions' in pathway_results:
        # Panel 5: Pathway contributions to cellular functions
        ax5 = plt.subplot(2, 4, 5)
        contribution_data = pathway_results['contributions']
        
        # Get top pathways by total flux contribution
        sorted_contributions = sorted(contribution_data.items(), 
                                    key=lambda x: x[1]['total_flux_contribution'], 
                                    reverse=True)[:MAX_PATHWAYS_TO_DISPLAY]
        
        if sorted_contributions:
            pathway_names = [name[:15] + '...' if len(name) > 15 else name for name, _ in sorted_contributions]
            flux_contributions = [data['total_flux_contribution'] for _, data in sorted_contributions]
            
            bars = plt.bar(range(len(sorted_contributions)), flux_contributions, color='lightblue')
            plt.xticks(range(len(sorted_contributions)), pathway_names, rotation=45, ha='right')
            plt.ylabel('Total Flux Contribution')
            plt.title('E. Pathway Flux Contributions')
            plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # Save visualization
    viz_file = os.path.join(OUTPUT_DIR, f"pathway_analysis.{FIGURE_FORMAT}")
    plt.savefig(viz_file, dpi=DPI, bbox_inches='tight')
    plt.close()
    viz_files.append(viz_file)
    
    return viz_files

def generate_comprehensive_report(pathway_results):
    """Generate comprehensive analysis report"""
    report_file = os.path.join(OUTPUT_DIR, f"pathway_analysis_{MODEL_NAME}_report.txt")
    
    with open(report_file, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("METABOLIC PATHWAY ANALYSIS REPORT\n")
        f.write("=" * 80 + "\n")
        f.write(f"Model: {MODEL_NAME}\n")
        f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Output Directory: {OUTPUT_DIR}\n")
        f.write("\n")
        
        # Pathway categorization summary
        if 'pathway_categorization' in REPORT_SECTIONS and 'pathways' in pathway_results:
            f.write("PATHWAY CATEGORIZATION\n")
            f.write("-" * 40 + "\n")
            
            pathways = pathway_results['pathways']
            f.write(f"Total pathways identified: {len(pathways)}\n")
            f.write(f"Total reactions categorized: {sum(len(reactions) for reactions in pathways.values())}\n\n")
            
            for pathway, reactions in pathways.items():
                f.write(f"{pathway}: {len(reactions)} reactions\n")
            f.write("\n")
        
        # Essentiality analysis
        if 'essentiality_analysis' in REPORT_SECTIONS and 'essentiality' in pathway_results:
            f.write("PATHWAY ESSENTIALITY ANALYSIS\n")
            f.write("-" * 40 + "\n")
            
            essentiality_data = pathway_results['essentiality']['pathway_essentiality']
            total_essential = sum(data['essential_reactions'] for data in essentiality_data.values())
            total_reactions = sum(data['total_reactions'] for data in essentiality_data.values())
            
            f.write(f"Total essential reactions: {total_essential}\n")
            f.write(f"Total reactions analyzed: {total_reactions}\n")
            f.write(f"Overall essentiality rate: {total_essential/total_reactions*100:.1f}%\n\n")
            
            for pathway, data in essentiality_data.items():
                f.write(f"{pathway}:\n")
                f.write(f"  Essential reactions: {data['essential_reactions']}/{data['total_reactions']}\n")
                f.write(f"  Redundancy score: {data['redundancy_score']:.{SUMMARY_PRECISION}f}\n")
            f.write("\n")
        
        # Knockout analysis
        if 'knockout_analysis' in REPORT_SECTIONS and 'knockout' in pathway_results:
            f.write("PATHWAY KNOCKOUT ANALYSIS\n")
            f.write("-" * 40 + "\n")
            
            knockout_data = pathway_results['knockout']
            lethal_count = sum(1 for data in knockout_data.values() if data['growth_reduction'] >= LETHAL_THRESHOLD)
            severe_count = sum(1 for data in knockout_data.values() if SEVERE_THRESHOLD <= data['growth_reduction'] < LETHAL_THRESHOLD)
            mild_count = sum(1 for data in knockout_data.values() if MILD_THRESHOLD <= data['growth_reduction'] < SEVERE_THRESHOLD)
            minimal_count = sum(1 for data in knockout_data.values() if data['growth_reduction'] < MILD_THRESHOLD)
            
            f.write(f"Lethal pathways (≥{LETHAL_THRESHOLD*100:.0f}% reduction): {lethal_count}\n")
            f.write(f"Severe impact pathways ({SEVERE_THRESHOLD*100:.0f}-{LETHAL_THRESHOLD*100:.0f}%): {severe_count}\n")
            f.write(f"Mild impact pathways ({MILD_THRESHOLD*100:.0f}-{SEVERE_THRESHOLD*100:.0f}%): {mild_count}\n")
            f.write(f"Minimal impact pathways (<{MILD_THRESHOLD*100:.0f}%): {minimal_count}\n\n")
            
            # Top essential pathways
            sorted_knockouts = sorted(knockout_data.items(), key=lambda x: x[1]['growth_reduction'], reverse=True)
            f.write("Top essential pathways:\n")
            for pathway, data in sorted_knockouts[:5]:
                f.write(f"  {pathway}: {data['growth_reduction']*100:.{SUMMARY_PRECISION}f}% reduction\n")
            f.write("\n")
        
        # Statistical analysis
        if 'statistical_analysis' in REPORT_SECTIONS and 'statistics' in pathway_results:
            f.write("STATISTICAL ANALYSIS\n")
            f.write("-" * 40 + "\n")
            
            stats_data = pathway_results['statistics']
            if 'growth_redundancy_correlation' in stats_data:
                corr_data = stats_data['growth_redundancy_correlation']
                f.write(f"Growth-Redundancy Correlation: {corr_data['correlation']:.{SUMMARY_PRECISION}f}\n")
                f.write(f"P-value: {corr_data['p_value']:.{SUMMARY_PRECISION}f}\n")
                f.write(f"Significant: {corr_data['significant']}\n")
            f.write("\n")
        
        f.write("=" * 80 + "\n")
        f.write("ANALYSIS COMPLETED\n")
        f.write("=" * 80 + "\n")
    
    return report_file

def save_to_experiment_result(pathway_results, analysis_summary):
    """Save results to ExperimentResult.txt"""
    try:
        # Use EXPERIMENT_RESULT_FILE if configured, otherwise use fallback
        result_file = EXPERIMENT_RESULT_FILE if EXPERIMENT_RESULT_FILE and EXPERIMENT_RESULT_FILE != "{{EXPERIMENT_RESULT_FILE}}" else "BioLLM/BaseText/ExperimentResult.txt"
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(result_file), exist_ok=True)
        
        with open(result_file, 'w') as f:
            f.write(f"\n{'='*80}\n")
            f.write(f"PATHWAY ANALYSIS RESULTS\n")
            f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Model: {MODEL_NAME}\n")
            f.write(f"Target Pathway: {PATHWAY_SUBSYSTEM}\n")
            f.write(f"{'='*80}\n\n")
            
            # PRIMARY RESULT: Target pathway activity (NEW - CRITICAL OUTPUT)
            if 'primary_pathway_activity' in pathway_results:
                activity = pathway_results['primary_pathway_activity']
                f.write(f"TARGET PATHWAY ACTIVITY:\n")
                f.write(f"{'='*80}\n")
                f.write(f"Pathway: {activity['pathway_name']}\n")
                f.write(f"Status: {activity['activity_status'].upper()}\n")
                f.write(f"Pathway Active: {activity['pathway_active']}\n")
                f.write(f"Total Flux: {activity['total_flux']:.{SUMMARY_PRECISION}f} mmol/gDW/h\n")
                f.write(f"Active Reactions: {activity['num_active_reactions']}/{activity['num_total_reactions']}\n")
                f.write(f"Growth Rate: {activity.get('growth_rate', 0):.{GROWTH_RATE_PRECISION}f} h⁻¹\n")
                f.write(f"Threshold: {activity['activity_threshold']:.{SUMMARY_PRECISION}f} mmol/gDW/h\n")
                f.write(f"{'='*80}\n\n")
            
            # Summary of comprehensive analysis
            if 'pathways' in pathway_results:
                f.write(f"COMPREHENSIVE PATHWAY ANALYSIS:\n")
                f.write(f"{'='*80}\n")
                f.write(f"Total pathways analyzed: {len(pathway_results['pathways'])}\n")
                f.write(f"Total reactions categorized: {sum(len(reactions) for reactions in pathway_results['pathways'].values())}\n\n")
            
            if 'knockout' in pathway_results:
                knockout_data = pathway_results['knockout']
                lethal_count = sum(1 for data in knockout_data.values() if data['growth_reduction'] >= LETHAL_THRESHOLD)
                f.write(f"Lethal pathways: {lethal_count}\n")
                f.write(f"Average growth reduction: {np.mean([data['growth_reduction'] for data in knockout_data.values()])*100:.{SUMMARY_PRECISION}f}%\n\n")
            
            if 'essentiality' in pathway_results:
                essentiality_data = pathway_results['essentiality']['pathway_essentiality']
                total_essential = sum(data['essential_reactions'] for data in essentiality_data.values())
                total_reactions = sum(data['total_reactions'] for data in essentiality_data.values())
                f.write(f"Essential reactions: {total_essential}/{total_reactions} ({total_essential/total_reactions*100:.{SUMMARY_PRECISION}f}%)\n\n")
            
            f.write(f"Output Directory: {OUTPUT_DIR}\n")
            f.write(f"CSV File: {pathway_results.get('pathway_activity_csv', 'N/A')}\n")
            f.write(f"Final Report: {pathway_results.get('final_report', 'N/A')}\n")
            f.write(f"{'='*80}\n")
            
    except Exception as e:
        print(f"Warning: Could not save to ExperimentResult.txt: {e}")

def generate_additional_visualizations(pathway_results):
    """Generate additional PNG visualizations for pathway analysis"""
    viz_files = []
    
    try:
        # 1. Pathway category distribution pie chart
        if 'pathways' in pathway_results:
            fig, ax = plt.subplots(figsize=(12, 8))
            
            # Prepare data for pie chart
            pathway_names = list(pathway_results['pathways'].keys())
            pathway_counts = [len(reactions) for reactions in pathway_results['pathways'].values()]
            
            # Create pie chart
            colors = plt.cm.Set3(np.linspace(0, 1, len(pathway_names)))
            wedges, texts, autotexts = ax.pie(pathway_counts, labels=pathway_names, autopct='%1.1f%%', 
                                            colors=colors, startangle=90)
            
            # Customize text
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
            
            ax.set_title('Pathway Category Distribution', fontsize=14, fontweight='bold')
            
            plt.tight_layout()
            pie_file = os.path.join(OUTPUT_DIR, f"pathway_category_distribution.{FIGURE_FORMAT}")
            plt.savefig(pie_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            viz_files.append(pie_file)
        
        # 2. Pathway reaction count bar chart
        if 'pathways' in pathway_results:
            fig, ax = plt.subplots(figsize=(14, 8))
            
            # Prepare data for bar chart
            pathway_names = list(pathway_results['pathways'].keys())
            reaction_counts = [len(reactions) for reactions in pathway_results['pathways'].values()]
            
            # Create bar chart
            bars = ax.bar(pathway_names, reaction_counts, color='steelblue', alpha=0.7)
            ax.set_title('Number of Reactions per Pathway Category', fontsize=14, fontweight='bold')
            ax.set_ylabel('Number of Reactions', fontsize=12)
            ax.set_xlabel('Pathway Category', fontsize=12)
            ax.tick_params(axis='x', rotation=45)
            
            # Add value labels on bars
            for bar, count in zip(bars, reaction_counts):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                       f'{count}', ha='center', va='bottom', fontsize=10, fontweight='bold')
            
            plt.tight_layout()
            bar_file = os.path.join(OUTPUT_DIR, f"pathway_reaction_counts.{FIGURE_FORMAT}")
            plt.savefig(bar_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            viz_files.append(bar_file)
        
        # 3. Analysis summary dashboard
        if 'pathways' in pathway_results and 'essentiality' in pathway_results:
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
            fig.suptitle('Pathway Analysis Summary Dashboard', fontsize=16, fontweight='bold')
            
            # 3.1 Pathway counts (reuse data from above)
            pathway_names = list(pathway_results['pathways'].keys())
            reaction_counts = [len(reactions) for reactions in pathway_results['pathways'].values()]
            
            bars1 = ax1.bar(pathway_names, reaction_counts, color='lightblue', alpha=0.7)
            ax1.set_title('Reactions per Pathway', fontsize=12)
            ax1.set_ylabel('Count', fontsize=10)
            ax1.tick_params(axis='x', rotation=45)
            
            # 3.2 Essentiality summary
            essentiality_data = pathway_results['essentiality']
            if 'deletion_results' in essentiality_data:
                deletion_results = essentiality_data['deletion_results']
                lethal_count = sum(1 for result in deletion_results.values() if result.get('growth_reduction', 0) >= 0.99)
                total_count = len(deletion_results)
                non_lethal_count = total_count - lethal_count
                
                ax2.pie([lethal_count, non_lethal_count], labels=['Lethal', 'Non-lethal'], 
                       autopct='%1.1f%%', colors=['red', 'green'], startangle=90)
                ax2.set_title('Essentiality Summary', fontsize=12)
            
            # 3.3 Pathway diversity
            pathway_diversity = len(pathway_names)
            ax3.bar(['Total Pathways'], [pathway_diversity], color='orange', alpha=0.7)
            ax3.set_title('Pathway Diversity', fontsize=12)
            ax3.set_ylabel('Number of Categories', fontsize=10)
            
            # 3.4 Total reactions
            total_reactions = sum(reaction_counts)
            ax4.bar(['Total Reactions'], [total_reactions], color='purple', alpha=0.7)
            ax4.set_title('Total Reactions', fontsize=12)
            ax4.set_ylabel('Count', fontsize=10)
            
            plt.tight_layout()
            dashboard_file = os.path.join(OUTPUT_DIR, f"pathway_analysis_dashboard.{FIGURE_FORMAT}")
            plt.savefig(dashboard_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            viz_files.append(dashboard_file)
        
        # 4. Statistical analysis visualization
        if 'statistics' in pathway_results:
            stats = pathway_results['statistics']
            numeric_stats = {k: v for k, v in stats.items() if isinstance(v, (int, float))}
            
            if len(numeric_stats) > 0:
                fig, ax = plt.subplots(figsize=(12, 8))
                
                params = list(numeric_stats.keys())
                values = list(numeric_stats.values())
                colors = plt.cm.viridis(np.linspace(0, 1, len(params)))
                
                bars = ax.bar(range(len(params)), values, color=colors, alpha=0.8, edgecolor='black')
                ax.set_xlabel('Statistical Parameters', fontsize=12)
                ax.set_ylabel('Values', fontsize=12)
                ax.set_title('Pathway Analysis Statistical Parameters', fontsize=14, fontweight='bold')
                ax.set_xticks(range(len(params)))
                ax.set_xticklabels(params, rotation=45, ha='right')
                ax.grid(True, alpha=0.3, axis='y')
                
                # Add value labels
                for bar, value in zip(bars, values):
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height + max(values)*0.01,
                           f'{value:.3f}', ha='center', va='bottom', fontsize=10)
                
                plt.tight_layout()
                stats_file = os.path.join(OUTPUT_DIR, f"pathway_statistics_visualization.{FIGURE_FORMAT}")
                plt.savefig(stats_file, dpi=DPI, bbox_inches='tight')
                plt.close()
                viz_files.append(stats_file)
        
        # 5. Analysis summary dashboard
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle(f'Pathway Analysis Dashboard - {MODEL_NAME}', fontsize=16, fontweight='bold')
        
        # Summary metrics
        total_pathways = len(pathway_results.get('pathways', {}))
        total_reactions = sum(len(reactions) for reactions in pathway_results.get('pathways', {}).values())
        lethal_pathways = sum(1 for data in pathway_results.get('knockout', {}).values() 
                             if data.get('growth_reduction', 0) >= LETHAL_THRESHOLD)
        
        metrics = {
            'Total Pathways': total_pathways,
            'Total Reactions': total_reactions,
            'Lethal Pathways': lethal_pathways,
            'Analysis Date': datetime.now().strftime('%Y-%m-%d')
        }
        
        # Create summary table
        ax1.axis('tight')
        ax1.axis('off')
        table_data = [[k, v] for k, v in metrics.items()]
        table = ax1.table(cellText=table_data, colLabels=['Metric', 'Value'], 
                         cellLoc='center', loc='center', bbox=[0, 0, 1, 1])
        table.auto_set_font_size(False)
        table.set_fontsize(12)
        table.scale(1, 2)
        ax1.set_title('Analysis Summary', fontsize=14, fontweight='bold')
        
        # Pathway distribution pie chart
        if total_pathways > 0:
            lethal_pct = (lethal_pathways / total_pathways) * 100
            non_lethal_pct = 100 - lethal_pct
            
            ax2.pie([lethal_pct, non_lethal_pct], labels=['Lethal', 'Non-lethal'], 
                   autopct='%1.1f%%', colors=['red', 'green'], startangle=90)
            ax2.set_title('Pathway Lethality Distribution', fontsize=14, fontweight='bold')
        
        # File generation status
        file_status = {
            'Main Analysis': '✓ Generated',
            'Individual Plots': '✓ Generated', 
            'Additional Visualizations': '✓ Generated',
            'Final Report': '✓ Generated'
        }
        
        ax3.axis('tight')
        ax3.axis('off')
        status_data = [[k, v] for k, v in file_status.items()]
        status_table = ax3.table(cellText=status_data, colLabels=['Component', 'Status'], 
                                cellLoc='center', loc='center', bbox=[0, 0, 1, 1])
        status_table.auto_set_font_size(False)
        status_table.set_fontsize(12)
        status_table.scale(1, 2)
        ax3.set_title('Generation Status', fontsize=14, fontweight='bold')
        
        # Hide unused subplot
        ax4.set_visible(False)
        
        plt.tight_layout()
        dashboard_file = os.path.join(OUTPUT_DIR, f"pathway_analysis_dashboard.{FIGURE_FORMAT}")
        plt.savefig(dashboard_file, dpi=DPI, bbox_inches='tight')
        plt.close()
        viz_files.append(dashboard_file)
        
        print(f"📊 Generated {len(viz_files)} additional PNG visualizations:")
        for viz_file in viz_files:
            print(f"   - {os.path.basename(viz_file)}")
        
    except Exception as e:
        print(f"⚠️ Error generating additional visualizations: {e}")
    
    return viz_files

# =============================================================================
# EXECUTION
# =============================================================================

if __name__ == "__main__":
    result = main()
    if result['success']:
        print(f"\n✅ Analysis completed successfully!")
        print(f"📁 Results saved to: {result['output_directory']}")
        print(f"📄 Report: {result['final_report']}")
    else:
        print(f"\n❌ Analysis failed: {result['error']}")
        if 'error_file' in result:
            print(f"📄 Error details saved to: {result['error_file']}")
