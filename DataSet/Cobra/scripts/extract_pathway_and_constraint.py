"""
Extract Pathway Analysis and Constraint-Based Analysis entries
Based on COBRA tutorial examples
"""
import cobra
import json
from datetime import date

def create_pathway_entries():
    """Create pathway analysis entries"""
    entries = []
    
    model = cobra.io.read_sbml_model('../Source/BiGG_Models/e_coli_core.xml')
    
    # Major pathways in e_coli_core
    pathways = [
        ('Glycolysis', ['PGI', 'PFK', 'FBA', 'TPI', 'GAPD', 'PGK', 'PGM', 'ENO', 'PYK'],
         'glucose catabolism to pyruvate with ATP production'),
        ('TCA_Cycle', ['CS', 'ACONTa', 'ACONTb', 'ICDHyr', 'AKGDH', 'SUCOAS', 'SUCDi', 'FUM', 'MDH'],
         'citric acid cycle for energy generation and biosynthetic precursors'),
        ('Pentose_Phosphate', ['G6PDH2r', 'PGL', 'GND', 'RPE', 'RPI', 'TKT1', 'TKT2', 'TALA'],
         'NADPH generation and pentose sugar production'),
        ('Oxidative_Phosphorylation', ['NADH16', 'CYTBD', 'ATPS4r'],
         'electron transport chain and ATP synthesis'),
        ('Fermentation', ['ALCD2x', 'LDH_D', 'PFL'],
         'anaerobic metabolism producing fermentation products')
    ]
    
    for i, (pathway_name, key_reactions, description) in enumerate(pathways, 1):
        # Check pathway activity (run FBA and check if reactions have flux)
        sol = model.optimize()
        active_rxns = [rxn for rxn in key_reactions 
                      if rxn in [r.id for r in model.reactions] 
                      and abs(sol.fluxes.get(rxn, 0)) > 1e-6]
        
        is_active = len(active_rxns) > 0
        
        entry = {
            "entry_id": f"COBRA_PA_{i:03d}_{pathway_name}",
            "experiment_type": "PathwayAnalysis",
            "task_description": f"Analyze the activity of the {pathway_name.replace('_', ' ')} pathway in E. coli core model under aerobic glucose minimal medium conditions.",
            "experimental_setup": {
                "description": f"E. coli core model on glucose minimal medium under aerobic conditions. Pathway analysis examines {description} by calculating flux through pathway reactions.",
                "organism": "Escherichia coli",
                "strain": "K-12",
                "carbon_source": "glucose",
                "oxygen_availability": "aerobic",
                "medium_type": "minimal",
                "temperature": 37,
                "uptake_constraints": {},
                "gene_knockouts": []
            },
            "model": {
                "name": "e_coli_core",
                "organism": "Escherichia coli",
                "genes_count": 137,
                "reactions_count": 95,
                "metabolites_count": 72
            },
            "computational_parameters": {
                "objective": "maximize biomass production",
                "objective_function": "Biomass_Ecoli_core",
                "optimization_method": "FBA",
                "constraints": {
                    "pathway": pathway_name,
                    "key_reactions": key_reactions
                },
                "parameters": {}
            },
            "expected_results": {
                "result_type": "pathway_activity",
                "value": {
                    "pathway_active": is_active,
                    "active_reactions_count": len(active_rxns),
                    "key_reactions": key_reactions
                },
                "interpretation": f"Under aerobic glucose conditions, {pathway_name.replace('_', ' ')} is {'active' if is_active else 'inactive'} with {len(active_rxns)}/{len(key_reactions)} reactions carrying flux."
            },
            "source": {
                "type": "tool",
                "reference": "COBRA tutorial - pathway analysis",
                "data_file": "tutorial outputs"
            }
        }
        entries.append(entry)
    
    return entries

def create_constraint_entries():
    """Create constraint-based analysis entries"""
    entries = []
    
    model = cobra.io.read_sbml_model('../Source/BiGG_Models/e_coli_core.xml')
    
    # Oxygen limitation analysis
    oxygen_levels = [(20, "high"), (10, "moderate"), (5, "limited"), (0, "anaerobic")]
    
    for i, (o2_rate, condition) in enumerate(oxygen_levels, 1):
        with model:
            model.reactions.EX_o2_e.lower_bound = -o2_rate if o2_rate > 0 else 0
            sol = model.optimize()
            
            entry = {
                "entry_id": f"COBRA_CA_{i:03d}_oxygen_{condition}",
                "experiment_type": "ConstraintBasedAnalysis",
                "task_description": f"Analyze the effect of {condition} oxygen availability on E. coli core model growth rate.",
                "experimental_setup": {
                    "description": f"E. coli core model on glucose minimal medium under {condition} oxygen conditions ({o2_rate} mmol/gDW/hr oxygen uptake limit).",
                    "organism": "Escherichia coli",
                    "strain": "K-12",
                    "carbon_source": "glucose",
                    "oxygen_availability": "aerobic" if o2_rate >= 10 else "anaerobic" if o2_rate == 0 else "microaerobic",
                    "medium_type": "minimal",
                    "temperature": 37,
                    "uptake_constraints": {
                        "EX_o2_e": {
                            "rate": -o2_rate if o2_rate > 0 else 0,
                            "units": "mmol/gDW/hr"
                        }
                    },
                    "gene_knockouts": []
                },
                "model": {
                    "name": "e_coli_core",
                    "organism": "Escherichia coli",
                    "genes_count": 137,
                    "reactions_count": 95,
                    "metabolites_count": 72
                },
                "computational_parameters": {
                    "objective": "maximize biomass production",
                    "objective_function": "Biomass_Ecoli_core",
                    "optimization_method": "FBA",
                    "constraints": {
                        "oxygen_constraint": o2_rate
                    },
                    "parameters": {}
                },
                "expected_results": {
                    "result_type": "constraint_effect_on_growth",
                    "value": {
                        "growth_rate": round(sol.objective_value, 6),
                        "oxygen_level": o2_rate,
                        "condition": condition
                    },
                    "units": "1/hr",
                    "interpretation": f"Under {condition} oxygen ({o2_rate} mmol/gDW/hr), growth rate is {sol.objective_value:.4f} 1/hr."
                },
                "source": {
                    "type": "tool",
                    "reference": "COBRA tutorial - oxygen limitation analysis",
                    "data_file": "tutorial outputs"
                }
            }
            entries.append(entry)
    
    # Glucose uptake rate variation
    glucose_rates = [(-5, "limited"), (-10, "moderate"), (-20, "high")]
    for i, (glc_rate, level) in enumerate(glucose_rates, len(oxygen_levels)+1):
        with model:
            if 'EX_glc__D_e' in [r.id for r in model.reactions]:
                model.reactions.EX_glc__D_e.lower_bound = glc_rate
                sol = model.optimize()
                
                entry = {
                    "entry_id": f"COBRA_CA_{i:03d}_glucose_{level}",
                    "experiment_type": "ConstraintBasedAnalysis",
                    "task_description": f"Analyze the effect of {level} glucose uptake rate on E. coli core model growth.",
                    "experimental_setup": {
                        "description": f"E. coli core model on minimal medium with {level} glucose uptake ({glc_rate} mmol/gDW/hr) under aerobic conditions.",
                        "organism": "Escherichia coli",
                        "strain": "K-12",
                        "carbon_source": "glucose",
                        "oxygen_availability": "aerobic",
                        "medium_type": "minimal",
                        "temperature": 37,
                        "uptake_constraints": {
                            "EX_glc__D_e": {
                                "rate": glc_rate,
                                "units": "mmol/gDW/hr"
                            }
                        },
                        "gene_knockouts": []
                    },
                    "model": {
                        "name": "e_coli_core",
                        "organism": "Escherichia coli",
                        "genes_count": 137,
                        "reactions_count": 95,
                        "metabolites_count": 72
                    },
                    "computational_parameters": {
                        "objective": "maximize biomass production",
                        "objective_function": "Biomass_Ecoli_core",
                        "optimization_method": "FBA",
                        "constraints": {
                            "glucose_uptake": glc_rate
                        },
                        "parameters": {}
                    },
                    "expected_results": {
                        "result_type": "constraint_effect_on_growth",
                        "value": {
                            "growth_rate": round(sol.objective_value, 6),
                            "glucose_uptake": glc_rate,
                            "level": level
                        },
                        "units": "1/hr",
                        "interpretation": f"With {level} glucose uptake ({glc_rate} mmol/gDW/hr), growth rate is {sol.objective_value:.4f} 1/hr."
                    },
                    "source": {
                        "type": "tool",
                        "reference": "COBRA tutorial - substrate uptake constraint analysis",
                        "data_file": "tutorial outputs"
                    }
                }
                entries.append(entry)
    
    return entries

def main():
    print("Generating Pathway Analysis entries...")
    pathway_entries = create_pathway_entries()
    
    print("\nGenerating Constraint-Based Analysis entries...")
    constraint_entries = create_constraint_entries()
    
    # Save Pathway
    dataset_pa = {
        "dataset_metadata": {
            "name": "Cobra_PathwayAnalysis",
            "version": "1.0",
            "description": "Pathway analysis entries examining major metabolic pathways in E. coli core model",
            "source_type": "tool",
            "creation_date": str(date.today())
        },
        "entries": pathway_entries
    }
    
    with open('../dataset/pathway_entries.json', 'w') as f:
        json.dump(dataset_pa, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Created {len(pathway_entries)} Pathway Analysis entries")
    
    # Save Constraint
    dataset_ca = {
        "dataset_metadata": {
            "name": "Cobra_ConstraintBasedAnalysis",
            "version": "1.0",
            "description": "Constraint-based analysis entries examining effects of varying constraints on growth",
            "source_type": "tool",
            "creation_date": str(date.today())
        },
        "entries": constraint_entries
    }
    
    with open('../dataset/constraint_entries.json', 'w') as f:
        json.dump(dataset_ca, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Created {len(constraint_entries)} Constraint-Based Analysis entries")
    print(f"\n{'='*70}")
    print(f"Total entries: {len(pathway_entries) + len(constraint_entries)}")
    print(f"{'='*70}")
    
    return pathway_entries, constraint_entries

if __name__ == "__main__":
    main()

