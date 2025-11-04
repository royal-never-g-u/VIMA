"""
Phenotype Prediction Template
This template provides a complete phenotype prediction workflow.
Note: All configuration variables are provided by config_code.py which is prepended to this template.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

import os
import cobra
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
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
#   - GROWTH_THRESHOLD (NEW)
#   - Environmental conditions (AEROBIC_OXYGEN_UPTAKE, etc.)
#   - Nutrient concentrations (GLUCOSE_CONCENTRATIONS, etc.)
#   - Metabolite analysis settings (KEY_METABOLITES, FLUX_THRESHOLD)
#   - Visualization settings (FIGURE_SIZE, DPI, COLORS, etc.)
#   - Analysis parameters (GROWTH_RATE_PRECISION, etc.)
#   - Report settings (REPORT_SECTIONS, SUMMARY_PRECISION)

# =============================================================================
# MEDIUM SETUP HELPER FUNCTIONS (from Gene Knockout optimization)
# =============================================================================

def setup_inorganic_exchanges(model):
    """
    Set up inorganic exchanges for minimal medium
    Uses exact matching to avoid false positives (from FBA/Gene Knockout optimization)
    """
    opened_count = 0
    for rxn in model.exchanges:
        if rxn.id in INORGANIC_EXCHANGES:
            rxn.lower_bound = -1000.0  # Unlimited uptake
            opened_count += 1
    print(f"  ✓ Opened {opened_count}/{len(INORGANIC_EXCHANGES)} inorganic exchanges")
    return opened_count

def block_alternative_carbon_sources(model):
    """
    Block alternative carbon sources to ensure single carbon source condition
    Uses whitelist approach: only blocks known primary carbon sources
    Following FBA/Gene Knockout optimization pattern - permissive by default
    """
    # Primary carbon sources from FBA optimization (61 exchanges)
    # Do NOT include amino acids (ala, leu, etc.) - they can be metabolic byproducts
    primary_carbon_sources = [
        # Major sugars (6-carbon)
        'glc', 'fru', 'gal', 'man',
        # 5-carbon sugars
        'xyl', 'arab', 'rib',
        # Disaccharides
        'suc', 'mal', 'lcts',
        # Sugar phosphates (when used as carbons)
        'g6p', 'f6p', 'g1p', 'man6p',
        # Organic acids (when used as primary carbons)
        'succ', 'fum', 'cit', 'icit',
        # Fermentation products / alcohols
        'etoh', 'glyc', 'for_',
        # Short-chain acids
        'ac_',  # acetate
        # 3-carbon compounds
        'pyr',  # pyruvate (but be careful with derivatives)
    ]
    
    blocked_count = 0
    current_carbon = CARBON_SOURCE_EXCHANGE
    
    for rxn in model.exchanges:
        # Skip the carbon source we want to test
        if rxn.id == current_carbon:
            continue
        
        # Check if this is a primary carbon source to block
        rxn_id_lower = rxn.id.lower()
        should_block = False
        
        for carbon_pattern in primary_carbon_sources:
            if carbon_pattern in rxn_id_lower:
                should_block = True
                break
        
        if should_block:
            rxn.lower_bound = 0
            blocked_count += 1
    
    print(f"  ✓ Blocked {blocked_count} primary carbon sources")
    return blocked_count

def setup_carbon_source(model):
    """
    Configure carbon source for the experiment
    Following FBA optimization pattern: set uptake rate, then block alternatives
    """
    carbon_exchange = None
    for rxn in model.exchanges:
        if rxn.id == CARBON_SOURCE_EXCHANGE:
            carbon_exchange = rxn
            break
    
    if carbon_exchange is None:
        # Try alternate formats
        alt_formats = [
            CARBON_SOURCE_EXCHANGE.replace('_e', '(e)'),
            CARBON_SOURCE_EXCHANGE.replace('(e)', '_e')
        ]
        for alt_id in alt_formats:
            for rxn in model.exchanges:
                if rxn.id == alt_id:
                    carbon_exchange = rxn
                    break
            if carbon_exchange:
                break
    
    if carbon_exchange:
        carbon_exchange.lower_bound = -CARBON_UPTAKE_RATE
        print(f"  ✓ Carbon source {carbon_exchange.id} set to -{CARBON_UPTAKE_RATE} mmol/gDW/h")
        
        # CRITICAL: Block alternative carbon sources for single carbon source testing
        if BLOCK_ALTERNATIVE_CARBON_SOURCES:
            blocked = block_alternative_carbon_sources(model)
    else:
        print(f"  ⚠️  Warning: Carbon source {CARBON_SOURCE_EXCHANGE} not found")

def setup_oxygen_availability(model):
    """Configure oxygen availability"""
    oxygen_patterns = ['EX_o2_e', 'EX_o2(e)', 'EX_o2']
    
    for rxn in model.exchanges:
        if rxn.id in oxygen_patterns:
            if OXYGEN_AVAILABILITY.lower() == "aerobic":
                rxn.lower_bound = -OXYGEN_UPTAKE_RATE
                print(f"  ✓ Aerobic: O2 uptake = {OXYGEN_UPTAKE_RATE} mmol/gDW/h")
            else:
                rxn.lower_bound = 0
                print(f"  ✓ Anaerobic: O2 blocked")
            break

def configure_medium(model):
    """
    Configure the growth medium with all specified parameters
    Order: carbon (set uptake rate) → block alternatives → inorganic → oxygen
    Following FBA optimization pattern: permissive by default, selective blocking
    """
    print("\n" + "=" * 60)
    print("CONFIGURING GROWTH MEDIUM")
    print("=" * 60)
    
    # Step 1: Set carbon source uptake rate
    setup_carbon_source(model)
    
    # Step 2: Open inorganic exchanges (permissive)
    setup_inorganic_exchanges(model)
    
    # Step 3: Set oxygen availability
    setup_oxygen_availability(model)
    
    print("=" * 60 + "\n")

# =============================================================================
# GENE KNOCKOUT HELPER FUNCTIONS (NEW)
# =============================================================================

def apply_gene_knockouts(model):
    """
    Apply gene knockouts to the model
    Following Gene Knockout optimization pattern
    """
    if not GENE_KNOCKOUT_LIST:
        print("  ✓ No gene knockouts specified (wildtype)")
        return 0
    
    knocked_out_count = 0
    for gene_id in GENE_KNOCKOUT_LIST:
        try:
            if gene_id in model.genes:
                gene = model.genes.get_by_id(gene_id)
                gene.knock_out()
                knocked_out_count += 1
                print(f"  ✓ Knocked out gene: {gene_id}")
            else:
                print(f"  ⚠️  Gene {gene_id} not found in model")
        except Exception as e:
            print(f"  ⚠️  Failed to knock out gene {gene_id}: {e}")
    
    return knocked_out_count

def apply_nutrient_availability(model):
    """
    Apply specific nutrient availability constraints
    CRITICAL: Skip carbon source and oxygen - they are handled separately
    """
    if not NUTRIENT_AVAILABILITY:
        print("  ✓ No specific nutrient constraints")
        return 0
    
    applied_count = 0
    
    # Oxygen patterns to skip (handled by setup_oxygen_availability)
    oxygen_patterns = ['EX_o2_e', 'EX_o2(e)', 'EX_o2']
    
    for nutrient_id, availability in NUTRIENT_AVAILABILITY.items():
        # Skip carbon source (handled by setup_carbon_source)
        if nutrient_id == CARBON_SOURCE_EXCHANGE:
            print(f"  ⏭️  Skipping {nutrient_id} (carbon source, handled separately)")
            continue
        
        # Skip oxygen (handled by setup_oxygen_availability)
        if nutrient_id in oxygen_patterns:
            print(f"  ⏭️  Skipping {nutrient_id} (oxygen, handled separately)")
            continue
        
        try:
            if nutrient_id in model.reactions:
                rxn = model.reactions.get_by_id(nutrient_id)
                if availability is False:
                    # Block nutrient
                    rxn.lower_bound = 0
                    rxn.upper_bound = 0
                    print(f"  ✓ Blocked nutrient: {nutrient_id}")
                elif isinstance(availability, (int, float)):
                    # Set specific limit
                    rxn.lower_bound = -abs(availability)
                    print(f"  ✓ Limited nutrient {nutrient_id} to {abs(availability)}")
                applied_count += 1
            else:
                print(f"  ⚠️  Nutrient exchange {nutrient_id} not found in model")
        except Exception as e:
            print(f"  ⚠️  Failed to apply constraint for {nutrient_id}: {e}")
    
    return applied_count

def determine_phenotype_classification(can_grow, growth_rate, gene_knockouts, nutrient_blocks, optimization_status):
    """
    Determine detailed phenotype classification based on conditions
    
    Phenotype types:
    - "growth": Normal growth
    - "no_growth": Cannot grow
    - "auxotroph": Nutrient auxotrophy (gene knockout + specific nutrient deficiency causing no growth)
    - "lethal": Lethal gene knockout (essential gene)
    
    Args:
        can_grow: Boolean, whether growth rate exceeds threshold
        growth_rate: Float, actual growth rate
        gene_knockouts: List of knocked out genes
        nutrient_blocks: Dict of blocked nutrients
        optimization_status: FBA optimization status
    
    Returns:
        str: Phenotype classification
    """
    # If can grow, simple classification
    if can_grow:
        return 'growth'
    
    # If cannot grow, determine why
    # Priority 1: Gene knockout + nutrient block → auxotroph
    if gene_knockouts and nutrient_blocks:
        # Both gene knockout and nutrient deficiency present
        return 'auxotroph'
    
    # Priority 2: Only nutrient block (no gene knockout) → auxotroph
    if nutrient_blocks and not gene_knockouts:
        return 'auxotroph'
    
    # Priority 3: Only gene knockout → lethal (essential gene)
    if gene_knockouts and not nutrient_blocks:
        return 'lethal'
    
    # Priority 4: Infeasible solution → no_growth
    if optimization_status == 'infeasible':
        return 'no_growth'
    
    # Default: no_growth
    return 'no_growth'

# =============================================================================
# MAIN ANALYSIS WORKFLOW (REWRITTEN FOR SINGLE CONDITION PREDICTION)
# =============================================================================

def main():
    """
    Main phenotype prediction analysis workflow
    OPTIMIZED: Single condition prediction instead of multi-condition scanning
    """
    
    print("=" * 80)
    print("🧬 PHENOTYPE PREDICTION ANALYSIS")
    print(f"📅 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🎯 Model: {MODEL_NAME}")
    print(f"📁 Model Location: {MODEL_LOCATION}")
    print("=" * 80)
    
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"📁 Output directory created: {OUTPUT_DIR}")
    
    # Initialize results storage
    phenotype_results = {}
    
    try:
        # Step 1: Load and setup model
        print("\n🔬 Step 1: Loading and setting up model...")
        model = load_model()
        print("✅ Model loaded successfully")
        
        # Step 2: Apply gene knockouts (if any)
        print("\n🧬 Step 2: Applying gene knockouts...")
        knockout_count = apply_gene_knockouts(model)
        phenotype_results['gene_knockouts'] = GENE_KNOCKOUT_LIST
        phenotype_results['knockout_count'] = knockout_count
        print(f"✅ Applied {knockout_count} gene knockout(s)")
        
        # Step 3: Configure medium
        print("\n🧪 Step 3: Configuring growth medium...")
        configure_medium(model)
        print("✅ Medium configured")
        
        # Step 4: Apply nutrient availability constraints
        print("\n🥗 Step 4: Applying nutrient availability constraints...")
        nutrient_count = apply_nutrient_availability(model)
        phenotype_results['nutrient_constraints'] = NUTRIENT_AVAILABILITY
        print(f"✅ Applied {nutrient_count} nutrient constraint(s)")
        
        # Step 5: Run FBA to predict phenotype
        print("\n🔬 Step 5: Running FBA to predict phenotype...")
        solution = model.optimize()
        
        growth_rate = solution.objective_value if solution.status == 'optimal' else 0.0
        can_grow = growth_rate >= GROWTH_THRESHOLD
        
        # Determine detailed phenotype classification
        phenotype = determine_phenotype_classification(
            can_grow=can_grow,
            growth_rate=growth_rate,
            gene_knockouts=GENE_KNOCKOUT_LIST,
            nutrient_blocks=NUTRIENT_AVAILABILITY,
            optimization_status=solution.status
        )
        
        phenotype_results['optimization_status'] = solution.status
        phenotype_results['growth_rate'] = growth_rate
        phenotype_results['can_grow'] = can_grow
        phenotype_results['phenotype'] = phenotype  # Detailed classification
        phenotype_results['growth_threshold'] = GROWTH_THRESHOLD
        
        print(f"  ✓ Optimization status: {solution.status}")
        print(f"  ✓ Growth rate: {growth_rate:.{GROWTH_RATE_PRECISION}f} h⁻¹")
        print(f"  ✓ Can grow: {can_grow} (threshold: {GROWTH_THRESHOLD} h⁻¹)")
        print(f"  ✓ Phenotype: {phenotype_results['phenotype']}")
        
        # Step 6: Save results to CSV
        print("\n💾 Step 6: Saving results to CSV...")
        csv_file = save_results_to_csv(phenotype_results)
        phenotype_results['results_csv'] = csv_file
        print(f"✅ Results saved to: {csv_file}")
        
        # Step 7: Generate visualization
        print("\n📊 Step 7: Generating visualization...")
        viz_file = generate_phenotype_visualization(phenotype_results)
        phenotype_results['visualization_file'] = viz_file
        print(f"✅ Visualization saved to: {viz_file}")
        
        # Step 8: Save to ExperimentResult.txt
        print("\n📄 Step 8: Saving to ExperimentResult.txt...")
        save_to_experiment_result(phenotype_results)
        print("✅ Results saved to ExperimentResult.txt")
        
        # Optional Step 9: Extended analysis (if enabled)
        if ENABLE_EXTENDED_ANALYSIS:
            print("\n🔬 Step 9: Running extended analysis...")
            print("  (Environmental conditions, nutrient limitations, metabolite production)")
            
            # Create a fresh model copy for extended analysis
            extended_model = load_model()
            configure_medium(extended_model)
            
            # Run extended analyses
            extended_results = {}
            extended_results['environmental'] = analyze_environmental_conditions(extended_model)
            extended_results['nutrient_limitations'] = analyze_nutrient_limitations(extended_model)
            extended_results['metabolite_production'] = analyze_metabolite_production(extended_model)
            
            # Generate extended visualizations
            extended_viz = generate_extended_visualizations(extended_results)
            
            phenotype_results['extended_analysis'] = extended_results
            phenotype_results['extended_visualizations'] = extended_viz
            
            print("✅ Extended analysis completed")
        
        print("\n" + "=" * 80)
        print("🎉 PHENOTYPE PREDICTION ANALYSIS COMPLETED SUCCESSFULLY!")
        print(f"📁 Results directory: {OUTPUT_DIR}")
        print(f"📊 Growth prediction: {'GROWTH' if can_grow else 'NO GROWTH'}")
        print(f"📈 Growth rate: {growth_rate:.{GROWTH_RATE_PRECISION}f} h⁻¹")
        if ENABLE_EXTENDED_ANALYSIS:
            print(f"🔬 Extended analysis: INCLUDED")
        print("=" * 80)
        
        return {
            'success': True,
            'output_directory': OUTPUT_DIR,
            'phenotype_results': phenotype_results
        }
        
    except Exception as e:
        error_msg = f"Phenotype prediction analysis failed: {str(e)}"
        print(f"\n❌ {error_msg}")
        
        # Save error information
        error_file = os.path.join(OUTPUT_DIR, f"phenotype_prediction_error_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        with open(error_file, 'w') as f:
            f.write(f"Phenotype Prediction Analysis Error\n")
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
# HELPER FUNCTIONS (REWRITTEN FOR SINGLE CONDITION PREDICTION)
# =============================================================================

def load_model():
    """
    Load the metabolic model
    Simplified version for single condition prediction
    """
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
        
        print(f"  ✓ Model loaded: {model.id}")
        print(f"  ✓ Reactions: {len(model.reactions)}")
        print(f"  ✓ Metabolites: {len(model.metabolites)}")
        print(f"  ✓ Genes: {len(model.genes)}")
        
        return model
        
    except Exception as e:
        raise Exception(f"Failed to load model: {str(e)}")

def save_results_to_csv(phenotype_results):
    """
    Save phenotype prediction results to CSV file
    Format compatible with result_extractor expectations
    """
    csv_file = os.path.join(OUTPUT_DIR, "phenotype_prediction_results.csv")
    
    # Create DataFrame with results
    df = pd.DataFrame([{
        'model_name': MODEL_NAME,
        'carbon_source': CARBON_SOURCE_EXCHANGE,
        'oxygen_availability': OXYGEN_AVAILABILITY,
        'gene_knockouts': ', '.join(GENE_KNOCKOUT_LIST) if GENE_KNOCKOUT_LIST else 'None',
        'optimization_status': phenotype_results['optimization_status'],
        'growth_rate': phenotype_results['growth_rate'],
        'can_grow': phenotype_results['can_grow'],
        'phenotype': phenotype_results['phenotype'],
        'growth_threshold': phenotype_results['growth_threshold']
    }])
    
    df.to_csv(csv_file, index=False)
    return csv_file

def generate_phenotype_visualization(phenotype_results):
    """
    Generate simple visualization of phenotype prediction
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=FIGURE_SIZE)
    
    # Left: Growth rate bar
    growth_rate = phenotype_results['growth_rate']
    threshold = phenotype_results['growth_threshold']
    can_grow = phenotype_results['can_grow']
    
    color = '#2E8B57' if can_grow else '#DC143C'
    ax1.bar(['Predicted\nGrowth Rate'], [growth_rate], color=color, alpha=0.7, edgecolor='black', linewidth=2)
    ax1.axhline(y=threshold, color='orange', linestyle='--', linewidth=2, label=f'Threshold: {threshold} h⁻¹')
    ax1.set_ylabel('Growth Rate (h⁻¹)', fontsize=12, fontweight='bold')
    ax1.set_title('Growth Rate Prediction', fontsize=14, fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3, axis='y')
    
    # Add value label
    ax1.text(0, growth_rate + threshold * 0.1, f'{growth_rate:.{GROWTH_RATE_PRECISION}f}',
             ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    # Right: Phenotype classification
    phenotype_text = 'GROWTH' if can_grow else 'NO GROWTH'
    phenotype_color = '#90EE90' if can_grow else '#FFB6C1'
    
    ax2.text(0.5, 0.5, phenotype_text, ha='center', va='center',
             fontsize=32, fontweight='bold', color='black',
             bbox=dict(boxstyle='round,pad=1', facecolor=phenotype_color, edgecolor='black', linewidth=3))
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.axis('off')
    ax2.set_title('Phenotype Classification', fontsize=14, fontweight='bold')
    
    # Add conditions as subtitle
    conditions = f"Carbon: {CARBON_SOURCE_EXCHANGE}\nOxygen: {OXYGEN_AVAILABILITY}"
    if GENE_KNOCKOUT_LIST:
        conditions += f"\nKnockouts: {', '.join(GENE_KNOCKOUT_LIST)}"
    ax2.text(0.5, 0.15, conditions, ha='center', va='center', fontsize=10, style='italic')
    
    plt.tight_layout()
    
    viz_file = os.path.join(OUTPUT_DIR, f"phenotype_prediction.{FIGURE_FORMAT}")
    plt.savefig(viz_file, dpi=DPI, bbox_inches='tight')
    plt.close()
    
    return viz_file

def save_to_experiment_result(phenotype_results, analysis_summary=None):
    """
    Save results to ExperimentResult.txt
    Following FBA/Gene Knockout optimization pattern
    analysis_summary parameter is optional for backward compatibility
    """
    try:
        # Use EXPERIMENT_RESULT_FILE if configured, otherwise use fallback
        result_file = EXPERIMENT_RESULT_FILE if EXPERIMENT_RESULT_FILE and EXPERIMENT_RESULT_FILE != "{{EXPERIMENT_RESULT_FILE}}" else "BioLLM/BaseText/ExperimentResult.txt"
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(result_file), exist_ok=True)
        
        with open(result_file, 'w') as f:
            f.write(f"\n{'='*80}\n")
            f.write(f"PHENOTYPE PREDICTION ANALYSIS RESULTS\n")
            f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Model: {MODEL_NAME}\n")
            f.write(f"{'='*80}\n\n")
            
            # Carbon source and oxygen
            f.write(f"Carbon Source: {CARBON_SOURCE_EXCHANGE}\n")
            f.write(f"Oxygen Availability: {OXYGEN_AVAILABILITY}\n")
            f.write(f"Medium Type: {MEDIUM_TYPE}\n")
            
            # Gene knockouts
            if GENE_KNOCKOUT_LIST:
                f.write(f"Gene Knockouts: {', '.join(GENE_KNOCKOUT_LIST)}\n")
            else:
                f.write(f"Gene Knockouts: None (wildtype)\n")
            
            # Nutrient constraints
            if NUTRIENT_AVAILABILITY:
                f.write(f"Nutrient Constraints: {NUTRIENT_AVAILABILITY}\n")
            
            f.write(f"\n{'='*80}\n")
            f.write(f"PHENOTYPE PREDICTION RESULTS\n")
            f.write(f"{'='*80}\n\n")
            
            # Results
            f.write(f"Optimization Status: {phenotype_results['optimization_status']}\n")
            f.write(f"Growth Rate: {phenotype_results['growth_rate']:.{GROWTH_RATE_PRECISION}f} h⁻¹\n")
            f.write(f"Growth Threshold: {phenotype_results['growth_threshold']} h⁻¹\n")
            f.write(f"Can Grow: {phenotype_results['can_grow']}\n")
            f.write(f"Phenotype: {phenotype_results['phenotype']}\n")
            
            f.write(f"\n{'='*80}\n")
            f.write(f"OUTPUT FILES\n")
            f.write(f"{'='*80}\n\n")
            
            f.write(f"Output Directory: {OUTPUT_DIR}\n")
            f.write(f"Results CSV: {phenotype_results['results_csv']}\n")
            f.write(f"Visualization: {phenotype_results['visualization_file']}\n")
            
            f.write(f"\n{'='*80}\n")
            
    except Exception as e:
        print(f"Warning: Could not save to ExperimentResult.txt: {e}")

# =============================================================================
# EXTENDED ANALYSIS FUNCTIONS (OPTIONAL - CONTROLLED BY ENABLE_EXTENDED_ANALYSIS)
# =============================================================================
# These functions provide richer insights through multi-condition analysis
# They are preserved from the original implementation for optional use

def analyze_environmental_conditions(model):
    """Analyze cell phenotypes under different environmental conditions"""
    results = {}
    
    # 1. Aerobic condition
    print("  🔄 Analyzing aerobic conditions...")
    try:
        model_aerobic = model.copy()
    except:
        model_aerobic = model
    model_aerobic.reactions.EX_o2_e.lower_bound = AEROBIC_OXYGEN_UPTAKE
    solution_aerobic = model_aerobic.optimize()
    
    if solution_aerobic.status == 'optimal':
        results['aerobic'] = {
            'growth_rate': solution_aerobic.objective_value,
            'glucose_uptake': -solution_aerobic.fluxes['EX_glc__D_e'],
            'oxygen_uptake': -solution_aerobic.fluxes['EX_o2_e'],
            'co2_production': solution_aerobic.fluxes['EX_co2_e'],
            'acetate_production': solution_aerobic.fluxes['EX_ac_e']
        }
        print(f"    Growth rate: {solution_aerobic.objective_value:.{GROWTH_RATE_PRECISION}f} h⁻¹")
    
    # 2. Anaerobic condition
    print("  🔄 Analyzing anaerobic conditions...")
    try:
        model_anaerobic = model.copy()
    except:
        model_anaerobic = model
    model_anaerobic.reactions.EX_o2_e.lower_bound = ANAEROBIC_OXYGEN_UPTAKE
    solution_anaerobic = model_anaerobic.optimize()
    
    if solution_anaerobic.status == 'optimal':
        results['anaerobic'] = {
            'growth_rate': solution_anaerobic.objective_value,
            'glucose_uptake': -solution_anaerobic.fluxes['EX_glc__D_e'],
            'oxygen_uptake': -solution_anaerobic.fluxes['EX_o2_e'],
            'co2_production': solution_anaerobic.fluxes['EX_co2_e'],
            'acetate_production': solution_anaerobic.fluxes['EX_ac_e'],
            'ethanol_production': solution_anaerobic.fluxes['EX_etoh_e'],
            'formate_production': solution_anaerobic.fluxes['EX_for_e']
        }
        print(f"    Growth rate: {solution_anaerobic.objective_value:.{GROWTH_RATE_PRECISION}f} h⁻¹")
    
    return results

def generate_extended_visualizations(extended_results):
    """
    Generate visualizations for extended analysis results
    """
    viz_files = []
    
    try:
        # Simple summary visualization
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Extract some summary metrics
        summary_text = "Extended Analysis Summary\n\n"
        
        if 'environmental' in extended_results:
            env = extended_results['environmental']
            if 'aerobic' in env:
                summary_text += f"Aerobic growth: {env['aerobic'].get('growth_rate', 0):.3f} h⁻¹\n"
            if 'anaerobic' in env:
                summary_text += f"Anaerobic growth: {env['anaerobic'].get('growth_rate', 0):.3f} h⁻¹\n"
        
        ax.text(0.5, 0.5, summary_text, ha='center', va='center', fontsize=12,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        ax.axis('off')
        
        viz_file = os.path.join(OUTPUT_DIR, f"extended_analysis_summary.{FIGURE_FORMAT}")
        plt.savefig(viz_file, dpi=DPI, bbox_inches='tight')
        plt.close()
        viz_files.append(viz_file)
        
    except Exception as e:
        print(f"  ⚠️  Warning: Extended visualization generation failed: {e}")
    
    return viz_files

def analyze_nutrient_limitations(model):
    """Analyze the effects of nutrient limitation on growth"""
    results = {}
    
    def test_nutrient_limitation(model, nutrient_exchange, concentrations, nutrient_name):
        """Test the effect of limiting a specific nutrient"""
        nutrient_results = {'concentration': [], 'growth_rate': [], 'nutrient_uptake': []}
        
        for conc in concentrations:
            try:
                test_model = model.copy()
            except:
                test_model = model
            test_model.reactions.get_by_id(nutrient_exchange).lower_bound = -conc
            
            solution = test_model.optimize()
            if solution.status == 'optimal':
                nutrient_results['concentration'].append(conc)
                nutrient_results['growth_rate'].append(solution.objective_value)
                nutrient_results['nutrient_uptake'].append(-solution.fluxes[nutrient_exchange])
            else:
                nutrient_results['concentration'].append(conc)
                nutrient_results['growth_rate'].append(0)
                nutrient_results['nutrient_uptake'].append(0)
        
        return pd.DataFrame(nutrient_results)
    
    # Test glucose limitation
    print("  🔄 Testing glucose limitation...")
    glucose_results = test_nutrient_limitation(model, 'EX_glc__D_e', GLUCOSE_CONCENTRATIONS, 'Glucose')
    results['glucose_limitation'] = glucose_results
    
    # Test oxygen limitation
    print("  🔄 Testing oxygen limitation...")
    oxygen_results = test_nutrient_limitation(model, 'EX_o2_e', OXYGEN_CONCENTRATIONS, 'Oxygen')
    results['oxygen_limitation'] = oxygen_results
    
    # Test phosphate limitation
    print("  🔄 Testing phosphate limitation...")
    phosphate_results = test_nutrient_limitation(model, 'EX_pi_e', PHOSPHATE_CONCENTRATIONS, 'Phosphate')
    results['phosphate_limitation'] = phosphate_results
    
    return results

def analyze_metabolite_production(model):
    """Analyze metabolite production under different conditions"""
    conditions_to_test = [
        ('Normal aerobic', {}),
        ('Anaerobic', {'EX_o2_e': (0.0, 0.0)}),
        ('High glucose aerobic', {'EX_glc__D_e': (HIGH_GLUCOSE_UPTAKE, 1000.0)}),
        ('Low glucose aerobic', {'EX_glc__D_e': (LOW_GLUCOSE_UPTAKE, 1000.0)}),
        ('Glucose limited anaerobic', {'EX_o2_e': (0.0, 0.0), 'EX_glc__D_e': (LOW_GLUCOSE_UPTAKE, 1000.0)}),
        ('Phosphate limited', {'EX_pi_e': (-1.0, 1000.0)}),
        ('Multiple limitations', {'EX_o2_e': (0.0, 0.0), 'EX_glc__D_e': (LOW_GLUCOSE_UPTAKE, 1000.0), 'EX_pi_e': (-0.5, 1000.0)})
    ]
    
    metabolite_results = []
    
    for condition_name, modifications in conditions_to_test:
        print(f"  🔄 Testing {condition_name}...")
        try:
            test_model = model.copy()
        except:
            test_model = model
        
        # Apply modifications
        for rxn_id, bounds in modifications.items():
            test_model.reactions.get_by_id(rxn_id).bounds = bounds
        
        solution = test_model.optimize()
        
        if solution.status == 'optimal':
            # Get exchange fluxes for key metabolites
            exchange_fluxes = {}
            for metabolite in KEY_METABOLITES:
                if metabolite in solution.fluxes:
                    flux = solution.fluxes[metabolite]
                    if abs(flux) > FLUX_THRESHOLD:
                        exchange_fluxes[metabolite] = flux
            
            metabolite_results.append({
                'condition': condition_name,
                'growth_rate': solution.objective_value,
                'exchange_fluxes': exchange_fluxes
            })
    
    return metabolite_results

def perform_statistical_analysis(phenotype_results):
    """Perform statistical analysis on the results"""
    stats_results = {}
    
    # Calculate half-maximal concentrations (Km values)
    if ENABLE_KM_ANALYSIS:
        def find_km(data, max_growth=None):
            if max_growth is None:
                max_growth = max(data['growth_rate'])
            half_max = max_growth / 2
            
            diff = [abs(gr - half_max) for gr in data['growth_rate']]
            min_idx = diff.index(min(diff))
            return data['concentration'][min_idx]
        
        if 'glucose_limitation' in phenotype_results:
            glucose_km = find_km(phenotype_results['glucose_limitation'].to_dict('list'))
            stats_results['glucose_km'] = glucose_km
        
        if 'oxygen_limitation' in phenotype_results:
            oxygen_km = find_km(phenotype_results['oxygen_limitation'].to_dict('list'))
            stats_results['oxygen_km'] = oxygen_km
        
        if 'phosphate_limitation' in phenotype_results:
            phosphate_km = find_km(phenotype_results['phosphate_limitation'].to_dict('list'))
            stats_results['phosphate_km'] = phosphate_km
    
    return stats_results

def generate_visualizations(phenotype_results):
    """Generate comprehensive visualizations"""
    viz_files = []
    
    # Create comprehensive figure
    fig = plt.figure(figsize=FIGURE_SIZE)
    
    # 1. Growth rate comparison
    ax1 = plt.subplot(2, 4, 1)
    if 'aerobic' in phenotype_results and 'anaerobic' in phenotype_results:
        conditions = ['Aerobic', 'Anaerobic']
        growth_rates = [phenotype_results['aerobic']['growth_rate'], 
                       phenotype_results['anaerobic']['growth_rate']]
        bars1 = ax1.bar(conditions, growth_rates, color=[COLORS['aerobic'], COLORS['anaerobic']])
        ax1.set_ylabel('Growth Rate (h⁻¹)')
        ax1.set_title('Growth Rate: Aerobic vs Anaerobic')
        ax1.grid(True, alpha=0.3)
        
        # Add value labels
        for bar, value in zip(bars1, growth_rates):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                     f'{value:.{GROWTH_RATE_PRECISION}f}', ha='center', va='bottom')
    
    # 2. Glucose limitation curve
    ax2 = plt.subplot(2, 4, 2)
    if 'glucose_limitation' in phenotype_results:
        glucose_data = phenotype_results['glucose_limitation']
        ax2.plot(glucose_data['concentration'], glucose_data['growth_rate'], 
                'o-', linewidth=2, markersize=8, color=COLORS['glucose'])
        ax2.set_xlabel('Glucose Concentration (mmol/gDW/h)')
        ax2.set_ylabel('Growth Rate (h⁻¹)')
        ax2.set_title('Effect of Glucose Limitation')
        ax2.grid(True, alpha=0.3)
    
    # 3. Oxygen limitation curve
    ax3 = plt.subplot(2, 4, 3)
    if 'oxygen_limitation' in phenotype_results:
        oxygen_data = phenotype_results['oxygen_limitation']
        ax3.plot(oxygen_data['concentration'], oxygen_data['growth_rate'], 
                'o-', linewidth=2, markersize=8, color=COLORS['oxygen'])
        ax3.set_xlabel('Oxygen Concentration (mmol/gDW/h)')
        ax3.set_ylabel('Growth Rate (h⁻¹)')
        ax3.set_title('Effect of Oxygen Limitation')
        ax3.grid(True, alpha=0.3)
    
    # 4. Phosphate limitation curve
    ax4 = plt.subplot(2, 4, 4)
    if 'phosphate_limitation' in phenotype_results:
        phosphate_data = phenotype_results['phosphate_limitation']
        ax4.plot(phosphate_data['concentration'], phosphate_data['growth_rate'], 
                'o-', linewidth=2, markersize=8, color=COLORS['phosphate'])
        ax4.set_xlabel('Phosphate Concentration (mmol/gDW/h)')
        ax4.set_ylabel('Growth Rate (h⁻¹)')
        ax4.set_title('Effect of Phosphate Limitation')
        ax4.grid(True, alpha=0.3)
    
    # 5-8. Additional subplots for metabolite production
    if 'metabolite_production' in phenotype_results:
        metabolite_data = phenotype_results['metabolite_production']
        
        # Growth rate comparison across conditions
        ax5 = plt.subplot(2, 4, 5)
        conditions = [item['condition'] for item in metabolite_data]
        growth_rates = [item['growth_rate'] for item in metabolite_data]
        bars5 = ax5.bar(range(len(conditions)), growth_rates, color='lightblue')
        ax5.set_ylabel('Growth Rate (h⁻¹)')
        ax5.set_title('Growth Rate Across Conditions')
        ax5.set_xticks(range(len(conditions)))
        ax5.set_xticklabels(conditions, rotation=45, ha='right')
        ax5.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # Save main comprehensive visualization
    viz_file = os.path.join(OUTPUT_DIR, f"phenotype_prediction_analysis.{FIGURE_FORMAT}")
    plt.savefig(viz_file, dpi=DPI, bbox_inches='tight')
    plt.close()
    viz_files.append(viz_file)
    
    # Generate additional individual visualizations
    print("📊 Generating additional individual visualizations...")
    
    # 1. Growth rate comparison chart
    if 'aerobic' in phenotype_results and 'anaerobic' in phenotype_results:
        fig, ax = plt.subplots(figsize=(8, 6))
        conditions = ['Aerobic', 'Anaerobic']
        growth_rates = [phenotype_results['aerobic']['growth_rate'], 
                       phenotype_results['anaerobic']['growth_rate']]
        bars = ax.bar(conditions, growth_rates, color=[COLORS['aerobic'], COLORS['anaerobic']])
        ax.set_ylabel('Growth Rate (h⁻¹)')
        ax.set_title('Growth Rate Comparison: Aerobic vs Anaerobic')
        ax.grid(True, alpha=0.3)
        
        # Add value labels
        for bar, value in zip(bars, growth_rates):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                   f'{value:.{GROWTH_RATE_PRECISION}f}', ha='center', va='bottom')
        
        growth_chart_file = os.path.join(OUTPUT_DIR, f"growth_rate_comparison.{FIGURE_FORMAT}")
        plt.savefig(growth_chart_file, dpi=DPI, bbox_inches='tight')
        plt.close()
        viz_files.append(growth_chart_file)
    
    # 2. Nutrient limitation curves
    if 'glucose_limitation' in phenotype_results:
        fig, ax = plt.subplots(figsize=(10, 6))
        glucose_data = phenotype_results['glucose_limitation']
        ax.plot(glucose_data['concentration'], glucose_data['growth_rate'], 
                'o-', linewidth=2, markersize=8, color=COLORS['glucose'])
        ax.set_xlabel('Glucose Concentration (mmol/gDW/h)')
        ax.set_ylabel('Growth Rate (h⁻¹)')
        ax.set_title('Glucose Limitation Curve')
        ax.grid(True, alpha=0.3)
        
        glucose_curve_file = os.path.join(OUTPUT_DIR, f"glucose_limitation_curve.{FIGURE_FORMAT}")
        plt.savefig(glucose_curve_file, dpi=DPI, bbox_inches='tight')
        plt.close()
        viz_files.append(glucose_curve_file)
    
    # 3. Oxygen limitation curves
    if 'oxygen_limitation' in phenotype_results:
        fig, ax = plt.subplots(figsize=(10, 6))
        oxygen_data = phenotype_results['oxygen_limitation']
        ax.plot(oxygen_data['concentration'], oxygen_data['growth_rate'], 
                'o-', linewidth=2, markersize=8, color=COLORS['oxygen'])
        ax.set_xlabel('Oxygen Concentration (mmol/gDW/h)')
        ax.set_ylabel('Growth Rate (h⁻¹)')
        ax.set_title('Oxygen Limitation Curve')
        ax.grid(True, alpha=0.3)
        
        oxygen_curve_file = os.path.join(OUTPUT_DIR, f"oxygen_limitation_curve.{FIGURE_FORMAT}")
        plt.savefig(oxygen_curve_file, dpi=DPI, bbox_inches='tight')
        plt.close()
        viz_files.append(oxygen_curve_file)
    
    # 4. Phosphate limitation curves
    if 'phosphate_limitation' in phenotype_results:
        fig, ax = plt.subplots(figsize=(10, 6))
        phosphate_data = phenotype_results['phosphate_limitation']
        ax.plot(phosphate_data['concentration'], phosphate_data['growth_rate'], 
                'o-', linewidth=2, markersize=8, color=COLORS['phosphate'])
        ax.set_xlabel('Phosphate Concentration (mmol/gDW/h)')
        ax.set_ylabel('Growth Rate (h⁻¹)')
        ax.set_title('Phosphate Limitation Curve')
        ax.grid(True, alpha=0.3)
        
        phosphate_curve_file = os.path.join(OUTPUT_DIR, f"phosphate_limitation_curve.{FIGURE_FORMAT}")
        plt.savefig(phosphate_curve_file, dpi=DPI, bbox_inches='tight')
        plt.close()
        viz_files.append(phosphate_curve_file)
    
    # 5. Metabolite production heatmap
    if 'metabolite_production' in phenotype_results:
        metabolite_data = phenotype_results['metabolite_production']
        if len(metabolite_data) > 1:
            fig, ax = plt.subplots(figsize=(12, 8))
            
            # Create data matrix for heatmap
            conditions = [item['condition'] for item in metabolite_data]
            metabolites = list(metabolite_data[0]['production_rates'].keys())
            
            data_matrix = []
            for item in metabolite_data:
                row = [item['production_rates'].get(met, 0) for met in metabolites]
                data_matrix.append(row)
            
            data_matrix = np.array(data_matrix)
            
            im = ax.imshow(data_matrix, cmap='viridis', aspect='auto')
            ax.set_xticks(range(len(metabolites)))
            ax.set_xticklabels(metabolites, rotation=45, ha='right')
            ax.set_yticks(range(len(conditions)))
            ax.set_yticklabels(conditions)
            ax.set_title('Metabolite Production Heatmap')
            
            # Add colorbar
            cbar = plt.colorbar(im, ax=ax)
            cbar.set_label('Production Rate (mmol/gDW/h)')
            
            # Add text annotations
            for i in range(len(conditions)):
                for j in range(len(metabolites)):
                    text = ax.text(j, i, f'{data_matrix[i, j]:.2f}',
                                 ha="center", va="center", color="white" if data_matrix[i, j] < data_matrix.max()/2 else "black")
            
            metabolite_heatmap_file = os.path.join(OUTPUT_DIR, f"metabolite_production_heatmap.{FIGURE_FORMAT}")
            plt.savefig(metabolite_heatmap_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            viz_files.append(metabolite_heatmap_file)
    
    print(f"✅ Generated {len(viz_files)} visualization files")
    return viz_files

# =============================================================================
# EXTENDED ANALYSIS VISUALIZATION FUNCTIONS
# =============================================================================
# Preserved from original implementation for optional extended analysis

def generate_additional_visualizations_extended(phenotype_results):
    """Generate additional PNG visualizations for extended analysis (not used in standard mode)"""
    viz_files = []
    
    try:
        # 1. Growth rate comparison bar chart (only for extended analysis)
        if 'aerobic' in phenotype_results and 'anaerobic' in phenotype_results:
            fig, ax = plt.subplots(figsize=(10, 8))
            conditions = ['Aerobic', 'Anaerobic']
            growth_rates = [phenotype_results['aerobic']['growth_rate'], 
                           phenotype_results['anaerobic']['growth_rate']]
            colors = ['#2E8B57', '#DC143C']
            
            bars = ax.bar(conditions, growth_rates, color=colors, alpha=0.8, edgecolor='black', linewidth=2)
            ax.set_ylabel('Growth Rate (h⁻¹)', fontsize=12, fontweight='bold')
            ax.set_title('Growth Rate Comparison: Aerobic vs Anaerobic Conditions', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3, axis='y')
            
            # Add value labels on bars
            for bar, rate in zip(bars, growth_rates):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                       f'{rate:.3f}', ha='center', va='bottom', 
                       fontsize=11, fontweight='bold')
            
            plt.tight_layout()
            growth_chart_file = os.path.join(OUTPUT_DIR, f"growth_rate_comparison_detailed.{FIGURE_FORMAT}")
            plt.savefig(growth_chart_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            viz_files.append(growth_chart_file)
        
        # 2. Nutrient limitation comprehensive plot
        if any(key in phenotype_results for key in ['glucose_limitation', 'oxygen_limitation', 'phosphate_limitation']):
            fig, axes = plt.subplots(2, 2, figsize=(16, 12))
            fig.suptitle('Comprehensive Nutrient Limitation Analysis', fontsize=16, fontweight='bold')
            
            plot_idx = 0
            nutrients = ['glucose_limitation', 'oxygen_limitation', 'phosphate_limitation']
            colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
            
            for i, nutrient in enumerate(nutrients):
                if nutrient in phenotype_results and plot_idx < 3:
                    row, col = plot_idx // 2, plot_idx % 2
                    ax = axes[row, col]
                    
                    data = phenotype_results[nutrient]
                    ax.plot(data['concentration'], data['growth_rate'], 
                           'o-', linewidth=3, markersize=8, color=colors[i], 
                           markerfacecolor='white', markeredgecolor=colors[i], markeredgewidth=2)
                    ax.set_xlabel(f'{nutrient.replace("_", " ").title()} Concentration (mmol/gDW/h)', fontsize=11)
                    ax.set_ylabel('Growth Rate (h⁻¹)', fontsize=11)
                    ax.set_title(f'{nutrient.replace("_", " ").title()} Limitation Curve', fontsize=12, fontweight='bold')
                    ax.grid(True, alpha=0.3)
                    ax.set_facecolor('#F8F9FA')
                    
                    plot_idx += 1
            
            # Hide unused subplot
            if plot_idx < 4:
                axes[1, 1].set_visible(False)
            
            plt.tight_layout()
            nutrient_plot_file = os.path.join(OUTPUT_DIR, f"nutrient_limitation_comprehensive.{FIGURE_FORMAT}")
            plt.savefig(nutrient_plot_file, dpi=DPI, bbox_inches='tight')
            plt.close()
            viz_files.append(nutrient_plot_file)
        
        # 3. Metabolite production radar chart
        if 'metabolite_production' in phenotype_results:
            metabolite_data = phenotype_results['metabolite_production']
            if len(metabolite_data) > 0:
                fig, ax = plt.subplots(figsize=(12, 10), subplot_kw=dict(projection='polar'))
                
                # Get all metabolites across all conditions
                all_metabolites = set()
                for item in metabolite_data:
                    all_metabolites.update(item['production_rates'].keys())
                all_metabolites = list(all_metabolites)
                
                if len(all_metabolites) > 0:
                    angles = np.linspace(0, 2 * np.pi, len(all_metabolites), endpoint=False).tolist()
                    angles += angles[:1]  # Complete the circle
                    
                    colors = plt.cm.Set3(np.linspace(0, 1, len(metabolite_data)))
                    
                    for i, item in enumerate(metabolite_data):
                        values = [item['production_rates'].get(met, 0) for met in all_metabolites]
                        values += values[:1]  # Complete the circle
                        
                        ax.plot(angles, values, 'o-', linewidth=2, label=item['condition'], color=colors[i])
                        ax.fill(angles, values, alpha=0.25, color=colors[i])
                    
                    ax.set_xticks(angles[:-1])
                    ax.set_xticklabels(all_metabolites, fontsize=10)
                    ax.set_title('Metabolite Production Profile Comparison', fontsize=14, fontweight='bold', pad=20)
                    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
                    ax.grid(True)
                    
                    plt.tight_layout()
                    radar_file = os.path.join(OUTPUT_DIR, f"metabolite_production_radar.{FIGURE_FORMAT}")
                    plt.savefig(radar_file, dpi=DPI, bbox_inches='tight')
                    plt.close()
                    viz_files.append(radar_file)
        
        # 4. Statistical analysis summary plot
        if 'statistical_analysis' in phenotype_results:
            stats = phenotype_results['statistical_analysis']
            numeric_stats = {k: v for k, v in stats.items() if isinstance(v, (int, float))}
            
            if len(numeric_stats) > 0:
                fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
                fig.suptitle('Statistical Analysis Summary', fontsize=16, fontweight='bold')
                
                # Bar chart of statistical parameters
                params = list(numeric_stats.keys())
                values = list(numeric_stats.values())
                colors = plt.cm.viridis(np.linspace(0, 1, len(params)))
                
                bars = ax1.bar(range(len(params)), values, color=colors, alpha=0.8, edgecolor='black')
                ax1.set_xlabel('Statistical Parameters', fontsize=12)
                ax1.set_ylabel('Values', fontsize=12)
                ax1.set_title('Statistical Parameters Values', fontsize=14, fontweight='bold')
                ax1.set_xticks(range(len(params)))
                ax1.set_xticklabels(params, rotation=45, ha='right')
                ax1.grid(True, alpha=0.3, axis='y')
                
                # Add value labels
                for bar, value in zip(bars, values):
                    height = bar.get_height()
                    ax1.text(bar.get_x() + bar.get_width()/2., height + max(values)*0.01,
                           f'{value:.3f}', ha='center', va='bottom', fontsize=10)
                
                # Pie chart of parameter categories
                categories = {'Growth': 0, 'Metabolism': 0, 'Other': 0}
                for param in params:
                    if any(keyword in param.lower() for keyword in ['growth', 'rate', 'km']):
                        categories['Growth'] += 1
                    elif any(keyword in param.lower() for keyword in ['flux', 'metabolite', 'production']):
                        categories['Metabolism'] += 1
                    else:
                        categories['Other'] += 1
                
                ax2.pie(categories.values(), labels=categories.keys(), autopct='%1.1f%%', 
                       colors=['#FF9999', '#66B2FF', '#99FF99'], startangle=90)
                ax2.set_title('Parameter Categories Distribution', fontsize=14, fontweight='bold')
                
                plt.tight_layout()
                stats_plot_file = os.path.join(OUTPUT_DIR, f"statistical_analysis_summary.{FIGURE_FORMAT}")
                plt.savefig(stats_plot_file, dpi=DPI, bbox_inches='tight')
                plt.close()
                viz_files.append(stats_plot_file)
        
        # 5. Analysis summary dashboard
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle(f'Phenotype Prediction Analysis Dashboard - {MODEL_NAME}', fontsize=16, fontweight='bold')
        
        # Summary metrics
        metrics = {
            'Conditions Analyzed': len(phenotype_results.get('metabolite_production', [])),
            'Nutrients Tested': len([k for k in phenotype_results.keys() if 'limitation' in k]),
            'Max Growth Rate': max([
                phenotype_results.get('aerobic', {}).get('growth_rate', 0),
                phenotype_results.get('anaerobic', {}).get('growth_rate', 0)
            ]),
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
        
        # File generation status
        file_status = {
            'Main Analysis': '✓ Generated',
            'Individual Plots': '✓ Generated', 
            'Additional Visualizations': '✓ Generated',
            'Final Report': '✓ Generated'
        }
        
        ax2.axis('tight')
        ax2.axis('off')
        status_data = [[k, v] for k, v in file_status.items()]
        status_table = ax2.table(cellText=status_data, colLabels=['Component', 'Status'], 
                                cellLoc='center', loc='center', bbox=[0, 0, 1, 1])
        status_table.auto_set_font_size(False)
        status_table.set_fontsize(12)
        status_table.scale(1, 2)
        ax2.set_title('Generation Status', fontsize=14, fontweight='bold')
        
        # Hide unused subplots
        ax3.set_visible(False)
        ax4.set_visible(False)
        
        plt.tight_layout()
        dashboard_file = os.path.join(OUTPUT_DIR, f"analysis_dashboard.{FIGURE_FORMAT}")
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
    else:
        print(f"\n❌ Analysis failed: {result['error']}")
        if 'error_file' in result:
            print(f"📄 Error details saved to: {result['error_file']}")
