"""
Extract extended experiments from e_coli_core:
- Double gene knockouts
- More carbon/nitrogen source combinations
- Complex constraint scenarios
"""
import cobra
import json
from datetime import date
from itertools import combinations

def create_double_knockout_entries():
    """Create double gene knockout entries"""
    entries = []
    
    model = cobra.io.read_sbml_model('../Source/BiGG_Models/e_coli_core.xml')
    
    # Select gene pairs for double knockout (genes known to have synthetic lethality or interactions)
    gene_pairs = [
        ('b0720', 'b2935', 'gltA and sucD'),  # TCA cycle genes
        ('b0116', 'b2935', 'pgl and sucD'),   # Different pathways
        ('b1779', 'b0116', 'gapA and pgl'),   # Glycolysis and pentose phosphate
    ]
    
    for gene1, gene2, description in gene_pairs:
        if gene1 in [g.id for g in model.genes] and gene2 in [g.id for g in model.genes]:
            with model:
                model.genes.get_by_id(gene1).knock_out()
                model.genes.get_by_id(gene2).knock_out()
                sol = model.optimize()
                
                is_lethal = sol.status != 'optimal' or sol.objective_value < 0.01
                growth = 0.0 if is_lethal else round(sol.objective_value, 6)
                
                entry = {
                    "entry_id": f"COBRA_GK_double_{gene1}_{gene2}",
                    "experiment_type": "GeneKnockout",
                    "task_description": f"Determine the combined effect of knocking out genes {gene1} and {gene2} ({description}) in E. coli core model.",
                    "experimental_setup": {
                        "description": f"E. coli core model with double knockout of {gene1} and {gene2} on glucose minimal medium under aerobic conditions to test synthetic lethality.",
                        "organism": "Escherichia coli",
                        "strain": "K-12",
                        "carbon_source": "glucose",
                        "oxygen_availability": "aerobic",
                        "medium_type": "minimal",
                        "temperature": 37,
                        "uptake_constraints": {},
                        "gene_knockouts": [gene1, gene2]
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
                            "gene_knockouts": [gene1, gene2],
                            "knockout_type": "double"
                        },
                        "parameters": {}
                    },
                    "expected_results": {
                        "result_type": "essentiality",
                        "value": "synthetic_lethal" if is_lethal else "viable",
                        "growth_rate_after_knockout": growth,
                        "interpretation": f"Double knockout of {gene1} and {gene2} results in {'synthetic lethality' if is_lethal else f'viable growth at {growth:.4f} 1/hr'}."
                    },
                    "source": {
                        "type": "tool",
                        "reference": "COBRA tutorial - double gene knockout analysis",
                        "data_file": "e_coli_core.xml"
                    }
                }
                entries.append(entry)
    
    return entries

def create_nitrogen_source_entries():
    """Create nitrogen source variation entries"""
    entries = []
    
    model = cobra.io.read_sbml_model('../Source/BiGG_Models/e_coli_core.xml')
    
    # NH4 uptake variation (default is NH4)
    nh4_levels = [
        (-5, "limited", "nitrogen-limited conditions"),
        (-20, "excess", "excess nitrogen availability")
    ]
    
    for rate, level, desc in nh4_levels:
        if 'EX_nh4_e' in [r.id for r in model.reactions]:
            with model:
                model.reactions.EX_nh4_e.lower_bound = rate
                sol = model.optimize()
                
                if sol.status == 'optimal':
                    entry = {
                        "entry_id": f"COBRA_CA_nh4_{level}",
                        "experiment_type": "ConstraintBasedAnalysis",
                        "task_description": f"Analyze the effect of {level} nitrogen availability on E. coli core model growth.",
                        "experimental_setup": {
                            "description": f"E. coli core model on glucose minimal medium under {desc} with NH4 uptake rate of {rate} mmol/gDW/hr.",
                            "organism": "Escherichia coli",
                            "strain": "K-12",
                            "carbon_source": "glucose",
                            "oxygen_availability": "aerobic",
                            "medium_type": "minimal",
                            "temperature": 37,
                            "uptake_constraints": {
                                "EX_nh4_e": {"rate": rate, "units": "mmol/gDW/hr"}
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
                            "constraints": {"nitrogen_constraint": rate},
                            "parameters": {}
                        },
                        "expected_results": {
                            "result_type": "constraint_effect_on_growth",
                            "value": {
                                "growth_rate": round(sol.objective_value, 6),
                                "nitrogen_level": rate,
                                "condition": level
                            },
                            "units": "1/hr",
                            "interpretation": f"Under {level} nitrogen ({rate} mmol/gDW/hr NH4), growth rate is {sol.objective_value:.4f} 1/hr."
                        },
                        "source": {
                            "type": "tool",
                            "reference": "COBRA tutorial - nitrogen constraint analysis",
                            "data_file": "e_coli_core.xml"
                        }
                    }
                    entries.append(entry)
    
    return entries

def create_mixed_carbon_entries():
    """Create mixed carbon source entries"""
    entries = []
    
    model = cobra.io.read_sbml_model('../Source/BiGG_Models/e_coli_core.xml')
    
    # Mixed substrates
    mixed_tests = [
        ('glucose_acetate', [('EX_glc__D_e', -5), ('EX_ac_e', -5)], 
         'glucose and acetate co-utilization'),
        ('glucose_succinate', [('EX_glc__D_e', -5), ('EX_succ_e', -5)],
         'glucose and succinate co-metabolism')
    ]
    
    for name, substrates, desc in mixed_tests:
        available = all(ex_id in [r.id for r in model.reactions] for ex_id, _ in substrates)
        if available:
            with model:
                # Set all substrates
                for ex_id, rate in substrates:
                    model.reactions.get_by_id(ex_id).lower_bound = rate
                sol = model.optimize()
                
                if sol.status == 'optimal':
                    entry = {
                        "entry_id": f"COBRA_PP_mixed_{name}",
                        "experiment_type": "PhenotypePrediction",
                        "task_description": f"Predict E. coli core model growth on mixed carbon sources: {desc}.",
                        "experimental_setup": {
                            "description": f"E. coli core model on minimal medium with mixed carbon sources ({desc}) under aerobic conditions.",
                            "organism": "Escherichia coli",
                            "strain": "K-12",
                            "carbon_source": name.replace('_', '+'),
                            "oxygen_availability": "aerobic",
                            "medium_type": "minimal",
                            "temperature": 37,
                            "uptake_constraints": {
                                ex_id: {"rate": rate, "units": "mmol/gDW/hr"} 
                                for ex_id, rate in substrates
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
                            "parameters": {"substrate_type": "mixed"}
                        },
                        "expected_results": {
                            "result_type": "growth_phenotype",
                            "value": {
                                "predicted_growth_rate": round(sol.objective_value, 6),
                                "can_grow": True,
                                "phenotype": "growth"
                            },
                            "units": "1/hr",
                            "interpretation": f"On mixed substrates ({desc}), growth rate is {sol.objective_value:.4f} 1/hr."
                        },
                        "source": {
                            "type": "tool",
                            "reference": "COBRA tutorial - mixed substrate utilization",
                            "data_file": "e_coli_core.xml"
                        }
                    }
                    entries.append(entry)
    
    return entries

def main():
    print("="*70)
    print("Extracting extended experiments from e_coli_core")
    print("="*70)
    
    all_entries = []
    
    print("\n1. Double gene knockouts...")
    double_ko = create_double_knockout_entries()
    all_entries.extend(double_ko)
    print(f"   → {len(double_ko)} entries")
    
    print("\n2. Nitrogen source variations...")
    nitrogen = create_nitrogen_source_entries()
    all_entries.extend(nitrogen)
    print(f"   → {len(nitrogen)} entries")
    
    print("\n3. Mixed carbon sources...")
    mixed = create_mixed_carbon_entries()
    all_entries.extend(mixed)
    print(f"   → {len(mixed)} entries")
    
    # Save
    dataset = {
        "dataset_metadata": {
            "name": "Cobra_Extended_Experiments",
            "version": "1.0",
            "description": "Extended experiments on e_coli_core: double knockouts, nitrogen variations, mixed substrates",
            "source_type": "tool",
            "creation_date": str(date.today())
        },
        "entries": all_entries
    }
    
    with open('../dataset/extended_experiments_entries.json', 'w') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*70}")
    print(f"✓ Total extracted: {len(all_entries)} entries")
    print(f"✓ Saved to: dataset/extended_experiments_entries.json")
    print(f"{'='*70}")

if __name__ == "__main__":
    main()

