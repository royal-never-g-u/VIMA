#!/usr/bin/env python3
"""
Extract Phenotype Prediction entries from Yeast 5 experimental auxotroph data

Data source: Table S4 - Auxotroph-inducing genes from SGD
All data from experimental growth phenotype screens
"""

import pandas as pd
import json
from pathlib import Path

def load_auxotroph_data():
    """Load auxotroph genes from SGD experimental data"""
    excel_path = Path(__file__).parent.parent / "Source" / "12918_2012_970_MOESM9_ESM.xls"
    df = pd.read_excel(excel_path, sheet_name='Sup Table 4 Auxotrophies')
    return df

def extract_phenotype_entries():
    """Extract phenotype prediction entries from experimental auxotroph data"""
    
    df = load_auxotroph_data()
    entries = []
    # Real auxotrophy of each SGD gene. Column "Auxotrophy as annotated by SGD"
    # belongs to "SGD Auxotroph list" on the same row, not to Selected Auxotroph List.
    sgd_auxotrophy = {}
    for _, row in df.iterrows():
        sgd_gene = row["SGD Auxotroph list"]
        sgd_need = row["Auxotrophy as annotated by SGD"]
        if pd.notna(sgd_gene) and pd.notna(sgd_need) and str(sgd_gene).startswith("Y"):
            sgd_auxotrophy.setdefault(str(sgd_gene), str(sgd_need))
    # These nutrients are present in standard yeast nitrogen base.
    supplied_by_minimal = {
        "myo-inositol", "inositol", "biotin", "riboflavin", "nicotinic acid",
        "pantothenic acid", "pantothenate", "thiamine", "folic acid", "pyridoxine",
    }
    
    # Group by auxotrophy type and select representatives
    auxotrophy_groups = {}
    
    for idx in range(1, len(df)):
        # Keep the gene from Selected Auxotroph List. That is the gene used in the
        # benchmark question and in the completed runs. The auxotrophy column on
        # this row belongs to a different gene, so it is only a nutrient name in
        # the question text. Growth is judged on glucose minimal medium.
        gene = df.iloc[idx]['Selected Auxotroph List ']
        auxotrophy = df.iloc[idx]['Auxotrophy as annotated by SGD']
        
        if pd.notna(gene) and pd.notna(auxotrophy):
            if auxotrophy not in auxotrophy_groups:
                auxotrophy_groups[auxotrophy] = []
            auxotrophy_groups[auxotrophy].append(gene)
    
    # Select representatives from each auxotrophy type
    entry_counter = 1
    
    for auxotrophy_type, genes in sorted(auxotrophy_groups.items()):
        # Take 2-3 genes per auxotrophy type, up to 40 total
        num_to_take = min(3, len(genes))
        if entry_counter > 40:
            break
            
        for gene_id in genes[:num_to_take]:
            if entry_counter > 40:
                break
                
            # Determine nutrient name
            nutrient_map = {
                'myo-inositol': 'myo-inositol',
                'methionine': 'L-methionine',
                'lysine': 'L-lysine',
                'adenine': 'adenine',
                'histidine': 'L-histidine',
                'cysteine': 'L-cysteine',
                'leucine': 'L-leucine',
                'biotin': 'biotin',
                'riboflavin': 'riboflavin',
                'nicotinic acid': 'nicotinic acid',
                'pantothenic acid': 'pantothenic acid',
                'glutamate(1-)': 'L-glutamate',
                'dTMP': 'thymidine'
            }
            
            real_need = sgd_auxotrophy.get(str(gene_id))
            if real_need is None:
                raise ValueError(f"{gene_id} is not in the SGD auxotroph list")
            can_grow = real_need in supplied_by_minimal or "inositol" in real_need
            phenotype = "growth" if can_grow else "auxotroph"
            
            entry = {
                "entry_id": f"Yeast5_PP_{entry_counter:03d}",
                "experiment_type": "PhenotypePrediction",
                "task_description": f"Predict whether Saccharomyces cerevisiae with gene {gene_id} deleted can grow on glucose minimal medium.",
                "experimental_setup": {
                    "description": f"S. cerevisiae strain with gene {gene_id} deleted, cultured on glucose minimal medium (yeast nitrogen base plus glucose, no amino-acid or nucleobase supplement). SGD Table S4 lists this gene as an auxotroph for {real_need}.",
                    "organism": "Saccharomyces cerevisiae",
                    "strain": "BY4741",
                    "carbon_source": "glucose",
                    "oxygen_availability": "aerobic",
                    "medium_type": "minimal",
                    "temperature": 30,
                    "uptake_constraints": {
                        "glucose": {
                            "role": "carbon source",
                            "description": "glucose minimal medium; vitamins in yeast nitrogen base remain available"
                        }
                    },
                    "gene_knockouts": [gene_id]
                },
                "model": {
                    "name": "Yeast5",
                    "organism": "Saccharomyces cerevisiae",
                    "genes_count": 923,
                    "reactions_count": 1761,
                    "metabolites_count": 1168
                },
                "computational_parameters": {
                    "objective": "maximize biomass production",
                    "objective_function": "BIOMASS_SC5_notrace",
                    "optimization_method": "FBA",
                    "constraints": {
                        "gene_knockout": gene_id,
                        "medium": "glucose minimal",
                        "sgd_auxotrophy": real_need
                    },
                    "parameters": {}
                },
                "expected_results": {
                    "result_type": "growth_phenotype",
                    "value": {
                        "can_grow": can_grow,
                        "phenotype": phenotype,
                        "sgd_auxotrophy": real_need
                    },
                    "experimental_evidence": f"SGD Table S4: {gene_id} is an auxotroph for {real_need}",
                    "computational_prediction": "growth" if can_grow else "no growth without the required nutrient",
                    "prediction_accuracy": "Label follows the SGD auxotrophy and yeast nitrogen base composition",
                    "interpretation": (
                        f"{gene_id} is an SGD auxotroph for {real_need}. "
                        "Standard glucose minimal medium supplies inositol, biotin and riboflavin, "
                        "and does not supply amino acids or nucleobases. "
                        f"The scored outcome on that medium is can_grow={can_grow}."
                    )
                },
                "source": {
                    "type": "literature",
                    "reference": "Heavner BD et al. (2012) BMC Systems Biology 6:55. Experimental data from Saccharomyces Genome Database (SGD)",
                    "data_file": "Supplementary Table S4 - Auxotroph-inducing genes from SGD",
                    "reliability": "experimental"
                }
            }
            entries.append(entry)
            entry_counter += 1
    
    return entries

def save_entries(entries):
    """Save entries to JSON file"""
    output_path = Path(__file__).parent.parent / "dataset" / "phenotype_entries.json"
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    
    print(f"Saved {len(entries)} phenotype prediction entries from SGD auxotroph data")

if __name__ == "__main__":
    entries = extract_phenotype_entries()
    save_entries(entries)
    
    # Count by auxotrophy type
    from collections import Counter
    auxotrophy_types = [e['expected_results']['value']['sgd_auxotrophy'] for e in entries]
    counts = Counter(auxotrophy_types)
    print(f"\nAuxotrophy types:")
    for aux_type, count in sorted(counts.items()):
        print(f"  {aux_type}: {count}")

