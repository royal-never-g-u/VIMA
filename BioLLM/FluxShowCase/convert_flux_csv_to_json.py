#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Convert Flux Distribution CSV to JSON

This script converts the flux_distribution.csv file from FBA results
into a JSON file format suitable for Escher maps.

Usage:
    python BioLLM/FluxShowCase/convert_flux_csv_to_json.py

The script will:
1. Read flux_distribution.csv from test_results/COBRA_FBA_001/run_1/07_experiment_outputs/
2. Convert to JSON format: {reaction_id: flux_value}
3. Save to BioLLM/FluxShowCase/flux_results.json
"""

import os
import sys
import json
import pandas as pd
from pathlib import Path

# Add script directory to path for imports
script_dir = Path(__file__).parent.absolute()
project_root = script_dir.parent.parent
sys.path.insert(0, str(project_root))

# =============================================================================
# CONFIGURATION
# =============================================================================

# Paths relative to this script
FLUXSHOWCASE_DIR = script_dir
TEST_RESULTS_DIR = FLUXSHOWCASE_DIR / "test_results" / "COBRA_FBA_001" / "run_1"
FLUX_CSV_PATH = TEST_RESULTS_DIR / "07_experiment_outputs" / "flux_distribution.csv"

# Output JSON file
OUTPUT_JSON_PATH = FLUXSHOWCASE_DIR / "flux_results.json"

# =============================================================================
# MAIN FUNCTION
# =============================================================================

def main():
    """Convert flux distribution CSV to JSON format."""
    print("=" * 70)
    print("Flux Distribution CSV to JSON Converter")
    print("=" * 70)
    
    # Step 1: Load CSV file
    print("\n" + "=" * 70)
    print("Step 1: Loading flux distribution CSV...")
    print("=" * 70)
    
    if not FLUX_CSV_PATH.exists():
        raise FileNotFoundError(
            f"Flux CSV file not found: {FLUX_CSV_PATH}\n"
            f"Please ensure COBRA_FBA_001 test results are available."
        )
    
    print(f"✓ Reading CSV file: {FLUX_CSV_PATH}")
    df = pd.read_csv(FLUX_CSV_PATH)
    
    # Validate required columns
    if 'Reaction_ID' not in df.columns:
        raise ValueError("CSV file must contain 'Reaction_ID' column")
    if 'Flux_Value' not in df.columns:
        raise ValueError("CSV file must contain 'Flux_Value' column")
    
    print(f"✓ Loaded {len(df)} reactions")
    print(f"  Non-zero fluxes: {sum(df['Flux_Value'] != 0)}")
    
    # Step 2: Convert to dictionary format {reaction_id: flux_value}
    print("\n" + "=" * 70)
    print("Step 2: Converting to JSON format...")
    print("=" * 70)
    
    flux_dict = {}
    for _, row in df.iterrows():
        reaction_id = str(row['Reaction_ID'])
        flux_value = float(row['Flux_Value'])
        flux_dict[reaction_id] = flux_value
    
    print(f"✓ Converted {len(flux_dict)} reactions to dictionary")
    print(f"  Sample reactions:")
    sample_count = 0
    for rxn_id, flux in list(flux_dict.items())[:5]:
        print(f"    {rxn_id}: {flux:.6f}")
        sample_count += 1
    
    # Step 3: Save to JSON file
    print("\n" + "=" * 70)
    print("Step 3: Saving to JSON file...")
    print("=" * 70)
    
    with open(OUTPUT_JSON_PATH, 'w') as f:
        json.dump(flux_dict, f, indent=2)
    
    print(f"✓ Saved JSON file: {OUTPUT_JSON_PATH}")
    print(f"  File size: {OUTPUT_JSON_PATH.stat().st_size} bytes")
    
    # Step 4: Verify JSON file
    print("\n" + "=" * 70)
    print("Step 4: Verifying JSON file...")
    print("=" * 70)
    
    with open(OUTPUT_JSON_PATH, 'r') as f:
        loaded_dict = json.load(f)
    
    if len(loaded_dict) == len(flux_dict):
        print(f"✓ JSON file verified: {len(loaded_dict)} reactions")
    else:
        print(f"⚠️  Warning: JSON file has {len(loaded_dict)} reactions, expected {len(flux_dict)}")
    
    print("\n" + "=" * 70)
    print("✓ SUCCESS: Flux distribution converted to JSON!")
    print("=" * 70)
    print(f"\nOutput file: {OUTPUT_JSON_PATH}")
    print(f"\nJSON format: {{'Reaction_ID': flux_value, ...}}")
    print(f"Total reactions: {len(flux_dict)}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n✗ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

