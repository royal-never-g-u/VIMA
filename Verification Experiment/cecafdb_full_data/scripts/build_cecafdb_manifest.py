#!/usr/bin/env python3
"""Build a download manifest from the legacy CeCaFDB download page."""

from __future__ import annotations

import csv
import html
import re
from pathlib import Path
from urllib.parse import urljoin


ROOT = Path(__file__).resolve().parents[1]
DOWNLOAD_HTML = ROOT / "data" / "raw" / "cecafdb_download.html"
RAW_FILES_DIR = ROOT / "data" / "raw" / "download_files"
MANIFEST_CSV = ROOT / "data" / "processed" / "cecafdb_download_manifest.csv"
CURL_CONFIG = ROOT / "data" / "raw" / "download_cecafdb_files.curl"
BASE_URL = "http://www.cecafdb.org/download_action"


def clean_html_text(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def sanitize(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9]+", "_", value.strip())
    value = re.sub(r"_+", "_", value).strip("_")
    return value[:80] or "unknown"


def main() -> None:
    if not DOWNLOAD_HTML.exists():
        raise FileNotFoundError(f"Missing download page: {DOWNLOAD_HTML}")

    source = DOWNLOAD_HTML.read_text(encoding="utf-8", errors="ignore")
    block_pattern = re.compile(
        r"<tr>\s*<td>(?P<organism>[^<]+)</td>\s*<td\s+colspan=\"2\">\s*<ul>(?P<block>.*?)</ul>",
        flags=re.DOTALL | re.IGNORECASE,
    )
    item_pattern = re.compile(
        r"<li[^>]*>(?P<reference>.*?)</li>.*?<a\s+href=\"(?P<href>[^\"]+\.xls)\"",
        flags=re.DOTALL | re.IGNORECASE,
    )

    rows = []
    seen = set()
    for block_match in block_pattern.finditer(source):
        organism = clean_html_text(block_match.group("organism"))
        block = block_match.group("block")
        for item_match in item_pattern.finditer(block):
            reference = clean_html_text(item_match.group("reference"))
            href = html.unescape(item_match.group("href"))
            url = urljoin(BASE_URL, href)
            source_filename = Path(href).name
            key = (organism, reference, url)
            if key in seen:
                continue
            seen.add(key)
            local_filename = f"{sanitize(organism)}__{source_filename}"
            rows.append(
                {
                    "organism": organism,
                    "reference": reference,
                    "url": url,
                    "source_filename": source_filename,
                    "local_filename": local_filename,
                    "local_path": str(Path("data/raw/download_files") / local_filename),
                }
            )

    if not rows:
        raise RuntimeError("No CeCaFDB download links were parsed.")

    RAW_FILES_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_CSV.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST_CSV.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    with CURL_CONFIG.open("w") as f:
        f.write("location\n")
        f.write("fail\n")
        f.write("retry = 3\n")
        f.write("retry-delay = 2\n")
        for row in rows:
            output_path = RAW_FILES_DIR / row["local_filename"]
            f.write(f"url = \"{row['url']}\"\n")
            f.write(f"output = \"{output_path}\"\n")

    organisms = sorted({row["organism"] for row in rows})
    print(f"Wrote {MANIFEST_CSV} ({len(rows)} files, {len(organisms)} organisms)")
    print(f"Wrote {CURL_CONFIG}")
    print("Organisms:")
    for organism in organisms:
        print(f"- {organism}")


if __name__ == "__main__":
    main()
