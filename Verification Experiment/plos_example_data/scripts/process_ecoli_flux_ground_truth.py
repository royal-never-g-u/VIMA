#!/usr/bin/env python3
"""Process public E. coli 13C-MFA flux ground-truth data.

Input data:
  Rivas-Astroza and Conejeros, PLOS ONE 2020, S2 File.
  The workbook states that the flux data were retrieved from CeCaFDB.

The script intentionally preserves the reaction direction notation from the
source workbook. Some reaction identifiers are prefixed with "-" when the
source direction differs from the iJR904 model direction. Downstream comparison
code should decide explicitly whether to compare signed or absolute fluxes.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import openpyxl


ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "plosone_2020_s2_ecoli_various_conditions.xlsx"
OUT_LONG = ROOT / "data" / "processed" / "ecoli_13c_mfa_flux_ground_truth_long.csv"
OUT_CONDITIONS = ROOT / "data" / "processed" / "ecoli_13c_mfa_conditions.csv"
OUT_METADATA = ROOT / "data" / "processed" / "ecoli_13c_mfa_metadata.json"
OUT_STARTER = ROOT / "data" / "processed" / "ecoli_13c_mfa_starter_fischer2004_exp1.csv"
STARTER_CONDITION = "Fischer2004 Exp1"


def clean_text(value):
    if value is None:
        return ""
    return str(value).strip()


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def main() -> None:
    if not RAW_FILE.exists():
        raise FileNotFoundError(f"Missing raw workbook: {RAW_FILE}")

    wb = openpyxl.load_workbook(RAW_FILE, data_only=True)
    ws = wb["Ecoli"]

    headers = [clean_text(ws.cell(1, col).value) for col in range(1, ws.max_column + 1)]
    condition_names = headers[1:]

    reaction_rows = []
    growth_rates = {}
    for row_idx in range(2, ws.max_row + 1):
        first = clean_text(ws.cell(row_idx, 1).value)
        if not first:
            continue
        if first == "Growth rate [1/h]":
            for col_idx, condition in enumerate(condition_names, start=2):
                value = ws.cell(row_idx, col_idx).value
                growth_rates[condition] = float(value) if is_number(value) else ""
            break
        reaction_rows.append(row_idx)

    references = {}
    for row_idx in range(1, ws.max_row + 1):
        if clean_text(ws.cell(row_idx, 1).value) == "Data identifier":
            for ref_row in range(row_idx + 1, ws.max_row + 1):
                key = clean_text(ws.cell(ref_row, 1).value)
                ref = clean_text(ws.cell(ref_row, 2).value)
                if key and ref:
                    references[key] = ref
            break

    rows = []
    for row_idx in reaction_rows:
        raw_reaction_id = clean_text(ws.cell(row_idx, 1).value)
        has_reverse_prefix = raw_reaction_id.startswith("-")
        cobra_reaction_id = raw_reaction_id[1:] if has_reverse_prefix else raw_reaction_id

        for col_idx, condition in enumerate(condition_names, start=2):
            value = ws.cell(row_idx, col_idx).value
            if not is_number(value):
                continue
            dataset_id = condition.split()[0] if condition else ""
            rows.append(
                {
                    "organism": "Escherichia coli",
                    "source_model_notation": "iJR904",
                    "condition_id": condition,
                    "dataset_id": dataset_id,
                    "growth_rate_1_per_h": growth_rates.get(condition, ""),
                    "raw_reaction_id": raw_reaction_id,
                    "cobra_reaction_id": cobra_reaction_id,
                    "has_reverse_direction_prefix": str(has_reverse_prefix).lower(),
                    "reported_flux": float(value),
                    "abs_reported_flux": abs(float(value)),
                    "reference": references.get(dataset_id, ""),
                }
            )

    condition_rows = []
    for condition in condition_names:
        if not condition:
            continue
        dataset_id = condition.split()[0]
        measured_count = sum(1 for row in rows if row["condition_id"] == condition)
        condition_rows.append(
            {
                "condition_id": condition,
                "dataset_id": dataset_id,
                "organism": "Escherichia coli",
                "source_model_notation": "iJR904",
                "growth_rate_1_per_h": growth_rates.get(condition, ""),
                "measured_flux_count": measured_count,
                "reference": references.get(dataset_id, ""),
            }
        )

    OUT_LONG.parent.mkdir(parents=True, exist_ok=True)
    with OUT_LONG.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    with OUT_CONDITIONS.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(condition_rows[0]))
        writer.writeheader()
        writer.writerows(condition_rows)

    starter_rows = [row for row in rows if row["condition_id"] == STARTER_CONDITION]
    with OUT_STARTER.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(starter_rows)

    metadata = {
        "dataset": "E. coli central-carbon 13C-MFA flux ground truth",
        "processed_from": str(RAW_FILE.relative_to(ROOT)),
        "primary_source": "Rivas-Astroza M, Conejeros R. Metabolic flux configuration determination using information entropy. PLOS ONE 2020.",
        "supplementary_file": "S2 File, DOI: 10.1371/journal.pone.0243067.s005",
        "upstream_database": "CeCaFDB",
        "organism": "Escherichia coli",
        "source_model_notation": "iJR904",
        "condition_count": len(condition_rows),
        "long_table_rows": len(rows),
        "starter_condition": STARTER_CONDITION,
        "starter_rows": len(starter_rows),
        "note": "Fluxes are preserved as reported. Reaction IDs prefixed with '-' indicate source direction opposite to the genome-scale model direction according to the workbook readme.",
    }
    OUT_METADATA.write_text(json.dumps(metadata, indent=2) + "\n")

    print(f"Wrote {OUT_LONG} ({len(rows)} rows)")
    print(f"Wrote {OUT_CONDITIONS} ({len(condition_rows)} conditions)")
    print(f"Wrote {OUT_STARTER} ({len(starter_rows)} rows)")
    print(f"Wrote {OUT_METADATA}")


if __name__ == "__main__":
    main()
