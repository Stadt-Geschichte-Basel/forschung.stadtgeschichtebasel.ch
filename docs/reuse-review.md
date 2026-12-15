# Reuse review

Review date: 2026-12-15. Scope: find, download, cite and reuse one resource.

Sources: the local export `_data/sgb-metadata-csv.csv` (2862 rows), the local `objects/manifests`, a local Jekyll build, and the live site.
The live site does not yet have the PR #298 changes. All IIIF results below come from the local `objects/manifests` files and are not deployed.
Pre-existing issues are marked "pre-existing". They also appear on the live site.

## Result in short

The data chain works. A researcher can find a record, resolve its ARK, open the original file and read the license.
The main risks are a corrupt public CSV, the final rebuild after the DaSCH update, and two open rights decisions.

## What works

| Check                  | Result                                                                                                                                                                                               |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Parent and child links | 1323 parents, 1539 children. Every `parentid` matches a parent `objectid`. No duplicate `objectid`.                                                                                                  |
| ARK columns            | `ark` and `ark_version` are filled in all 2862 rows. All match the DaSCH pattern. No duplicate `ark`.                                                                                                |
| ARK resolution         | `curl -sIL` on 2 ARKs and 2 version ARKs ends with HTTP 200 after one redirect to `app.dasch.swiss`.                                                                                                 |
| Version ARK            | The DSP-API answers 200 for the version of abb77089. It answers 404 for a made-up version. The timestamp equals `creationDate`.                                                                      |
| Manifests (local)      | 853 files. All are valid JSON. Each `id` equals the `iiif_manifest` value of its parent row. Each file has a CSV row and each CSV value has a file.                                                  |
| Canvases (local)       | The canvas count equals the number of children with a DaSCH IIIF image, for all 853 manifests.                                                                                                       |
| Image service          | `info.json` of one canvas image (abb10039) answers 200.                                                                                                                                              |
| Manifest rights        | Each canvas carries its own license. The manifest carries a license only if all canvases share one.                                                                                                  |
| Original files         | One image, one PDF, one GeoJSON and one CSV original answer 200 with a ranged GET and the right content type.                                                                                        |
| Metadata-only record   | abb1531 (in copyright, no `object_location`) shows a disabled download menu. It has no file link.                                                                                                    |
| Export columns         | `metadata-export-fields` contains `objectid`, `parentid`, `ark`, `ark_version`, `iiif_manifest`, `license`, `rights`, `relation` and `object_location`. A local build puts them all in CSV and JSON. |
| Export values          | `ark`, `ark_version`, `iiif_manifest`, `license` and `parentid` equal the source values in all 2862 rows (CSV and JSON).                                                                             |
| Item page              | Item pages show the citation, the reference link, the ARK, the version ARK and the rights.                                                                                                           |
| Related resources      | The Zenodo concept DOI, a GitHub permalink and the book DOI resolve.                                                                                                                                 |

## Gaps, ranked by impact

1. **The public CSV corrupts text (pre-existing).**
   `assets/data/metadata.csv` applies `| escape` to every value.
   The live file holds 603 `&amp;`, 415 `&#39;` and 230 `&quot;` entities. Local build: 617 cells differ from the source.
   URLs in `relation` and `source` break, because `&` in a query string becomes `&amp;`.
   Fix: remove `| escape`. Double each `"` with `replace: '"', '""'`.
2. **The final rebuild is not done yet.**
   The live site has no ARK columns, no ARK on item pages and no manifest (`objects/manifests/abb77089.json` and `abb10039.json` answer 404). PR #298 is not merged.
   The DaSCH update from issue #279 (comment 7711117317) and sgb-figures#33 is not in the data.
   Today `m39543_3` still links to a `/blob/main` page. The 55 CSV datasets have the Zenodo concept DOI and a commit permalink, but no version DOI.
   After the DaSCH update, run the export again. The deploy workflow does this on each run.
   Then check `relation` and `ark_version` of the changed records (see "Final rebuild").
3. **A version ARK may point to a state before an edit.**
   For two checked records, the DSP-API shows no `lastModificationDate`. Their version ARK uses the `creationDate`.
   After the `hasRelation` update, expect the version ARK of an edited record to change. Check this after the update.
   The old version ARK still resolves, but it shows the state before the edit.
   Rebuild after the update, so the site shows the new version ARKs. `API.md` says "current version"; the text is correct only after a rebuild.
4. **Duplicate `object_location` (pre-existing).**
   The CSV header lists `object_location` twice. Each JSON object has the key twice.
   pandas renames the second column. Source: `assets/data/metadata.csv`, `assets/data/metadata.json`.
   Fix: write the column once. Remove the extra column or the extra key from the templates.
5. **`&#59` reaches the user (pre-existing).**
   `process_data.py` replaces `;` in a value with `&#59` (function `multi_text`). The code needs this for the CSV.
   The JSON uses lists and does not need it, but it contains the escape 204 times.
   `pages/data.md` now explains the escape. A fix in the JSON template or in `process_data.py` is optional.
6. **`license`, `rights`, `type` and `format` exist only on child rows.**
   A parent row has no license. `pages/data.md` now says this. No code change is needed.
7. **`API.md` is out of date (pre-existing, not PR #298).**
   - "Key Columns" lists `temporal` and `filename`. The export has no such columns.
   - The JSON example shows a bare array. The public file is `{"objects": [...]}`.
   - The OAI-PMH section names `/oai-pmh/`. This path answers 404. The live endpoint is `/oai.xml`.
   - The ARK section says "current version". See gap 3.
   - It says "Last updated 2025-11-11".
8. **Open rights decisions (no change made).**
   - 63 records are in copyright (`InC` or `InC-RUU`) and still have a public `object_location`. 296 other in-copyright records have none.
   - A preservation bundle must filter on `license`. It must not use "has `object_location`" as the rule.
   - 55 manifests carry the rights statement `InC`. One carries `InC-RUU`.
   - The JSON-LD of the data cards and `datapackage.json` state CC0 for the metadata export. This is the CollectionBuilder default. No page states a license for the metadata. The project must decide.
9. **Small defects (pre-existing).**
   - `collection-info.json` is invalid JSON, live and local. An empty `format` of parent rows gives the key `null`.
   - The build writes an empty `subjects.json`. No page links it.
   - The original download name is a hash, for example `d6b7f352...csv`. The original file name is lost.
   - 218 PDF, CSV and GeoJSON children have `type` = `Image`, for example `m77089_3` (CSV). Fix this in DaSCH only.
10. **Identifier text on `pages/data.md` is partly wrong.**
    - The example `abb01313` does not exist (HTTP 404). The text now uses `abb10039` in the URL example. The text and the graphic still show `abb01313`.
    - The text says "five digits". 7 of 1112 `abb` identifiers differ, for example `abb1531` and `abb2023001`.
    - The Data Story pattern in the text is `ds-[Titel]-[n]` and `m-[Titel]_[n]`. The data has `ds-bioarchaeologie-01` and `m-bioarchaeologie-01_1`.

## PR #298 versus open gaps

Covered by PR #298 (issue #297):

- Columns `ark`, `ark_version` and `iiif_manifest` in CSV and JSON.
- ARKs read from the DSP-API, never built. The export stops on a missing or wrong ARK.
- One manifest per parent with public images (853), written to `objects/manifests/`.
- ARK and manifest rows with copy buttons on item pages and in child modals.
- A first description in `pages/data.md` and `API.md`.

Not covered by PR #298:

- Gaps 1, 4, 5, 7, 8, 9 and 10 above.
- The final rebuild (gaps 2 and 3).
- Post-deploy checks in the PR use `curl -sI`. `ingest.dasch.swiss` answers HEAD with 405 on every original file. Use `curl -s -r 0-100` for originals. ARKs answer HEAD.
- The ARK resolver redirects to a single-page app that answers 200 for any version. Check a version ARK through the DSP-API (`?version=`), not through HTTP status.

## Final rebuild

Do these steps after the DaSCH `hasRelation` update (sgb-figures#33, task 2 and 3).
Never hard-code a release date.

1. Confirm that DaSCH has the new `hasRelation` values for the 55 CSV datasets and for `m39543_3`.
2. Run the deploy workflow, or `npm run populate` locally. The export fails closed.
3. Check that `relation` of `m77089_3` and `m39543_3` has the new values.
4. Compare `ark_version` before and after for the changed records. Expect new timestamps.
5. Check the live files: `/assets/data/metadata.csv`, `/assets/data/metadata.json`, one manifest, one ARK and one version ARK.
6. Open one manifest in Mirador or Universal Viewer.

## Files to change outside this work package

| File                                | Change                                      |
| ----------------------------------- | ------------------------------------------- |
| `assets/data/metadata.csv`          | Gap 1 and gap 4.                            |
| `assets/data/metadata.json`         | Gap 4.                                      |
| `assets/data/collection-info.json`  | Gap 9. Skip `format` values that are empty. |
| `API.md`                            | Gap 7.                                      |
| `.github/workflows/process_data.py` | Gap 5 (optional).                           |
| README or archive notes             | Gap 8: filter the bundle on `license`.      |
