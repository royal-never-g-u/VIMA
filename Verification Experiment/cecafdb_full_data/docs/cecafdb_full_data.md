# CeCaFDB Full Data

This subfolder stores a local copy of the public CeCaFDB download set for
building a larger flux-grounded verification benchmark.

## Source

- Database: CeCaFDB, a curated database for central carbon metabolic flux
  distributions explored by 13C-fluxomics.
- Legacy download page used here: `http://www.cecafdb.org/download_action`
- Downloaded files: 118 `.xls` workbooks
- Organism coverage parsed from the page: 36 organisms

The website also has a newer HTTPS landing page for CeCaFLUX. For the curated
CeCaFDB flux-distribution downloads, the legacy HTTP page is the usable source.

## Files

- `data/raw/cecafdb_http_home.html`
  - Snapshot of the legacy CeCaFDB home page.
- `data/raw/cecafdb_download.html`
  - Snapshot of the legacy CeCaFDB Download page.
- `data/raw/download_files/`
  - Raw `.xls` workbooks downloaded from CeCaFDB.
- `data/raw/download_cecafdb_files.curl`
  - Reproducible curl config generated from the parsed manifest.
- `data/processed/cecafdb_download_manifest.csv`
  - One row per downloadable workbook, with organism, reference, URL, and local
    filename.
- `data/processed/cecafdb_organism_summary.csv`
  - Organism-level file counts.
- `data/processed/cecafdb_download_metadata.json`
  - Machine-readable download summary.
- `data/processed/cecafdb_conditions_long.csv`
  - One row per CeCaFDB condition/case, including organism, strain, genotype,
    culture medium, carbon source, growth rate, and case-specific description.
- `data/processed/cecafdb_fluxes_long.csv`
  - One row per measured reaction flux, linked to `case_id`.
- `data/processed/cecafdb_specific_rates_long.csv`
  - One row per reported specific rate, such as glucose uptake or product
    secretion rates when present in the source workbook.
- `data/processed/cecafdb_processed_organism_summary.csv`
  - Processed condition, flux, rate, reference, and reaction-string counts by
    organism.
- `data/processed/ecoli_cecafdb_conditions_long.csv`
  - E. coli-only subset for immediate verification experiments.
- `data/processed/ecoli_cecafdb_fluxes_long.csv`
  - E. coli-only flux table.
- `data/processed/ecoli_cecafdb_specific_rates_long.csv`
  - E. coli-only specific-rate table.
- `data/processed/cecafdb_processing_issues.csv`
  - Workbooks that failed to parse. This is currently empty.
- `data/processed/cecafdb_processed_metadata.json`
  - Machine-readable processing summary.

## Scripts

- `scripts/build_cecafdb_manifest.py`
  - Parses `cecafdb_download.html`, extracts workbook links, and writes the
    manifest plus curl config.
- `scripts/summarize_cecafdb_download.py`
  - Checks local download completeness and writes organism-level metadata.
- `scripts/process_cecafdb_workbooks.py`
  - Parses all legacy `.xls` workbooks and writes normalized long-format CSV
    tables.

## Current status

All 118 workbooks listed in the parsed manifest were downloaded and normalized.
The processed dataset contains:

- 581 condition/case rows
- 16,203 reaction-flux rows
- 1,252 specific-rate rows
- 36 organisms
- 0 parsing failures

The E. coli subset contains:

- 297 condition/case rows
- 8,144 reaction-flux rows
- 633 specific-rate rows

## Reproducibility

The processing script requires `xlrd` because CeCaFDB uses legacy Excel `.xls`
workbooks. A local virtual environment was created under
`Verification Experiment/.venv`.

To regenerate the processed tables:

```bash
'Verification Experiment/.venv/bin/python' 'Verification Experiment/cecafdb_full_data/scripts/build_cecafdb_manifest.py'
curl --config 'Verification Experiment/cecafdb_full_data/data/raw/download_cecafdb_files.curl'
'Verification Experiment/.venv/bin/python' 'Verification Experiment/cecafdb_full_data/scripts/summarize_cecafdb_download.py'
'Verification Experiment/.venv/bin/python' 'Verification Experiment/cecafdb_full_data/scripts/process_cecafdb_workbooks.py'
```

## Interpretation notes

The `reaction` column preserves the reaction string as reported by CeCaFDB, and
`reaction_name` usually contains a KEGG reaction identifier such as `R01786`.
These values are not yet mapped to BiGG/COBRA reaction IDs. For model-level
comparison, a separate reaction-mapping layer should be constructed rather than
silently renaming reactions during data cleaning.

Many fluxes are reported as `relative flux`, often normalized to glucose uptake.
Use `cecafdb_specific_rates_long.csv` when absolute uptake or secretion rates
are needed to recover absolute units or configure model exchange bounds.
