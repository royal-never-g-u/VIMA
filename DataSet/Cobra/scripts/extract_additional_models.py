"""
Extract entries from additional BiGG models (iJO1366, iND750)
to increase dataset diversity with multiple organisms and model scales
"""
import cobra
import json
from datetime import date

def extract_iJO1366_entries():
    """Extract entries from iJO1366 - larger E. coli model"""
    entries = []
    
    try:
        model = cobra.io.read_sbml_model('../Source/BiGG_Models/iJO1366.xml')
        print(f"✓ Loaded iJO1366: {len(model.genes)} genes, {len(model.reactions)} reactions")
        
        # FBA entries
        # Basic FBA
        sol = model.optimize()
        if sol.status == 'optimal':
            entry = {
                "entry_id": "COBRA_FBA_iJO1366_001",
                "experiment_type": "FBA",
                "task_description": "Predict growth rate of E. coli using the genome-scale iJO1366 model under aerobic glucose minimal medium conditions.",
                "experimental_setup": {
                    "description": "E. coli K-12 MG1655 genome-scale model with 1366 genes under aerobic glucose minimal medium at standard conditions.",
                    "organism": "Escherichia coli",
                    "strain": "K-12 MG1655",
                    "carbon_source": "glucose",
                    "oxygen_availability": "aerobic",
                    "medium_type": "minimal",
                    "temperature": 37,
                    "uptake_constraints": {},
                    "gene_knockouts": []
                },
                "model": {
                    "name": "iJO1366",
                    "organism": "Escherichia coli",
                    "genes_count": len(model.genes),
                    "reactions_count": len(model.reactions),
                    "metabolites_count": len(model.metabolites)
                },
                "computational_parameters": {
                    "objective": "maximize biomass production",
                    "objective_function": model.objective.expression.__str__(),
                    "optimization_method": "FBA",
                    "constraints": {},
                    "parameters": {}
                },
                "expected_results": {
                    "result_type": "growth_rate",
                    "value": {"growth_rate": round(sol.objective_value, 6)},
                    "units": "1/hr",
                    "interpretation": f"iJO1366 predicts growth rate of {sol.objective_value:.4f} 1/hr on glucose minimal medium."
                },
                "source": {
                    "type": "tool",
                    "reference": "BiGG Models - iJO1366 (Orth et al. 2011)",
                    "data_file": "iJO1366.xml from BiGG Models database"
                }
            }
            entries.append(entry)
        
        # Anaerobic FBA
        with model:
            model.reactions.EX_o2_e.lower_bound = 0
            sol = model.optimize()
            if sol.status == 'optimal':
                entry = {
                    "entry_id": "COBRA_FBA_iJO1366_002",
                    "experiment_type": "FBA",
                    "task_description": "Predict E. coli growth under anaerobic fermentation using iJO1366 genome-scale model.",
                    "experimental_setup": {
                        "description": "iJO1366 model under anaerobic conditions (no oxygen) on glucose minimal medium, utilizing fermentative metabolism.",
                        "organism": "Escherichia coli",
                        "strain": "K-12 MG1655",
                        "carbon_source": "glucose",
                        "oxygen_availability": "anaerobic",
                        "medium_type": "minimal",
                        "temperature": 37,
                        "uptake_constraints": {"EX_o2_e": {"rate": 0, "units": "mmol/gDW/hr"}},
                        "gene_knockouts": []
                    },
                    "model": {
                        "name": "iJO1366",
                        "organism": "Escherichia coli",
                        "genes_count": len(model.genes),
                        "reactions_count": len(model.reactions),
                        "metabolites_count": len(model.metabolites)
                    },
                    "computational_parameters": {
                        "objective": "maximize biomass production",
                        "objective_function": model.objective.expression.__str__(),
                        "optimization_method": "FBA",
                        "constraints": {"oxygen": "none"},
                        "parameters": {}
                    },
                    "expected_results": {
                        "result_type": "growth_rate",
                        "value": {"growth_rate": round(sol.objective_value, 6)},
                        "units": "1/hr",
                        "interpretation": f"Under anaerobic conditions, iJO1366 predicts growth rate of {sol.objective_value:.4f} 1/hr."
                    },
                    "source": {
                        "type": "tool",
                        "reference": "BiGG Models - iJO1366",
                        "data_file": "iJO1366.xml"
                    }
                }
                entries.append(entry)
        
        # Gene knockout analysis - select a few genes
        test_genes = ['b0720', 'b2935', 'b1779', 'b0116']  # mix of essential and non-essential
        for gene_id in test_genes:
            if gene_id in [g.id for g in model.genes]:
                with model:
                    gene = model.genes.get_by_id(gene_id)
                    gene.knock_out()
                    sol = model.optimize()
                    
                    is_essential = sol.status != 'optimal' or sol.objective_value < 0.01
                    growth = 0.0 if is_essential else round(sol.objective_value, 6)
                    
                    entry = {
                        "entry_id": f"COBRA_GK_iJO1366_{gene_id}",
                        "experiment_type": "GeneKnockout",
                        "task_description": f"Determine essentiality of gene {gene_id} in E. coli iJO1366 model under aerobic glucose conditions.",
                        "experimental_setup": {
                            "description": f"iJO1366 genome-scale model with gene {gene_id} knocked out, on glucose minimal medium under aerobic conditions.",
                            "organism": "Escherichia coli",
                            "strain": "K-12 MG1655",
                            "carbon_source": "glucose",
                            "oxygen_availability": "aerobic",
                            "medium_type": "minimal",
                            "temperature": 37,
                            "uptake_constraints": {},
                            "gene_knockouts": [gene_id]
                        },
                        "model": {
                            "name": "iJO1366",
                            "organism": "Escherichia coli",
                            "genes_count": len(model.genes),
                            "reactions_count": len(model.reactions),
                            "metabolites_count": len(model.metabolites)
                        },
                        "computational_parameters": {
                            "objective": "maximize biomass production",
                            "objective_function": model.objective.expression.__str__(),
                            "optimization_method": "FBA",
                            "constraints": {"gene_knockout": gene_id},
                            "parameters": {}
                        },
                        "expected_results": {
                            "result_type": "essentiality",
                            "value": "essential" if is_essential else "non-essential",
                            "growth_rate_after_knockout": growth,
                            "interpretation": f"Gene {gene_id} is {'essential' if is_essential else 'non-essential'} with knockout growth rate {growth:.4f} 1/hr."
                        },
                        "source": {
                            "type": "tool",
                            "reference": "BiGG Models - iJO1366 gene knockout analysis",
                            "data_file": "iJO1366.xml"
                        }
                    }
                    entries.append(entry)
        
        # Phenotype prediction - alternative carbon sources
        carbon_tests = [
            ('acetate', 'EX_ac_e', 'two-carbon organic acid'),
            ('succinate', 'EX_succ_e', 'TCA cycle intermediate'),
            ('glycerol', 'EX_glyc_e', 'three-carbon sugar alcohol')
        ]
        
        for name, ex_id, desc in carbon_tests:
            if ex_id in [r.id for r in model.reactions]:
                with model:
                    # Close glucose
                    if 'EX_glc__D_e' in [r.id for r in model.reactions]:
                        model.reactions.EX_glc__D_e.lower_bound = 0
                    # Open target
                    model.reactions.get_by_id(ex_id).lower_bound = -10
                    sol = model.optimize()
                    
                    can_grow = sol.status == 'optimal' and sol.objective_value > 0.01
                    
                    entry = {
                        "entry_id": f"COBRA_PP_iJO1366_{name}",
                        "experiment_type": "PhenotypePrediction",
                        "task_description": f"Predict whether E. coli iJO1366 model can grow on {name} as sole carbon source.",
                        "experimental_setup": {
                            "description": f"iJO1366 model on minimal medium with {name} ({desc}) as sole carbon source under aerobic conditions.",
                            "organism": "Escherichia coli",
                            "strain": "K-12 MG1655",
                            "carbon_source": name,
                            "oxygen_availability": "aerobic",
                            "medium_type": "minimal",
                            "temperature": 37,
                            "uptake_constraints": {ex_id: {"rate": -10.0, "units": "mmol/gDW/hr"}},
                            "gene_knockouts": []
                        },
                        "model": {
                            "name": "iJO1366",
                            "organism": "Escherichia coli",
                            "genes_count": len(model.genes),
                            "reactions_count": len(model.reactions),
                            "metabolites_count": len(model.metabolites)
                        },
                        "computational_parameters": {
                            "objective": "maximize biomass production",
                            "objective_function": model.objective.expression.__str__(),
                            "optimization_method": "FBA",
                            "constraints": {},
                            "parameters": {}
                        },
                        "expected_results": {
                            "result_type": "growth_phenotype",
                            "value": {
                                "predicted_growth_rate": round(sol.objective_value, 6) if can_grow else 0.0,
                                "can_grow": can_grow,
                                "phenotype": "growth" if can_grow else "no_growth"
                            },
                            "units": "1/hr",
                            "interpretation": f"iJO1366 {'can' if can_grow else 'cannot'} grow on {name} with predicted rate {sol.objective_value:.4f} 1/hr."
                        },
                        "source": {
                            "type": "tool",
                            "reference": "BiGG Models - iJO1366 phenotype prediction",
                            "data_file": "iJO1366.xml"
                        }
                    }
                    entries.append(entry)
        
    except Exception as e:
        print(f"⚠ Error loading iJO1366: {e}")
    
    return entries

def extract_iND750_entries():
    """Extract entries from iND750 - yeast model"""
    entries = []
    
    try:
        model = cobra.io.read_sbml_model('../Source/BiGG_Models/iND750.xml')
        print(f"✓ Loaded iND750: {len(model.genes)} genes, {len(model.reactions)} reactions")
        
        # Basic FBA
        sol = model.optimize()
        if sol.status == 'optimal':
            entry = {
                "entry_id": "COBRA_FBA_iND750_001",
                "experiment_type": "FBA",
                "task_description": "Predict growth rate of Saccharomyces cerevisiae using iND750 genome-scale model under aerobic glucose conditions.",
                "experimental_setup": {
                    "description": "S. cerevisiae genome-scale model iND750 with 750 genes under aerobic glucose minimal medium at standard conditions.",
                    "organism": "Saccharomyces cerevisiae",
                    "strain": "S288C",
                    "carbon_source": "glucose",
                    "oxygen_availability": "aerobic",
                    "medium_type": "minimal",
                    "temperature": 30,
                    "uptake_constraints": {},
                    "gene_knockouts": []
                },
                "model": {
                    "name": "iND750",
                    "organism": "Saccharomyces cerevisiae",
                    "genes_count": len(model.genes),
                    "reactions_count": len(model.reactions),
                    "metabolites_count": len(model.metabolites)
                },
                "computational_parameters": {
                    "objective": "maximize biomass production",
                    "objective_function": model.objective.expression.__str__(),
                    "optimization_method": "FBA",
                    "constraints": {},
                    "parameters": {}
                },
                "expected_results": {
                    "result_type": "growth_rate",
                    "value": {"growth_rate": round(sol.objective_value, 6)},
                    "units": "1/hr",
                    "interpretation": f"iND750 predicts yeast growth rate of {sol.objective_value:.4f} 1/hr on glucose."
                },
                "source": {
                    "type": "tool",
                    "reference": "BiGG Models - iND750 (Duarte et al. 2004)",
                    "data_file": "iND750.xml from BiGG Models database"
                }
            }
            entries.append(entry)
        
        # Anaerobic (fermentation)
        with model:
            if 'EX_o2_e' in [r.id for r in model.reactions]:
                model.reactions.EX_o2_e.lower_bound = 0
                sol = model.optimize()
                if sol.status == 'optimal':
                    entry = {
                        "entry_id": "COBRA_FBA_iND750_002",
                        "experiment_type": "FBA",
                        "task_description": "Predict S. cerevisiae growth under anaerobic fermentation using iND750 model.",
                        "experimental_setup": {
                            "description": "iND750 model under anaerobic conditions on glucose, utilizing fermentative metabolism (ethanol production).",
                            "organism": "Saccharomyces cerevisiae",
                            "strain": "S288C",
                            "carbon_source": "glucose",
                            "oxygen_availability": "anaerobic",
                            "medium_type": "minimal",
                            "temperature": 30,
                            "uptake_constraints": {"EX_o2_e": {"rate": 0, "units": "mmol/gDW/hr"}},
                            "gene_knockouts": []
                        },
                        "model": {
                            "name": "iND750",
                            "organism": "Saccharomyces cerevisiae",
                            "genes_count": len(model.genes),
                            "reactions_count": len(model.reactions),
                            "metabolites_count": len(model.metabolites)
                        },
                        "computational_parameters": {
                            "objective": "maximize biomass production",
                            "objective_function": model.objective.expression.__str__(),
                            "optimization_method": "FBA",
                            "constraints": {"oxygen": "none"},
                            "parameters": {}
                        },
                        "expected_results": {
                            "result_type": "growth_rate",
                            "value": {"growth_rate": round(sol.objective_value, 6)},
                            "units": "1/hr",
                            "interpretation": f"Under anaerobic fermentation, iND750 predicts {sol.objective_value:.4f} 1/hr."
                        },
                        "source": {
                            "type": "tool",
                            "reference": "BiGG Models - iND750",
                            "data_file": "iND750.xml"
                        }
                    }
                    entries.append(entry)
        
        # Gene knockout - sample genes
        test_genes = []
        for gene in list(model.genes)[:3]:  # First 3 genes as sample
            test_genes.append(gene.id)
        
        for gene_id in test_genes:
            with model:
                gene = model.genes.get_by_id(gene_id)
                gene.knock_out()
                sol = model.optimize()
                
                is_essential = sol.status != 'optimal' or sol.objective_value < 0.01
                growth = 0.0 if is_essential else round(sol.objective_value, 6)
                
                entry = {
                    "entry_id": f"COBRA_GK_iND750_{gene_id}",
                    "experiment_type": "GeneKnockout",
                    "task_description": f"Determine essentiality of gene {gene_id} in S. cerevisiae iND750 model.",
                    "experimental_setup": {
                        "description": f"iND750 model with gene {gene_id} knocked out, on glucose minimal medium under aerobic conditions.",
                        "organism": "Saccharomyces cerevisiae",
                        "strain": "S288C",
                        "carbon_source": "glucose",
                        "oxygen_availability": "aerobic",
                        "medium_type": "minimal",
                        "temperature": 30,
                        "uptake_constraints": {},
                        "gene_knockouts": [gene_id]
                    },
                    "model": {
                        "name": "iND750",
                        "organism": "Saccharomyces cerevisiae",
                        "genes_count": len(model.genes),
                        "reactions_count": len(model.reactions),
                        "metabolites_count": len(model.metabolites)
                    },
                    "computational_parameters": {
                        "objective": "maximize biomass production",
                        "objective_function": model.objective.expression.__str__(),
                        "optimization_method": "FBA",
                        "constraints": {"gene_knockout": gene_id},
                        "parameters": {}
                    },
                    "expected_results": {
                        "result_type": "essentiality",
                        "value": "essential" if is_essential else "non-essential",
                        "growth_rate_after_knockout": growth,
                        "interpretation": f"Gene {gene_id} is {'essential' if is_essential else 'non-essential'} in yeast."
                    },
                    "source": {
                        "type": "tool",
                        "reference": "BiGG Models - iND750 gene knockout",
                        "data_file": "iND750.xml"
                    }
                }
                entries.append(entry)
        
        # Phenotype - alternative carbon sources common for yeast
        carbon_tests = [
            ('galactose', 'EX_gal_e', 'hexose sugar metabolized via Leloir pathway'),
            ('ethanol', 'EX_etoh_e', 'two-carbon alcohol'),
            ('glycerol', 'EX_glyc_e', 'three-carbon sugar alcohol')
        ]
        
        for name, ex_id, desc in carbon_tests:
            if ex_id in [r.id for r in model.reactions]:
                with model:
                    # Close glucose
                    if 'EX_glc__D_e' in [r.id for r in model.reactions]:
                        model.reactions.EX_glc__D_e.lower_bound = 0
                    # Open target
                    model.reactions.get_by_id(ex_id).lower_bound = -10
                    sol = model.optimize()
                    
                    can_grow = sol.status == 'optimal' and sol.objective_value > 0.01
                    
                    entry = {
                        "entry_id": f"COBRA_PP_iND750_{name}",
                        "experiment_type": "PhenotypePrediction",
                        "task_description": f"Predict whether S. cerevisiae iND750 can grow on {name} as sole carbon source.",
                        "experimental_setup": {
                            "description": f"iND750 model on minimal medium with {name} ({desc}) as sole carbon source.",
                            "organism": "Saccharomyces cerevisiae",
                            "strain": "S288C",
                            "carbon_source": name,
                            "oxygen_availability": "aerobic",
                            "medium_type": "minimal",
                            "temperature": 30,
                            "uptake_constraints": {ex_id: {"rate": -10.0, "units": "mmol/gDW/hr"}},
                            "gene_knockouts": []
                        },
                        "model": {
                            "name": "iND750",
                            "organism": "Saccharomyces cerevisiae",
                            "genes_count": len(model.genes),
                            "reactions_count": len(model.reactions),
                            "metabolites_count": len(model.metabolites)
                        },
                        "computational_parameters": {
                            "objective": "maximize biomass production",
                            "objective_function": model.objective.expression.__str__(),
                            "optimization_method": "FBA",
                            "constraints": {},
                            "parameters": {}
                        },
                        "expected_results": {
                            "result_type": "growth_phenotype",
                            "value": {
                                "predicted_growth_rate": round(sol.objective_value, 6) if can_grow else 0.0,
                                "can_grow": can_grow,
                                "phenotype": "growth" if can_grow else "no_growth"
                            },
                            "units": "1/hr",
                            "interpretation": f"iND750 {'can' if can_grow else 'cannot'} grow on {name}."
                        },
                        "source": {
                            "type": "tool",
                            "reference": "BiGG Models - iND750 phenotype prediction",
                            "data_file": "iND750.xml"
                        }
                    }
                    entries.append(entry)
    
    except Exception as e:
        print(f"⚠ Error loading iND750: {e}")
    
    return entries

def main():
    print("="*70)
    print("Extracting entries from additional BiGG models")
    print("="*70)
    
    all_entries = []
    
    print("\n1. Processing iJO1366 (E. coli genome-scale)...")
    ijo_entries = extract_iJO1366_entries()
    all_entries.extend(ijo_entries)
    print(f"   → Extracted {len(ijo_entries)} entries")
    
    print("\n2. Processing iND750 (S. cerevisiae)...")
    ind_entries = extract_iND750_entries()
    all_entries.extend(ind_entries)
    print(f"   → Extracted {len(ind_entries)} entries")
    
    # Save
    dataset = {
        "dataset_metadata": {
            "name": "Cobra_Additional_Models",
            "version": "1.0",
            "description": "Entries from additional BiGG models (iJO1366, iND750) for dataset diversity",
            "source_type": "tool",
            "creation_date": str(date.today())
        },
        "entries": all_entries
    }
    
    with open('../dataset/additional_models_entries.json', 'w') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*70}")
    print(f"✓ Total extracted: {len(all_entries)} entries")
    print(f"✓ Saved to: dataset/additional_models_entries.json")
    print(f"{'='*70}")

if __name__ == "__main__":
    main()

