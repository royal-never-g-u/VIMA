#!/usr/bin/env python3
"""Apply the corrected complete dataset to every other entry file under DataSet.

Entries that exist in Complete_Dataset.json are replaced with that corrected copy.
Entries that cannot be scored are removed. The two iJO1366 phenotype rows that
remain only in the source files are aligned to the Table 12 metabolite that
owns the growth rate.
"""

import json
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "DataSet"
CANONICAL_PATH = DATA / "Summary" / "Complete_Dataset.json"
TABLE12 = DATA / "iJO1366" / "Source" / "msb201165-s2.xls"

UNUSABLE = {
    "MG1655_GK_b0345",
    "MG1655_GK_b0439",
    "MG1655_GK_b3066",
    "MG1655_GK_b3987",
    "Yeast5_FBA_003",
    "Yeast5_FBA_004",
    "Yeast5_FBA_005",
    "Cobra_PA_010",
    "Cobra_PA_013",
    "Cobra_PA_014",
    "Cobra_CA_017",
    "Yeast5_CA_003",
}

# Not single-gene knockout items. They cannot be scored as gene essentiality.
NOT_GENE_KNOCKOUT = {
    "COBRA_GK_double_b0116_b2935",
    "COBRA_GK_double_b0720_b2935",
    "COBRA_GK_double_b1779_b0116",
    "COBRA_GK_rxn_CS",
    "COBRA_GK_rxn_FBA",
    "COBRA_GK_rxn_GLUDy",
}

DROP = UNUSABLE | NOT_GENE_KNOCKOUT
SUMMARY_BY_TYPE = {
    "FBA_all.json": "FBA",
    "GeneKnockout_all.json": "GeneKnockout",
    "PhenotypePrediction_all.json": "PhenotypePrediction",
    "PathwayAnalysis_all.json": "PathwayAnalysis",
    "ConstraintBasedAnalysis_all.json": "ConstraintBasedAnalysis",
}


def load_rates():
    frame = pd.read_excel(TABLE12, sheet_name="Table 12", header=1)
    rates = {}
    for _, row in frame.iterrows():
        metabolite = row["Metabolite Abbreviation"]
        growth = row["Growth Rate (hr-1)"]
        if pd.isna(metabolite) or pd.isna(growth):
            continue
        key = str(metabolite)
        if key not in rates:
            rates[key] = float(growth)
    return rates


def align_ijo(entry, rates):
    carbon = str(entry["experimental_setup"].get("carbon_source"))
    if carbon not in rates:
        raise KeyError(f"{entry['entry_id']} carbon source {carbon} is not in Table 12")
    rate = round(rates[carbon], 6)
    can_grow = rate > 0.01
    entry["task_description"] = (
        "Predict whether Escherichia coli K-12 MG1655 can grow on minimal medium "
        f"with {carbon} as sole carbon source under aerobic conditions."
    )
    entry["experimental_setup"]["description"] = (
        "E. coli K-12 MG1655 cultured on M9 minimal medium with "
        f"{carbon} as sole carbon source under aerobic conditions at 37 C."
    )
    value = entry["expected_results"]["value"]
    value["can_grow"] = bool(can_grow)
    value["phenotype"] = "growth" if can_grow else "no growth"
    if "growth_rate" in value or "predicted_growth_rate" not in value:
        value["growth_rate"] = rate
    value["predicted_growth_rate"] = rate
    entry["expected_results"]["interpretation"] = (
        f"Table 12 growth rate on {carbon} is {rate} 1/hr under aerobic minimal medium conditions."
    )
    return entry


def entry_list(obj):
    if isinstance(obj, list) and obj and isinstance(obj[0], dict) and "entry_id" in obj[0]:
        return obj, "list"
    if isinstance(obj, dict) and isinstance(obj.get("entries"), list):
        return obj["entries"], "entries"
    return None, None


def refresh_statistics(obj, entries):
    meta = obj.get("dataset_metadata") if isinstance(obj, dict) else None
    if not isinstance(meta, dict):
        return
    stats = meta.setdefault("statistics", {})
    stats["total_entries"] = len(entries)
    stats["by_experiment_type"] = dict(Counter(e["experiment_type"] for e in entries))


def transform(entries, canonical, rates):
    output = []
    for entry in entries:
        entry_id = entry.get("entry_id")
        if entry_id in DROP:
            continue
        if entry_id in canonical:
            output.append(json.loads(json.dumps(canonical[entry_id])))
            continue
        if entry_id in {"iJO1366_PP_001", "iJO1366_PP_010"}:
            output.append(align_ijo(entry, rates))
            continue
        output.append(entry)
    return output


def main():
    canonical = {
        entry["entry_id"]: entry
        for entry in json.load(open(CANONICAL_PATH, encoding="utf-8"))["entries"]
    }
    rates = load_rates()
    broken = DATA / "MG1655" / "dataset" / "pathway_entries_attempted_fix.json"
    if broken.exists():
        broken.unlink()
        print(f"Removed unreadable file {broken}")

    changed = 0
    for path in sorted(DATA.rglob("*.json")):
        if "Source" in path.parts or "COBRApy" in path.parts:
            continue
        if path.resolve() == CANONICAL_PATH.resolve():
            continue
        try:
            obj = json.load(open(path, encoding="utf-8"))
        except json.JSONDecodeError:
            print(f"Skipped unreadable {path}")
            continue
        entries, kind = entry_list(obj)
        if entries is None:
            continue
        if path.name in SUMMARY_BY_TYPE:
            task = SUMMARY_BY_TYPE[path.name]
            new_entries = [
                json.loads(json.dumps(entry))
                for entry in canonical.values()
                if entry["experiment_type"] == task
            ]
        else:
            new_entries = transform(entries, canonical, rates)
        if kind == "list":
            obj = new_entries
        else:
            obj["entries"] = new_entries
            refresh_statistics(obj, new_entries)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(obj, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        changed += 1
        print(f"{path.relative_to(ROOT)}: {len(entries)} -> {len(new_entries)}")
    print(f"Updated {changed} files")


if __name__ == "__main__":
    main()
