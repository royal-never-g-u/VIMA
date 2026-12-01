"""
Extract Phenotype Prediction entries
Testing growth on different carbon sources and conditions
Based on COBRA tutorial examples
"""
import cobra
import json
from datetime import date

def create_phenotype_entries():
    """Create phenotype prediction entries"""
    entries = []
    
    # Load e_coli_core
    model = cobra.io.read_sbml_model('../Source/BiGG_Models/e_coli_core.xml')
    
    # Test various carbon sources (from COBRA FBA tutorials)
    carbon_sources = [
        ('glucose', 'EX_glc__D_e', 'common hexose sugar'),
        ('fructose', 'EX_fru_e', 'hexose sugar metabolized via glycolysis'),
        ('acetate', 'EX_ac_e', 'two-carbon organic acid'),
        ('succinate', 'EX_succ_e', 'TCA cycle intermediate'),
        ('lactate', 'EX_lac__D_e', 'fermentation product'),
        ('pyruvate', 'EX_pyr_e', 'glycolysis end product'),
        ('formate', 'EX_for_e', 'one-carbon compound'),
        ('ethanol', 'EX_etoh_e', 'fermentation product'),
        ('glycerol', 'EX_glyc_e', 'three-carbon sugar alcohol'),
        ('fumarate', 'EX_fum_e', 'TCA cycle intermediate')
    ]
    
    for i, (name, ex_id, description) in enumerate(carbon_sources, 1):
        if ex_id in [r.id for r in model.reactions]:
            with model:
                # Close all other carbon sources
                for c_ex in ['EX_glc__D_e', 'EX_fru_e', 'EX_ac_e', 'EX_succ_e', 'EX_lac__D_e']:
                    if c_ex in [r.id for r in model.reactions] and c_ex != ex_id:
                        model.reactions.get_by_id(c_ex).lower_bound = 0
                
                # Open target carbon source
                model.reactions.get_by_id(ex_id).lower_bound = -10
                sol = model.optimize()
                
                can_grow = (sol.status == 'optimal' and sol.objective_value > 0.01)
                
                entry = {
                    "entry_id": f"COBRA_PP_{i:03d}_{name}",
                    "experiment_type": "PhenotypePrediction",
                    "task_description": f"Predict whether E. coli core model can grow using {name} as the sole carbon source under aerobic minimal medium conditions.",
                    "experimental_setup": {
                        "description": f"E. coli core model on minimal medium with {name} ({description}) as the sole carbon source under aerobic conditions.",
                        "organism": "Escherichia coli",
                        "strain": "K-12",
                        "carbon_source": name,
                        "oxygen_availability": "aerobic",
                        "medium_type": "minimal",
                        "temperature": 37,
                        "uptake_constraints": {
                            ex_id: {
                                "rate": -10.0,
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
                        "constraints": {},
                        "parameters": {
                            "growth_threshold": {
                                "value": 0.01,
                                "units": "1/hr"
                            }
                        }
                    },
                    "expected_results": {
                        "result_type": "growth_phenotype",
                        "value": {
                            "predicted_growth_rate": round(sol.objective_value, 6),
                            "can_grow": can_grow,
                            "phenotype": "growth" if can_grow else "no_growth"
                        },
                        "units": "1/hr",
                        "interpretation": f"E. coli core model {'can' if can_grow else 'cannot'} grow on {name} with predicted growth rate of {sol.objective_value:.4f} 1/hr."
                    },
                    "source": {
                        "type": "tool",
                        "reference": "COBRA tutorial - phenotype prediction based on carbon source utilization",
                        "data_file": "tutorial outputs"
                    }
                }
                entries.append(entry)
    
    return entries

def main():
    print("Generating Phenotype Prediction entries...")
    entries = create_phenotype_entries()
    
    dataset = {
        "dataset_metadata": {
            "name": "Cobra_PhenotypePrediction",
            "version": "1.0",
            "description": "Phenotype prediction entries for growth on various carbon sources using E. coli core model",
            "source_type": "tool",
            "creation_date": str(date.today())
        },
        "entries": entries
    }
    
    with open('../dataset/phenotype_entries.json', 'w') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Created {len(entries)} Phenotype Prediction entries")
    print(f"✓ Saved to dataset/phenotype_entries.json")
    return dataset

if __name__ == "__main__":
    main()

