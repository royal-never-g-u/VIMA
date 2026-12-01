#!/usr/bin/env python3
"""Summarize CeCaFDB download completeness from the manifest."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_CSV = ROOT / "data" / "processed" / "cecafdb_download_manifest.csv"
SUMMARY_CSV = ROOT / "data" / "processed" / "cecafdb_organism_summary.csv"
METADATA_JSON = ROOT / "data" / "processed" / "cecafdb_download_metadata.json"


def main() -> None:
    with MANIFEST_CSV.open(newline="") as f:
        rows = list(csv.DictReader(f))

    by_organism = defaultdict(list)
    missing = []
    total_bytes = 0
    for row in rows:
        path = ROOT / row["local_path"]
        exists = path.exists()
        size = path.stat().st_size if exists else 0
        total_bytes += size
        row["downloaded"] = str(exists).lower()
        row["file_size_bytes"] = size
        by_organism[row["organism"]].append(row)
        if not exists:
            missing.append(row)

    summary_rows = []
    for organism, organism_rows in sorted(by_organism.items()):
        downloaded = sum(1 for row in organism_rows if row["downloaded"] == "true")
        summary_rows.append(
            {
                "organism": organism,
                "manifest_file_count": len(organism_rows),
                "downloaded_file_count": downloaded,
                "reference_count": len({row["reference"] for row in organism_rows}),
                "total_file_size_bytes": sum(int(row["file_size_bytes"]) for row in organism_rows),
            }
        )

    with SUMMARY_CSV.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0]))
        writer.writeheader()
        writer.writerows(summary_rows)

    metadata = {
        "dataset": "CeCaFDB full public download set",
        "source_url": "http://www.cecafdb.org/download_action",
        "download_page_snapshot": "data/raw/cecafdb_download.html",
        "raw_files_directory": "data/raw/download_files",
        "manifest_file_count": len(rows),
        "downloaded_file_count": len(rows) - len(missing),
        "missing_file_count": len(missing),
        "organism_count": len(by_organism),
        "total_file_size_bytes": total_bytes,
        "files_by_organism": dict(sorted(Counter(row["organism"] for row in rows).items())),
        "note": "Raw files are the legacy CeCaFDB .xls files linked from the public Download page. Further normalization requires reading legacy Excel .xls workbooks.",
    }
    METADATA_JSON.write_text(json.dumps(metadata, indent=2) + "\n")

    print(f"Wrote {SUMMARY_CSV}")
    print(f"Wrote {METADATA_JSON}")
    print(f"Downloaded {metadata['downloaded_file_count']}/{metadata['manifest_file_count']} files")
    print(f"Organisms: {metadata['organism_count']}")


if __name__ == "__main__":
    main()
