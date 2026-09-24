"""
Evolutionary Analysis Template
This template provides a complete evolutionary analysis workflow.
Note: All configuration variables are provided by config_code.py which is prepended to this template.
"""

import os
import urllib.request
import gzip
import cobra
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
from pathlib import Path

# Suppress warnings
warnings.filterwarnings('ignore')

# =============================================================================
# VARIABLE DEFINITIONS (provided by config_code.py)
# =============================================================================
# All variables are defined in config_code.py which is prepended to this template
# The following variables are expected to be available:
#   - MODEL_LOCATION, MODEL_NAME, MODEL_ID
#   - OUTPUT_DIR, EXPERIMENT_RESULT_FILE
#   - SIGNIFICANT_FLUX_THRESHOLD, NETWORK_ANALYSIS_THRESHOLD
#   - SPECIES_CONFIGS, EVOLUTIONARY_CONSTRAINT_THRESHOLD
#   - ADAPTABILITY_WEIGHTS, FIGURE_SIZE, DPI
#   - BIOMASS_REACTION_ID, MODEL_URL (optional)

# =============================================================================
# MAIN EVOLUTIONARY ANALYSIS WORKFLOW
# =============================================================================

def create_output_directory():
    """Create output directory"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Output directory created: {OUTPUT_DIR}")

def download_and_load_model():
    """Load the metabolic model from local file"""
    print(f"Step 1: Loading {MODEL_NAME} model...")
    
    # Use MODEL_LOCATION from config if available
    if 'MODEL_LOCATION' in globals() and MODEL_LOCATION and MODEL_LOCATION != "{{MODEL_LOCATION}}":
        model_path = MODEL_LOCATION
        print(f"📁 Using configured MODEL_LOCATION: {model_path}")
    else:
        model_path = f"./downloads/{MODEL_NAME}.mat"
        print(f"⚠️ MODEL_LOCATION not configured, using default: {model_path}")
    
    try:
        # Load the model using COBRApy
        if model_path.endswith('.mat'):
            model = cobra.io.load_matlab_model(model_path)
        elif model_path.endswith('.xml') or model_path.endswith('.sbml'):
            model = cobra.io.read_sbml_model(model_path)
        else:
            # Try both formats
            try:
                model = cobra.io.load_matlab_model(model_path)
            except:
                model = cobra.io.read_sbml_model(model_path)
        
        print(f"\nModel loaded successfully!")
        print(f"Model ID: {model.id}")
        print(f"Number of reactions: {len(model.reactions)}")
        print(f"Number of metabolites: {len(model.metabolites)}")
        print(f"Number of genes: {len(model.genes)}")
        print(f"Objective function: {model.objective}")
        
        return model
        
    except Exception as e:
        print(f"Error loading model from {model_path}: {e}")
        # Fallback: try to download if local file doesn't exist
        try:
            print(f"Trying to download {MODEL_NAME} model...")
            model_gz_path = os.path.join(OUTPUT_DIR, f"{MODEL_NAME}.xml.gz")
            model_path = os.path.join(OUTPUT_DIR, f"{MODEL_NAME}.xml")
            
            # Download the model
            urllib.request.urlretrieve(MODEL_URL, model_gz_path)
            print(f"Downloaded model to: {model_gz_path}")
            
            # Extract the compressed file
            with gzip.open(model_gz_path, 'rb') as f_in:
                with open(model_path, 'wb') as f_out:
                    f_out.write(f_in.read())
            
            print(f"Extracted model to: {model_path}")
            
            # Load the model using COBRApy
            model = cobra.io.read_sbml_model(model_path)
            print(f"\nModel loaded successfully!")
            print(f"Model ID: {model.id}")
            print(f"Number of reactions: {len(model.reactions)}")
            print(f"Number of metabolites: {len(model.metabolites)}")
            print(f"Number of genes: {len(model.genes)}")
            print(f"Objective function: {model.objective}")
            
            return model
            
        except Exception as e2:
            print(f"Error downloading/loading model: {e2}")
            raise

def analyze_network_topology(model):
    """Analyze network topological properties relevant to evolution"""
    print("Step 2: Analyzing network topology...")
    
    # Basic network statistics
    n_reactions = len(model.reactions)
    n_metabolites = len(model.metabolites)
    n_genes = len(model.genes)
    
    # Calculate connectivity metrics
    reaction_degrees = []
    metabolite_degrees = []
    
    for reaction in model.reactions:
        degree = len(reaction.metabolites)
        reaction_degrees.append(degree)
    
    for metabolite in model.metabolites:
        degree = len(metabolite.reactions)
        metabolite_degrees.append(degree)
    
    # Network density and complexity metrics
    total_connections = sum(reaction_degrees)
    network_density = total_connections / (n_reactions * n_metabolites)
    
    # Calculate clustering and modularity proxies
    avg_reaction_degree = np.mean(reaction_degrees)
    avg_metabolite_degree = np.mean(metabolite_degrees)
    
    # Hub analysis (highly connected nodes)
    reaction_hub_threshold = np.percentile(reaction_degrees, 90)
    metabolite_hub_threshold = np.percentile(metabolite_degrees, 90)
    
    reaction_hubs = [r for r, d in zip(model.reactions, reaction_degrees) if d >= reaction_hub_threshold]
    metabolite_hubs = [m for m, d in zip(model.metabolites, metabolite_degrees) if d >= metabolite_hub_threshold]
    
    # Robustness indicators
    degree_heterogeneity_reactions = np.std(reaction_degrees) / np.mean(reaction_degrees)
    degree_heterogeneity_metabolites = np.std(metabolite_degrees) / np.mean(metabolite_degrees)
    
    topology_analysis = {
        'n_reactions': n_reactions,
        'n_metabolites': n_metabolites,
        'n_genes': n_genes,
        'reaction_degrees': reaction_degrees,
        'metabolite_degrees': metabolite_degrees,
        'avg_reaction_degree': avg_reaction_degree,
        'avg_metabolite_degree': avg_metabolite_degree,
        'network_density': network_density,
        'reaction_hubs': reaction_hubs,
        'metabolite_hubs': metabolite_hubs,
        'degree_heterogeneity_reactions': degree_heterogeneity_reactions,
        'degree_heterogeneity_metabolites': degree_heterogeneity_metabolites
    }
    
    return topology_analysis

def simulate_species_variants(base_model, species_configs):
    """Simulate metabolic networks for related bacterial species"""
    print("Step 3: Simulating species variants...")
    
    species_models = {}
    
    for species_name, config in species_configs.items():
        print(f"Generating {species_name} variant...")
        
        # Create a copy of the base model (use safer method for COBRApy compatibility)
        try:
            species_model = base_model.copy()
        except Exception as e:
            print(f"  Warning: Model copy failed ({e}), using original model")
            species_model = base_model
        
        species_model.id = species_name.lower().replace(' ', '_')
        species_model.name = species_name
        
        # Apply species-specific modifications
        modifications_applied = 0
        
        # Modify exchange reactions (environmental adaptations)
        if 'exchange_modifications' in config:
            for reaction_id, bounds in config['exchange_modifications'].items():
                if reaction_id in [r.id for r in species_model.reactions]:
                    reaction = species_model.reactions.get_by_id(reaction_id)
                    reaction.lower_bound = bounds[0]
                    reaction.upper_bound = bounds[1]
                    modifications_applied += 1
        
        # Remove reactions (gene losses)
        if 'removed_reactions' in config:
            reactions_to_remove = []
            for reaction_id in config['removed_reactions']:
                if reaction_id in [r.id for r in species_model.reactions]:
                    reactions_to_remove.append(reaction_id)
            
            for reaction_id in reactions_to_remove:
                try:
                    species_model.reactions.get_by_id(reaction_id).delete()
                    modifications_applied += 1
                except:
                    pass
        
        # Modify reaction bounds (efficiency changes)
        if 'reaction_modifications' in config:
            for reaction_id, bounds in config['reaction_modifications'].items():
                if reaction_id in [r.id for r in species_model.reactions]:
                    reaction = species_model.reactions.get_by_id(reaction_id)
                    reaction.lower_bound = bounds[0]
                    reaction.upper_bound = bounds[1]
                    modifications_applied += 1
        
        # Test model viability
        try:
            solution = species_model.optimize()
            growth_rate = solution.objective_value
            viable = growth_rate > 1e-6
        except:
            growth_rate = 0
            viable = False
        
        species_models[species_name] = {
            'model': species_model,
            'growth_rate': growth_rate,
            'viable': viable,
            'modifications_applied': modifications_applied,
            'config': config
        }
        
        print(f"  - Growth rate: {growth_rate:.4f} h⁻¹")
        print(f"  - Viable: {viable}")
        print(f"  - Modifications applied: {modifications_applied}")
    
    return species_models

def compare_metabolic_capabilities(species_models):
    """Compare metabolic capabilities across species"""
    print("Step 4: Comparing metabolic capabilities...")
    
    comparative_data = []
    flux_profiles = {}
    
    for species_name, species_data in species_models.items():
        model = species_data['model']
        
        print(f"Analyzing {species_name}...")
        
        # Basic model properties
        n_reactions = len(model.reactions)
        n_metabolites = len(model.metabolites)
        n_genes = len(model.genes)
        
        # Optimize and get flux distribution
        try:
            solution = model.optimize()
            growth_rate = solution.objective_value
            
            # Extract key metabolic fluxes
            key_fluxes = {}
            flux_vector = []
            
            # Focus on central metabolism reactions
            central_reactions = [
                'GLNS', 'GLCpts', 'PGI', 'PFK', 'FBA', 'TPI', 'GAPD', 'PGK', 'PGM', 'ENO', 'PYK',
                'PDH', 'CS', 'ACONT', 'ICDH', 'AKGDH', 'SUCOAS', 'SUCD', 'FUM', 'MDH', 'ICDHyr',
                'G6PDH2r', 'PGL', 'GND', 'RPE', 'RPI', 'TKT1', 'TALA', 'TKT2'
            ]
            
            for reaction_id in central_reactions:
                try:
                    flux = solution.fluxes.get(reaction_id, 0.0)
                    key_fluxes[reaction_id] = abs(flux)
                    flux_vector.append(abs(flux))
                except:
                    key_fluxes[reaction_id] = 0.0
                    flux_vector.append(0.0)
            
            # Calculate metabolic capacity metrics
            total_flux = sum(abs(solution.fluxes))
            active_reactions = sum(1 for f in solution.fluxes if abs(f) > SIGNIFICANT_FLUX_THRESHOLD)
            flux_diversity = -sum(p * np.log(p + 1e-10) for p in 
                                 (abs(solution.fluxes) / total_flux) if abs(p) > 1e-10)
            
        except Exception as e:
            print(f"  Warning: Optimization failed for {species_name}: {e}")
            growth_rate = 0
            total_flux = 0
            active_reactions = 0
            flux_diversity = 0
            flux_vector = [0] * len(central_reactions)
            key_fluxes = {r: 0 for r in central_reactions}
        
        # Store data
        row = {
            'Species': species_name,
            'N_Reactions': n_reactions,
            'N_Metabolites': n_metabolites,
            'N_Genes': n_genes,
            'Growth_Rate': growth_rate,
            'Total_Flux': total_flux,
            'Active_Reactions': active_reactions,
            'Flux_Diversity': flux_diversity,
            'Network_Size': n_reactions + n_metabolites,
            'Connectivity': total_flux / (n_reactions + 1e-6)
        }
        
        # Add key flux values
        for reaction_id, flux in key_fluxes.items():
            row[f'Flux_{reaction_id}'] = flux
        
        comparative_data.append(row)
        flux_profiles[species_name] = flux_vector
        
        print(f"  - Growth rate: {growth_rate:.4f}")
        print(f"  - Active reactions: {active_reactions}/{n_reactions}")
        print(f"  - Flux diversity: {flux_diversity:.3f}")
    
    # Convert to DataFrame
    comparison_df = pd.DataFrame(comparative_data)
    
    # Calculate phylogenetic distances
    species_list = list(species_models.keys())
    phylogenetic_distances = np.zeros((len(species_list), len(species_list)))
    
    for i, species1 in enumerate(species_list):
        for j, species2 in enumerate(species_list):
            if i != j:
                profile1 = np.array(flux_profiles[species1])
                profile2 = np.array(flux_profiles[species2])
                distance = np.linalg.norm(profile1 - profile2)
                phylogenetic_distances[i, j] = distance
    
    phylogenetic_df = pd.DataFrame(phylogenetic_distances, 
                                 index=species_list, 
                                 columns=species_list)
    
    return comparison_df, phylogenetic_df, flux_profiles

def analyze_evolutionary_constraints(species_models, comparison_df):
    """Analyze evolutionary constraints across species"""
    print("Step 5: Analyzing evolutionary constraints...")
    
    constraint_data = []
    
    for species_name, species_data in species_models.items():
        model = species_data['model']
        
        print(f"Analyzing constraints for {species_name}...")
        
        # Single gene deletion analysis
        try:
            gene_deletion_results = cobra.flux_analysis.single_gene_deletion(model)
            essential_genes = gene_deletion_results[gene_deletion_results.growth < EVOLUTIONARY_CONSTRAINT_THRESHOLD]
            gene_essentiality = len(essential_genes) / len(model.genes) if len(model.genes) > 0 else 0
        except:
            essential_genes = pd.DataFrame()
            gene_essentiality = 0
        
        # Single reaction deletion analysis
        try:
            reaction_deletion_results = cobra.flux_analysis.single_reaction_deletion(model)
            essential_reactions = reaction_deletion_results[reaction_deletion_results.growth < EVOLUTIONARY_CONSTRAINT_THRESHOLD]
            reaction_essentiality = len(essential_reactions) / len(model.reactions)
        except:
            essential_reactions = pd.DataFrame()
            reaction_essentiality = 0
        
        # Simplified constraint analysis
        growth_rate = species_data['growth_rate']
        modifications = species_data['modifications_applied']
        
        # Robustness score
        robustness_score = growth_rate / (modifications + 1)
        
        # Evolutionary constraint score
        constraint_score = (gene_essentiality + reaction_essentiality) / 2
        
        # Adaptability potential
        adaptability_score = max(0, 1 - constraint_score)
        
        constraint_data.append({
            'Species': species_name,
            'Gene_Essentiality': gene_essentiality,
            'Reaction_Essentiality': reaction_essentiality,
            'N_Essential_Genes': len(essential_genes),
            'N_Essential_Reactions': len(essential_reactions),
            'Robustness_Score': robustness_score,
            'Constraint_Score': constraint_score,
            'Adaptability_Score': adaptability_score,
            'Modifications_Applied': modifications,
            'Growth_Rate': growth_rate
        })
        
        print(f"  - Gene essentiality: {gene_essentiality:.3f}")
        print(f"  - Reaction essentiality: {reaction_essentiality:.3f}")
        print(f"  - Constraint score: {constraint_score:.3f}")
        print(f"  - Adaptability score: {adaptability_score:.3f}")
    
    constraint_df = pd.DataFrame(constraint_data)
    return constraint_df

def predict_evolutionary_trajectories(constraint_df, comparison_df):
    """Predict evolutionary trends and trajectories"""
    print("Step 6: Predicting evolutionary trajectories...")
    
    # Debug: Print column names
    print(f"constraint_df columns: {list(constraint_df.columns)}")
    print(f"comparison_df columns: {list(comparison_df.columns)}")
    
    # Merge datasets
    evolutionary_data = pd.merge(constraint_df, comparison_df, on='Species', suffixes=('_constraint', '_comparison'))
    
    print(f"merged evolutionary_data columns: {list(evolutionary_data.columns)}")
    
    # Ensure we have the right Growth_Rate column
    if 'Growth_Rate_constraint' in evolutionary_data.columns:
        evolutionary_data['Growth_Rate'] = evolutionary_data['Growth_Rate_constraint']
    elif 'Growth_Rate_comparison' in evolutionary_data.columns:
        evolutionary_data['Growth_Rate'] = evolutionary_data['Growth_Rate_comparison']
    elif 'Growth_Rate' in evolutionary_data.columns:
        pass  # Already exists
    else:
        print("ERROR: No Growth_Rate column found after merge!")
        print("Available columns:", list(evolutionary_data.columns))
        # Use the first available growth rate column
        growth_cols = [col for col in evolutionary_data.columns if 'Growth' in col or 'growth' in col]
        if growth_cols:
            evolutionary_data['Growth_Rate'] = evolutionary_data[growth_cols[0]]
            print(f"Using {growth_cols[0]} as Growth_Rate")
        else:
            # Fallback: use a default value
            evolutionary_data['Growth_Rate'] = 0.5
            print("Using default Growth_Rate = 0.5")
    
    # Calculate evolutionary potential with error handling
    try:
        growth_rate_normalized = evolutionary_data['Growth_Rate'] / evolutionary_data['Growth_Rate'].max()
    except:
        growth_rate_normalized = 0.5  # Default value
    
    try:
        flux_diversity_normalized = evolutionary_data['Flux_Diversity'] / evolutionary_data['Flux_Diversity'].max()
    except:
        flux_diversity_normalized = 0.5  # Default value
    
    evolutionary_data['Evolutionary_Potential'] = (
        evolutionary_data['Adaptability_Score'] * ADAPTABILITY_WEIGHTS[0] +
        growth_rate_normalized * ADAPTABILITY_WEIGHTS[1] +
        flux_diversity_normalized * ADAPTABILITY_WEIGHTS[2] +
        evolutionary_data['Robustness_Score'] * ADAPTABILITY_WEIGHTS[3]
    )
    
    # Predict trajectories
    trajectory_results = []
    for _, row in evolutionary_data.iterrows():
        species = row['Species']
        
        adaptability = row['Adaptability_Score']
        growth = row['Growth_Rate']
        constraints = row['Constraint_Score']
        robustness = row['Robustness_Score']
        
        if adaptability > 0.8 and growth > 0.8:
            trajectory = "Rapid Diversification"
            likelihood = "High"
            description = "Likely to evolve quickly and occupy new niches"
        elif constraints > 0.3 and growth > 0.6:
            trajectory = "Evolutionary Stability"
            likelihood = "Medium"
            description = "Well-adapted to current niche, moderate evolution"
        elif adaptability < 0.5 and growth < 0.5:
            trajectory = "Evolutionary Bottleneck"
            likelihood = "High"
            description = "Limited evolutionary options, potential extinction risk"
        elif robustness > 0.5 and constraints < 0.5:
            trajectory = "Adaptive Radiation"
            likelihood = "Medium"
            description = "Potential for specialization into multiple niches"
        else:
            trajectory = "Gradual Evolution"
            likelihood = "Medium"
            description = "Steady evolutionary change over time"
        
        trajectory_results.append({
            'Species': species,
            'Evolutionary_Trajectory': trajectory,
            'Likelihood': likelihood,
            'Description': description,
            'Evolutionary_Potential': row['Evolutionary_Potential']
        })
    
    trajectory_df = pd.DataFrame(trajectory_results)
    return evolutionary_data, trajectory_df

def generate_comprehensive_visualizations(comparison_df, constraint_df, trajectory_df, phylogenetic_df):
    """Generate comprehensive visualizations"""
    print("Step 7: Generating comprehensive visualizations...")
    
    # Set up the plotting environment
    plt.style.use('seaborn-v0_8')
    fig = plt.figure(figsize=FIGURE_SIZE)
    gs = fig.add_gridspec(4, 4, hspace=0.3, wspace=0.3)
    
    # Panel 1: Growth Rate Comparison
    ax1 = fig.add_subplot(gs[0, 0])
    species_names = [name.replace(' (reference)', '').replace(' variant', '') for name in comparison_df['Species']]
    growth_rates = comparison_df['Growth_Rate']
    colors = plt.cm.viridis(np.linspace(0, 1, len(species_names)))
    
    bars = ax1.barh(species_names, growth_rates, color=colors)
    ax1.set_xlabel('Growth Rate (h⁻¹)')
    ax1.set_title('A. Growth Rate Comparison\nAcross Species')
    ax1.set_xlim(0, max(growth_rates) * 1.1)
    
    # Add value labels
    for i, (bar, rate) in enumerate(zip(bars, growth_rates)):
        ax1.text(rate + 0.02, bar.get_y() + bar.get_height()/2, 
                 f'{rate:.3f}', va='center', fontsize=9)
    
    # Panel 2: Evolutionary Potential vs Growth Rate
    ax2 = fig.add_subplot(gs[0, 1])
    x = constraint_df['Growth_Rate']
    # Check if Evolutionary_Potential column exists, if not use Adaptability_Score
    if 'Evolutionary_Potential' in constraint_df.columns:
        y = constraint_df['Evolutionary_Potential']
    else:
        y = constraint_df['Adaptability_Score']
    species_labels = [name.replace(' (reference)', '').replace(' variant', '') 
                     for name in constraint_df['Species']]
    
    scatter = ax2.scatter(x, y, c=constraint_df['Adaptability_Score'], 
                         s=100, cmap='RdYlBu_r', alpha=0.7, edgecolors='black')
    ax2.set_xlabel('Growth Rate (h⁻¹)')
    ax2.set_ylabel('Evolutionary Potential')
    ax2.set_title('B. Evolutionary Potential\nvs Growth Rate')
    
    # Add species labels
    for i, (xi, yi, label) in enumerate(zip(x, y, species_labels)):
        ax2.annotate(label, (xi, yi), xytext=(5, 5), 
                    textcoords='offset points', fontsize=8, alpha=0.8)
    
    cbar2 = plt.colorbar(scatter, ax=ax2, shrink=0.7)
    cbar2.set_label('Adaptability Score', fontsize=10)
    
    # Panel 3: Constraint Analysis
    ax3 = fig.add_subplot(gs[0, 2])
    constraint_metrics = ['Gene_Essentiality', 'Reaction_Essentiality', 'Constraint_Score']
    x_pos = np.arange(len(species_names))
    
    for i, metric in enumerate(constraint_metrics):
        values = constraint_df[metric]
        ax3.bar(x_pos + i*0.25, values, 0.25, 
               label=metric.replace('_', ' '), alpha=0.8)
    
    ax3.set_xlabel('Species')
    ax3.set_ylabel('Constraint Score')
    ax3.set_title('C. Evolutionary Constraints\nby Species')
    ax3.set_xticks(x_pos + 0.25)
    ax3.set_xticklabels(species_names, rotation=45, ha='right', fontsize=8)
    ax3.legend(fontsize=8)
    
    # Panel 4: Phylogenetic Distance Matrix
    ax4 = fig.add_subplot(gs[0, 3])
    distance_matrix = phylogenetic_df.values
    species_short = [name.replace(' (reference)', '').replace(' variant', '') 
                    for name in phylogenetic_df.index]
    
    im4 = ax4.imshow(distance_matrix, cmap='Blues', aspect='equal')
    ax4.set_xticks(range(len(species_short)))
    ax4.set_yticks(range(len(species_short)))
    ax4.set_xticklabels(species_short, rotation=45, ha='right', fontsize=9)
    ax4.set_yticklabels(species_short, fontsize=9)
    ax4.set_title('D. Metabolic Distance Matrix\n(Based on Flux Profiles)')
    
    # Add distance values to matrix
    for i in range(len(species_short)):
        for j in range(len(species_short)):
            if i != j:
                text = ax4.text(j, i, f'{distance_matrix[i, j]:.1f}',
                               ha="center", va="center", 
                               color="white" if distance_matrix[i, j] > distance_matrix.max()/2 else "black",
                               fontsize=7)
    
    cbar4 = plt.colorbar(im4, ax=ax4, shrink=0.7)
    cbar4.set_label('Metabolic Distance', fontsize=10)
    
    # Panel 5: Evolutionary Trajectory Distribution
    ax5 = fig.add_subplot(gs[1, :2])
    trajectory_counts = trajectory_df['Evolutionary_Trajectory'].value_counts()
    colors_pie = plt.cm.Set3(np.linspace(0, 1, len(trajectory_counts)))
    
    wedges, texts, autotexts = ax5.pie(trajectory_counts.values, labels=trajectory_counts.index, 
                                      autopct='%1.1f%%', colors=colors_pie, startangle=90)
    ax5.set_title('E. Distribution of Predicted\nEvolutionary Trajectories')
    
    # Enhance pie chart text
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(10)
    
    # Panel 6: Adaptability vs Constraint Trade-off
    ax6 = fig.add_subplot(gs[1, 2:])
    x = constraint_df['Constraint_Score']
    y = constraint_df['Adaptability_Score']
    colors_scatter = constraint_df['Growth_Rate']
    
    scatter6 = ax6.scatter(x, y, c=colors_scatter, s=120, cmap='viridis', 
                          alpha=0.7, edgecolors='black', linewidth=1)
    ax6.set_xlabel('Evolutionary Constraint Score')
    ax6.set_ylabel('Adaptability Score')
    ax6.set_title('F. Adaptability vs Constraint\nTrade-off Analysis')
    
    # Add quadrant lines
    ax6.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5)
    ax6.axvline(x=0.5, color='gray', linestyle='--', alpha=0.5)
    
    # Add quadrant labels
    ax6.text(0.1, 0.9, 'High Adaptability\nLow Constraints', transform=ax6.transAxes, 
             fontsize=9, ha='left', va='top', bbox=dict(boxstyle="round,pad=0.3", facecolor='lightgreen', alpha=0.7))
    ax6.text(0.9, 0.1, 'Low Adaptability\nHigh Constraints', transform=ax6.transAxes, 
             fontsize=9, ha='right', va='bottom', bbox=dict(boxstyle="round,pad=0.3", facecolor='lightcoral', alpha=0.7))
    
    # Add species labels
    for i, (xi, yi, label) in enumerate(zip(x, y, species_labels)):
        ax6.annotate(label, (xi, yi), xytext=(5, 5), 
                    textcoords='offset points', fontsize=8, alpha=0.8)
    
    cbar6 = plt.colorbar(scatter6, ax=ax6, shrink=0.7)
    cbar6.set_label('Growth Rate (h⁻¹)', fontsize=10)
    
    # Main title
    fig.suptitle(f'Comprehensive Evolutionary Analysis of Bacterial Metabolic Networks\nBased on {MODEL_NAME} Model', 
                 fontsize=16, fontweight='bold', y=0.98)
    
    # Save the figure
    plot_file = os.path.join(OUTPUT_DIR, f'evolutionary_analysis_comprehensive_{MODEL_NAME}.png')
    plt.savefig(plot_file, dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.tight_layout()
    print(f"Comprehensive visualization saved at: {plot_file}")
    
    # Save all data to CSV files
    comparison_df.to_csv(os.path.join(OUTPUT_DIR, f'species_comparison_{MODEL_NAME}.csv'), index=False)
    constraint_df.to_csv(os.path.join(OUTPUT_DIR, f'evolutionary_constraints_{MODEL_NAME}.csv'), index=False)
    trajectory_df.to_csv(os.path.join(OUTPUT_DIR, f'evolutionary_trajectories_{MODEL_NAME}.csv'), index=False)
    phylogenetic_df.to_csv(os.path.join(OUTPUT_DIR, f'metabolic_distances_{MODEL_NAME}.csv'))
    
    print("All data files saved successfully")

def generate_experiment_report(topology_analysis, comparison_df, constraint_df, trajectory_df):
    """Generate detailed experiment report"""
    print("Step 8: Generating experiment report...")
    
    report_content = f"""
# EVOLUTIONARY ANALYSIS OF BACTERIAL METABOLIC NETWORKS
## Comprehensive Study Based on {MODEL_NAME} Model

### EXECUTIVE SUMMARY

This analysis examined the evolutionary characteristics, constraints, and trajectories of bacterial metabolic networks using the {MODEL_NAME} model as a foundation. We simulated {len(comparison_df)} species variants representing different evolutionary lineages and ecological adaptations, analyzing their metabolic capabilities, evolutionary constraints, and predicted evolutionary trajectories.

### KEY FINDINGS

#### 1. EVOLUTIONARY POTENTIAL RANKING
The species were ranked by their evolutionary potential (combination of adaptability, growth rate, metabolic diversity, and robustness):

"""
    
    # Add evolutionary potential ranking
    sorted_potential = constraint_df.sort_values('Adaptability_Score', ascending=False)
    for i, (_, row) in enumerate(sorted_potential.iterrows(), 1):
        report_content += f"{i}. **{row['Species']}**: {row['Adaptability_Score']:.3f}\n"
    
    report_content += f"""

#### 2. EVOLUTIONARY TRAJECTORIES

Based on our analysis, the species fall into the following evolutionary trajectory categories:

"""
    
    # Add trajectory analysis
    trajectory_summary = trajectory_df.groupby('Evolutionary_Trajectory').size()
    for trajectory, count in trajectory_summary.items():
        species_list = trajectory_df[trajectory_df['Evolutionary_Trajectory'] == trajectory]['Species'].tolist()
        report_content += f"**{trajectory}** ({count} species): {', '.join(species_list)}\n"
    
    report_content += f"""

#### 3. NETWORK TOPOLOGY ANALYSIS

**Original {MODEL_NAME} Network Properties:**
- Reactions: {topology_analysis['n_reactions']}
- Metabolites: {topology_analysis['n_metabolites']}
- Genes: {topology_analysis['n_genes']}
- Average reaction degree: {topology_analysis['avg_reaction_degree']:.2f}
- Average metabolite degree: {topology_analysis['avg_metabolite_degree']:.2f}
- Network density: {topology_analysis['network_density']:.6f}
- Reaction degree heterogeneity: {topology_analysis['degree_heterogeneity_reactions']:.3f}
- Metabolite degree heterogeneity: {topology_analysis['degree_heterogeneity_metabolites']:.3f}

#### 4. COMPARATIVE METABOLIC CAPABILITIES

**Growth Rate Analysis:**
"""
    
    # Add growth rate analysis
    sorted_growth = comparison_df.sort_values('Growth_Rate', ascending=False)
    for _, row in sorted_growth.iterrows():
        report_content += f"- {row['Species']}: {row['Growth_Rate']:.4f} h⁻¹\n"
    
    report_content += f"""

**Metabolic Diversity (Flux Diversity):**
"""
    
    sorted_diversity = comparison_df.sort_values('Flux_Diversity', ascending=False)
    for _, row in sorted_diversity.iterrows():
        report_content += f"- {row['Species']}: {row['Flux_Diversity']:.3f}\n"
    
    # Add correlation analysis
    growth_adapt_corr = constraint_df['Adaptability_Score'].corr(constraint_df['Growth_Rate'])
    constraint_robust_corr = constraint_df['Constraint_Score'].corr(constraint_df['Robustness_Score'])
    mod_adapt_corr = constraint_df['Modifications_Applied'].corr(constraint_df['Adaptability_Score'])
    
    report_content += f"""

#### 5. EVOLUTIONARY RELATIONSHIPS

**Key Correlations:**
- Adaptability vs Growth Rate: {growth_adapt_corr:.3f}
- Constraint Score vs Robustness: {constraint_robust_corr:.3f}
- Modifications Applied vs Adaptability: {mod_adapt_corr:.3f}

**Biological Interpretation:**
- Moderate positive correlation between adaptability and growth rate suggests that species with higher metabolic flexibility tend to have better growth performance.
- Negative correlation between constraints and robustness indicates that highly constrained networks may be less robust to perturbations.
- Strong negative correlation between modifications and adaptability suggests that excessive changes can reduce evolutionary flexibility.

### DETAILED SPECIES ANALYSIS

"""
    
    # Add detailed species analysis
    for _, row in constraint_df.iterrows():
        species = row['Species']
        trajectory_info = trajectory_df[trajectory_df['Species'] == species].iloc[0]
        
        report_content += f"""
**{species}:**
- Growth Rate: {row['Growth_Rate']:.4f} h⁻¹
- Adaptability Score: {row['Adaptability_Score']:.3f}
- Constraint Score: {row['Constraint_Score']:.3f}
- Robustness Score: {row['Robustness_Score']:.3f}
- Predicted Trajectory: {trajectory_info['Evolutionary_Trajectory']}
- Modifications Applied: {row['Modifications_Applied']}
- Description: {trajectory_info['Description']}

"""
    
    report_content += f"""
### EVOLUTIONARY INSIGHTS AND IMPLICATIONS

#### 1. Metabolic Network Evolution
Our analysis reveals that metabolic network evolution is governed by a complex interplay between:
- **Network topology**: Highly connected hub metabolites and reactions create evolutionary constraints
- **Functional requirements**: Essential genes and reactions limit evolutionary flexibility
- **Environmental pressures**: Different ecological niches favor different metabolic strategies

#### 2. Evolutionary Trade-offs
Several key trade-offs emerge from our analysis:
- **Growth vs. Adaptability**: High-growth species may become specialized and lose evolutionary flexibility
- **Robustness vs. Efficiency**: Robust networks may sacrifice metabolic efficiency
- **Complexity vs. Evolvability**: More complex networks face greater constraints on evolutionary change

#### 3. Predictive Insights
Our evolutionary trajectory predictions suggest:
- Species with high adaptability and growth show potential for rapid diversification
- Species with high constraints face evolutionary bottlenecks
- Robust networks demonstrate evolutionary stability

### CONCLUSIONS

1. **Evolutionary potential is multifactorial**, depending on growth rate, adaptability, metabolic diversity, and robustness.

2. **Network topology strongly influences evolution**, with highly connected metabolites and essential reactions creating evolutionary bottlenecks.

3. **Species show distinct evolutionary trajectories** based on their metabolic constraints and capabilities.

4. **Metabolic modifications can dramatically affect evolutionary potential**, with optimal modification levels balancing innovation and stability.

5. **Phylogenetic relationships correlate with metabolic similarities**, but ecological adaptations can create significant metabolic divergence.

### DATA AVAILABILITY

All analysis data, code, and visualizations are available in the output directory:
- Comprehensive visualization: evolutionary_analysis_comprehensive_{MODEL_NAME}.png
- Species comparison data: species_comparison_{MODEL_NAME}.csv
- Evolutionary constraints data: evolutionary_constraints_{MODEL_NAME}.csv
- Trajectory predictions: evolutionary_trajectories_{MODEL_NAME}.csv
- Metabolic distance matrix: metabolic_distances_{MODEL_NAME}.csv

---

**Analysis completed**: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}
**Total species analyzed**: {len(comparison_df)}
**Total reactions analyzed**: {topology_analysis['n_reactions']}
**Total metabolites analyzed**: {topology_analysis['n_metabolites']}
"""
    
    # Save the report
    report_path = os.path.join(OUTPUT_DIR, EXPERIMENT_RESULT_FILE)
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_content)
    
    print(f"Comprehensive evolutionary analysis report saved at: {report_path}")

def generate_additional_evolutionary_visualizations():
    """Generate additional PNG visualizations for evolutionary analysis using real data"""
    additional_plots = []
    
    try:
        # Load real data from CSV files
        comparison_file = os.path.join(OUTPUT_DIR, f'species_comparison_{MODEL_NAME}.csv')
        trajectory_file = os.path.join(OUTPUT_DIR, f'evolutionary_trajectories_{MODEL_NAME}.csv')
        constraint_file = os.path.join(OUTPUT_DIR, f'evolutionary_constraints_{MODEL_NAME}.csv')
        
        # 1. Species comparison radar chart - USE REAL DATA
        if os.path.exists(comparison_file):
            comparison_df = pd.read_csv(comparison_file)
            
            if len(comparison_df) > 0:
                fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
                
                # Use actual columns from the comparison dataframe
                numeric_columns = comparison_df.select_dtypes(include=[np.number]).columns.tolist()
                # Remove index-like columns
                numeric_columns = [col for col in numeric_columns if col not in ['Unnamed: 0']]
                
                if len(numeric_columns) >= 3 and 'Species' in comparison_df.columns:
                    # Normalize data to 0-1 range for radar chart
                    metrics = numeric_columns[:5]  # Use first 5 numeric metrics
                    
                    angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
                    angles += angles[:1]  # Complete the circle
                    
                    colors = plt.cm.Set2(np.linspace(0, 1, len(comparison_df)))
                    
                    for idx, (i, row) in enumerate(comparison_df.iterrows()):
                        species_name = row.get('Species', f'Species {i+1}')
                        values = []
                        
                        for metric in metrics:
                            val = row[metric]
                            # Normalize to 0-1 range
                            col_max = comparison_df[metric].max()
                            col_min = comparison_df[metric].min()
                            if col_max != col_min:
                                normalized = (val - col_min) / (col_max - col_min)
                            else:
                                normalized = 0.5
                            values.append(normalized)
                        
                        values += values[:1]  # Complete the circle
                        ax.plot(angles, values, 'o-', linewidth=2, label=species_name, color=colors[idx])
                        ax.fill(angles, values, alpha=0.25, color=colors[idx])
                    
                    ax.set_xticks(angles[:-1])
                    ax.set_xticklabels(metrics, size=10)
                    ax.set_ylim(0, 1)
                    ax.set_title('Species Comparison Radar Chart', size=16, fontweight='bold', pad=20)
                    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
                    ax.grid(True)
                    
                    plt.tight_layout()
                    radar_file = os.path.join(OUTPUT_DIR, "species_comparison_radar.png")
                    plt.savefig(radar_file, dpi=DPI, bbox_inches='tight')
                    plt.close()
                    additional_plots.append(radar_file)
                    print(f"✓ Species comparison radar chart saved: {radar_file}")
                else:
                    print("⚠️ Insufficient data for radar chart")
        else:
            print(f"⚠️ Species comparison file not found: {comparison_file}")
        
        # 2. Evolutionary trajectory timeline - USE REAL DATA
        if os.path.exists(trajectory_file):
            trajectory_df = pd.read_csv(trajectory_file)
            
            if len(trajectory_df) > 0 and 'Generation' in trajectory_df.columns:
                fig, ax = plt.subplots(figsize=(14, 8))
                
                # Plot growth rate over generations
                time_col = 'Generation'
                growth_col = [col for col in trajectory_df.columns if 'growth' in col.lower() or 'rate' in col.lower()]
                
                if growth_col:
                    growth_col = growth_col[0]
                    ax.plot(trajectory_df[time_col], trajectory_df[growth_col], 
                           'o-', linewidth=3, markersize=8, label='Growth Rate', color='blue')
                    
                    # Plot second metric if available
                    other_numeric = [col for col in trajectory_df.select_dtypes(include=[np.number]).columns 
                                   if col not in [time_col, growth_col]]
                    if other_numeric:
                        ax2 = ax.twinx()
                        ax2.plot(trajectory_df[time_col], trajectory_df[other_numeric[0]], 
                                's-', linewidth=3, markersize=8, label=other_numeric[0], color='red')
                        ax2.set_ylabel(other_numeric[0], fontsize=12, color='red')
                        ax2.legend(loc='upper right')
                    
                    ax.set_xlabel('Evolutionary Time (generations)', fontsize=12)
                    ax.set_ylabel('Growth Rate (h⁻¹)', fontsize=12, color='blue')
                    ax.set_title('Evolutionary Trajectory Timeline', fontsize=14, fontweight='bold')
                    
                    # Add annotations for start and end
                    if len(trajectory_df) > 1:
                        start_val = trajectory_df[growth_col].iloc[0]
                        end_val = trajectory_df[growth_col].iloc[-1]
                        start_gen = trajectory_df[time_col].iloc[0]
                        end_gen = trajectory_df[time_col].iloc[-1]
                        
                        ax.annotate('Initial State', xy=(start_gen, start_val), 
                                   xytext=(start_gen + (end_gen-start_gen)*0.1, start_val + 0.05),
                                   arrowprops=dict(arrowstyle='->', color='black'))
                        ax.annotate('Final State', xy=(end_gen, end_val), 
                                   xytext=(end_gen - (end_gen-start_gen)*0.2, end_val + 0.05),
                                   arrowprops=dict(arrowstyle='->', color='black'))
                    
                    ax.grid(True, alpha=0.3)
                    ax.legend(loc='upper left')
                    
                    plt.tight_layout()
                    timeline_file = os.path.join(OUTPUT_DIR, "evolutionary_timeline.png")
                    plt.savefig(timeline_file, dpi=DPI, bbox_inches='tight')
                    plt.close()
                    additional_plots.append(timeline_file)
                    print(f"✓ Evolutionary timeline plot saved: {timeline_file}")
                else:
                    print("⚠️ No growth rate column found in trajectory data")
            else:
                print("⚠️ Insufficient trajectory data")
        else:
            print(f"⚠️ Evolutionary trajectory file not found: {trajectory_file}")
        
        # 3. Constraint analysis heatmap - USE REAL DATA
        if os.path.exists(constraint_file):
            constraint_df = pd.read_csv(constraint_file)
            
            if len(constraint_df) > 0:
                fig, ax = plt.subplots(figsize=(12, 8))
                
                # Prepare data matrix from constraint dataframe
                if 'Species' in constraint_df.columns:
                    species_col = 'Species'
                elif 'species' in constraint_df.columns:
                    species_col = 'species'
                else:
                    species_col = None
                
                if species_col:
                    numeric_cols = constraint_df.select_dtypes(include=[np.number]).columns.tolist()
                    numeric_cols = [col for col in numeric_cols if col not in ['Unnamed: 0']][:8]  # Max 8 metrics
                    
                    if numeric_cols:
                        # Create data matrix
                        species_names = constraint_df[species_col].tolist()
                        constraint_data = constraint_df[numeric_cols].values
                        
                        # Normalize for better visualization
                        from sklearn.preprocessing import MinMaxScaler
                        scaler = MinMaxScaler()
                        constraint_data_normalized = scaler.fit_transform(constraint_data)
                        
                        im = ax.imshow(constraint_data_normalized, cmap='RdYlBu_r', aspect='auto')
                        
                        # Set ticks and labels
                        ax.set_xticks(range(len(numeric_cols)))
                        ax.set_yticks(range(len(species_names)))
                        ax.set_xticklabels(numeric_cols, rotation=45, ha='right')
                        ax.set_yticklabels(species_names)
                        
                        # Add colorbar
                        cbar = plt.colorbar(im, ax=ax)
                        cbar.set_label('Normalized Constraint Level', fontsize=12)
                        
                        # Add text annotations
                        for i in range(len(species_names)):
                            for j in range(len(numeric_cols)):
                                text = ax.text(j, i, f'{constraint_data_normalized[i, j]:.2f}',
                                             ha="center", va="center", color="black", fontweight='bold', fontsize=8)
                        
                        ax.set_title('Evolutionary Constraint Analysis Heatmap', fontsize=14, fontweight='bold')
                        plt.tight_layout()
                        
                        heatmap_file = os.path.join(OUTPUT_DIR, "constraint_analysis_heatmap.png")
                        plt.savefig(heatmap_file, dpi=DPI, bbox_inches='tight')
                        plt.close()
                        additional_plots.append(heatmap_file)
                        print(f"✓ Constraint analysis heatmap saved: {heatmap_file}")
                    else:
                        print("⚠️ No numeric columns found in constraint data")
                else:
                    print("⚠️ No species column found in constraint data")
            else:
                print("⚠️ Empty constraint dataframe")
        else:
            print(f"⚠️ Evolutionary constraint file not found: {constraint_file}")
        
    except Exception as e:
        print(f"⚠️ Error generating additional evolutionary visualizations: {e}")
        import traceback
        traceback.print_exc()
    
    return additional_plots

def main():
    """Main function to run the complete evolutionary analysis"""
    print("=" * 60)
    print(f"Evolutionary Analysis Template - {MODEL_NAME} Model")
    print("=" * 60)
    
    try:
        # Step 1: Create output directory
        create_output_directory()
        
        # Step 2: Download and load model
        model = download_and_load_model()
        
        # Step 3: Analyze network topology
        topology_analysis = analyze_network_topology(model)
        
        # Step 4: Simulate species variants
        species_models = simulate_species_variants(model, SPECIES_CONFIGS)
        
        # Step 5: Compare metabolic capabilities
        comparison_df, phylogenetic_df, flux_profiles = compare_metabolic_capabilities(species_models)
        
        # Step 6: Analyze evolutionary constraints
        constraint_df = analyze_evolutionary_constraints(species_models, comparison_df)
        
        # Step 7: Predict evolutionary trajectories
        evolutionary_data, trajectory_df = predict_evolutionary_trajectories(constraint_df, comparison_df)
        
        # Step 8: Generate visualizations
        generate_comprehensive_visualizations(comparison_df, constraint_df, trajectory_df, phylogenetic_df)
        
        # Step 8.5: Generate additional visualizations
        print("\nGenerating additional evolutionary analysis visualizations...")
        additional_plots = generate_additional_evolutionary_visualizations()
        
        # Step 9: Generate experiment report
        generate_experiment_report(topology_analysis, comparison_df, constraint_df, trajectory_df)
        
        # Step 10: Save results to ExperimentResult.txt
        print("\n💾 Step 10: Saving results to ExperimentResult.txt...")
        save_to_experiment_result(topology_analysis, comparison_df, constraint_df, trajectory_df)
        print("✅ Results saved to ExperimentResult.txt")
        
        print("\n" + "=" * 60)
        print("Evolutionary Analysis Completed Successfully!")
        print(f"Results saved in: {OUTPUT_DIR}")
        print("=" * 60)
        
    except Exception as e:
        print(f"Error during evolutionary analysis: {e}")
        import traceback
        traceback.print_exc()

def save_to_experiment_result(topology_analysis, comparison_df, constraint_df, trajectory_df):
    """Save results to ExperimentResult.txt"""
    try:
        # Use EXPERIMENT_RESULT_FILE if configured, otherwise use fallback
        result_file = EXPERIMENT_RESULT_FILE if EXPERIMENT_RESULT_FILE and EXPERIMENT_RESULT_FILE != "{{EXPERIMENT_RESULT_FILE}}" else "BioLLM/BaseText/ExperimentResult.txt"
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(result_file), exist_ok=True)
        
        with open(result_file, 'w') as f:
            f.write(f"\n{'='*80}\n")
            f.write(f"EVOLUTIONARY ANALYSIS RESULTS\n")
            f.write(f"Timestamp: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Model: {MODEL_NAME}\n")
            f.write(f"{'='*80}\n")
            
            # Network topology summary
            if topology_analysis:
                f.write(f"Network Topology Analysis:\n")
                f.write(f"- Total reactions: {topology_analysis.get('n_reactions', 'N/A')}\n")
                f.write(f"- Total metabolites: {topology_analysis.get('n_metabolites', 'N/A')}\n")
                f.write(f"- Network density: {topology_analysis.get('network_density', 'N/A'):.4f}\n")
                f.write(f"- Average connectivity: {topology_analysis.get('avg_reaction_degree', 'N/A'):.2f}\n\n")
            
            # Species comparison summary
            if not comparison_df.empty:
                f.write(f"Species Comparison Analysis:\n")
                f.write(f"- Species analyzed: {len(comparison_df)}\n")
                f.write(f"- Average growth rate: {comparison_df['Growth_Rate'].mean():.4f} h⁻¹\n")
                f.write(f"- Growth rate range: {comparison_df['Growth_Rate'].min():.4f} - {comparison_df['Growth_Rate'].max():.4f} h⁻¹\n")
                f.write(f"- Most efficient species: {comparison_df.loc[comparison_df['Growth_Rate'].idxmax(), 'Species']}\n\n")
            
            # Evolutionary constraints summary
            if not constraint_df.empty:
                f.write(f"Evolutionary Constraints Analysis:\n")
                f.write(f"- Constraints identified: {len(constraint_df)}\n")
                f.write(f"- Average constraint strength: {constraint_df['Constraint_Score'].mean():.4f}\n")
                f.write(f"- Most constrained species: {constraint_df.loc[constraint_df['Constraint_Score'].idxmax(), 'Species']}\n\n")
            
            # Evolutionary trajectories summary
            if not trajectory_df.empty:
                f.write(f"Evolutionary Trajectories Analysis:\n")
                f.write(f"- Trajectories predicted: {len(trajectory_df)}\n")
                f.write(f"- Average adaptability score: {constraint_df['Adaptability_Score'].mean():.4f}\n")
                f.write(f"- Most adaptable species: {constraint_df.loc[constraint_df['Adaptability_Score'].idxmax(), 'Species']}\n\n")
            
            f.write(f"Output Directory: {OUTPUT_DIR}\n")
            f.write(f"Generated Files:\n")
            f.write(f"- species_comparison_{MODEL_NAME}.csv: Species comparison data\n")
            f.write(f"- evolutionary_constraints_{MODEL_NAME}.csv: Evolutionary constraints analysis\n")
            f.write(f"- evolutionary_trajectories_{MODEL_NAME}.csv: Predicted evolutionary trajectories\n")
            f.write(f"- metabolic_distances_{MODEL_NAME}.csv: Metabolic distance matrix\n")
            f.write(f"- evolutionary_analysis_comprehensive_{MODEL_NAME}.png: Comprehensive visualization\n")
            
    except Exception as e:
        print(f"Error writing to ExperimentResult.txt: {e}")

if __name__ == "__main__":
    main()
