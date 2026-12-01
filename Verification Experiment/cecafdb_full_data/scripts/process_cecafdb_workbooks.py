#!/usr/bin/env python3
"""Normalize legacy CeCaFDB .xls workbooks into long-format CSV tables."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import xlrd


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_CSV = ROOT / "data" / "processed" / "cecafdb_download_manifest.csv"
OUT_CONDITIONS = ROOT / "data" / "processed" / "cecafdb_conditions_long.csv"
OUT_FLUXES = ROOT / "data" / "processed" / "cecafdb_fluxes_long.csv"
OUT_RATES = ROOT / "data" / "processed" / "cecafdb_specific_rates_long.csv"
OUT_ISSUES = ROOT / "data" / "processed" / "cecafdb_processing_issues.csv"
OUT_METADATA = ROOT / "data" / "processed" / "cecafdb_processed_metadata.json"
OUT_ORGANISM_SUMMARY = ROOT / "data" / "processed" / "cecafdb_processed_organism_summary.csv"
OUT_ECOLI_CONDITIONS = ROOT / "data" / "processed" / "ecoli_cecafdb_conditions_long.csv"
OUT_ECOLI_FLUXES = ROOT / "data" / "processed" / "ecoli_cecafdb_fluxes_long.csv"
OUT_ECOLI_RATES = ROOT / "data" / "processed" / "ecoli_cecafdb_specific_rates_long.csv"

CONDITION_FIELDS = {
    "Strains": "strain",
    "genotype": "genotype",
    "culture medium": "culture_medium",
    "carbon source": "carbon_source",
    "growth rate": "growth_rate_raw",
    "Case-specific description": "case_specific_description",
}


def clean(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    text = str(value).replace("\xa0", " ").strip()
    return re.sub(r"\s+", " ", text)


def parse_number(value):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    text = clean(value)
    if not text:
        return None
    match = re.search(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", text)
    if not match:
        return None
    try:
        return float(match.group(0))
    except ValueError:
        return None


def read_manifest():
    with MANIFEST_CSV.open(newline="") as f:
        return list(csv.DictReader(f))


def row_values(sheet, row_idx):
    return [sheet.cell_value(row_idx, col) for col in range(sheet.ncols)]


def find_row(sheet, label):
    target = label.lower()
    for row_idx in range(sheet.nrows):
        for col_idx in range(sheet.ncols):
            if clean(sheet.cell_value(row_idx, col_idx)).lower() == target:
                return row_idx, col_idx
    return None, None


def value_at(sheet, row_idx, col_idx):
    if row_idx is None or col_idx is None:
        return ""
    if row_idx >= sheet.nrows or col_idx >= sheet.ncols:
        return ""
    return clean(sheet.cell_value(row_idx, col_idx))


def parse_workbook(manifest_row):
    path = ROOT / manifest_row["local_path"]
    book = xlrd.open_workbook(path)
    sheet = book.sheet_by_index(0)

    experiment_name = ""
    coordinator = ""
    for row_idx in range(sheet.nrows):
        first = clean(sheet.cell_value(row_idx, 0))
        if first == "Experiment Name (ID)":
            experiment_name = value_at(sheet, row_idx, 1)
        elif first == "Coordinator":
            coordinator = value_at(sheet, row_idx, 1)

    measurements_row, condition_marker_col = find_row(sheet, "Measurements")
    if measurements_row is None:
        raise RuntimeError("Could not find Measurements section.")

    measurement_condition_row = measurements_row
    for row_idx in range(measurements_row, min(measurements_row + 8, sheet.nrows)):
        for col_idx in range(sheet.ncols):
            if clean(sheet.cell_value(row_idx, col_idx)).lower() == "conditions":
                measurement_condition_row = row_idx
                condition_marker_col = col_idx
                break
        else:
            continue
        break

    value_columns = []
    for col_idx in range(condition_marker_col + 1, sheet.ncols):
        raw_case_number = sheet.cell_value(measurement_condition_row, col_idx)
        case_number = parse_number(raw_case_number)
        if case_number is None:
            continue
        value_columns.append((col_idx, int(case_number)))

    condition_label_row, _ = find_row(sheet, "Conditions")
    condition_rows_by_field = {}
    for row_idx in range(sheet.nrows):
        field = clean(sheet.cell_value(row_idx, 0))
        if field in CONDITION_FIELDS:
            condition_rows_by_field[CONDITION_FIELDS[field]] = row_idx

    base = {
        "organism": manifest_row["organism"],
        "reference": manifest_row["reference"],
        "source_url": manifest_row["url"],
        "source_filename": manifest_row["source_filename"],
        "local_filename": manifest_row["local_filename"],
        "experiment_name": experiment_name,
        "coordinator": coordinator,
        "sheet_name": sheet.name,
    }

    conditions = []
    for _, case_number in value_columns:
        metadata_col = case_number
        row = dict(base)
        row["case_number"] = case_number
        row["case_id"] = f"{manifest_row['local_filename']}::case_{case_number}"
        row["case_label"] = value_at(sheet, condition_label_row, metadata_col)
        for field, row_idx in condition_rows_by_field.items():
            row[field] = value_at(sheet, row_idx, metadata_col)
        row["growth_rate_value"] = parse_number(row.get("growth_rate_raw", ""))
        conditions.append(row)

    reaction_header_row, _ = find_row(sheet, "Reaction")
    if reaction_header_row is None:
        raise RuntimeError("Could not find Reaction header.")

    fluxes = []
    for row_idx in range(reaction_header_row + 1, sheet.nrows):
        reaction = clean(sheet.cell_value(row_idx, 0))
        reaction_name = clean(sheet.cell_value(row_idx, 1)) if sheet.ncols > 1 else ""
        unit = clean(sheet.cell_value(row_idx, 2)) if sheet.ncols > 2 else ""
        if not reaction:
            break
        for col_idx, case_number in value_columns:
            if col_idx >= sheet.ncols:
                continue
            raw_value = sheet.cell_value(row_idx, col_idx)
            value = parse_number(raw_value)
            if value is None:
                continue
            fluxes.append(
                {
                    **base,
                    "case_number": case_number,
                    "case_id": f"{manifest_row['local_filename']}::case_{case_number}",
                    "reaction": reaction,
                    "reaction_name": reaction_name,
                    "unit": unit,
                    "flux_value": value,
                    "raw_value": clean(raw_value),
                }
            )

    rates = []
    specific_rate_row, _ = find_row(sheet, "Specific Rate")
    if specific_rate_row is not None:
        for row_idx in range(specific_rate_row + 1, sheet.nrows):
            rate_name = clean(sheet.cell_value(row_idx, 0))
            if not rate_name:
                continue
            for _, case_number in value_columns:
                metadata_col = case_number
                raw_value = sheet.cell_value(row_idx, metadata_col) if metadata_col < sheet.ncols else ""
                value = parse_number(raw_value)
                if value is None:
                    continue
                rates.append(
                    {
                        **base,
                        "case_number": case_number,
                        "case_id": f"{manifest_row['local_filename']}::case_{case_number}",
                        "rate_name": rate_name,
                        "unit": value_at(sheet, specific_rate_row, metadata_col),
                        "rate_value": value,
                        "raw_value": clean(raw_value),
                    }
                )

    return conditions, fluxes, rates


def write_csv(path, rows, fieldnames):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    manifest_rows = read_manifest()
    all_conditions = []
    all_fluxes = []
    all_rates = []
    issues = []

    for manifest_row in manifest_rows:
        try:
            conditions, fluxes, rates = parse_workbook(manifest_row)
            all_conditions.extend(conditions)
            all_fluxes.extend(fluxes)
            all_rates.extend(rates)
        except Exception as exc:
            issues.append(
                {
                    "organism": manifest_row["organism"],
                    "local_filename": manifest_row["local_filename"],
                    "source_url": manifest_row["url"],
                    "error": str(exc),
                }
            )

    condition_fields = [
        "organism",
        "reference",
        "source_url",
        "source_filename",
        "local_filename",
        "experiment_name",
        "coordinator",
        "sheet_name",
        "case_number",
        "case_id",
        "case_label",
        "strain",
        "genotype",
        "culture_medium",
        "carbon_source",
        "growth_rate_raw",
        "growth_rate_value",
        "case_specific_description",
    ]
    flux_fields = [
        "organism",
        "reference",
        "source_url",
        "source_filename",
        "local_filename",
        "experiment_name",
        "coordinator",
        "sheet_name",
        "case_number",
        "case_id",
        "reaction",
        "reaction_name",
        "unit",
        "flux_value",
        "raw_value",
    ]
    rate_fields = [
        "organism",
        "reference",
        "source_url",
        "source_filename",
        "local_filename",
        "experiment_name",
        "coordinator",
        "sheet_name",
        "case_number",
        "case_id",
        "rate_name",
        "unit",
        "rate_value",
        "raw_value",
    ]

    OUT_CONDITIONS.parent.mkdir(parents=True, exist_ok=True)
    write_csv(OUT_CONDITIONS, all_conditions, condition_fields)
    write_csv(OUT_FLUXES, all_fluxes, flux_fields)
    write_csv(OUT_RATES, all_rates, rate_fields)
    write_csv(OUT_ISSUES, issues, ["organism", "local_filename", "source_url", "error"])

    organism_summary = []
    organisms = sorted({row["organism"] for row in all_conditions})
    for organism in organisms:
        organism_conditions = [row for row in all_conditions if row["organism"] == organism]
        organism_fluxes = [row for row in all_fluxes if row["organism"] == organism]
        organism_rates = [row for row in all_rates if row["organism"] == organism]
        organism_summary.append(
            {
                "organism": organism,
                "condition_count": len(organism_conditions),
                "reference_count": len({row["reference"] for row in organism_conditions}),
                "flux_row_count": len(organism_fluxes),
                "specific_rate_row_count": len(organism_rates),
                "unique_reaction_string_count": len({row["reaction"] for row in organism_fluxes}),
            }
        )
    write_csv(
        OUT_ORGANISM_SUMMARY,
        organism_summary,
        [
            "organism",
            "condition_count",
            "reference_count",
            "flux_row_count",
            "specific_rate_row_count",
            "unique_reaction_string_count",
        ],
    )

    ecoli_conditions = [row for row in all_conditions if row["organism"] == "Escherichia coli"]
    ecoli_fluxes = [row for row in all_fluxes if row["organism"] == "Escherichia coli"]
    ecoli_rates = [row for row in all_rates if row["organism"] == "Escherichia coli"]
    write_csv(OUT_ECOLI_CONDITIONS, ecoli_conditions, condition_fields)
    write_csv(OUT_ECOLI_FLUXES, ecoli_fluxes, flux_fields)
    write_csv(OUT_ECOLI_RATES, ecoli_rates, rate_fields)

    metadata = {
        "dataset": "CeCaFDB normalized long-format tables",
        "source_manifest": "data/processed/cecafdb_download_manifest.csv",
        "workbooks_in_manifest": len(manifest_rows),
        "processed_workbooks": len(manifest_rows) - len(issues),
        "failed_workbooks": len(issues),
        "condition_rows": len(all_conditions),
        "flux_rows": len(all_fluxes),
        "specific_rate_rows": len(all_rates),
        "organism_count": len({row["organism"] for row in all_conditions}),
        "ecoli_condition_rows": len(ecoli_conditions),
        "ecoli_flux_rows": len(ecoli_fluxes),
        "ecoli_specific_rate_rows": len(ecoli_rates),
        "note": "Flux reaction strings are preserved as reported by CeCaFDB. They are not yet mapped to BiGG/COBRA reaction IDs.",
    }
    OUT_METADATA.write_text(json.dumps(metadata, indent=2) + "\n")

    print(f"Wrote {OUT_CONDITIONS} ({len(all_conditions)} rows)")
    print(f"Wrote {OUT_FLUXES} ({len(all_fluxes)} rows)")
    print(f"Wrote {OUT_RATES} ({len(all_rates)} rows)")
    print(f"Wrote {OUT_ISSUES} ({len(issues)} issues)")
    print(f"Wrote {OUT_ORGANISM_SUMMARY} ({len(organism_summary)} rows)")
    print(f"Wrote E. coli subset ({len(ecoli_conditions)} conditions, {len(ecoli_fluxes)} flux rows)")
    print(f"Wrote {OUT_METADATA}")


if __name__ == "__main__":
    main()
