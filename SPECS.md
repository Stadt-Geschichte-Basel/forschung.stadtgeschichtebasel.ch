# SPECS: DaSCH ARK identifiers and IIIF manifests

## 1. Summary

The export script `.github/workflows/process_data.py` gets three new columns:
`ark`, `ark_version` and `iiif_manifest`. The same script writes one IIIF
Presentation 3.0 manifest for each parent that has public images. The manifests go
to `objects/manifests/<objectid>.json`, so GitHub Pages serves them. Item pages show
the ARKs and the manifest URL in the citation box, with a copy button. The public CSV
and JSON downloads get the three columns.

The change adds no new dependency, no new workflow step and no embedded viewer.

## 2. Facts from the live API

A probe of the anonymous DSP-API for project `0856` on 2026-12-15 found these facts.

### 2.1 ARKs

- All 2862 resources (1323 parents, 1539 children) have `knora-api:arkUrl` and
  `knora-api:versionArkUrl`. Values have ARKs too. This spec uses only resource ARKs.
- The API sends each ARK as an object:
  `{"@type": "xsd:anyURI", "@value": "https://ark.dasch.swiss/ark:/72163/1/0856/..."}`.
- Example for one child resource:
  - `arkUrl`: `https://ark.dasch.swiss/ark:/72163/1/0856/=1MeOu7TQiCqMVPyYRuh3wj`
  - `versionArkUrl`: the same URL plus `.20261211T104551620077564Z`
- The ARK comes from the resource UUID. A UUID that starts with `-` gets `=` in the
  ARK, and a check character follows. Thus code must copy the ARK from the API and must
  never build it from the IRI.
- The resolver answers `302`, then `200`. The plain ARK goes to
  `https://app.dasch.swiss/resource/0856/<uuid>`. The version ARK adds
  `?version=<timestamp>`.
- Today, the version timestamp is the `creationDate` of the resource (2026-12-11).

### 2.2 Images and IIIF Image API

- Sipi serves IIIF Image API 3.0, `ImageService3`, profile `level2`.
- `info.json` has no `maxWidth`, `maxHeight` or `maxArea`. Public images have no
  size limit.
- `knora-api:fileValueAsUrl` contains `:443`, but the `id` in `info.json` does not.
  The existing function `iiif_base()` removes `:443`. Manifests must use that form.
- Each still-image file value has `stillImageFileValueHasDimX` and
  `stillImageFileValueHasDimY`. For the one image the probe checked, these values agree
  with `info.json`.
- `iiif.dasch.swiss` sends CORS headers. The site sends
  `access-control-allow-origin: *` for its JSON files.

### 2.3 Permissions

| Item                                                     | Count |
| -------------------------------------------------------- | ----- |
| Still-image file values with anonymous `V`               | 873   |
| Still-image file values with anonymous `RV`              | 0     |
| Image resources without a file value for anonymous users | 31    |

- The 31 hidden images are the `InC` and `InC-RUU` items that DaSCH restricts. The API
  does not send their file values.
- 57 public images have the `InC` license. DaSCH shows them to anonymous users, so the
  manifests can include them.

### 2.4 Structure of compound objects

| Viewable images per parent | Parents |
| -------------------------- | ------- |
| 0                          | 470     |
| 1                          | 834     |
| 2                          | 18      |
| 3                          | 1       |

- 853 parents get a manifest. 19 manifests have more than one canvas.
- No parent mixes images with PDFs or other files.
- No sequence property exists. The API sends 60 parents with children out of order.
  The export already sorts children with `natural_key()`. Manifests use that order.

### 2.5 Rights and licenses

- Parents have no `hasRights` and no `hasLicenseList`. Rights come from the children.
- `SGB:hasLicenseList` points to list nodes whose labels are URIs:

| List node               | License URI                                          |
| ----------------------- | ---------------------------------------------------- |
| `license_cc_pdm`        | `https://creativecommons.org/publicdomain/mark/1.0/` |
| `license_cc_by_sa_4`    | `https://creativecommons.org/licenses/by-sa/4.0/`    |
| `license_in_c`          | `http://rightsstatements.org/vocab/InC/1.0/`         |
| `license_cc_by_4`       | `https://creativecommons.org/licenses/by/4.0/`       |
| `license_in_c_ruu`      | `http://rightsstatements.org/vocab/InC-RUU/1.0/`     |
| `license_cc0`           | `https://creativecommons.org/publicdomain/zero/1.0/` |
| `license_cc_by_nc_nd_4` | `https://creativecommons.org/licenses/by-nc-nd/4.0/` |
| `license_cc_by_nc_sa_4` | `https://creativecommons.org/licenses/by-nc-sa/4.0/` |

- The export writes these labels to the `license` column already. No mapping table is
  necessary.
- In each of the 19 multi-image parents, all images have the same license.
- `SGB:hasRights` is free text, for example "Public Domain, Schweizerisches
  Wirtschaftsarchiv, SWA HS 255 B 48-3935 (e-manuscripta)".
- File values have no DSP legal metadata (`hasCopyrightHolder`, `hasLicense`,
  `hasAuthorship`).

### 2.6 DaSCH manifests

- DSP-API has an experimental route `/v2/resources/iiifmanifest/{iri}`. It collects
  images that link with `knora-api:isPartOf`. SGB uses `SGB:linkToParentObject`.
- The route returns `404` for SGB parents and children.
- Sipi, dsp-ingest and DSP-APP make no manifests.
- Decision: the site makes its own manifests. Section 9 says when to change this.

## 3. Scope

### 3.1 In scope

- ARK and version ARK for each parent and each child record.
- One IIIF Presentation 3.0 manifest for each parent with at least one viewable image.
- ARK and manifest links with copy buttons on item pages and in child modals.
- Three new columns in the data files and in the public CSV and JSON downloads.
- Tests, and updates to `API.md`.

### 3.2 Out of scope

- An embedded viewer (Mirador or Universal Viewer). The issue asks only to expose the
  manifest URL. The unused include `_includes/item/iiif-manifest-universal-viewer.html`
  stays as it is.
- Manifests for single children, PDFs or other files.
- IIIF Collections, IIIF Content State and IIIF Search.
- ARKs of values (file values, text values).
- A change to the "Bevorzugte Zitierung" text (see section 9).
- A merge of upstream CollectionBuilder changes.

## 4. Data model

Add three columns to the end of `COLUMNS` in `process_data.py`. The existing columns
keep their positions.

| Column          | Parent row                          | Child row                    | Empty when                       |
| --------------- | ----------------------------------- | ---------------------------- | -------------------------------- |
| `ark`           | `arkUrl` of the parent              | `arkUrl` of the child        | never (the export stops)         |
| `ark_version`   | `versionArkUrl` of the parent       | `versionArkUrl` of the child | the API sends no version ARK     |
| `iiif_manifest` | absolute URL of the parent manifest | always empty                 | the parent has no viewable image |

Child rows have no manifest URL. A child is part of the manifest of its parent, and
`parentid` links the two rows.

## 5. Export script

All changes go into `.github/workflows/process_data.py`. Write the core logic as pure
functions, as `AGENTS.md` requires.

### 5.1 New configuration

| Name            | Value                                                               |
| --------------- | ------------------------------------------------------------------- |
| `SITE_URL`      | env `SITE_URL`, default `https://forschung.stadtgeschichtebasel.ch` |
| `MANIFESTS_DIR` | env `MANIFESTS_DIR`, default `objects/manifests`                    |
| `ARK_PREFIX`    | `f"https://ark.dasch.swiss/ark:/72163/1/{DSP_PROJECT_SHORTCODE}/"`  |

### 5.2 ARKs

Add `ark_urls(resource) -> tuple[str, str]`:

1. Read `knora-api:arkUrl` and `knora-api:versionArkUrl`. Accept an object with
   `@value` or a plain string.
2. If `arkUrl` is missing or does not start with `ARK_PREFIX`, raise `ValueError`.
3. If `versionArkUrl` is missing, return an empty string for it.
4. If `versionArkUrl` does not start with `arkUrl + "."`, raise `ValueError`.

Call it in `resource_to_record()` for parents and children.

### 5.3 Viewable images

Add `viewable_image(resource) -> tuple[str, int, int] | None`. It returns the IIIF
service id, the width and the height. It returns `None` when one of these is true:

- The resource has no `knora-api:hasStillImageFileValue`.
- `anonymous_level()` of the file value is lower than `V`. This excludes `RV`
  images, because their served size can be smaller than `DimX` and `DimY`.
- `DimX` or `DimY` is missing or 0. Log a warning in this case.

The service id is `iiif_base(value)`, for example
`https://iiif.dasch.swiss/0856/0zY28RjhehL-pqAvyQz6qpv.jpx`.

### 5.4 Manifest

Add `build_manifest(parent: Record, images: list[tuple[Record, str, int, int]]) -> JsonObject | None`.
`images` holds the child record, the service id, the width and the height, in
`natural_key()` order. If `images` is empty, return `None`.

Identifiers:

| Resource        | `id`                                                 |
| --------------- | ---------------------------------------------------- |
| Manifest        | `{SITE_URL}/{MANIFESTS_DIR}/{parent}.json`           |
| Canvas          | `{SITE_URL}/{MANIFESTS_DIR}/{parent}/canvas/{child}` |
| Annotation page | canvas id + `/page`                                  |
| Annotation      | canvas id + `/page/image`                            |
| Image body      | `{service}/full/max/0/default.jpg`                   |

Canvas ids are not resolvable. IIIF Presentation 3.0 allows this.

Manifest properties:

| Property            | Source                                                                                  |
| ------------------- | --------------------------------------------------------------------------------------- |
| `@context`          | `http://iiif.io/api/presentation/3/context.json`                                        |
| `label`             | `{"de": [parent.title]}`                                                                |
| `summary`           | `{"de": [parent.description]}`, if not empty. Apply the value rules below.              |
| `metadata`          | parent fields from the list below                                                       |
| `requiredStatement` | label `Rechte`, value: the different `rights` texts of the canvases, joined with `<br>` |
| `rights`            | the `license` of the canvases, if all canvases have the same valid URI                  |
| `homepage`          | `{SITE_URL}/items/{parent}.html`, `type: Text`, `format: text/html`                     |
| `thumbnail`         | `image_thumb` of the first canvas child. `iiif_size()` makes this size safe.            |
| `provider`          | Stadt.Geschichte.Basel, `type: Agent`, homepage `https://stadtgeschichtebasel.ch/`      |
| `items`             | one canvas for each image                                                               |

Canvas properties:

| Property   | Source                                              |
| ---------- | --------------------------------------------------- |
| `label`    | `{"de": [child.title or child.objectid]}`           |
| `width`    | `DimX`                                              |
| `height`   | `DimY`                                              |
| `metadata` | child fields from the list below                    |
| `rights`   | `child.license`, if it is a valid URI               |
| `items`    | one `AnnotationPage` with one `painting` annotation |

The image body is `{"id": ..., "type": "Image", "format": "image/jpeg", "width": ...,
"height": ..., "service": [{"id": service, "type": "ImageService3", "profile": "level2"}]}`.

Metadata fields, in this order. Use the German labels of `_data/config-metadata.csv`.
Leave out empty fields.

| Field       | Label                                 |
| ----------- | ------------------------------------- |
| `objectid`  | Identifikator                         |
| `ark`       | ARK                                   |
| `creator`   | Ersteller\*in                         |
| `date`      | Datum                                 |
| `coverage`  | Epoche                                |
| `isPartOf`  | Gehört zu                             |
| `source`    | Quelle                                |
| `publisher` | Verantwortliche Gedächtnisinstitution |
| `type`      | Typ                                   |
| `language`  | Sprache                               |

Value rules:

- Join list values with `<br/>`. Change a newline to `<br/>`.
- Change `&#59` back to `;`. `multi_text()` adds this escape for the CSV only.
- Escape `<`, `>` and `&` in the text. Then change Markdown links `[text](url)` to
  `<a href="url">text</a>`. IIIF allows the `a` and `br` tags.
- IIIF reads a value as HTML only if it is well-formed XML that starts with `<`. Thus wrap a value
  that has markup or an escape in one `<span>`. Leave plain values as they are.
- Show the ARK as a link.

The IIIF validator schema (`schema/iiif_3_0.json` in `IIIF/presentation-validator`)
accepts only `http://creativecommons.org/licenses/`,
`http://creativecommons.org/publicdomain/` and `http://rightsstatements.org/vocab/`.
All CC URIs in the license list use `https`. Thus `build_manifest()` must change
`https://creativecommons.org/` to `http://creativecommons.org/` in `rights`. The
`license` column keeps the `https` form. A license URI is valid if it matches one of
the supported forms after this change: `licenses/<code>/<version>/` and
`publicdomain/mark|zero/1.0/` of Creative Commons, or `vocab/<code>/1.0/` of
RightsStatements.org.

A complete example for a parent with one image:

```json
{
  "@context": "http://iiif.io/api/presentation/3/context.json",
  "id": "https://forschung.stadtgeschichtebasel.ch/objects/manifests/abb1531.json",
  "type": "Manifest",
  "label": {
    "de": [
      "Neubau der Innenstadt nach 1865: Der ‹Tramèr’sche Abrissplan› von 2010"
    ]
  },
  "summary": { "de": ["2010 erstellte Stephan Tramèr ..."] },
  "metadata": [
    { "label": { "de": ["Identifikator"] }, "value": { "de": ["abb1531"] } },
    {
      "label": { "de": ["ARK"] },
      "value": {
        "de": [
          "<a href=\"https://ark.dasch.swiss/ark:/72163/1/0856/...\">https://ark.dasch.swiss/ark:/72163/1/0856/...</a>"
        ]
      }
    }
  ],
  "requiredStatement": {
    "label": { "de": ["Rechte"] },
    "value": {
      "de": ["© Kantonale Denkmalpflege Basel-Stadt, Stephan Tramèr, 2018, ..."]
    }
  },
  "rights": "http://rightsstatements.org/vocab/InC/1.0/",
  "homepage": [
    {
      "id": "https://forschung.stadtgeschichtebasel.ch/items/abb1531.html",
      "type": "Text",
      "label": { "de": ["Forschungsdatenplattform Stadt.Geschichte.Basel"] },
      "format": "text/html"
    }
  ],
  "provider": [
    {
      "id": "https://stadtgeschichtebasel.ch/",
      "type": "Agent",
      "label": { "de": ["Stadt.Geschichte.Basel"] },
      "homepage": [
        {
          "id": "https://stadtgeschichtebasel.ch/",
          "type": "Text",
          "label": { "de": ["Stadt.Geschichte.Basel"] },
          "format": "text/html"
        }
      ]
    }
  ],
  "items": [
    {
      "id": "https://forschung.stadtgeschichtebasel.ch/objects/manifests/abb1531/canvas/m1531",
      "type": "Canvas",
      "label": { "de": ["Neubau der Innenstadt nach 1865: ..."] },
      "width": 2660,
      "height": 3313,
      "items": [
        {
          "id": "https://forschung.stadtgeschichtebasel.ch/objects/manifests/abb1531/canvas/m1531/page",
          "type": "AnnotationPage",
          "items": [
            {
              "id": "https://forschung.stadtgeschichtebasel.ch/objects/manifests/abb1531/canvas/m1531/page/image",
              "type": "Annotation",
              "motivation": "painting",
              "target": "https://forschung.stadtgeschichtebasel.ch/objects/manifests/abb1531/canvas/m1531",
              "body": {
                "id": "https://iiif.dasch.swiss/0856/<file>.jpx/full/max/0/default.jpg",
                "type": "Image",
                "format": "image/jpeg",
                "width": 2660,
                "height": 3313,
                "service": [
                  {
                    "id": "https://iiif.dasch.swiss/0856/<file>.jpx",
                    "type": "ImageService3",
                    "profile": "level2"
                  }
                ]
              }
            }
          ]
        }
      ]
    }
  ]
}
```

The example leaves out `thumbnail` and most metadata to keep it short.

### 5.5 Integration

1. Change `build_records()` so that it returns `(records, manifests)`. `manifests` is a
   `dict[str, JsonObject]` with the parent `objectid` as key.
2. In `build_records()`, call `viewable_image()` for each child resource. Keep the
   result next to the child record.
3. After the children of a parent are sorted, call `build_manifest()`.
4. If it returns a manifest, set `iiif_manifest` of the parent record to the manifest
   `id`. Otherwise set an empty string.
5. Add `save_manifests(manifests, directory)`. It writes one file for each manifest to a
   temporary directory. Then it replaces the old directory, so a failed write keeps the old files. Use `ensure_ascii=False`.
6. In `main()`, call `save_manifests()` after `build_records()` and before
   `save_to_files()`.

The script builds all data in memory first. Thus an error stops the export before it
writes a file.

### 5.6 Failure rules

| Condition                                     | Result                                  |
| --------------------------------------------- | --------------------------------------- |
| A resource has no `arkUrl`                    | Stop the export (`ValueError`)          |
| An ARK has a wrong prefix                     | Stop the export                         |
| `versionArkUrl` is missing                    | Empty `ark_version`, export continues   |
| `versionArkUrl` does not match `arkUrl`       | Stop the export                         |
| An image is `RV` or has no file value         | No canvas for it                        |
| An image has no dimensions                    | No canvas for it, log a warning         |
| A parent has no canvas                        | No manifest file, empty `iiif_manifest` |
| A license is not a CC or RightsStatements URI | No `rights` property, export continues  |
| A manifest file cannot be written             | Stop the export                         |

## 6. Site

### 6.1 Item pages

Change `_includes/item/citation-box.html` (parent pages). Add these rows after
"Referenzlink". Show each row only if its field is not empty.

| Label                            | Content                                                |
| -------------------------------- | ------------------------------------------------------ |
| Persistenter Identifikator (ARK) | link to `page.ark`, copy button                        |
| Diese Version (ARK)              | link to `page.ark_version`, copy button                |
| IIIF-Manifest                    | IIIF logo with link, manifest URL as link, copy button |

Change `_includes/item/child/citation-box.html` (child modals) in the same way, with
`child.ark` and `child.ark_version`. Child modals of images show the manifest row of the parent.

Rules for the links:

- Open ARK links in the same tab. They go to DaSCH.
- Use `{{ page.iiif_manifest }}?manifest={{ page.iiif_manifest }}` as the `href` of the
  IIIF logo. This is the IIIF drag-and-drop convention. GitHub Pages ignores the query
  string, so the link also opens the JSON file.
- Use the official IIIF logo as `assets/img/iiif-logo.svg`, with `alt="IIIF-Manifest"`.

Copy button:

- Add `_includes/helpers/copy-button.html`. It takes the parameter `text`.
- It renders `<button type="button" class="btn btn-sm btn-outline-secondary" data-copy="...">`
  with the icon `clipboard` from `assets/lib/icons/bootstrap-icons.svg` and an `aria-label`.
- Add one small script for all buttons. It calls `navigator.clipboard.writeText()` and
  shows "Kopiert" for two seconds.
- Load the script in `_layouts/item/item-page-base.html`.

Add the new labels to both `citation-box.html` sections of `_data/translations.yml`
(`de`, `en`, `es`).

### 6.2 Public downloads

Append `,ark,ark_version,iiif_manifest` to `metadata-export-fields` in
`_data/theme.yml`. The Liquid templates `assets/data/metadata.csv` and
`assets/data/metadata.json` read this list, so they need no change.

### 6.3 Repository files

| File                           | Change                                             |
| ------------------------------ | -------------------------------------------------- |
| `.gitignore`                   | Add `objects/manifests/`                           |
| `.github/workflows/jekyll.yml` | None. The job uploads `objects/` already.          |
| `API.md`                       | Document the three columns and the manifest format |
| `pages/data.md`                | Add one paragraph on ARKs and IIIF manifests       |

The repository contains no media. The manifests contain only links and metadata. CI
makes them for each deploy.

## 7. Tests and checks

### 7.1 Unit tests

Add these tests to `tests/test_process_data.py`. Add `arkUrl` and `versionArkUrl` to
`tests/fixtures/dsp_resources.json`, with values copied from the live API.

| Test                                         | Expected result                                                             |
| -------------------------------------------- | --------------------------------------------------------------------------- |
| `test_ark_urls_read_from_api`                | Both columns hold the API values                                            |
| `test_missing_ark_stops_export`              | `ValueError`                                                                |
| `test_wrong_ark_prefix_stops_export`         | `ValueError`                                                                |
| `test_missing_version_ark_is_empty`          | `ark_version == ""`                                                         |
| `test_manifest_single_image`                 | Required keys, `ImageService3`, no `:443`, dimensions                       |
| `test_manifest_canvas_order`                 | `m1_2` comes before `m1_10`                                                 |
| `test_restricted_image_has_no_canvas`        | An `RV` image and a hidden image give no canvas                             |
| `test_parent_without_images_has_no_manifest` | `None`, empty `iiif_manifest`                                               |
| `test_image_without_dimensions_skipped`      | No canvas, one warning                                                      |
| `test_manifest_rights`                       | Same URIs give `rights`, CC as `http`. Different or invalid URIs give none. |
| `test_metadata_value_html`                   | Markdown link becomes `<a>`, `&#59` becomes `;`, `<` is escaped             |
| `test_save_manifests_removes_stale`          | Old files are deleted                                                       |
| `test_csv_columns_order`                     | The three columns come last                                                 |
| `test_manifest_urls_match_files`             | Each `iiif_manifest` value has a written file                               |

### 7.2 Checks before merge

1. Run `npm run check` and `uv run pytest`.
2. Run `npm run populate`.
3. Make sure that `objects/manifests/` holds 853 files, or the current count.
4. Make sure that each parent row with `iiif_manifest` has a file, and no other row
   has one.
5. Validate three manifests with the
   [IIIF Presentation Validator](https://presentation-validator.iiif.io/), version 3.0:
   one with one image, one with three images, and one with `InC`.
6. Build the site locally with `bundle exec jekyll build`. Look at one parent page and one
   child modal.

### 7.3 Checks after deploy

1. Open three manifest URLs in Mirador and Universal Viewer.
2. Send `curl -sIL` to five ARKs. Each must give `302`, then `200` after the redirect.
3. Download `/assets/data/metadata.csv` and `/assets/data/metadata.json`. Make sure
   that the three columns are there.

## 8. Requirements of issue #297

| Requirement                                                   | Section  | Check                                                                  |
| ------------------------------------------------------------- | -------- | ---------------------------------------------------------------------- |
| Expose the ARK and the version ARK for parents and children   | 4, 5.2   | `test_ark_urls_read_from_api`                                          |
| Show ARKs as resolvable, copyable links                       | 6.1      | 7.2 step 6, 7.3 step 2                                                 |
| ARK and manifest URLs in the CSV and JSON exports             | 4, 6.2   | `test_csv_columns_order`, 7.3 step 3                                   |
| A valid IIIF Presentation 3.0 manifest; reuse DaSCH manifests | 2.6, 5.4 | 7.2 step 5                                                             |
| Images of compound objects in their order, in one manifest    | 5.4, 5.5 | `test_manifest_canvas_order`                                           |
| Use DaSCH image services; keep metadata and rights            | 5.4      | `test_manifest_single_image`, `test_manifest_rights`                   |
| Manifest URL on item pages for Mirador and UV                 | 6.1      | 7.3 step 1                                                             |
| Respect DaSCH permissions; no fabricated identifiers          | 5.2, 5.3 | `test_restricted_image_has_no_canvas`, `test_missing_ark_stops_export` |
| Keep identifiers, item URLs, previews and downloads           | 4, 5.5   | Existing tests stay green                                              |
| No broken or unavailable links                                | 5.6, 6.1 | `test_manifest_urls_match_files`, 7.3                                  |

## 9. Open questions

1. **Citation text.** "Bevorzugte Zitierung" uses the page URL. Should it use the ARK?
   The ARK goes to DaSCH, not to this site. This spec keeps the page URL.
2. **Re-import on DaSCH.** A new import gives new UUIDs and new ARKs. The export then
   writes the new ARKs, and old ARKs can break. Only DaSCH can prevent this.
3. **DaSCH manifests.** dsp-api PR #4408 adds an IIIF image service property. If DaSCH
   later serves manifests for `linkToParentObject` structures, replace section 5.4 with
   a link to them.

## 10. Effort

About 150 lines of Python, 14 tests, 60 lines of Liquid and JavaScript, and one SVG.

## 11. Sources

- Live DSP-API probe, project `0856`, 2026-12-15 (136 anonymous GET requests).
- DSP-API permalinks:
  <https://github.com/dasch-swiss/dsp-api/blob/main/docs/03-endpoints/api-v2/permalinks.md>
- DSP-API experimental IIIF manifest route: <https://github.com/dasch-swiss/dsp-api/pull/1784>
- DSP-API IIIF image service property: <https://github.com/dasch-swiss/dsp-api/pull/4408>
- DSP-API legal metadata: <https://github.com/dasch-swiss/dsp-api/blob/main/docs/01-introduction/legal-info.md>
- IIIF Presentation API 3.0: <https://iiif.io/api/presentation/3.0/>
- IIIF Image API 3.0: <https://iiif.io/api/image/3.0/>
- IIIF Presentation Validator: <https://presentation-validator.iiif.io/>
- IIIF drag-and-drop convention: <https://iiif.io/guides/using_iiif_resources/>
