# Archive and rebuild guide

This guide explains how to preserve, rebuild and inspect the final site without access to DaSCH.
DaSCH project 0856 is the authoritative data source.
This repository holds the software only.

## Contents

- [What the archives contain](#what-the-archives-contain)
- [Create the data archive](#create-the-data-archive)
- [Rebuild from a preserved copy](#rebuild-from-a-preserved-copy)
- [Serve a preserved site](#serve-a-preserved-site)
- [What still depends on DaSCH](#what-still-depends-on-dasch)
- [Final rebuild before the archive](#final-rebuild-before-the-archive)
- [Deploy workflow and artifacts](#deploy-workflow-and-artifacts)
- [What was tested](#what-was-tested)

## What the archives contain

### Source archive

The source archive is the Git tag of the software release.
Zenodo archives this tag.
It contains these files:

- Jekyll templates, layouts, includes, plugins, styles and scripts.
- Site configuration and page text (`_config.yml`, `pages/`, `_data/config-*.csv`, `_data/translations.yml`, `_data/theme.yml`).
- The DaSCH export script `.github/workflows/process_data.py`, its tests and its test fixtures.
- The GitHub Actions workflows.
- The lock files `Gemfile.lock`, `uv.lock` and `package-lock.json`.
- The documentation, including this file.

The source archive does not contain these files:

- The generated exports `_data/sgb-metadata-csv.csv` and `_data/sgb-metadata-json.json`.
- The IIIF manifests in `objects/manifests/`.
- The PDF thumbnails in `objects/thumbs/`.
- The rendered site `_site/`.
- Installed packages (`vendor/`, `node_modules/`, `.venv/`).
- Images and original files. They stay on DaSCH.

The lock files pin all versions.
They do not contain the packages.
`bundle install` downloads the gems from rubygems.org.

### Data archive

The data archive is complete. It holds the whole rendered site, all generated data and all public PDF files.
The release workflow builds it in CI, only when a release is published.
Do not build it on a local machine. A local build can differ from the defined software state (Ruby, gems, Python).
The workflow attaches it to the GitHub release of the same tag, as the separate file `sgb-data-archive.tar.gz` with a `.sha256` file.
The Git tag and its source zip stay source-only.
Zenodo archives only the source zip of a GitHub release. It does not archive release assets.
Thus also deposit the data archive on Zenodo, or accept that GitHub alone keeps it.
Link both records to each other.

The data archive has this layout:

```text
sgb-data-archive/
  PROVENANCE.txt            source commit, deploy run, creation time, DaSCH project
  SHA256SUMS                checksums of all other files
  _data/
    sgb-metadata-csv.csv    export, one row per record
    sgb-metadata-json.json  same export as JSON
  objects/
    manifests/*.json        IIIF manifests, one per parent record
    thumbs/*.jpg            first page of each public PDF (page 1, 800 px)
    pdf/<objectid>.pdf      original of each public PDF, from DaSCH
  _site/                    complete rendered site (artifact github-pages)
```

The minimum file set to rebuild the site is:

1. The source archive (it includes `Gemfile.lock`).
2. `_data/sgb-metadata-csv.csv` and `_data/sgb-metadata-json.json`.
3. `objects/manifests/` (without it, the manifest links return 404).
4. `objects/thumbs/` (without it, the PDF previews are missing).

The minimum to inspect the site is `_site/` alone.
The PDF originals are not part of the site. The site links to them on DaSCH.
Without `objects/pdf/`, the PDF links stop working when DaSCH closes.

### Rule for in-copyright media

Do not add snapshots of in-copyright images to any archive.
Records of in-copyright images that are metadata-only on DaSCH keep the placeholder `assets/img/placeholder.svg`.
Do not replace the placeholder with a snapshot.

`objects/thumbs/` holds page-1 renders of PDFs that anonymous users may download from DaSCH.
It holds no image from `iiif.dasch.swiss`.
The archive keeps all of them, also the four of PDFs with the rights statement `InC` ("In Copyright, Stadt.Geschichte.Basel").
The project owns the rights of these four. Remove them if this changes.
`objects/pdf/` holds only PDFs with a public `object_location`.
It holds no file that DaSCH withholds from anonymous users.

## Create the data archive

The workflow `.github/workflows/release.yml` creates the data archive.
It runs only when a GitHub release is published, or when you start it by hand with a release tag.
Normal pushes and pull requests create no data archive.
The workflow checks out the release tag, runs the export, builds the site with `JEKYLL_ENV=production`, and runs `.github/scripts/make_data_archive.sh`.
Then it attaches `sgb-data-archive.tar.gz` and `sgb-data-archive.tar.gz.sha256` to the release.

The archive comes from this CI run, not from a local build.
`PROVENANCE.txt` in the archive names the run and the commit.
The export fails closed. If DaSCH is not available, the workflow stops and attaches nothing.
Thus publish the release before the DaSCH project closes.

The release workflow builds its own site. It does not reuse the artifacts of the deploy workflow, which expire after one day.
Publish the release after the final deploy, so that the archive and the live site hold the same data.

To build the archive by hand, run the export and the production build first. Then run the script from the repository root:

```bash
npm run populate
JEKYLL_ENV=production bundle exec jekyll build
bash .github/scripts/make_data_archive.sh
```

The script needs Python 3 (standard library only), `git` and `sha256sum` or `shasum`.
Compare the number of files in `objects/thumbs/` and `objects/pdf/` with the PDF rows of the CSV.
The script prints both numbers.

Check the archive in the folder that holds `sgb-data-archive.tar.gz`, after the copy to its final place:

```bash
mkdir check && tar -xzf sgb-data-archive.tar.gz -C check
(cd check/sgb-data-archive && (sha256sum -c SHA256SUMS 2>/dev/null || shasum -a 256 -c SHA256SUMS) | grep -v ': OK')
```

The second command must print nothing.

## Rebuild from a preserved copy

A rebuild needs no access to DaSCH.
It needs Ruby and Bundler only.
Python, uv and Node are not needed to rebuild.
They are needed only to run the export again, the tests and the format checks.

Tested versions:

| Tool    | Version                                                                |
| ------- | ---------------------------------------------------------------------- |
| Ruby    | 3.3.14 (`.ruby-version`)                                               |
| Bundler | 2.5.22 (`BUNDLED WITH` in `Gemfile.lock`)                              |
| Jekyll  | 4.4.1 (`Gemfile.lock`)                                                 |
| Python  | 3.13 (`.python-version`; 3.13.15 tested)                               |
| uv      | 0.13.15                                                                |
| Node.js | 22 in CI; 26.15.0 tested locally. Prettier 3.9.4 (`package-lock.json`) |

The Ruby container image `ruby:3.3.14` was tested on `aarch64` and `x86_64`.
The lock file lists the platforms `ruby`, `x86_64-linux`, `aarch64-linux`, `arm64-darwin` and `x86_64-darwin`.

Steps:

```bash
# 1. Unpack the source archive and the data archive.
unzip source-archive.zip -d source        # the folder name inside varies
tar -xzf sgb-data-archive.tar.gz
cd source/<folder>

# 2. Copy the data into the source tree.
cp -R ../../sgb-data-archive/_data/. _data/
cp -R ../../sgb-data-archive/objects/manifests ../../sgb-data-archive/objects/thumbs objects/

# 3. Build with Docker.
docker run --rm -e JEKYLL_ENV=production -v "$PWD":/srv -w /srv ruby:3.3.14 sh -c \
  'bundle config set --local frozen true && bundle config set --local path vendor/bundle && bundle install && bundle exec jekyll build'
```

Without Docker, install Ruby 3.3.14 and Bundler 2.5.22.
Then run:

```bash
bundle config set --local frozen true
bundle config set --local path vendor/bundle
bundle install
JEKYLL_ENV=production bundle exec jekyll build
```

The result is in `_site/`.
Compare it with the preserved copy:

```bash
diff -rq _site ../../sgb-data-archive/_site
```

Only `sitemap.xml` differs (the `lastmod` dates).

If rubygems.org no longer serves a gem, use the preserved `_site/` instead.
You can also run `bundle cache --all-platforms` before the final archive.
It writes 83 gems (115 MB) to `vendor/cache/`.
Add this folder to the data archive only if you need it.

### Build without any data

A source tree without exports builds, but the site has no item pages.
Jekyll exits with code 0 and logs `Error cb_page_gen`.
To build a small sample site, write the export from the test fixtures:

```bash
uv run tests/fixture_export.py
```

The command stops when an export exists.
It never overwrites real data unless you pass `--force`.
CI uses this command.

## Serve a preserved site

The preserved `_site/` is static.
Any web server can serve it:

```bash
cd sgb-data-archive/_site
python3 -m http.server 8000
```

Open `http://127.0.0.1:8000/`.

The site was built with an empty `baseurl`.
All internal links start with `/`.
Serve the folder from the root of a host, not from a sub-folder.
For a sub-folder, rebuild with `bundle exec jekyll build --baseurl "/sub-folder"`.

Canonical links, citation links and the `id` of each IIIF manifest still name `https://forschung.stadtgeschichtebasel.ch`.
A local copy does not change them.

## What still depends on DaSCH

After the project ends, these resources still depend on DaSCH:

| Resource                                                             | Host                 | Effect when DaSCH is gone                      |
| -------------------------------------------------------------------- | -------------------- | ---------------------------------------------- |
| Small images and thumbnails of images (`image_small`, `image_thumb`) | `iiif.dasch.swiss`   | Images do not load                             |
| IIIF image URLs inside the manifests                                 | `iiif.dasch.swiss`   | The viewer shows no image                      |
| Original files (`object_location`)                                   | `ingest.dasch.swiss` | Download links fail                            |
| ARK links (`ark`, `ark_version`)                                     | `ark.dasch.swiss`    | Persistent links do not resolve                |
| A new export (`npm run populate`)                                    | `api.dasch.swiss`    | The export stops. It never writes partial data |

These resources do not depend on DaSCH:

- The rendered pages in `_site/`.
- The metadata in the CSV and JSON exports.
- The manifest files themselves (their image links still point to DaSCH).
- The PDF thumbnails, which the export renders locally.
- The placeholder image, the icons, the styles and the scripts.

Maps need external tile servers.
Links to other sites (for example doi.org, Wikidata or the HLS) also need those sites.

## Final rebuild before the archive

Rebuild the site after the DaSCH Figures references are updated.
The exports hold the references as they were at the last export.

1. Update the Figures references in DaSCH (see the comment in issue #279 and sgb-figures#33).
2. Start the deploy workflow on `main`. It runs the export and the production build.
3. Wait for the deploy run to finish.
4. Publish the release for the tag. The release workflow builds the data archive and attaches it.
5. Check the archive as described above.
6. Deposit the data archive on Zenodo as well, if a second DOI is wanted. Link it to the software release.

Do not build the data archive from an older export.

## Deploy workflow and artifacts

The workflow `.github/workflows/jekyll.yml` does not need the exports in Git.
The job `data-processing` runs the export on every push to `main`.
It uploads the artifacts `sgb-metadata-csv`, `sgb-metadata-json` and `objects`.
The job `build` downloads them and builds the site.
It uploads the rendered site as the artifact `github-pages`.

The artifacts only pass data between the jobs. The workflow keeps them for one day.
The data archive is not made from them. The release workflow makes it (see "Create the data archive").

The pull request check (`ci.yml`) builds the site from the fixture export.
It fails when the build has no item pages.

## What was tested

On 15 December 2026, these checks ran on a clean copy of the source tree (Git `HEAD` plus the working-tree changes, without exports):

- The Docker rebuild steps above, word for word, on `ruby:3.3.14` for `aarch64` and `x86_64` (frozen lock file). Both builds exit with code 0 and write 1323 item pages. The lock file stayed unchanged.
- `JEKYLL_ENV=production bundle exec jekyll build` without exports. It exits with code 0 and builds no item pages.
- The same build after `uv run tests/fixture_export.py`. It builds 9 item pages.
- A build with the full export (2862 records, 853 manifests, 217 thumbnails). It writes 1323 item pages.
- An earlier version of the data archive script built the archive from a local build. A rebuild from it matched the preserved `_site/` except for `sitemap.xml`.
- `python3 -m http.server` on the preserved `_site/`. The home page, the browse page, an item page, a manifest, a style sheet and a thumbnail returned status 200. A removed thumbnail returned 404.

Not tested: the release workflow on GitHub, and the CI workflow changes on GitHub. On 15 December 2026, a local run of the archive script made a 929 MB file (the PDF originals are 882 MB of it). GitHub allows 2 GiB for each release asset.
