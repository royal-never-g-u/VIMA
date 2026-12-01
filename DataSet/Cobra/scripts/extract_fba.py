"""
Extract FBA entries from COBRA sources
Combines verified test data + tutorial-guided analyses
"""
import cobra
import json
from datetime import date

# Verified from test_model.py
VERIFIED_FBA = 0.8739215069684306

def create_fba_entries():
    """Create all FBA entries"""
    entries = []
    
    # Load e_coli_core
    model = cobra.io.read_sbml_model('../Source/BiGG_Models/e_coli_core.xml')
    
    # Entry 1: Basic FBA (test-verified)
    entry = {
        "entry_id": "COBRA_FBA_001",
        "experiment_type": "FBA",
        "task_description": "Perform flux balance analysis on the E. coli core model to predict growth rate under default aerobic glucose minimal medium conditions.",
        "experimental_setup": {
            "description": "E. coli core model (textbook model) with default medium constraints, maximizing biomass production under aerobic conditions with glucose as carbon source.",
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
            "constraints": {},
            "parameters": {}
        },
        "expected_results": {
            "result_type": "growth_rate",
            "value": {
                "growth_rate": VERIFIED_FBA
            },
            "units": "1/hr",
            "interpretation": "Under default aerobic glucose conditions, the E. coli core model predicts a growth rate of 0.8739 1/hr."
        },
        "source": {
            "type": "tool",
            "reference": "COBRApy test suite - test_model.py",
            "data_file": "tests/test_core/test_model.py"
        }
    }
    entries.append(entry)
    
    # Entry 2: pFBA (test-verified)
    entry = {
        "entry_id": "COBRA_FBA_002",
        "experiment_type": "FBA",
        "task_description": "Perform parsimonious flux balance analysis (pFBA) on the E. coli core model to find the flux distribution that maximizes growth while minimizing total flux.",
        "experimental_setup": {
            "description": "E. coli core model under aerobic glucose minimal medium conditions, using parsimonious FBA to find the optimal flux distribution with minimum total flux magnitude.",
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
            "objective": "maximize biomass, minimize total flux",
            "objective_function": "Biomass_Ecoli_core",
            "optimization_method": "pFBA",
            "constraints": {},
            "parameters": {
                "secondary_objective": "minimize sum of absolute fluxes"
            }
        },
        "expected_results": {
            "result_type": "growth_rate_and_flux_sum",
            "value": {
                "growth_rate": 0.8739,
                "total_flux_sum": 518.4221
            },
            "units": "1/hr for growth rate, mmol/gDW/hr for flux sum",
            "interpretation": "Parsimonious FBA predicts the same growth rate (0.8739 1/hr) as standard FBA but with minimum total flux of 518.4221 mmol/gDW/hr."
        },
        "source": {
            "type": "tool",
            "reference": "COBRApy test suite - test_parsimonious.py",
            "data_file": "tests/test_flux_analysis/test_parsimonious.py"
        }
    }
    entries.append(entry)
    
    # Tutorial-based FBA entries (running analyses)
    # Different carbon sources
    carbon_sources = {
        'acetate': ('EX_ac_e', 'acetate as carbon source for growth'),
        'succinate': ('EX_succ_e', 'succinate as TCA cycle intermediate carbon source'),
        'glycerol': ('EX_glyc_e', 'glycerol as carbon source')
    }
    
    for name, (ex_id, desc) in carbon_sources.items():
        if ex_id in [r.id for r in model.reactions]:
            with model:
                # Close default carbon sources
                for c_ex in ['EX_glc__D_e', 'EX_fru_e']:
                    if c_ex in [r.id for r in model.reactions]:
                        model.reactions.get_by_id(c_ex).lower_bound = 0
                # Open target
                model.reactions.get_by_id(ex_id).lower_bound = -10
                sol = model.optimize()
                
                if sol.status == 'optimal':
                    entry = {
                        "entry_id": f"COBRA_FBA_{len(entries)+1:03d}",
                        "experiment_type": "FBA",
                        "task_description": f"Predict E. coli core model growth rate using {name} as the sole carbon source under aerobic conditions.",
                        "experimental_setup": {
                            "description": f"E. coli core model on minimal medium with {desc}, under aerobic conditions.",
                            "organism": "Escherichia coli",
                            "strain": "K-12",
                            "carbon_source": name,
                            "oxygen_availability": "aerobic",
                            "medium_type": "minimal",
                            "temperature": 37,
                            "uptake_constraints": {
                                ex_id: {"rate": -10.0, "units": "mmol/gDW/hr"}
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
                            "parameters": {}
                        },
                        "expected_results": {
                            "result_type": "growth_rate",
                            "value": {"growth_rate": round(sol.objective_value, 6)},
                            "units": "1/hr",
                            "interpretation": f"Growth on {name} yields {sol.objective_value:.4f} 1/hr."
                        },
                        "source": {
                            "type": "tool",
                            "reference": "COBRA tutorial-based analysis",
                            "data_file": "tutorial outputs"
                        }
                    }
                    entries.append(entry)
    
    # Anaerobic FBA
    with model:
        model.reactions.EX_o2_e.lower_bound = 0
        sol = model.optimize()
        if sol.status == 'optimal':
            entry = {
                "entry_id": f"COBRA_FBA_{len(entries)+1:03d}",
                "experiment_type": "FBA",
                "task_description": "Predict E. coli core model growth under anaerobic glucose fermentation conditions.",
                "experimental_setup": {
                    "description": "E. coli core model on glucose minimal medium under anaerobic conditions (no oxygen available), using fermentative metabolism.",
                    "organism": "Escherichia coli",
                    "strain": "K-12",
                    "carbon_source": "glucose",
                    "oxygen_availability": "anaerobic",
                    "medium_type": "minimal",
                    "temperature": 37,
                    "uptake_constraints": {
                        "EX_o2_e": {"rate": 0, "units": "mmol/gDW/hr", "description": "no oxygen"}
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
                    "constraints": {"oxygen": "none"},
                    "parameters": {}
                },
                "expected_results": {
                    "result_type": "growth_rate",
                    "value": {"growth_rate": round(sol.objective_value, 6)},
                    "units": "1/hr",
                    "interpretation": f"Anaerobic fermentation yields {sol.objective_value:.4f} 1/hr, lower than aerobic growth due to less efficient ATP production."
                },
                "source": {
                    "type": "tool",
                    "reference": "COBRA tutorial - FBA under different oxygen conditions",
                    "data_file": "tutorial outputs"
                }
            }
            entries.append(entry)
    
    return entries

def main():
    print("Generating FBA entries...")
    entries = create_fba_entries()
    
    dataset = {
        "dataset_metadata": {
            "name": "Cobra_FBA",
            "version": "1.0",
            "description": "FBA entries from COBRA Toolbox and COBRApy sources",
            "source_type": "tool",
            "creation_date": str(date.today())
        },
        "entries": entries
    }
    
    with open('../dataset/fba_entries.json', 'w') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Created {len(entries)} FBA entries")
    print(f"✓ Saved to dataset/fba_entries.json")
    return dataset

if __name__ == "__main__":
    main()

