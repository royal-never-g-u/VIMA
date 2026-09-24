#!/usr/bin/env python3
"""
Fill BioCase/all/agent_*.csv from completed BioLLM runs under BioCase/Gpt/.

- agent_config.csv: model, bounds, growth_rate, gene_ko (single-KO semantics)
- agent_flux.csv: central-carbon fluxes from FBA flux_distribution.csv (6 FBA cases)
- agent_fva.csv: header only (BioLLM does not run loopless FVA)

Usage:
    python3 BioCase/fill_agent_tables_from_gpt.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GPT_DIR = ROOT / "Gpt"
ALL_DIR = ROOT / "all"
TEST_SET = ROOT / "biocase_test_set.json"
EXP_FLUX = ALL_DIR / "exp" / "agent_flux.csv"

ALT_REACTION_IDS = {
    "GLCptspp": ["GLCptspp", "GLCpts", "GLCptspp_i", "GLCt2r"],
}

CARBON_DEFAULTS = {
    "glucose": ("EX_glc__D_e", -10.0),
    "glycerol": ("EX_glyc_e", -10.0),
    "pyruvate": ("EX_pyr_e", -20.0),
    "acetate": ("EX_ac_e", -20.0),
}


def load_reaction_ids() -> list[str]:
    with open(EXP_FLUX, newline="", encoding="utf-8") as f:
        return sorted({row["cobra_reaction_id"] for row in csv.DictReader(f)})


def load_flux_map(flux_csv: Path) -> dict[str, float]:
    flux_map: dict[str, float] = {}
    with open(flux_csv, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rid = row.get("Reaction_ID") or row.get("reaction_id")
            if not rid:
                continue
            try:
                flux_map[rid] = float(row.get("Flux_Value") or row.get("flux") or 0)
            except (TypeError, ValueError):
                continue
    return flux_map


def raw_flux_for(rxn_id: str, flux_map: dict[str, float]) -> float | None:
    if rxn_id == "ACONTa+ACONTb":
        if "ACONTa" in flux_map or "ACONTb" in flux_map:
            return flux_map.get("ACONTa", 0.0) + flux_map.get("ACONTb", 0.0)
        return None
    if rxn_id in flux_map:
        return flux_map[rxn_id]
    for alt in ALT_REACTION_IDS.get(rxn_id, []):
        if alt in flux_map:
            return flux_map[alt]
    return None


def parse_medium(entry: dict) -> tuple:
    setup = entry["original_entry"]["experimental_setup"]
    uptake = setup.get("uptake_constraints", {})
    carbon = setup.get("carbon_source", "glucose")
    carbon_rxn, carbon_lb = CARBON_DEFAULTS.get(carbon, ("EX_glc__D_e", -10.0))
    extra_parts: list[str] = []

    for rxn_id, spec in uptake.items():
        rate = spec.get("rate", 0)
        if rxn_id == carbon_rxn or (
            carbon == "glucose" and "glc" in rxn_id.lower() and rate < 0
        ):
            carbon_rxn, carbon_lb = rxn_id, rate
        elif rate == 0 and "glc" in rxn_id.lower():
            extra_parts.append(f"{rxn_id}=0")

    o2_rxn, o2_lb = "EX_o2_e", -1000.0
    for rxn_id, spec in uptake.items():
        if "o2" in rxn_id.lower():
            o2_rxn, o2_lb = rxn_id, spec.get("rate", -1000.0)

    return carbon, carbon_rxn, carbon_lb, o2_rxn, o2_lb, ";".join(extra_parts)


def gene_ko_field(entry: dict) -> str:
    biocase = entry.get("biocase", {})
    names = biocase.get("gene_names", [])
    ids = entry["original_entry"]["experimental_setup"].get("gene_knockouts", [])
    if not ids:
        return ""
    parts = [f"{n}({g})" if n else g for n, g in zip(names, ids)]
    if biocase.get("knockout_mode") == "single_gene":
        return "single-KO:" + ";".join(parts)
    return ";".join(parts)


def growth_rate_from_validation(val: dict, entry: dict) -> float | None:
    details = val.get("details", {})
    if details.get("growth_rate"):
        return details["growth_rate"].get("actual")
    gene_rows = details.get("gene_results") or []
    if not gene_rows:
        return None
    ids = entry["original_entry"]["experimental_setup"].get("gene_knockouts", [])
    if len(ids) == 1:
        for row in gene_rows:
            if row.get("gene_id") == ids[0]:
                return row.get("ko_growth_rate") or row.get("wt_growth_rate")
    # Multi-gene single-KO batch: report WT baseline used in essentiality screen
    return gene_rows[0].get("wt_growth_rate")


def main() -> None:
    entries = {
        e["original_entry_id"]: e
        for e in json.loads(TEST_SET.read_text(encoding="utf-8"))["entries"]
    }
    reaction_ids = load_reaction_ids()

    config_rows: list[dict] = []
    flux_rows: list[dict] = []

    for cid in sorted(entries.keys()):
        entry = entries[cid]
        run_id = f"run__{cid}"
        run_dir = GPT_DIR / cid / "run_1"

        val = json.loads((run_dir / "08_validation.json").read_text(encoding="utf-8"))
        parse = json.loads((run_dir / "04_parse_result.json").read_text(encoding="utf-8"))
        exp_res = json.loads((run_dir / "05_experiment_result.json").read_text(encoding="utf-8"))

        carbon, carbon_rxn, carbon_lb, o2_rxn, o2_lb, extra = parse_medium(entry)
        params = entry["original_entry"]["computational_parameters"]
        ngam = params.get("parameters", {}).get("NGAM", {}).get("value", 6.86)
        growth = growth_rate_from_validation(val, entry)

        config_rows.append(
            {
                "run_id": run_id,
                "condition_id": cid,
                "nl_prompt": entry["biocase"]["nl_prompt"],
                "selected_model": parse.get("model_name", ""),
                "objective": params.get("objective_function", ""),
                "carbon_source": carbon,
                "carbon_exchange_rxn": carbon_rxn,
                "carbon_lb": carbon_lb,
                "o2_exchange_rxn": o2_rxn,
                "o2_lb": o2_lb,
                "atpm_rxn": "ATPM",
                "atpm_lb": ngam,
                "extra_bounds": extra,
                "gene_ko": gene_ko_field(entry),
                "solver": "cobrapy",
                "solver_status": "optimal" if exp_res.get("success") else "",
                "objective_value": f"{growth:.6f}" if growth is not None else "",
                "growth_rate": f"{growth:.6f}" if growth is not None else "",
            }
        )

        flux_file = run_dir / "07_experiment_outputs" / "flux_distribution.csv"
        if not flux_file.exists():
            continue

        flux_map = load_flux_map(flux_file)
        cu = abs(flux_map.get(carbon_rxn, carbon_lb or 10.0))
        if cu == 0:
            cu = abs(carbon_lb) if carbon_lb else 10.0

        for rxn in reaction_ids:
            raw = raw_flux_for(rxn, flux_map)
            if raw is None:
                continue
            flux_rows.append(
                {
                    "run_id": run_id,
                    "condition_id": cid,
                    "cobra_reaction_id": rxn,
                    "raw_flux": round(raw, 4),
                    "carbon_uptake_abs": round(cu, 4),
                    "normalized_flux": round(raw / cu * 100.0, 3),
                }
            )

    cfg_fields = [
        "run_id", "condition_id", "nl_prompt", "selected_model", "objective",
        "carbon_source", "carbon_exchange_rxn", "carbon_lb", "o2_exchange_rxn",
        "o2_lb", "atpm_rxn", "atpm_lb", "extra_bounds", "gene_ko", "solver",
        "solver_status", "objective_value", "growth_rate",
    ]
    with open(ALL_DIR / "agent_config.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=cfg_fields)
        writer.writeheader()
        writer.writerows(config_rows)

    flux_fields = [
        "run_id", "condition_id", "cobra_reaction_id", "raw_flux",
        "carbon_uptake_abs", "normalized_flux",
    ]
    with open(ALL_DIR / "agent_flux.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=flux_fields)
        writer.writeheader()
        writer.writerows(flux_rows)

    (ALL_DIR / "agent_fva.csv").write_text(
        "run_id,condition_id,cobra_reaction_id,fva_min_norm,fva_max_norm\n",
        encoding="utf-8",
    )

    print(f"Wrote {len(config_rows)} rows -> {ALL_DIR / 'agent_config.csv'}")
    print(f"Wrote {len(flux_rows)} flux rows ({len({r['condition_id'] for r in flux_rows})} FBA conditions)")
    print(f"Cleared {ALL_DIR / 'agent_fva.csv'} (no FVA in BioLLM pipeline)")


if __name__ == "__main__":
    main()
