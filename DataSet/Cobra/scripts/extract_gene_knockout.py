"""
Extract Gene Knockout entries from COBRApy test data
Uses verified expected values from test_deletion.py
"""
import cobra
import json
from datetime import date

# Verified from test_deletion.py (line 26-32)
GENE_KNOCKOUT_VERIFIED = {
    'b0008': 0.87,
    'b0114': 0.80,
    'b0116': 0.78,
    'b2276': 0.21,
    'b1779': 0.00  # Essential
}

# Verified from test_deletion.py (line 112-118) - Reaction deletions
REACTION_KNOCKOUT_VERIFIED = {
    'FBA': 0.70404,
    'FBP': 0.87392,
    'CS': 0,        # Essential
    'FUM': 0.81430,
    'GAPD': 0,      # Essential
    'GLUDy': 0.85139
}

def create_gene_knockout_entries():
    """Create gene knockout entries from verified test data"""
    entries = []
    
    # Gene knockouts
    for gene_id, expected_growth in GENE_KNOCKOUT_VERIFIED.items():
        is_essential = (expected_growth < 0.01)
        
        entry = {
            "entry_id": f"COBRA_GK_{gene_id}",
            "experiment_type": "GeneKnockout",
            "task_description": f"Determine the essentiality of gene {gene_id} for E. coli core model growth on glucose minimal medium under aerobic conditions using flux balance analysis.",
            "experimental_setup": {
                "description": f"E. coli core model (textbook model) with gene {gene_id} knocked out, cultured on glucose minimal medium under aerobic conditions. Essentiality determined by FBA-predicted growth rate.",
                "organism": "Escherichia coli",
                "strain": "K-12",
                "carbon_source": "glucose",
                "oxygen_availability": "aerobic",
                "medium_type": "minimal",
                "temperature": 37,
                "uptake_constraints": {},
                "gene_knockouts": [gene_id]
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
                    "gene_knockout": gene_id,
                    "method": "delete gene and constrain associated reactions to zero"
                },
                "parameters": {
                    "essentiality_threshold": {
                        "value": 0.01,
                        "units": "1/hr"
                    }
                }
            },
            "expected_results": {
                "result_type": "essentiality",
                "value": "essential" if is_essential else "non-essential",
                "growth_rate_after_knockout": expected_growth,
                "interpretation": f"Gene {gene_id} knockout results in growth rate of {expected_growth} 1/hr, classified as {'essential' if is_essential else 'non-essential'}."
            },
            "source": {
                "type": "tool",
                "reference": "COBRApy test suite - test_deletion.py (test_single_gene_deletion_fba)",
                "data_file": "tests/test_flux_analysis/test_deletion.py"
            }
        }
        entries.append(entry)
    
    # Reaction knockouts (treating as gene knockout type)
    for rxn_id, expected_growth in REACTION_KNOCKOUT_VERIFIED.items():
        is_essential = (expected_growth < 0.01)
        
        entry = {
            "entry_id": f"COBRA_GK_rxn_{rxn_id}",
            "experiment_type": "GeneKnockout",
            "task_description": f"Determine the essentiality of reaction {rxn_id} for E. coli core model growth on glucose minimal medium under aerobic conditions.",
            "experimental_setup": {
                "description": f"E. coli core model with reaction {rxn_id} deleted (flux constrained to zero), on glucose minimal medium under aerobic conditions.",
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
                    "reaction_knockout": rxn_id,
                    "method": "constrain reaction flux to zero"
                },
                "parameters": {}
            },
            "expected_results": {
                "result_type": "essentiality",
                "value": "essential" if is_essential else "non-essential",
                "growth_rate_after_knockout": expected_growth,
                "interpretation": f"Reaction {rxn_id} deletion results in growth rate of {expected_growth} 1/hr, classified as {'essential' if is_essential else 'non-essential'}."
            },
            "source": {
                "type": "tool",
                "reference": "COBRApy test suite - test_deletion.py (test_single_reaction_deletion)",
                "data_file": "tests/test_flux_analysis/test_deletion.py"
            }
        }
        entries.append(entry)
    
    return entries

def main():
    print("Generating Gene Knockout entries...")
    entries = create_gene_knockout_entries()
    
    dataset = {
        "dataset_metadata": {
            "name": "Cobra_GeneKnockout",
            "version": "1.0",
            "description": "Gene and reaction knockout entries from COBRApy test suite with verified expected growth rates",
            "source_type": "tool",
            "creation_date": str(date.today())
        },
        "entries": entries
    }
    
    with open('../dataset/gene_knockout_entries.json', 'w') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Created {len(entries)} Gene Knockout entries")
    print(f"  - Gene knockouts: {len(GENE_KNOCKOUT_VERIFIED)}")
    print(f"  - Reaction knockouts: {len(REACTION_KNOCKOUT_VERIFIED)}")
    print(f"✓ Saved to dataset/gene_knockout_entries.json")
    return dataset

if __name__ == "__main__":
    main()

