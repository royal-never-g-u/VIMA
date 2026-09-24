# BioCase × BioLLM Evaluation

Run BioCase scenarios through the **existing TestStruct pipeline** only. No custom solvers, FVA scripts, or CSV exporters are added to BioLLM.

## What this measures

| BioCase block | Cases | BioLLM task | TestStruct validates |
|---------------|-------|-------------|----------------------|
| Fischer2004 | 1 | FBA | `growth_rate` vs reference |
| Holms1996 | 4 | FBA | `growth_rate` per carbon source |
| Sauer2004 | 4 | FBA (WT) + GeneKnockout (3) | `growth_rate` / per-gene `essentiality` (single-gene KO) |

Reference numbers in `biocase_test_set.json` come from `BioCase/all/exp/agent_config.csv` (iML1515 oracle) where applicable. **Gene knockout cases use single-gene deletion semantics**: each listed gene is knocked out separately; validation checks per-gene essentiality (not combined-strain growth rates).

## Prerequisites

- `downloads/iML1515.mat` (and other models the agent may pick)
- OpenRouter API key in `BioLLM/config.py` (same as `TestStruct/Gpt` runs)
- LLM: **`openai/gpt-5-mini`** via OpenRouter — pinned automatically by `run_biocase_evaluation.py`

## Run all 9 cases (GPT, same as TestStruct/Gpt)

```bash
python3 BioCase/run_biocase_evaluation.py --all -y
```

Results go to `BioCase/Gpt/` (parallel to `TestStruct/Gpt/`).

## Run a single case

```bash
python3 BioCase/run_biocase_evaluation.py Fischer2004_Exp1/run_1
```

## Alternative (manual TestStruct runner)

If you call `TestStruct/run_batch_evaluation.py` directly, ensure `BioLLM/config.py` has
`PROVIDER=openrouter` and `MODEL_NAME=openai/gpt-5-mini` before running.

## Output layout (same as TestStruct / FluxShowCase)

Each case writes under `BioCase/Gpt/<condition_id>/run_1/`:

| File | Content |
|------|---------|
| `01_input_text.txt` | `generated_text_input` (single-turn TestStruct prompt) |
| `02_simple_agent_response.txt` | Table Filling Agent dialogue + checklist |
| `03_coretable.txt` | Parsed experimental plan |
| `04_parse_result.json` | Model + task type |
| `05_experiment_result.json` | ExperimentCore output |
| `07_experiment_outputs/` | Plots, CSVs from templates |
| `08_validation.json` | vs `expected_results` in test set |
| `execution_result.json` | Full stage trace |

## Compare to BioCase observations

- **BioCase flux / FVA tables** (`all/agent_flux.csv`, `agent_fva.csv`): FBA flux filled from `07_experiment_outputs/flux_distribution.csv`; FVA not produced by BioLLM (header only). Regenerate agent tables after runs:

```bash
python3 BioCase/fill_agent_tables_from_gpt.py
```

- **Agent configuration decisions**: compare `all/agent_config.csv` (BioLLM) vs `all/exp/agent_config.csv` (oracle).

## Test set source

`biocase_test_set.json` — 9 entries in TestStruct format:

| Field | Purpose |
|-------|---------|
| `generated_text_input` | Single-turn executable prompt (FBA / GeneKnockout templates + iML1515 oracle bounds) |
| `biocase.nl_prompt` | Original one-liner from `BioCase/all/agent_config.csv` |
| `original_entry` | Structured dataset entry (same schema as TestStruct `Complete_Dataset.json`) |
| `expected_results` | FBA: reference `growth_rate`; GeneKnockout: per-gene `essentiality` under `knockout_mode: single_gene` |
