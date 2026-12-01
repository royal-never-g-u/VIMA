#!/usr/bin/env python3
"""Extract and normalize 13C-MFA ground truth from the local datasets.

Outputs long-format, carbon-uptake-normalized ground-truth tables for the three
studies used in Experiment 2:

  - Fischer2004 (reaction-level, BiGG ids)            -> 2A
  - Holms1996   (carbon-source shift, KEGG ids)       -> 2B
  - Sauer2004   (genotype shift on glucose, KEGG ids) -> 2C (supplementary)

Normalization: every flux is divided by its condition's carbon-uptake flux and
scaled to 100 (the convention used by the source workbooks; in practice the
uptake row is already 100, so this is close to identity but kept explicit).

This reads ONLY the already-prepared local data and writes nothing outside
`exp2_outputs/ground_truth/`.
"""
from __future__ import annotations

import csv
from pathlib import Path

import common as C

ROOT = Path(__file__).resolve().parents[1]
PLOS_FISCHER = ROOT / "plos_example_data" / "data" / "processed" / "ecoli_13c_mfa_starter_fischer2004_exp1.csv"
CECA_FLUX = ROOT / "cecafdb_full_data" / "data" / "processed" / "ecoli_cecafdb_fluxes_long.csv"
CECA_COND = ROOT / "cecafdb_full_data" / "data" / "processed" / "ecoli_cecafdb_conditions_long.csv"

FIELDS = ["dataset", "condition_id", "source_id", "source_string", "measured_flux", "anchor_value", "measured_norm"]

# Holms1996: pick one case per carbon source (drop duplicate glucose/pyruvate cases)
HOLMS_CASE_BY_CARBON = {"Glucose": "case_1", "Glycerol": "case_2", "Pyruvate": "case_3", "Acetate": "case_4"}
# Sauer2004: glucose, four genotypes
SAUER_GENOTYPE = {
    "case_1": "WT",
    "case_2": "dudhA_pntAB",
    "case_3": "dzwf_edd_eda",
    "case_4": "dpgi",
}


def _fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def build_fischer():
    rows = []
    with PLOS_FISCHER.open() as f:
        data = list(csv.DictReader(f))
    anchor = None
    for r in data:
        if r["cobra_reaction_id"] == "HEX1":
            anchor = _fnum(r["reported_flux"])
    if not anchor:
        anchor = 100.0
    for r in data:
        v = _fnum(r["reported_flux"])
        if v is None:
            continue
        rows.append({
            "dataset": "Fischer2004",
            "condition_id": "Fischer2004_Exp1",
            "source_id": r["cobra_reaction_id"],
            "source_string": "",
            "measured_flux": v,
            "anchor_value": anchor,
            "measured_norm": v / anchor * 100.0,
        })
    return rows


def _load_ceca_cases(ref_substr):
    """Return {case_id: (carbon_source, growth_rate)} for matching study."""
    out = {}
    with CECA_COND.open() as f:
        for r in csv.DictReader(f):
            if ref_substr in r["reference"]:
                out[r["case_id"]] = (r["carbon_source"].strip(), r["growth_rate_value"])
    return out


def _load_ceca_flux(case_ids):
    out = {cid: [] for cid in case_ids}
    with CECA_FLUX.open() as f:
        for r in csv.DictReader(f):
            if r["case_id"] in out:
                out[r["case_id"]].append((r["reaction_name"], r["reaction"], _fnum(r["flux_value"])))
    return out


def _anchor_from_rows(flux_rows):
    """Carbon uptake = the row whose reaction string contains '(ex)'."""
    for _rn, rs, fv in flux_rows:
        if "(ex)" in rs.lower() and fv:
            return abs(fv)
    return 100.0


def build_holms():
    cases = _load_ceca_cases("Holms")
    wanted = {v: k for k, v in HOLMS_CASE_BY_CARBON.items()}  # short-case -> carbon
    # cases keyed by full case_id; map full -> short suffix
    target = {}
    for full, (carbon, _mu) in cases.items():
        short = full.split("::")[-1]
        if short in wanted and wanted[short] == carbon:
            target[full] = carbon
    flux = _load_ceca_flux(list(target))
    rows = []
    for full, carbon in target.items():
        anchor = _anchor_from_rows(flux[full])
        cond = f"Holms1996_{carbon}"
        for rn, rs, fv in flux[full]:
            if fv is None:
                continue
            rows.append({
                "dataset": "Holms1996",
                "condition_id": cond,
                "source_id": rn,
                "source_string": rs,
                "measured_flux": fv,
                "anchor_value": anchor,
                "measured_norm": fv / anchor * 100.0,
            })
    return rows


def build_sauer():
    cases = _load_ceca_cases("6613")
    target = {}
    for full in cases:
        short = full.split("::")[-1]
        if short in SAUER_GENOTYPE:
            target[full] = SAUER_GENOTYPE[short]
    flux = _load_ceca_flux(list(target))
    rows = []
    for full, geno in target.items():
        anchor = _anchor_from_rows(flux[full])
        cond = f"Sauer2004_{geno}"
        for rn, rs, fv in flux[full]:
            if fv is None:
                continue
            rows.append({
                "dataset": "Sauer2004",
                "condition_id": cond,
                "source_id": rn,
                "source_string": rs,
                "measured_flux": fv,
                "anchor_value": anchor,
                "measured_norm": fv / anchor * 100.0,
            })
    return rows


def _write(name, rows):
    path = C.GT_DIR / name
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {path} ({len(rows)} rows)")


def main():
    C.GT_DIR.mkdir(parents=True, exist_ok=True)
    _write("fischer_gt_long.csv", build_fischer())
    _write("holms_gt_long.csv", build_holms())
    _write("sauer_gt_long.csv", build_sauer())


if __name__ == "__main__":
    main()
