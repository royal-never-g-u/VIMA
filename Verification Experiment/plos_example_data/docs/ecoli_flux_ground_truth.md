# E. coli Flux Ground Truth

This folder contains a small, reproducible ground-truth dataset for verifying
whether the agent can translate natural-language metabolic conditions into
biologically meaningful flux simulations.

## Data source

- Primary source: Rivas-Astroza M, Conejeros R. *Metabolic flux configuration
  determination using information entropy*. PLOS ONE, 2020.
- Supplementary file used here: S2 File,
  `https://doi.org/10.1371/journal.pone.0243067.s005`
- The workbook states that the E. coli flux data were obtained from CeCaFDB.
- Organism: *Escherichia coli*
- Model notation in the workbook: iJR904

## Processed files

- `data/processed/ecoli_13c_mfa_flux_ground_truth_long.csv`
  - Long-format reaction flux table.
  - One row per condition and measured reaction flux.
- `data/processed/ecoli_13c_mfa_conditions.csv`
  - Condition-level table with growth rates and references.
- `data/processed/ecoli_13c_mfa_metadata.json`
  - Machine-readable provenance metadata.
- `data/processed/ecoli_13c_mfa_starter_fischer2004_exp1.csv`
  - A small starter subset for a first E. coli verification run.
  - This condition has a reported growth rate of 0.82 1/h and 33 measured
    fluxes in the source workbook.

## Important interpretation note

The source workbook prefixes some reaction IDs with `-` when the reaction
direction in CeCaFDB is opposite to the direction used in the genome-scale
model. The processing script preserves these values as reported and exposes:

- `raw_reaction_id`: original ID, including any `-` prefix.
- `cobra_reaction_id`: ID with the prefix removed.
- `has_reverse_direction_prefix`: whether the prefix was present.
- `reported_flux`: flux value exactly as reported in the workbook.
- `abs_reported_flux`: absolute value for magnitude-based comparisons.

For a first verification experiment, compare only reactions that can be mapped
unambiguously to the model used by the agent. Because FBA can admit multiple
alternative optima, report both signed-flux agreement and magnitude/pathway
agreement, and prefer pFBA or FVA-aware comparisons when possible.

## Suggested first verification task

Use a simple natural-language prompt such as:

> Simulate *E. coli* central carbon metabolism under glucose-limited aerobic
> growth and report the main fluxes through glycolysis, the pentose phosphate
> pathway, the TCA cycle, and fermentation-related reactions.

Then compare the agent-generated fluxes against
`ecoli_13c_mfa_starter_fischer2004_exp1.csv` or another selected condition from
`ecoli_13c_mfa_conditions.csv`.

Recommended metrics:

- reaction ID mapping coverage;
- Pearson or Spearman correlation on comparable measured fluxes;
- sign consistency for mapped signed fluxes;
- absolute flux magnitude correlation;
- pathway-level explanation agreement, especially glycolysis, PPP, TCA cycle,
  glyoxylate shunt, and overflow metabolism.
