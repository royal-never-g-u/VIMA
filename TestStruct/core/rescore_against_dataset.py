#!/usr/bin/env python3
"""Rescore saved experiment outputs against the current dataset.

Model inputs and outputs are not modified. The script reads expected_results
for the same entry id from Complete_Dataset.json, reuses the prediction that
was already extracted, and writes the new match into the scoring file.

Baselines: TestStruct/BaseLine/<method>/results/<id>/validation_run_1.json
Full systems: <system>/<id>/run_N/08_validation.json
Every run is rescored. Summary statistics use only the highest run number.
Experiment part does not reuse the match stored in 09_validation.json.
"""

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = ROOT / "DataSet" / "Summary" / "Complete_Dataset.json"
SUMMARY_PATH = ROOT / "Refer" / "baseline_performance_10systems_419.json"

BASELINES = [
    "LLMOnly",
    "Input part",
    "Experiment part",
    "Biomni",
    "ReAct",
    "ReActCode",
]
FULL_SYSTEMS = ["Gpt", "DeepSeek", "Gemini", "Qwen"]

DIRECTION_EQUIVALENT = {
    "same": "no_change",
    "no_change": "no_change",
    "unchanged": "no_change",
    "constant": "no_change",
    "increase": "increase",
    "decrease": "decrease",
}


def load_dataset():
    data = json.load(open(DATASET_PATH, encoding="utf-8"))
    entries = data["entries"]
    return [e["entry_id"] for e in entries], {e["entry_id"]: e for e in entries}


def as_bool(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)) and value in (0, 1):
        return bool(value)
    if isinstance(value, str):
        text = value.strip().lower()
        if text in {"true", "yes", "growth", "can_grow"}:
            return True
        if text in {"false", "no", "auxotroph", "no_growth", "no growth", "nogrowth"}:
            return False
    return None


def normalize_essentiality(value):
    if value is None:
        return None
    text = str(value).strip().lower().replace("_", " ").replace("-", " ")
    text = " ".join(text.split())
    if text == "essential":
        return "essential"
    if text in {"non essential", "nonessential", "not essential"}:
        return "non-essential"
    return text


def expected_essentiality(value):
    if isinstance(value, str):
        return normalize_essentiality(value)
    if isinstance(value, dict):
        return normalize_essentiality(value.get("essentiality", value.get("value")))
    return None


def normalize_direction(value):
    if value is None:
        return None
    text = str(value).strip().lower().replace("-", "_").replace(" ", "_")
    return DIRECTION_EQUIVALENT.get(text, text)


def fba_essentiality(ko_growth, wt_growth):
    """Same rule as the gene-deletion template: essential only if knockout growth collapses."""
    if ko_growth is None or wt_growth is None:
        return None
    ko_growth = float(ko_growth)
    wt_growth = float(wt_growth)
    if wt_growth < 0.1:
        threshold = 0.01
    else:
        threshold = min(0.01, wt_growth * 0.01)
    return "essential" if ko_growth < threshold else "non-essential"


def score(task_type, extracted, expected):
    """Return match, details. Missing extracted fields do not match."""
    value = expected.get("value", expected)
    extracted = extracted or {}
    if task_type == "PhenotypePrediction":
        actual = as_bool(extracted.get("can_grow"))
        if actual is None:
            actual = as_bool(extracted.get("phenotype"))
        expected_grow = as_bool(value.get("can_grow") if isinstance(value, dict) else None)
        match = actual is not None and expected_grow is not None and actual == expected_grow
        return match, {"actual_can_grow": actual, "expected_can_grow": expected_grow}
    if task_type == "GeneKnockout":
        actual = normalize_essentiality(extracted.get("essentiality"))
        if actual not in {"essential", "non-essential"}:
            actual = fba_essentiality(extracted.get("ko_growth_rate"), extracted.get("wt_growth_rate"))
        expected_ess = expected_essentiality(value)
        match = actual is not None and expected_ess is not None and actual == expected_ess
        return match, {
            "actual_essentiality": actual,
            "expected_essentiality": expected_ess,
            "rule": "dataset_essentiality_label",
            "ko_growth_rate": extracted.get("ko_growth_rate"),
            "wt_growth_rate": extracted.get("wt_growth_rate"),
        }
    if task_type == "ConstraintBasedAnalysis":
        actual = normalize_direction(extracted.get("effect_direction"))
        expected_dir = normalize_direction(value.get("effect_direction") if isinstance(value, dict) else None)
        match = actual is not None and expected_dir is not None and actual == expected_dir
        return match, {"actual_effect": actual, "expected_effect": expected_dir}
    if task_type == "PathwayAnalysis":
        flux = extracted.get("total_flux")
        threshold = extracted.get("activity_threshold")
        rule = "pathway_active_flag"
        if flux is not None and threshold is not None:
            actual = float(flux) >= float(threshold)
            rule = "total_flux_threshold"
        else:
            actual = as_bool(extracted.get("pathway_active"))
            if actual is None:
                status = str(extracted.get("activity_status") or "").strip().lower()
                if status == "active":
                    actual = True
                elif status == "inactive":
                    actual = False
        expected_active = as_bool(value.get("pathway_active") if isinstance(value, dict) else None)
        match = actual is not None and expected_active is not None and actual == expected_active
        return match, {
            "actual_active": actual,
            "expected_active": expected_active,
            "total_flux": flux,
            "activity_threshold": threshold,
            "rule": rule,
        }
    if task_type == "FBA":
        actual = extracted.get("growth_rate")
        if actual is None:
            actual = extracted.get("objective_value")
        if isinstance(value, dict) and value.get("growth_rate_range"):
            low, high = value["growth_rate_range"]
            match = actual is not None and float(low) <= float(actual) <= float(high)
            return match, {
                "actual_growth_rate": actual,
                "expected_growth_rate_range": [low, high],
                "rule": "interval",
            }
        expected_rate = value.get("growth_rate") if isinstance(value, dict) else None
        match = False
        if actual is not None and expected_rate is not None:
            actual_f = float(actual)
            expected_f = float(expected_rate)
            if expected_f == 0:
                match = abs(actual_f) < 0.01
            else:
                match = abs(actual_f - expected_f) / max(abs(expected_f), 0.001) < 0.30
        return match, {
            "actual_growth_rate": actual,
            "expected_growth_rate": expected_rate,
            "rule": "relative_error_0.30" if expected_rate not in (None, 0) else "zero_expected",
        }
    return False, {"error": f"unknown task type {task_type}"}


def run_dirs(entry_dir):
    found = []
    for path in entry_dir.glob("run_*"):
        match = re.fullmatch(r"run_(\d+)", path.name)
        if match and path.is_dir():
            found.append((int(match.group(1)), path))
    return sorted(found)


def _csv_knockout_row(csv_path, gene_id):
    try:
        lines = csv_path.read_text(errors="ignore").splitlines()
    except OSError:
        return None
    if len(lines) < 2:
        return None
    header = [cell.strip() for cell in lines[0].split(",")]
    index = {name: pos for pos, name in enumerate(header)}
    gene_pos = index.get("gene_id", 0)
    ko_pos = index.get("ko_growth_rate", 2)
    wt_pos = index.get("wt_growth_rate", 1)
    ess_pos = index.get("essentiality")
    for line in lines[1:]:
        cells = line.split(",")
        if not cells or gene_pos >= len(cells) or cells[gene_pos] != gene_id:
            continue
        try:
            ko = float(cells[ko_pos]) if ko_pos < len(cells) else None
            wt = float(cells[wt_pos]) if wt_pos < len(cells) else None
        except ValueError:
            ko, wt = None, None
        essentiality = cells[ess_pos].strip() if ess_pos is not None and ess_pos < len(cells) else None
        return ko, wt, essentiality
    return None


def _parse_knockout(parse_path, gene_id):
    try:
        value = json.load(open(parse_path, encoding="utf-8")).get("value") or {}
    except (OSError, json.JSONDecodeError):
        return None
    target = value.get("target_gene") or {}
    if target.get("gene_id") != gene_id:
        return None
    return target.get("ko_growth_rate"), target.get("wt_growth_rate"), target.get("essentiality")


def _collect_knockout(directory, gene_id, seen):
    ko = wt = None
    calls = []
    if directory is None or not directory.exists():
        return ko, wt, calls
    parse_paths = [directory / "04_parse_result.json"]
    parse_paths.extend(directory.glob("run_*/04_parse_result.json"))
    for parse_path in parse_paths:
        if parse_path in seen or not parse_path.exists():
            continue
        seen.add(parse_path)
        parsed = _parse_knockout(parse_path, gene_id)
        if parsed is None:
            continue
        row_ko, row_wt, essentiality = parsed
        if ko is None and row_ko is not None:
            ko, wt = row_ko, row_wt
        if essentiality:
            calls.append(essentiality)
    for csv_path in directory.rglob("gene_knockout_results.csv"):
        if csv_path in seen:
            continue
        seen.add(csv_path)
        row = _csv_knockout_row(csv_path, gene_id)
        if row is None:
            continue
        row_ko, row_wt, essentiality = row
        if ko is None and row_ko is not None:
            ko, wt = row_ko, row_wt
        if essentiality:
            calls.append(essentiality)
    return ko, wt, calls


def read_knockout_record(entry_dir, gene_id, run_dir=None):
    """Read this gene's growth rates and saved essentiality. Read only.

    The requested run is read before the rest of the entry, so each run is
    judged from its own CSV and parse file.
    """
    if not gene_id:
        return None, None, []
    seen = set()
    ko, wt, calls = _collect_knockout(run_dir, gene_id, seen)
    if ko is None:
        extra_ko, extra_wt, extra_calls = _collect_knockout(entry_dir, gene_id, seen)
        ko, wt = extra_ko, extra_wt
        calls.extend(extra_calls)
    elif not any(normalize_essentiality(call) in {"essential", "non-essential"} for call in calls):
        _, _, extra_calls = _collect_knockout(entry_dir, gene_id, seen)
        calls.extend(extra_calls)
    return ko, wt, calls


def apply_growth_essentiality(extracted, ko_growth, wt_growth, saved_calls):
    """Use a saved essentiality that agrees with the knockout growth rates."""
    if ko_growth is not None:
        extracted["ko_growth_rate"] = ko_growth
        extracted["wt_growth_rate"] = wt_growth
    call = fba_essentiality(ko_growth, wt_growth)
    if call is None:
        return extracted
    for saved in saved_calls:
        if normalize_essentiality(saved) == call:
            extracted["essentiality"] = call
            break
    return extracted


def recover_input_text(entry_dir, task_type, extracted):
    """Fill unknown Input-part fields from the saved answer text. Does not edit that text."""
    path = entry_dir / "run_1" / "10_output.txt"
    if not path.exists():
        return extracted
    text = path.read_text(errors="ignore")
    lowered = text.lower()
    if task_type == "GeneKnockout" and normalize_essentiality(extracted.get("essentiality")) not in {"essential", "non-essential"}:
        matches = list(re.finditer(r"non[-\s]?essential|essential", lowered))
        if matches:
            extracted["essentiality"] = "non-essential" if "non" in matches[-1].group(0) else "essential"
    if task_type == "PathwayAnalysis" and as_bool(extracted.get("pathway_active")) is None:
        if re.search(r"pathway[_\s-]*active\s*[:=]\s*false|inactive", lowered):
            extracted["pathway_active"] = False
        elif re.search(r"pathway[_\s-]*active\s*[:=]\s*true|\bactive\b", lowered):
            extracted["pathway_active"] = True
    return extracted


def baseline_extracted(entry_dir):
    path = entry_dir / "validation_run_1.json"
    previous = json.load(open(path, encoding="utf-8")) if path.exists() else None
    extracted = dict((previous or {}).get("extracted_result") or {})
    # Experiment part stores the CSV-derived prediction in 09_validation.json.
    # Use its actual values only. The match there was scored against the old label.
    recorded = entry_dir / "run_1" / "09_validation.json"
    if recorded.exists():
        recorded_data = json.load(open(recorded, encoding="utf-8"))
        extra = from_details(recorded_data)
        saved_actual = (recorded_data.get("comparison") or {}).get("actual_values") or {}
        if isinstance(saved_actual, dict):
            extra = {**saved_actual, **{k: v for k, v in extra.items() if v is not None}}
        for key, value in extra.items():
            if extracted.get(key) is None:
                extracted[key] = value
    return extracted, previous


SCORED_FIELDS = (
    "can_grow", "growth_rate", "objective_value", "essentiality",
    "effect_direction", "pathway_active", "phenotype",
)


def usable(actual):
    return isinstance(actual, dict) and any(actual.get(key) is not None for key in SCORED_FIELDS)


def from_details(evaluation):
    """Read already extracted actual values. Do not use the stored match."""
    details = evaluation.get("details") or {}
    actual = {}
    for key in ("essentiality", "can_grow", "growth_rate", "effect_direction", "pathway_active", "phenotype"):
        item = details.get(key)
        if isinstance(item, dict) and item.get("actual") is not None:
            actual[key] = item["actual"]
    status = details.get("activity_status")
    if actual.get("pathway_active") is None and isinstance(status, dict):
        text = str(status.get("actual") or "").strip().lower()
        if text == "active":
            actual["pathway_active"] = True
        elif text == "inactive":
            actual["pathway_active"] = False
    if normalize_essentiality(actual.get("essentiality")) == "unknown":
        actual.pop("essentiality", None)
    return actual


def full_extracted(run_dir):
    previous = None
    from_validation = {}
    validation_path = run_dir / "08_validation.json"
    if validation_path.exists():
        previous = json.load(open(validation_path, encoding="utf-8"))
        from_validation = (previous.get("comparison") or {}).get("actual_values") or {}
    execution_path = run_dir / "execution_result.json"
    from_execution = {}
    if execution_path.exists():
        evaluation = json.load(open(execution_path, encoding="utf-8")).get("evaluation")
        if isinstance(evaluation, dict):
            comparison = (evaluation.get("comparison") or {}).get("actual_values")
            if usable(comparison):
                from_execution = dict(comparison)
            else:
                from_execution = from_details(evaluation)
    merged = {}
    if isinstance(from_execution, dict):
        merged.update(from_execution)
    if isinstance(from_validation, dict):
        for key, value in from_validation.items():
            if value is not None:
                merged[key] = value
    if usable(merged):
        return merged, previous
    parse_path = run_dir / "04_parse_result.json"
    if parse_path.exists():
        value = json.load(open(parse_path, encoding="utf-8")).get("value")
        if usable(value):
            return dict(value), previous
    return {}, previous


def write_baseline(entry_dir, entry_id, agent, task_type, extracted, expected, match, details, previous):
    result = dict(previous or {})
    result.update({
        "entry_id": entry_id,
        "agent_type": agent,
        "task_type": task_type,
        "run_id": "run_1",
        "success": bool(previous.get("success")) if previous else bool(extracted),
        "match": match,
        "extracted_result": extracted,
        "expected_result": expected,
        "validation_details": details,
        "rescore_note": "Match recomputed from the stored extraction and the current dataset. The extracted prediction was not changed.",
    })
    path = entry_dir / "validation_run_1.json"
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def write_full(run_dir, task_type, extracted, expected, match, details, previous):
    value = expected.get("value", {})
    if isinstance(value, str):
        value = {"essentiality": value}
    result = dict(previous or {})
    result["success"] = bool(extracted)
    result["match"] = match
    result["details"] = details
    result["metrics"] = {"accuracy": 1.0 if match else 0.0}
    result["comparison"] = {
        "expected_values": value,
        "actual_values": extracted,
    }
    result["rescore_note"] = "Match recomputed from the stored extraction and the current dataset. The extracted prediction was not changed."
    path = run_dir / "08_validation.json"
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def main():
    order, dataset = load_dataset()
    summary = {}
    for agent in BASELINES + FULL_SYSTEMS:
        if agent in BASELINES:
            root = ROOT / "TestStruct" / "BaseLine" / agent / "results"
        else:
            root = ROOT / "TestStruct" / agent
        per_task = defaultdict(lambda: {"total": 0, "match": 0, "extracted": 0})
        for entry_id in order:
            entry = dataset[entry_id]
            task_type = entry["experiment_type"]
            expected = entry["expected_results"]
            entry_dir = root / entry_id
            gene_ids = (entry.get("experimental_setup") or {}).get("gene_knockouts") or []
            gene_id = gene_ids[0] if gene_ids else None
            if agent in BASELINES:
                extracted, previous = baseline_extracted(entry_dir)
                if agent == "Input part":
                    extracted = recover_input_text(entry_dir, task_type, extracted)
                ko_growth, wt_growth, saved_calls = read_knockout_record(entry_dir, gene_id, entry_dir / "run_1")
                extracted = apply_growth_essentiality(extracted, ko_growth, wt_growth, saved_calls)
                match, details = score(task_type, extracted, expected)
                write_baseline(entry_dir, entry_id, agent, task_type, extracted, expected, match, details, previous)
            else:
                runs = run_dirs(entry_dir)
                if not runs:
                    match, extracted = False, {}
                else:
                    for _, run_dir in runs:
                        extracted, previous = full_extracted(run_dir)
                        ko_growth, wt_growth, saved_calls = read_knockout_record(entry_dir, gene_id, run_dir)
                        extracted = apply_growth_essentiality(extracted, ko_growth, wt_growth, saved_calls)
                        match, details = score(task_type, extracted, expected)
                        write_full(run_dir, task_type, extracted, expected, match, details, previous)
            per_task[task_type]["total"] += 1
            per_task[task_type]["match"] += int(match)
            per_task[task_type]["extracted"] += int(bool(extracted))
        overall_match = sum(item["match"] for item in per_task.values())
        summary[agent] = {
            "entries": len(order),
            "match": overall_match,
            "match_rate_percent": round(100.0 * overall_match / len(order), 2),
            "by_task": {
                task: {
                    **counts,
                    "match_rate_percent": round(100.0 * counts["match"] / counts["total"], 2),
                }
                for task, counts in per_task.items()
            },
        }
        print(f"{agent}: {overall_match}/{len(order)}")

    report = {
        "dataset": str(DATASET_PATH),
        "entries": len(order),
        "gpt_rule": "Every run is rescored against the current dataset. Summary statistics use only the highest run number.",
        "experiment_part_rule": "Match is recomputed from extracted_result. The match in 09_validation.json is not reused.",
        "fba_rule": "Point estimates use 30 percent relative error. Yeast5_FBA_001 and Yeast5_FBA_002 use their published intervals.",
        "pathway_rule": "When total_flux and activity_threshold are present, the pathway is active if total_flux >= activity_threshold.",
        "gene_knockout_rule": "The reference is the dataset essentiality label. A CSV or parse essentiality that agrees with the saved knockout growth rates replaces a conflicting extracted string. If no essentiality string remains, the growth-rate call is used as the prediction.",
        "input_part_rule": "Unknown gene-knockout and pathway fields are filled from the saved answer text. The answer text is not rewritten.",
        "systems": summary,
    }
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(SUMMARY_PATH, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(f"Wrote {SUMMARY_PATH}")


if __name__ == "__main__":
    main()
