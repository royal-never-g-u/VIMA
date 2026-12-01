# Summary - Combined Datasets

**Version**: 2.2
**Total Entries**: 419

Scores use the current dataset labels. A prediction is a match only when it agrees with that label.

## Files

| File | Type | Entries |
| --- | --- | ---: |
| `FBA_all.json` | FBA | 97 |
| `GeneKnockout_all.json` | Gene Knockout | 106 |
| `PhenotypePrediction_all.json` | Phenotype Prediction | 116 |
| `PathwayAnalysis_all.json` | Pathway Analysis | 49 |
| `ConstraintBasedAnalysis_all.json` | Constraint-Based Analysis | 51 |
| `Complete_Dataset.json` | All tasks | 419 |
| `dataset_v2.2_summary.json` | Composition and match rates | 419 |

## Dataset composition

| Task | Entries | Share |
| --- | ---: | ---: |
| FBA | 97 | 23.15% |
| Gene Knockout | 106 | 25.30% |
| Phenotype Prediction | 116 | 27.68% |
| Pathway Analysis | 49 | 11.69% |
| Constraint-Based Analysis | 51 | 12.17% |

| Source dataset | Entries | Share | GEM |
| --- | ---: | ---: | --- |
| MG1655 | 144 | 34.37% | iAF1260 |
| iJO1366 | 131 | 31.26% | iJO1366 |
| Yeast5 | 81 | 19.33% | Yeast5 |
| Cobra | 63 | 15.04% | e_coli_core, iJO1366, iND750 |

| Reliability | Entries | Share |
| --- | ---: | ---: |
| Published computational | 177 | 42.24% |
| Experimental | 141 | 33.65% |
| Self-computed | 101 | 24.11% |

## Match rates

VIMA uses only the highest run number. The other systems each have one run.

| System | Total | FBA | Gene Knockout | Phenotype | Pathway | Constraint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| VIMA | 367/419 (87.59%) | 78/97 (80.41%) | 85/106 (80.19%) | 111/116 (95.69%) | 47/49 (95.92%) | 46/51 (90.2%) |
| LLM | 194/419 (46.3%) | 23/97 (23.71%) | 20/106 (18.87%) | 66/116 (56.9%) | 38/49 (77.55%) | 47/51 (92.16%) |
| Input | 178/419 (42.48%) | 23/97 (23.71%) | 38/106 (35.85%) | 53/116 (45.69%) | 32/49 (65.31%) | 32/51 (62.75%) |
| Experiment | 261/419 (62.29%) | 44/97 (45.36%) | 55/106 (51.89%) | 82/116 (70.69%) | 42/49 (85.71%) | 38/51 (74.51%) |
| Biomni | 172/419 (41.05%) | 26/97 (26.8%) | 54/106 (50.94%) | 35/116 (30.17%) | 26/49 (53.06%) | 31/51 (60.78%) |
| ReAct | 198/419 (47.26%) | 37/97 (38.14%) | 19/106 (17.92%) | 65/116 (56.03%) | 34/49 (69.39%) | 43/51 (84.31%) |
| ReActCode | 129/419 (30.79%) | 31/97 (31.96%) | 29/106 (27.36%) | 38/116 (32.76%) | 16/49 (32.65%) | 15/51 (29.41%) |
| DeepSeek | 120/419 (28.64%) | 58/97 (59.79%) | 58/106 (54.72%) | 0/116 (0.0%) | 4/49 (8.16%) | 0/51 (0.0%) |
| Gemini | 184/419 (43.91%) | 58/97 (59.79%) | 56/106 (52.83%) | 49/116 (42.24%) | 18/49 (36.73%) | 3/51 (5.88%) |
| Qwen | 108/419 (25.78%) | 44/97 (45.36%) | 25/106 (23.58%) | 1/116 (0.86%) | 32/49 (65.31%) | 6/51 (11.76%) |

Per-model counts for each task are in `dataset_v2.2_summary.json`.

## Usage

```python
import json
with open('DataSet/Summary/Complete_Dataset.json') as f:
    data = json.load(f)
entries = data['entries']
```

## Source datasets

- **MG1655**: E. coli K-12 MG1655, model iAF1260
- **iJO1366**: E. coli K-12 MG1655, model iJO1366
- **Yeast5**: S. cerevisiae, model Yeast5
- **Cobra**: e_coli_core, plus some iJO1366 and iND750 cases

