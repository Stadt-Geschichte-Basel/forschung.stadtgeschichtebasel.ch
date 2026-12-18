#!/usr/bin/env bash
# Build the research website archive from the export and the production build in the current tree.
# Run it after "npm run populate" and "JEKYLL_ENV=production bundle exec jekyll build".
# The release workflow runs it. See ARCHIVE.md.
# Output: sgb-research-archive.tar.gz and sgb-research-archive.tar.gz.sha256 in the current folder.
# The script checks the archive before it ends. A failed check stops it with a non-zero exit code.
set -euo pipefail

OUT=sgb-research-archive
test -f _site/index.html || { echo "_site/index.html is missing. Build the site first." >&2; exit 1; }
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
cp ARCHIVE.md "$OUT/ARCHIVE.md"

# Original files of all public PDFs. The site only links to them on DaSCH.
python3 - "$OUT" <<'EOF'
import csv
import http.client
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ATTEMPTS = 4
DELAY = float(os.environ.get("ARCHIVE_RETRY_DELAY", "2"))


def fetch(url: str) -> bytes:
    """Downloads a file. Retries transient errors, then stops the archive."""
    request = urllib.request.Request(url, headers={"User-Agent": "archive-builder"})
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            transient = error.code == 429 or error.code >= 500
            if not transient:
                raise SystemExit(f"Download failed ({error.code}): {url}")
        except (urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError):
            pass
        if attempt == ATTEMPTS:
            raise SystemExit(f"Download failed after {ATTEMPTS} attempts: {url}")
        time.sleep(DELAY * 2 ** (attempt - 1))
    raise SystemExit(f"Download failed: {url}")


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
    data = fetch(row["object_location"])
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
  echo "repository: ${GITHUB_REPOSITORY:-$(git config --get remote.origin.url || echo unknown)}"
  echo "release tag: ${RELEASE_TAG:-$(git describe --tags --always)}"
  echo "commit: $(git rev-parse HEAD)"
  echo "CI run: $RUN_INFO"
  echo "created (UTC): $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "tools: Ruby $(ruby -e 'print RUBY_VERSION'), $(bundle --version), Jekyll $(bundle exec jekyll --version | awk '{print $2}'), $(python3 --version), $(uv --version 2>/dev/null || echo 'uv not installed')"
  echo "upstream sources: DaSCH project 0856 (https://app.dasch.swiss/project/OVf9fHCnT5qRzQc0ZRW_TQ/data); DSP-API https://api.dasch.swiss; original files https://ingest.dasch.swiss"
} > "$OUT/PROVENANCE.txt"

SUM=$(command -v sha256sum || echo "shasum -a 256")
(cd "$OUT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 $SUM > SHA256SUMS)
COPYFILE_DISABLE=1 tar -czf "$OUT.tar.gz" "$OUT"
$SUM "$OUT.tar.gz" > "$OUT.tar.gz.sha256"

# Check the finished archive: the external checksum, the unpacked files and the internal checksums.
$SUM -c "$OUT.tar.gz.sha256"
CHECK=$(mktemp -d)
trap 'rm -rf "$CHECK"' EXIT
tar -xzf "$OUT.tar.gz" -C "$CHECK"
(cd "$CHECK/$OUT" && $SUM -c SHA256SUMS > /dev/null)
for required in ARCHIVE.md PROVENANCE.txt SHA256SUMS _site/index.html _data/sgb-metadata-csv.csv objects/manifests; do
  test -e "$CHECK/$OUT/$required" || { echo "Missing in the archive: $required" >&2; exit 1; }
done
# Same guard as the CI job "Check item pages": Jekyll exits with 0 when the export is missing.
test -n "$(find "$CHECK/$OUT/_site/items" -name '*.html' 2>/dev/null | head -1)" || { echo "Missing in the archive: item pages in _site/items" >&2; exit 1; }
echo "Wrote and checked $OUT.tar.gz"
