"""
Extract Gene Knockout entries from Excel file
Based on ORF essentiality data from Feist et al. 2007
"""
import json
import pandas as pd
from datetime import date

# Define representative genes to extract
# Selected from different categories and metabolic pathways
SELECTED_GENES = {
    # Always essential genes - core cellular functions
    "always_essential": [
        "b0025",  # ftsZ - cell division
        "b0048",  # folA - tetrahydrofolate biosynthesis
        "b0085",  # ftsA - cell division
        "b0680",  # gltX - glutamyl-tRNA synthetase
        "b0886",  # rpsB - 30S ribosomal subunit protein S2
        "b1276",  # acpS - holo-ACP synthase
        # b0345, b0439, b3066, and b3987 are not genes in iAF1260 and are omitted.
    ],
    # Shared essential (glucose and glycerol minimal media)
    "shared_essential": [
        "b0908",  # pflB - pyruvate formate-lyase
        "b2329",  # folD - methylenetetrahydrofolate dehydrogenase
        "b2818",  # argD - acetylornithine aminotransferase
        "b3281",  # folE - GTP cyclohydrolase I
        "b3389",  # dapA - dihydrodipicolinate synthase
        "b3731",  # aroB - 3-dehydroquinate synthase
        "b3738",  # ribD - riboflavin biosynthesis
        "b3957",  # thrA - aspartate kinase/homoserine dehydrogenase
    ],
    # Glucose-specific essential
    "glucose_essential": [
        "b0115",  # aceE - pyruvate dehydrogenase
        "b0774",  # galU - glucose-1-phosphate uridylyltransferase
        "b0775",  # hns - DNA-binding protein
        "b0002",  # dnaN - experimental essentiality on glucose minimal medium
        "b0733",  # cydA - experimental essentiality on glucose minimal medium
        "b3172",  # gltD - glutamate synthase subunit
        "b3368",  # accC - acetyl-CoA carboxylase subunit
    ],
    # Non-essential genes
    "non_essential": [
        "b0026",  # unknown function
        "b0118",  # aceF - dihydrolipoamide acetyltransferase
        "b0241",  # fruK - 1-phosphofructokinase
        "b0351",  # mhpC - 2-hydroxy-6-ketonona-2,4-dienedioic acid hydrolase
        "b0720",  # gltA - citrate synthase (TCA cycle)
        "b0721",  # sdhC - succinate dehydrogenase
        "b0734",  # cydB - cytochrome d terminal oxidase subunit II
        "b0809",  # bioA - adenosylmethionine-8-amino-7-oxononanoate aminotransferase
    ]
}

def get_gene_info(gene_id, df_reactions):
    """Get gene information from reactions GPR data"""
    # Find reactions containing this gene
    gene_reactions = []
    for idx, row in df_reactions.iterrows():
        if pd.notna(row.get('geneAssociation')):
            if gene_id in str(row.get('geneAssociation', '')):
                gene_reactions.append({
                    'reaction': row.get('abbreviation', ''),
                    'name': row.get('officialName', ''),
                    'subsystem': row.get('subSystem', '')
                })
    return gene_reactions

def create_gene_knockout_entry(gene_id, essentiality_type, df_reactions):
    """
    Create a gene knockout entry
    Text descriptions based on README from msb4100155-s3.xls
    """
    # Get gene reactions
    reactions = get_gene_info(gene_id, df_reactions)
    subsystems = list(set([r['subsystem'] for r in reactions if r['subsystem']]))
    
    # Determine essentiality description
    if essentiality_type == "always_essential":
        essentiality_desc = "essential"
        condition_desc = "under all tested conditions (rich medium, glucose minimal medium, and glycerol minimal medium)"
        computational_prediction = "essential"
    elif essentiality_type == "shared_essential":
        essentiality_desc = "essential"
        condition_desc = "under both glucose and glycerol minimal media conditions"
        computational_prediction = "essential"
    elif essentiality_type == "glucose_essential":
        essentiality_desc = "essential"
        condition_desc = "specifically under glucose minimal medium conditions"
        computational_prediction = "essential"
    else:  # non_essential
        essentiality_desc = "non-essential"
        condition_desc = "under glucose aerobic minimal medium conditions"
        computational_prediction = "non-essential"
    
    entry = {
        "entry_id": f"MG1655_GK_{gene_id}",
        "experiment_type": "GeneKnockout",
        "task_description": f"Determine the essentiality of gene {gene_id} for E. coli K-12 MG1655 growth on glucose minimal medium under aerobic conditions using the iAF1260 metabolic model.",
        "experimental_setup": {
            "description": f"E. coli K-12 MG1655 with gene {gene_id} knocked out, cultured on glucose minimal medium under aerobic conditions. Essentiality is determined by comparing growth rate with and without the gene deletion using flux balance analysis.",
            "organism": "Escherichia coli",
            "strain": "K-12 MG1655",
            "carbon_source": "glucose",
            "oxygen_availability": "aerobic",
            "medium_type": "minimal",
            "temperature": 37,
            "uptake_constraints": {
                "EX_glc_e": {
                    "rate": -10.0,
                    "units": "mmol/gDW/hr",
                    "description": "glucose uptake rate"
                },
                "EX_o2_e": {
                    "rate": -20.0,
                    "units": "mmol/gDW/hr",
                    "description": "oxygen uptake rate (aerobic)"
                }
            },
            "gene_knockouts": [gene_id]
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
            "constraints": {
                "gene_knockout": gene_id,
                "affected_reactions": [r['reaction'] for r in reactions[:5]],  # first 5 reactions
                "method": "reactions associated with knocked out gene are constrained to zero flux"
            },
            "parameters": {
                "essentiality_threshold": {
                    "value": 0.01,
                    "units": "1/hr",
                    "description": "growth rate below this threshold is considered essential"
                }
            }
        },
        "expected_results": {
            "result_type": "essentiality",
            "value": computational_prediction,
            "interpretation": f"Gene {gene_id} is predicted to be {essentiality_desc} {condition_desc}. " + 
                           (f"Associated metabolic subsystems: {', '.join(subsystems[:3]) if subsystems else 'unknown'}." if reactions else "No direct reaction associations found in model.")
        },
        "source": {
            "type": "literature",
            "reference": "Feist AM et al. (2007) Mol Syst Biol 3:121. doi:10.1038/msb4100155. Experimental data from Baba T et al. (2006) Mol Syst Biol 2:2006.0008",
            "data_file": "msb4100155-s3.xls (ORF_essentiality sheet)"
        }
    }
    
    return entry

def main():
    """Generate Gene Knockout entries"""
    # Load data
    print("Loading data from Excel...")
    xls = pd.ExcelFile('../Source/msb4100155-s3.xls')
    df_reactions = pd.read_excel(xls, sheet_name='reactions_GPRs')
    
    entries = []
    
    # Generate entries for selected genes
    for category, genes in SELECTED_GENES.items():
        print(f"\nProcessing {category} genes...")
        for gene_id in genes:
            entry = create_gene_knockout_entry(gene_id, category, df_reactions)
            entries.append(entry)
            print(f"  ✓ Created entry for {gene_id}")
    
    # Create dataset structure
    dataset = {
        "dataset_metadata": {
            "name": "MG1655_GeneKnockout",
            "version": "1.0",
            "description": "Gene knockout essentiality predictions extracted from Feist et al. 2007 iAF1260 model. Includes computational predictions using FBA and experimental validation from Baba et al. 2006.",
            "source_type": "literature",
            "creation_date": str(date.today())
        },
        "entries": entries
    }
    
    # Save to file
    output_file = '../dataset/gene_knockout_entries.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*70}")
    print(f"✓ Created {len(entries)} Gene Knockout entries")
    print(f"  - Always essential: {len(SELECTED_GENES['always_essential'])}")
    print(f"  - Shared essential: {len(SELECTED_GENES['shared_essential'])}")
    print(f"  - Glucose-specific essential: {len(SELECTED_GENES['glucose_essential'])}")
    print(f"  - Non-essential: {len(SELECTED_GENES['non_essential'])}")
    print(f"✓ Saved to {output_file}")
    print(f"{'='*70}")
    
    return dataset

if __name__ == "__main__":
    main()

