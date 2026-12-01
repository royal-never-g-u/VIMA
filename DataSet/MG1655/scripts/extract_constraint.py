"""
Extract Constraint-Based Analysis entries
Based on varying constraints and their effects on growth
"""
import json
from datetime import date

# Define constraint variation scenarios
CONSTRAINT_SCENARIOS = [
    {
        'id': 'GAM_variation',
        'name': 'Growth-Associated Maintenance Variation',
        'description': 'Analyze the effect of varying GAM (Growth-Associated Maintenance) costs on predicted growth rate',
        'parameter': 'GAM',
        'baseline_value': 59.81,
        'test_value': 45.0,
        'units': 'mmol ATP/gDW'
    },
    {
        'id': 'NGAM_variation',
        'name': 'Non-Growth-Associated Maintenance Variation',
        'description': 'Analyze the effect of varying NGAM (Non-Growth-Associated Maintenance) costs on growth',
        'parameter': 'NGAM',
        'baseline_value': 8.39,
        'test_value': 5.0,
        'units': 'mmol ATP/gDW/hr'
    },
    {
        'id': 'glucose_uptake_rate',
        'name': 'Glucose Uptake Rate Constraint',
        'description': 'Analyze growth response to different glucose uptake rate constraints',
        'parameter': 'glucose_uptake',
        'baseline_value': 10.0,
        'test_value': 5.0,
        'units': 'mmol/gDW/hr'
    },
    {
        'id': 'oxygen_limitation',
        'name': 'Oxygen Limitation Analysis',
        'description': 'Analyze metabolic shift under oxygen-limited conditions',
        'parameter': 'oxygen_uptake',
        'baseline_value': 20.0,
        'test_value': 5.0,
        'units': 'mmol/gDW/hr'
    }
]

def create_constraint_entry(scenario):
    """
    Create a constraint-based analysis entry
    """
    entry_id = f"MG1655_CA_{scenario['id']}"
    
    # Determine specific setup based on scenario
    if 'GAM' in scenario['parameter']:
        constraint_desc = f"varying the GAM parameter from baseline {scenario['baseline_value']} to {scenario['test_value']} {scenario['units']}"
        test_constraint = {
            "GAM": scenario['test_value']
        }
    elif 'NGAM' in scenario['parameter']:
        constraint_desc = f"varying the NGAM parameter from baseline {scenario['baseline_value']} to {scenario['test_value']} {scenario['units']}"
        test_constraint = {
            "NGAM": scenario['test_value']
        }
    elif 'glucose' in scenario['parameter']:
        constraint_desc = f"constraining glucose uptake rate to {scenario['test_value']} {scenario['units']}"
        test_constraint = {
            "EX_glc": {"lower_bound": -scenario['test_value'], "upper_bound": 0}
        }
    elif 'oxygen' in scenario['parameter']:
        constraint_desc = f"limiting oxygen uptake to {scenario['test_value']} {scenario['units']} to simulate oxygen-limited conditions"
        test_constraint = {
            "EX_o2": {"lower_bound": -scenario['test_value'], "upper_bound": 0}
        }
    
    entry = {
        "entry_id": entry_id,
        "experiment_type": "ConstraintBasedAnalysis",
        "task_description": f"{scenario['description']} in E. coli K-12 MG1655 growing on glucose minimal medium using the iAF1260 metabolic model.",
        "experimental_setup": {
            "description": f"E. coli K-12 MG1655 cultured on glucose minimal medium under aerobic conditions, {constraint_desc} to examine the impact on metabolic flux distribution and growth rate.",
            "organism": "Escherichia coli",
            "strain": "K-12 MG1655",
            "carbon_source": "glucose",
            "oxygen_availability": "aerobic" if 'oxygen' not in scenario['parameter'] or scenario['test_value'] > 10 else "oxygen-limited",
            "medium_type": "minimal",
            "temperature": 37,
            "uptake_constraints": {
                "EX_glc": {
                    "rate": -10.0 if 'glucose' not in scenario['parameter'] else -scenario['test_value'],
                    "units": "mmol/gDW/hr",
                    "description": "glucose uptake rate"
                },
                "EX_o2": {
                    "rate": -20.0 if 'oxygen' not in scenario['parameter'] else -scenario['test_value'],
                    "units": "mmol/gDW/hr",
                    "description": "oxygen uptake rate"
                }
            },
            "gene_knockouts": []
        },
        "model": {
            "name": "iAF1260",
            "organism": "Escherichia coli K-12 MG1655",
            "genes_count": 1260,
            "reactions_count": 2381,
            "metabolites_count": 1039
        },
        "computational_parameters": {
            "objective": "maximize biomass objective function",
            "objective_function": "Ec_biomass_iAF1260_core_59p81M",
            "optimization_method": "FBA",
            "constraints": test_constraint,
            "parameters": {
                "baseline_" + scenario['parameter']: {
                    "value": scenario['baseline_value'],
                    "units": scenario['units']
                },
                "test_" + scenario['parameter']: {
                    "value": scenario['test_value'],
                    "units": scenario['units']
                }
            }
        },
        "expected_results": {
            "result_type": "constraint_effect_on_growth",
            "value": {
                "constraint_parameter": scenario['parameter'],
                "baseline_value": scenario['baseline_value'],
                "test_value": scenario['test_value'],
                "effect": "growth_rate_change",
                "expected_direction": "decrease" if scenario['test_value'] < scenario['baseline_value'] or 'limit' in scenario['description'].lower() else "change"
            },
            "units": scenario['units'],
            "interpretation": f"Changing {scenario['parameter']} from {scenario['baseline_value']} to {scenario['test_value']} {scenario['units']} is expected to impact growth rate and metabolic flux distribution. This tests the model's response to {scenario['description'].lower()}."
        },
        "source": {
            "type": "literature",
            "reference": "Feist AM et al. (2007) Mol Syst Biol 3:121. doi:10.1038/msb4100155",
            "data_file": "msb4100155-s5.xls (maintenance sheet) and msb4100155-s6/Ec_iAF1260_flux1.xml"
        }
    }
    return entry

def main():
    """Generate Constraint-Based Analysis entries"""
    print("Generating Constraint-Based Analysis entries...")
    
    entries = []
    
    for scenario in CONSTRAINT_SCENARIOS:
        entry = create_constraint_entry(scenario)
        entries.append(entry)
        print(f"  ✓ {scenario['name']:45s}")
    
    # Create dataset
    dataset = {
        "dataset_metadata": {
            "name": "MG1655_ConstraintBasedAnalysis",
            "version": "1.0",
            "description": "Constraint-based analysis entries examining the effect of varying constraints on E. coli K-12 MG1655 metabolism using the iAF1260 model",
            "source_type": "literature",
            "creation_date": str(date.today())
        },
        "entries": entries
    }
    
    # Save
    output_file = '../dataset/constraint_entries.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*70}")
    print(f"✓ Created {len(entries)} Constraint-Based Analysis entries")
    print(f"✓ Saved to {output_file}")
    print(f"{'='*70}")
    
    return dataset

if __name__ == "__main__":
    main()

