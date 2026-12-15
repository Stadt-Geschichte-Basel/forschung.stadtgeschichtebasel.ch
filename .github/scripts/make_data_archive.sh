#!/usr/bin/env bash
# Build the data archive from the export and the production build in the current tree.
# Run it after "npm run populate" and "JEKYLL_ENV=production bundle exec jekyll build".
# The release workflow runs it. See ARCHIVE.md.
# Output: sgb-data-archive.tar.gz and sgb-data-archive.tar.gz.sha256 in the current folder.
set -euo pipefail

OUT=sgb-data-archive
rm -rf "$OUT" "$OUT.tar.gz" "$OUT.tar.gz.sha256"
mkdir -p "$OUT/_data" "$OUT/objects"

cp _data/sgb-metadata-csv.csv _data/sgb-metadata-json.json "$OUT/_data/"
cp -R objects/manifests "$OUT/objects/"
# The export creates objects/thumbs only after the first PDF thumbnail.
mkdir -p "$OUT/objects/thumbs"
if [ -d objects/thumbs ]; then
  cp -R objects/thumbs/. "$OUT/objects/thumbs/"
fi
cp -R _site "$OUT/_site"

# Original files of all public PDFs. The site only links to them on DaSCH.
python3 - "$OUT" <<'EOF'
import csv
import sys
import urllib.request
from pathlib import Path

out = Path(sys.argv[1])
target = out / "objects" / "pdf"
target.mkdir(parents=True, exist_ok=True)
with open(out / "_data" / "sgb-metadata-csv.csv", encoding="utf-8", newline="") as handle:
    rows = [
        row
        for row in csv.DictReader(handle)
        if row["format"] == "application/pdf" and row["object_location"]
    ]
missing = [
    row["objectid"]
    for row in rows
    if not row["image_thumb"].startswith("objects/thumbs/")
    or not (out / row["image_thumb"]).is_file()
]
if missing:
    raise SystemExit(f"PDFs without a preview in the archive: {', '.join(missing)}")
for row in rows:
    data = urllib.request.urlopen(row["object_location"], timeout=120).read()
    if not data.startswith(b"%PDF"):
        raise SystemExit(f"Not a PDF: {row['objectid']}")
    (target / f"{row['objectid']}.pdf").write_bytes(data)
thumbs = len(list((out / "objects" / "thumbs").glob("*.jpg")))
print(f"Saved {len(rows)} PDFs, {thumbs} thumbnails")
EOF

if [ -n "${GITHUB_RUN_ID:-}" ]; then
  RUN_INFO="${GITHUB_SERVER_URL}/${GITHUB_REPOSITORY}/actions/runs/${GITHUB_RUN_ID}"
else
  RUN_INFO="local build"
fi
{
  echo "source commit: $(git rev-parse HEAD)"
  echo "workflow run: $RUN_INFO"
  echo "created: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "DaSCH project: 0856"
} > "$OUT/PROVENANCE.txt"

SUM=$(command -v sha256sum || echo "shasum -a 256")
(cd "$OUT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 $SUM > SHA256SUMS)
COPYFILE_DISABLE=1 tar -czf "$OUT.tar.gz" "$OUT"
$SUM "$OUT.tar.gz" > "$OUT.tar.gz.sha256"
echo "Wrote $OUT.tar.gz"
