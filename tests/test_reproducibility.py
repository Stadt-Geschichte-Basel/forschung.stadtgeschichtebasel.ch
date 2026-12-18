"""Tests for the rebuild path of a preserved source tree.

They check that the fixture export runs offline, and that the source tree
keeps the files a rebuild needs while the generated exports stay out of Git.
"""

import csv
import shutil
import subprocess
from pathlib import Path

import pytest
from fixture_export import write_fixture_export

ROOT = Path(__file__).resolve().parents[1]


def test_fixture_export_runs_offline(tmp_path: Path) -> None:
    csv_path = tmp_path / "export.csv"
    count = write_fixture_export(
        str(csv_path), str(tmp_path / "export.json"), str(tmp_path / "manifests")
    )
    with csv_path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert count == len(rows) > 0
    assert all(row["objectid"] for row in rows)
    assert (tmp_path / "export.json").exists()


def test_lockfiles_are_committed() -> None:
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    for name in ("Gemfile.lock", "uv.lock", "package-lock.json"):
        assert (ROOT / name).exists()
        assert name not in ignored
    assert (ROOT / ".ruby-version").read_text(encoding="utf-8").strip()


def test_generated_exports_are_not_tracked() -> None:
    if not shutil.which("git") or not (ROOT / ".git").exists():
        pytest.skip("not a Git checkout")
    result = subprocess.run(
        [
            "git",
            "ls-files",
            "_data/sgb-metadata-*",
            "objects/thumbs",
            "objects/manifests",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == ""
