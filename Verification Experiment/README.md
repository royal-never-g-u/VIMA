# Verification Experiment

This directory contains flux-grounded datasets for evaluating whether the agent
can translate natural-language metabolic conditions into biologically meaningful
genome-scale metabolic simulations.

## Subfolders

- `plos_example_data/`
  - Small pilot dataset for rapid E. coli verification.
  - Uses the PLOS ONE 2020 supplementary workbook that reports E. coli fluxes
    derived from CeCaFDB.
  - Includes processed long-format CSV files ready for immediate comparison.

- `cecafdb_full_data/`
  - Full public CeCaFDB download set from the legacy Download page.
  - Contains 118 raw `.xls` files covering 36 organisms.
  - Includes a parsed download manifest and organism-level summary.

## Suggested use

Start with `plos_example_data` for a controlled E. coli pilot experiment. Use
`cecafdb_full_data` for scaling the benchmark to many organisms, conditions,
and literature-derived flux distributions after normalizing the legacy Excel
workbooks.
