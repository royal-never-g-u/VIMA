"""
Extract Phenotype Prediction entries from nutrient source testing data
Based on msb4100155-s4.xls - Biolog phenotype array data
"""
import json
import pandas as pd
from datetime import date

# Representative carbon sources to extract
CARBON_SOURCES = {
    # Common sugars
    'EX_glc_e': 'glucose',
    'EX_fru(e)': 'fructose', 
    'EX_gal(e)': 'galactose',
    'EX_arab_L(e)': 'L-arabinose',
    'EX_xyl_D(e)': 'D-xylose',
    'EX_rib_D(e)': 'D-ribose',
    'EX_man(e)': 'mannose',
    'EX_glcn(e)': 'gluconate',
    
    # Sugar alcohols
    'EX_glyc(e)': 'glycerol',
    'EX_malt(e)': 'maltose',
    'EX_sbt_D(e)': 'D-sorbitol',
    
    # Organic acids (TCA cycle)
    'EX_ac(e)': 'acetate',
    'EX_succ(e)': 'succinate',
    'EX_fum(e)': 'fumarate',
    'EX_lac_D(e)': 'D-lactate',
    'EX_mal_L(e)': 'L-malate',
    'EX_pyr(e)': 'pyruvate',
    'EX_akg(e)': 'alpha-ketoglutarate',
    
    # Amino acids
    'EX_ala_D(e)': 'D-alanine',
    'EX_asp_L(e)': 'L-aspartate',
    'EX_glu_L(e)': 'L-glutamate',
    'EX_ser_L(e)': 'L-serine',
    'EX_pro_L(e)': 'L-proline',
    
    # Others
    'EX_for(e)': 'formate',
    'EX_meoh(e)': 'methanol'
}

# Nitrogen sources
NITROGEN_SOURCES = {
    'EX_nh4(e)': 'ammonia',
    'EX_no3(e)': 'nitrate',
    'EX_no2(e)': 'nitrite',
    'EX_ura(e)': 'uracil',
    'EX_gly(e)': 'glycine',
    'EX_gln_L(e)': 'L-glutamine',
    'EX_asn_L(e)': 'L-asparagine',
    'EX_arg_L(e)': 'L-arginine'
}

def create_phenotype_entry(nutrient_abbrev, nutrient_name, predicted_growth, computational_growth, biolog_growth, nutrient_type):
    """
    Create a phenotype prediction entry
    Text based on README from msb4100155-s4.xls
    """
    # Clean up nutrient abbreviation
    clean_abbrev = nutrient_abbrev.replace('(e)', '_e').replace('EX_', '')
    
    # Determine if growth or no growth
    can_grow = (computational_growth == 'growth')
    growth_value = predicted_growth if isinstance(predicted_growth, (int, float)) else 0.0
    
    entry = {
        "entry_id": f"MG1655_PP_{clean_abbrev}",
        "experiment_type": "PhenotypePrediction",
        "task_description": f"Predict whether E. coli K-12 MG1655 can grow using {nutrient_name} as the sole {nutrient_type} source under aerobic conditions using the iAF1260 metabolic model.",
        "experimental_setup": {
            "description": f"E. coli K-12 MG1655 cultured on minimal medium with {nutrient_name} as the sole {nutrient_type} source under aerobic conditions. Growth phenotype determined using flux balance analysis by maximizing biomass production.",
            "organism": "Escherichia coli",
            "strain": "K-12 MG1655",
            "carbon_source": nutrient_name if nutrient_type == "carbon" else "not specified",
            "nitrogen_source": nutrient_name if nutrient_type == "nitrogen" else "ammonia",
            "oxygen_availability": "aerobic",
            "medium_type": "minimal",
            "temperature": 37,
            "uptake_constraints": {
                nutrient_abbrev: {
                    "rate": "unlimited",
                    "description": f"{nutrient_name} uptake ({nutrient_type} source)"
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
            "constraints": {
                f"{nutrient_type}_source": nutrient_abbrev,
                "method": f"maximize growth with {nutrient_name} as sole {nutrient_type} source"
            },
            "parameters": {
                "growth_threshold": {
                    "value": 0.01,
                    "units": "1/hr",
                    "description": "minimum growth rate to be considered viable growth"
                }
            }
        },
        "expected_results": {
            "result_type": "growth_phenotype",
            "value": {
                "predicted_growth_rate": round(float(growth_value), 6),
                "can_grow": can_grow,
                "phenotype": "growth" if can_grow else "no_growth",
                "biolog_experimental": str(biolog_growth) if pd.notna(biolog_growth) else "not_tested"
            },
            "units": "1/hr for growth rate",
            "interpretation": f"Model predicts {'growth' if can_grow else 'no growth'} on {nutrient_name} with predicted growth rate of {growth_value:.4f} 1/hr. Biolog experimental result: {biolog_growth}."
        },
        "source": {
            "type": "literature",
            "reference": "Feist AM et al. (2007) Mol Syst Biol 3:121. doi:10.1038/msb4100155",
            "data_file": f"msb4100155-s4.xls ({nutrient_type[0].upper()}_iAF1260 sheet)"
        }
    }
    return entry

def main():
    """Generate Phenotype Prediction entries"""
    print("Loading phenotype data from Excel...")
    xls = pd.ExcelFile('../Source/msb4100155-s4.xls')
    
    entries = []
    
    # Extract carbon sources
    print("\nProcessing carbon sources...")
    df_c = pd.read_excel(xls, sheet_name='C_iAF1260')
    
    for ex_abbrev, nutrient_name in CARBON_SOURCES.items():
        # Find matching row
        row = df_c[df_c['Abbrev'] == ex_abbrev]
        if not row.empty:
            row = row.iloc[0]
            entry = create_phenotype_entry(
                ex_abbrev,
                nutrient_name,
                row['predicted growth'],
                row['growth?'],
                row['BL growth?'],
                'carbon'
            )
            entries.append(entry)
            print(f"  ✓ {nutrient_name:20s} - growth rate: {row['predicted growth']:.4f}")
    
    # Extract nitrogen sources
    print("\nProcessing nitrogen sources...")
    df_n = pd.read_excel(xls, sheet_name='N_iAF1260')
    
    for ex_abbrev, nutrient_name in NITROGEN_SOURCES.items():
        row = df_n[df_n['Abbrev'] == ex_abbrev]
        if not row.empty:
            row = row.iloc[0]
            entry = create_phenotype_entry(
                ex_abbrev,
                nutrient_name,
                row['predicted growth'],
                row['growth ?'],  # Note: different column name
                row['BL growth?'],
                'nitrogen'
            )
            entries.append(entry)
            print(f"  ✓ {nutrient_name:20s} - growth rate: {row['predicted growth']:.4f}")
    
    # Create dataset
    dataset = {
        "dataset_metadata": {
            "name": "MG1655_PhenotypePrediction",
            "version": "1.0",
            "description": "Phenotype prediction entries for growth on various carbon and nitrogen sources, extracted from Feist et al. 2007 iAF1260 model Biolog phenotype array validation data",
            "source_type": "literature",
            "creation_date": str(date.today())
        },
        "entries": entries
    }
    
    # Save
    output_file = '../dataset/phenotype_entries.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*70}")
    print(f"✓ Created {len(entries)} Phenotype Prediction entries")
    print(f"  - Carbon sources: {len(CARBON_SOURCES)}")
    print(f"  - Nitrogen sources: {len(NITROGEN_SOURCES)}")
    print(f"✓ Saved to {output_file}")
    print(f"{'='*70}")
    
    return dataset

if __name__ == "__main__":
    main()

