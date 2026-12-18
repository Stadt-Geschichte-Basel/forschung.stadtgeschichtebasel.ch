"""Write a small sample export from the offline test fixtures.

The real exports are generated production data and are not in Git. A clean
checkout has no `_data/sgb-metadata-*` files, and Jekyll then builds a site
without item pages. This script writes the same files from the fixtures in
tests/fixtures/, so a build can run without access to DaSCH.

Run: uv run tests/fixture_export.py

The script writes to the paths of process_data.py (CSV_PATH, JSON_PATH,
MANIFESTS_DIR). It stops if a target file exists, so it never overwrites a
real export. Use --force to overwrite.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

FIXTURES = Path(__file__).parent / "fixtures"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".github" / "workflows"))

import process_data as p  # noqa: E402


def write_fixture_export(csv_path: str, json_path: str, manifests_dir: str) -> int:
    """Writes the export files from the fixtures and returns the record count."""
    resources: list[dict[str, Any]] = json.loads(
        (FIXTURES / "dsp_resources.json").read_text(encoding="utf-8")
    )
    labels: dict[str, str] = json.loads(
        (FIXTURES / "dsp_list_labels.json").read_text(encoding="utf-8")
    )
    parents = [r for r in resources if r["@type"] == f"{p.DSP_ONTOLOGY_NAME}:Parent"]
    children = [r for r in resources if r not in parents]
    records, manifests = p.build_records(parents, children, labels)
    p.save_manifests(manifests, manifests_dir)
    p.save_to_files([p.normalize_record(r) for r in records], csv_path, json_path)
    return len(records)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Write a sample export from the offline test fixtures."
    )
    parser.add_argument("--force", action="store_true", help="overwrite existing files")
    args = parser.parse_args()
    targets = (p.CSV_PATH, p.JSON_PATH, p.MANIFESTS_DIR)
    existing = [path for path in targets if Path(path).exists()]
    if existing and not args.force:
        sys.exit(f"Refusing to overwrite {existing}. Use --force.")
    count = write_fixture_export(p.CSV_PATH, p.JSON_PATH, p.MANIFESTS_DIR)
    print(f"Wrote {count} fixture records to {p.CSV_PATH} and {p.JSON_PATH}")


if __name__ == "__main__":
    main()
