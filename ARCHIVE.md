# Archive and rebuild guide

This guide explains how to preserve, rebuild and inspect the final site without access to DaSCH.
DaSCH project 0856 is the authoritative data source.
This repository holds the software only.

## Contents

- [What the archives contain](#what-the-archives-contain)
- [Create the website archive](#create-the-website-archive)
- [Verify the website archive](#verify-the-website-archive)
- [Rebuild from preserved inputs](#rebuild-from-preserved-inputs)
- [Serve a preserved site](#serve-a-preserved-site)
- [What still depends on DaSCH](#what-still-depends-on-dasch)
- [Zenodo and long-term deposit](#zenodo-and-long-term-deposit)
- [Data state](#data-state)
- [Final release](#final-release)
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

### Website archive

The website archive is complete. It holds the whole rendered site, all generated data and all public PDF files.
The release workflow builds it in CI, only when a final release is published. It skips a pre-release.
Do not build it on a local machine. A local build can differ from the defined software state (Ruby, gems, Python).
The workflow attaches it to the GitHub release of the same tag, as the file `sgb-research-archive.tar.gz` with the checksum file `sgb-research-archive.tar.gz.sha256`.
The Git tag and its source zip stay source-only.
Zenodo archives only the source zip of a GitHub release. It does not archive release assets.
See [Zenodo and long-term deposit](#zenodo-and-long-term-deposit) for the plan for the website archive.

The website archive has this layout:

```text
sgb-research-archive/
  ARCHIVE.md                this guide
  PROVENANCE.txt            repository, release tag, commit, CI run, creation time (UTC), tools, upstream sources
  SHA256SUMS                checksums of all other files
  _data/
    sgb-metadata-csv.csv    export, one row per record
    sgb-metadata-json.json  same export as JSON
  objects/
    manifests/*.json        IIIF manifests, one per parent record
    thumbs/*.jpg            first page of each public PDF (page 1, 800 px)
    pdf/<objectid>.pdf      original of each public PDF, from DaSCH
  _site/                    complete rendered site
```

The folders `_data/` and `objects/` have the same names as in the source tree. Thus you can copy them into a source tree to rebuild.

The minimum file set to rebuild the site is:

1. The source archive of the tag in `PROVENANCE.txt` (it includes `Gemfile.lock`).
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

## Create the website archive

The workflow `.github/workflows/release.yml` creates the website archive.
It runs only when a GitHub release is published, and not for a pre-release.
It has no manual trigger. Normal pushes and pull requests create no website archive.
The workflow checks out the release tag, runs the export with the locked Python packages (`uv.lock`), builds the site with the locked gems (`Gemfile.lock`) and `JEKYLL_ENV=production`, and runs `.github/scripts/make_archive.sh`.
The script checks the archive before it ends. Then the workflow attaches `sgb-research-archive.tar.gz` and `sgb-research-archive.tar.gz.sha256` to the release.

The archive comes from this CI run, not from a local build.
`PROVENANCE.txt` in the archive names the run and the commit.
The export fails closed. If DaSCH is not available, the workflow stops and attaches nothing.
Thus publish the release before the DaSCH project closes.

To repeat a failed run, use "Re-run all jobs" on the workflow run in the Actions tab.
The upload replaces files of the same name.
Publish the final release as a release, not as a pre-release. Changing a pre-release to a release does not start the workflow.

The release workflow builds its own site. It does not reuse the artifacts of the deploy workflow, which expire after one day.
Publish the release after the final deploy, so that the archive and the live site hold the same data.

To test the script by hand, run the export and the production build first. Then run the script from the repository root:

```bash
npm run populate
JEKYLL_ENV=production bundle exec jekyll build
bash .github/scripts/make_archive.sh
```

The script needs Python 3 (standard library only), `git`, Ruby with Bundler, `uv`, and `sha256sum` or `shasum`.
It stops if a public PDF has no thumbnail in the archive, if a download is not a PDF, or if a check fails.
It prints the number of PDFs and thumbnails at the end.

## Verify the website archive

The script runs these checks. You can repeat them in the folder that holds the archive, after the copy to its final place:

```bash
shasum -a 256 -c sgb-research-archive.tar.gz.sha256
mkdir check && tar -xzf sgb-research-archive.tar.gz -C check
(cd check/sgb-research-archive && shasum -a 256 -c SHA256SUMS | grep -v ': OK')
```

The first command must print `OK`. The last command must print nothing.
On Linux, use `sha256sum` instead of `shasum -a 256`.

## Rebuild from preserved inputs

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
# 1. Unpack the source archive (the tag in PROVENANCE.txt) and the website archive.
unzip source-archive.zip -d source        # the folder name inside varies
tar -xzf sgb-research-archive.tar.gz
cd source/<folder>

# 2. Copy the data into the source tree.
cp -R ../../sgb-research-archive/_data/. _data/
cp -R ../../sgb-research-archive/objects/manifests ../../sgb-research-archive/objects/thumbs objects/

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
diff -rq _site ../../sgb-research-archive/_site
```

In a rebuild on the same day, only `sitemap.xml` differs (the `lastmod` dates).
A rebuild on another day also differs in the build date: the page comments, the generated citations and `assets/data/collection-info.json` hold it.

If rubygems.org no longer serves a gem, use the preserved `_site/` instead.
You can also run `bundle cache --all-platforms` before the final archive.
It writes 83 gems (115 MB) to `vendor/cache/`.
This folder is not part of the website archive. Keep it with the source archive if you need it.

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
cd sgb-research-archive/_site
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

## Zenodo and long-term deposit

The GitHub–Zenodo integration archives the tagged source and keeps its DOIs. This guide does not change it.
The website archive and its `.sha256` file stay attached to the GitHub release.
At project closure, the project team deposits the three website archives and their three `.sha256` files by hand in ONE collective Zenodo record.
The proposed title is "Stadt.Geschichte.Basel – Website Archives (2026)".
The record has one DOI. No website archive has its own DOI.
The project uses no Zenodo API automation and stores no Zenodo credentials in GitHub Actions.
The DOI of the collective record does not exist yet.
The decision is in [issue 213](https://github.com/Stadt-Geschichte-Basel/stadtgeschichtebasel.ch/issues/213#issuecomment-7763428466).
The three website archives are `sgb-portal-archive.tar.gz` (portal), `sgb-documentation-archive.tar.gz` (documentation) and `sgb-research-archive.tar.gz` (this repository).

## Data state

This section describes the export of 18 December 2026.
The source is the live `assets/data/metadata.csv` after the deploy of commit `1c3f6ae`.

| Item                                                 | Count |
| ---------------------------------------------------- | ----- |
| Records                                              | 2862  |
| Parent records                                       | 1323  |
| Child records                                        | 1539  |
| Parent records with a IIIF manifest                  | 853   |
| Child records with a public file (`object_location`) | 1241  |
| Child records without a public file                  | 298   |
| Records with `ark` and `ark_version`                 | 2862  |

Known exceptions:

- 298 child records have an empty `object_location`. They show the placeholder image and have no file link. 296 of them have the rights statement `InC` or `InC-RUU`. Two have an open license but no public file: `m19640` (Public Domain Mark) and `m38098` (CC BY-SA 4.0).
- The Figures references in `relation` are the values at the time of the export. Issue sgb-figures#33 updates them in DaSCH before the final release.
- The counts describe the export only. This repository does not check the export for completeness against DaSCH.

ARK check: on 18 December 2026, the project ARK and nine item ARKs (`ark` and `ark_version`) redirected to DaSCH (HTTP 302).

## Final release

Rebuild the site after the DaSCH Figures references are updated.
The exports hold the references as they were at the last export.

1. Update the Figures references in DaSCH (see the comment in issue #279 and sgb-figures#33).
2. Start the deploy workflow on `main`. It runs the export and the production build.
3. Wait for the deploy run to finish.
4. Compare the counts in [Data state](#data-state) with the new `assets/data/metadata.csv`. Update the counts, the date and the commit.
5. Set the release date in `date-released` of `CITATION.cff` and in the v1.0.0 heading of `CHANGELOG.md`. Merge these changes to `main`.
6. Create the signed tag `v1.0.0` on the merge commit.
7. Publish the release for the tag (not as a pre-release). The release workflow builds the website archive and attaches it.
8. Check the archive as described in [Verify the website archive](#verify-the-website-archive).
9. Record the Zenodo version DOI and the SWHID of the tag in `README.md` and in issue #284.
10. At project closure, deposit the archive in the collective Zenodo record (see [Zenodo and long-term deposit](#zenodo-and-long-term-deposit)).

Do not build the website archive from an older export.

## Deploy workflow and artifacts

The workflow `.github/workflows/jekyll.yml` does not need the exports in Git.
The job `data-processing` runs the export on every push to `main`.
It uploads the artifacts `sgb-metadata-csv`, `sgb-metadata-json` and `objects`.
The job `build` downloads them and builds the site.
It uploads the rendered site as the artifact `github-pages`.

The artifacts only pass data between the jobs. The workflow keeps them for one day.
The website archive is not made from them. The release workflow makes it (see "Create the website archive").

The pull request check (`ci.yml`) builds the site from the fixture export.
It fails when the build has no item pages.

## What was tested

Date: 16 December 2026. Computer: macOS, Apple silicon. Container: `ruby:3.3.14` on `aarch64`.

Tested locally:

- The archive script in the container, with the real export (2862 records) and a production build with the frozen lock file. It wrote a 928 MB archive with 217 PDFs and 217 thumbnails. It printed "Wrote and checked".
- The external checksum, the unpacked archive and the 5466 internal checksums. All were OK.
- `ARCHIVE.md` in the archive is identical to the file in the repository.
- Failure handling: the script stops with exit code 1 when `_site/index.html` is missing. A changed file in the unpacked archive fails `SHA256SUMS`. A changed archive fails the `.sha256` file.
- `python3 -m http.server` on the unpacked `_site/`: the home page, the browse page, an item page, a manifest and a thumbnail returned status 200. A thumbnail that does not exist returned 404.
- The rebuild steps above on `ruby:3.3.14`, from a clean copy of the committed source plus `_data/`, `objects/manifests/` and `objects/thumbs/` of the archive. The build exited with code 0. Only `sitemap.xml` differed from the preserved `_site/` (the `lastmod` dates). The rebuild ran on the same day as the archive.
- `uv run pytest` (59 tests) and `npm run check`. Both passed.
- The workflow file with `actionlint`. It reported no problem.
- Earlier tests (15 December 2026): the Docker rebuild on `aarch64` and `x86_64` (1323 item pages with the full export), the build without export (no item pages) and the build with the fixture export (9 item pages).

Not tested:

- The release workflow on GitHub: the trigger on a published release, the skip of a pre-release, a re-run, the checkout of the tag and `gh release upload`. Only a published release starts it.
- The export step in the workflow with `uv run --locked`. The local run used the export that was already in the tree.
- The size limit on GitHub. The archive has 928 MB. GitHub allows 2 GiB for each release asset.
- The collective Zenodo deposit. It happens by hand at project closure.
