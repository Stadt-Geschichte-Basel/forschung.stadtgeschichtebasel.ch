# API Documentation

This document describes the APIs and data interfaces used in the forschung.stadtgeschichtebasel.ch project.

## Table of Contents

- [Overview](#overview)
- [Migration note](#migration-note)
- [Public data](#public-data)
- [DaSCH DSP-API](#dasch-dsp-api)
- [Data Processing Pipeline](#data-processing-pipeline)
- [Internal APIs](#internal-apis)
- [JSON Data Feeds](#json-data-feeds)
- [Schema.org Integration](#schemaorg-integration)
- [OAI-PMH static repository](#oai-pmh-static-repository)

## Overview

The Stadt.Geschichte.Basel research data platform integrates several APIs and data sources:

```mermaid
graph TB
    A[DaSCH DSP-API] -->|Fetch Metadata| B[Data Processing Pipeline]
    B -->|Generate| C[Jekyll Data Files]
    C -->|CSV/JSON| D[Static Site Generator]
    D -->|Build| E[Web Platform]
    E -->|Client-side| F[JavaScript APIs]
    F -->|Search| G[Lunr.js]
    E -->|Static file| H[OAI-PMH static repository]

    style A fill:#e8b4b8,stroke:#3a1e3e
    style E fill:#e8b4b8,stroke:#3a1e3e
    style H fill:#e8b4b8,stroke:#3a1e3e
```

**Key Components**:

- **DaSCH DSP-API**: Primary source for collection metadata
- **Jekyll Data Files**: Static JSON/CSV files generated from the DSP-API
- **JavaScript APIs**: Client-side data access through Lunr.js and custom scripts
- **OAI-PMH**: A static repository file (`/oai.xml`). It is not a live endpoint

## Migration note

- **v0.9.0** is the last Omeka-based version. It read the collection from an Omeka S instance. It is source code only and cannot rebuild the site after the instance closes.
- **v1.0.0** reads the collection from [DaSCH](https://www.dasch.swiss/) project 0856. Its export script `.github/workflows/process_data.py` replaces the Omeka S export.
- The CSV and JSON files keep the CollectionBuilder column names. Omeka S property names no longer apply.
- The data model has no `subject` field.
- The columns `ark`, `ark_version` and `iiif_manifest` are new. They exist only in versions that include PR #298.

## Public data

The site publishes these files. All are static.

| URL path                             | Content                                                                    |
| ------------------------------------ | -------------------------------------------------------------------------- |
| `/assets/data/metadata.csv`          | Download of all records as CSV                                             |
| `/assets/data/metadata.json`         | Download of all records as JSON, in the form `{"objects": [...]}`          |
| `/objects/manifests/<objectid>.json` | IIIF Presentation 3.0 manifest of one parent (parents with a public image) |
| `/assets/data/datapackage.json`      | Frictionless data package description (CollectionBuilder template)         |

### Identifier relationships

- `objectid` is the identifier of a record. It is part of the item URL, for example `/items/abb01313.html`.
- `parentid` is the `objectid` of the parent of a child record. It is empty for parents.
- A child record has the item URL of its parent and the anchor `#<objectid>`. This is the `reference_url` of the public downloads.
- `ark` is the persistent DaSCH identifier of the record. It resolves to DaSCH, not to this site.
- `ark_version` is `ark` plus `.` and a version timestamp. It identifies one fixed version of the record.
- `iiif_manifest` is the manifest URL of a parent. Each child with a public image is one canvas of the manifest of its parent.

A new import at DaSCH can create new UUIDs and new ARKs. The export then writes the new ARKs. Old ARKs can fail. Only DaSCH can prevent this.

### Licenses

The `license` column holds a license URI. Parent records have an empty `license`. Child records can have these values:

| Value                                                | Meaning                                                   |
| ---------------------------------------------------- | --------------------------------------------------------- |
| `https://creativecommons.org/publicdomain/mark/1.0/` | Public Domain Mark 1.0                                    |
| `https://creativecommons.org/publicdomain/zero/1.0/` | CC0 1.0                                                   |
| `https://creativecommons.org/licenses/by/4.0/`       | CC BY 4.0                                                 |
| `https://creativecommons.org/licenses/by-sa/4.0/`    | CC BY-SA 4.0                                              |
| `https://creativecommons.org/licenses/by-nc-sa/4.0/` | CC BY-NC-SA 4.0                                           |
| `https://creativecommons.org/licenses/by-nc-nd/4.0/` | CC BY-NC-ND 4.0                                           |
| `http://rightsstatements.org/vocab/InC/1.0/`         | In Copyright                                              |
| `http://rightsstatements.org/vocab/InC-RUU/1.0/`     | In Copyright, rights-holder unlocatable or unidentifiable |

The DaSCH license list defines these values. A value can have no record. The `rights` column holds the free rights text. The manifests use the `license` as `rights` only when all canvases have the same valid URI. They change `https://creativecommons.org/` to `http://creativecommons.org/` for this.

## DaSCH DSP-API

The platform reads the collection from the project "Stadt.Geschichte.Basel" (shortname `sgb`, shortcode `0856`) at [DaSCH](https://www.dasch.swiss/), the Swiss National Data and Service Center for the Humanities.

- Project page: [app.dasch.swiss](https://app.dasch.swiss/project/OVf9fHCnT5qRzQc0ZRW_TQ/data)
- Project IRI: `http://rdfh.ch/projects/OVf9fHCnT5qRzQc0ZRW_TQ`
- Ontology: `SGB` with the classes `Parent`, `Image`, `Document`, `Text` and `ResourceWithoutMedia`
- Each resource has an ARK, for example `https://ark.dasch.swiss/ark:/72163/1/0856/...`
- The project ARK is `https://ark.dasch.swiss/ark:/72163/1/0856`. It resolves to the DaSCH project page. Write it without a trailing slash.

### Authentication

The export reads public data anonymously. It needs no API key and no secret.

### Configuration

All environment variables are optional. The defaults are:

```bash
DSP_API_URL=https://api.dasch.swiss
DSP_PROJECT_SHORTCODE=0856
DSP_ONTOLOGY_NAME=SGB
DSP_INGEST_URL=https://ingest.dasch.swiss
# CSV_PATH and JSON_PATH change the output files.
```

### API Endpoints Used

```http
GET /admin/projects/shortcode/0856
GET /admin/lists?projectIri={projectIri}
GET /v2/lists/{listIri}
GET /v2/resources?resourceClass={classIri}&page={N}
```

- The resource request sends the header `X-Knora-Accept-Project`.
- The API returns 25 resources per page.
- The script follows `knora-api:mayHaveMoreResults` until the last page.
- The script retries each request 3 times.

### Example Request

```bash
curl "https://api.dasch.swiss/admin/projects/shortcode/0856"
```

### Field Mapping

| CSV field        | DSP-API property                              |
| ---------------- | --------------------------------------------- |
| `objectid`       | `hasIdentifier`                               |
| `parentid`       | Identifier of the `linkToParentObject` target |
| `title`          | `hasTitle`                                    |
| `description`    | `hasDescription`                              |
| `coverage`       | `hasTemporalList`                             |
| `isPartOf`       | `isPartOf`                                    |
| `creator`        | `hasCreator`                                  |
| `publisher`      | `hasPublisher`                                |
| `source`         | `hasSource`                                   |
| `date`           | `hasDate` (EDTF text)                         |
| `type`           | `hasTypeList` (title case)                    |
| `format`         | `hasFormatList`                               |
| `extent`         | `hasExtent`                                   |
| `language`       | `hasLanguageList`                             |
| `relation`       | `hasRelation`                                 |
| `rights`         | `hasRights`                                   |
| `license`        | `hasLicenseList`                              |
| `image_alt_text` | `hasAbstract`                                 |
| `ark`            | ARK of the resource (all records)             |
| `ark_version`    | ARK of the resource with version timestamp    |
| `iiif_manifest`  | URL of the IIIF manifest (parents only)       |

Links in formatted text become Markdown links, `[label](url)`. In multi-value fields, plain values come before links.

### ARK and IIIF columns

The export adds three columns to the CSV and JSON files:

- `ark`: the persistent ARK of the record at DaSCH. It is the value of `knora-api:arkUrl`. The export copies it and never builds it.
- `ark_version`: the ARK of the current version of the record, `knora-api:versionArkUrl`. It is the `ark` plus `.` and a timestamp.
- `iiif_manifest`: the URL of the IIIF Presentation manifest. Only parent records have this column filled.

The export stops when a resource has no ARK or an ARK with a wrong prefix. `ark_version` is empty when DaSCH gives no version ARK. `iiif_manifest` is empty for children and for parents without a viewable image. Item pages hide an empty row.

An ARK resolves in two steps. The resolver `ark.dasch.swiss` redirects to `https://app.dasch.swiss/resource/0856/<uuid>`. A version ARK adds `?version=<timestamp>`. Thus an ARK leads to DaSCH and not to this site. Item pages cite the page URL under "Bevorzugte Zitierung".

#### Manifests

- The script writes one manifest for each parent with at least one viewable image, to `objects/manifests/<objectid>.json`. The folder is generated at build time and is not in git.
- The manifest `id` is `{SITE_URL}/objects/manifests/<objectid>.json`. `SITE_URL` defaults to `https://forschung.stadtgeschichtebasel.ch`.
- The manifest follows IIIF Presentation 3.0. Each viewable child image is one canvas, in natural order of `objectid`.
- A child image is viewable when anonymous users have the permission `V` and DaSCH gives its width and height. A restricted image, a hidden image or an image without size gets no canvas.
- Images come from the DaSCH IIIF image service (`ImageService3`, profile `level2`). The manifest holds no image files.
- Canvas ids are not resolvable URLs. IIIF Presentation 3.0 allows this.
- Metadata and the German labels follow `_data/config-metadata.csv`. The ARK is a link.
- Open the manifest URL in a IIIF viewer, or drag the IIIF logo from the item page into a viewer.

### Media URLs

The browser of the visitor loads images and files directly from DaSCH. DaSCH makes no previews of PDFs. The script downloads each public PDF once and renders page 1 to `objects/thumbs/{assetId}.jpg` (800 px). The deploy workflow caches this folder, so later runs download only new PDFs. A failed PDF thumbnail logs a warning, and the record keeps the PDF icon. The next export downloads that PDF again, because no JPEG was saved. The cache also downloads again every PDF it lacks, for example after a cache miss.

- `image_thumb`: `https://iiif.dasch.swiss/0856/{file}/full/!300,300/0/default.jpg`
- `image_small`: `https://iiif.dasch.swiss/0856/{file}/full/!1200,1200/0/default.jpg`
- `object_location`: `https://ingest.dasch.swiss/projects/0856/assets/{assetId}/original`
- PDF `image_thumb` and `image_small`: `objects/thumbs/{assetId}.jpg`

DaSCH answers HTTP 400 when a size is larger than the original. For originals smaller than the size, the export uses `/full/max/` instead of `!1200,1200` or `!300,300`. The image lightbox opens a high-resolution IIIF JPEG (`/full/!4000,4000/0/default.jpg`, or `max` for originals below 4000 px). The browse page and the home page request `^!400`, `^!800` and `^!1200` sizes through `srcset`, so Retina screens get sharp thumbnails. Full resolution (`max`) is too large for some scans (up to 37,000 px). The download button links the original file.

The script writes a URL only when anonymous users have view permission. Otherwise it writes no URL (fail closed).

Fallback images:

- CSV children: `assets/lib/icons/table.svg`
- GeoJSON children: `assets/lib/icons/sgb-globe.svg`
- Images without a public file: `assets/img/placeholder.svg`
- Parents use the preview image of the first child.

## Data Processing Pipeline

The data processing script (`process_data.py`) transforms DSP-API data into Jekyll-compatible formats.

### Running the Pipeline

```bash
# Process all data from the DSP-API (anonymous, no variables needed)
npm run populate

# Or run directly
uv run .github/workflows/process_data.py
```

### Processing Steps

The data processing pipeline transforms DSP-API data into Jekyll-compatible formats through these steps:

```mermaid
flowchart LR
    A[DaSCH DSP-API] -->|1. Fetch Data| B[Retrieve Resources]
    B -->|2. Transform| C[Convert Metadata]
    C -->|3. Generate| D[CSV File]
    C -->|3. Generate| E[JSON File]

    D --> F[_data/sgb-metadata-csv.csv]
    E --> G[_data/sgb-metadata-json.json]

    style A fill:#e8b4b8,stroke:#3a1e3e
    style F fill:#d4edda,stroke:#3a1e3e
    style G fill:#d4edda,stroke:#3a1e3e
```

**Steps**:

1. **Fetch Data**: Read parents first, then their children, from the DSP-API. Sort naturally by identifier.
2. **Transform Metadata**: Convert DSP-API properties to the CollectionBuilder schema.
3. **Generate CSV**: Create `_data/sgb-metadata-csv.csv`.
4. **Generate JSON**: Create `_data/sgb-metadata-json.json`.

The export fails closed. It stops on any of these errors:

- an HTTP error after 3 tries
- a missing or duplicate identifier
- a child without a known parent
- an empty resource class

A stopped export never deploys partial data.

### Output Files

The script writes two internal files. They are generated, they are not in git and they hold all 25 columns:

- `_data/sgb-metadata-csv.csv` (CSV, lists joined with `;`)
- `_data/sgb-metadata-json.json` (JSON array of records, lists as arrays)

The scripts for the public downloads read these files. `npm run clean` removes them.

#### Columns of the internal files

| Column             | Content                                                                |
| ------------------ | ---------------------------------------------------------------------- |
| `objectid`         | Identifier of the record (`abb01313`, `m01313`)                        |
| `parentid`         | `objectid` of the parent. Empty for parents                            |
| `title`            | Title                                                                  |
| `description`      | Description                                                            |
| `coverage`         | Period (source field `temporal`). Allowed values are in the README     |
| `isPartOf`         | Publications that contain the item (list)                              |
| `creator`          | Creators (list)                                                        |
| `publisher`        | Responsible institutions (list)                                        |
| `source`           | Source and catalogue links (list)                                      |
| `date`             | Date in EDTF format                                                    |
| `type`             | Media type, in title case                                              |
| `format`           | Format, for example `image/jpeg`                                       |
| `extent`           | Extent                                                                 |
| `language`         | Language code                                                          |
| `relation`         | Links to related resources (list)                                      |
| `rights`           | Free rights text                                                       |
| `license`          | License URI. Empty for parents                                         |
| `display_template` | Item layout of the site, for example `image`, `pdf`, `compound_object` |
| `object_location`  | URL of the original file at DaSCH. Empty without anonymous access      |
| `image_small`      | URL of the medium preview image                                        |
| `image_thumb`      | URL of the thumbnail                                                   |
| `image_alt_text`   | Alternative text, from `hasAbstract`. Empty when DaSCH has no text     |
| `ark`              | ARK of the record                                                      |
| `ark_version`      | ARK of the current version                                             |
| `iiif_manifest`    | Manifest URL. Parents with a viewable image only                       |

#### Public downloads

The files `/assets/data/metadata.csv` and `/assets/data/metadata.json` hold the fields of `metadata-export-fields` in `_data/theme.yml`. These are `objectid`, `parentid`, `title`, `description`, `relation`, `coverage`, `isPartOf`, `creator`, `publisher`, `source`, `date`, `type`, `format`, `extent`, `language`, `rights`, `license`, `image_alt_text`, `ark`, `ark_version` and `iiif_manifest`. They add these fields:

- `object_thumb`: the absolute URL of `image_thumb`
- `object_location`: the URL of the original file at DaSCH. The header appears once
- `reference_url`: the item URL. A parent gives `/items/<objectid>.html`. A child gives `/items/<parentid>.html#<objectid>`

The public files omit `display_template`, `image_small` and `image_thumb`. The JSON file keeps empty values, for example an empty `parentid`.

Example of a parent record in `metadata.json` (shortened):

```json
{
  "objects": [
    {
      "objectid": "abb01313",
      "parentid": "",
      "title": "Example Item",
      "coverage": "20. Jahrhundert",
      "ark": "https://ark.dasch.swiss/ark:/72163/1/0856/<id>",
      "ark_version": "https://ark.dasch.swiss/ark:/72163/1/0856/<id>.<timestamp>",
      "iiif_manifest": "https://forschung.stadtgeschichtebasel.ch/objects/manifests/abb01313.json",
      "object_location": "",
      "reference_url": "https://forschung.stadtgeschichtebasel.ch/items/abb01313.html"
    }
  ]
}
```

## Internal APIs

The site uses these generated files for client-side functions. They are not a stable interface.

### Search

- `assets/js/lunr-store.js` defines the array `store` with the searchable records. The fields come from `_data/config-search.csv`.
- The browser builds the Lunr.js index from `store` when the page loads. The site has no prebuilt index file.

```javascript
// In the page, after lunr.min.js and lunr-store.js
const results = idx.search("query");
```

### Table data

`assets/js/metadata.min.json` feeds the table page. It has the form `{"objects": [...]}`.

### Timeline data

`assets/data/timelinejs.json` holds the records with a `date`, in the format of TimelineJS.

## JSON Data Feeds

The platform exposes several JSON endpoints for integration with external systems.

### Collection Metadata Feed

```
https://forschung.stadtgeschichtebasel.ch/assets/data/metadata.json
```

**Format**: JSON object with the array `objects`. Each entry holds the fields of the [public downloads](#public-downloads).

**Use Cases**:

- External aggregators
- Custom visualizations
- Data analysis tools

### Geospatial Data

The site builds this file from records that have `latitude` and `longitude` values. The DaSCH export writes no coordinates, so no collection item has its own coordinates and the file lists no collection items:

```
https://forschung.stadtgeschichtebasel.ch/assets/data/geodata.json
```

**Format**: GeoJSON FeatureCollection

**Example**:

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "objectid": "abb01313",
        "title": "Example Location"
      },
      "geometry": {
        "type": "Point",
        "coordinates": [7.5886, 47.5596]
      }
    }
  ]
}
```

## Schema.org Integration

All item pages include structured data using Schema.org vocabulary.

### Metadata Format

The platform embeds JSON-LD in item pages:

```html
<script type="application/ld+json">
  {
    "@context": "http://schema.org",
    "@type": "CreativeWork",
    "name": "Item Title",
    "description": "Item description",
    "creator": {
      "@type": "Organization",
      "name": "Creator Name"
    },
    "dateCreated": "1950-01-15",
    "image": "https://forschung.stadtgeschichtebasel.ch/objects/abb01313.jpg",
    "license": "https://creativecommons.org/licenses/by/4.0/"
  }
</script>
```

### Supported Types

- `CreativeWork`: General items
- `ImageObject`: Images
- `MediaObject`: Audio/video
- `Dataset`: Data files

### Testing Schema.org Markup

Use [Google's Rich Results Test](https://search.google.com/test/rich-results) to validate:

```
https://forschung.stadtgeschichtebasel.ch/items/abb01313.html
```

## OAI-PMH static repository

The template can generate an OAI-PMH static repository file:

```
https://forschung.stadtgeschichtebasel.ch/oai.xml
```

- The build generates this file only in the production environment (`utilities/oai.xml`).
- The front matter holds a placeholder gateway URL and the admin e-mail of the CollectionBuilder team. The project registered no OAI-PMH gateway.
- The site answers no OAI-PMH requests (`verb=...`). The path `/oai-pmh/` does not exist.

See [docs/oai-pmh.md](docs/oai-pmh.md) for the format.

## Rate Limiting and Best Practices

### DaSCH DSP-API

- **Authentication**: The export reads public data anonymously.
- **Pagination**: The API returns 25 resources per page. The script follows `knora-api:mayHaveMoreResults`.
- **Retries**: The script retries each request 3 times.
- **Error Handling**: Any error after the last retry stops the export.
- **Load**: Run the export only when needed. Do not run it in a loop.

### Client-Side APIs

- **Lazy Loading**: Images use lazy loading by default
- **Pagination**: Large datasets are paginated
- **Caching**: Browser caching enabled for static JSON files

## CORS and Cross-Origin Access

GitHub Pages sends the header `access-control-allow-origin: *` for static files, for example `/assets/data/metadata.json`. The repository sets no CORS headers of its own. If the hosting changes, the new host must send this header.

## Authentication and Security

### Production Environment

- **HTTPS Only**: All API requests use HTTPS
- **API Keys**: Never commit keys to version control
- **Environment Variables**: Store credentials in `.env` file
- **CI/CD Secrets**: Use GitHub Secrets for automated builds

### Development Environment

For local development:

```bash
# Never commit this file
echo ".env" >> .gitignore

# Store credentials securely
chmod 600 .env
```

## Data Model Reference

See [README.md#data-model](README.md#data-model) for the complete data model with field descriptions.

### Key Fields

| Field             | Type   | Description                               | Example                          |
| ----------------- | ------ | ----------------------------------------- | -------------------------------- |
| `objectid`        | String | Unique identifier                         | `abb01313`                       |
| `title`           | String | Item title                                | `"Spalentor, Basel"`             |
| `date`            | String | Date in EDTF format                       | `1950-01-15`                     |
| `coverage`        | String | Historical period (German)                | `20. Jahrhundert`                |
| `object_location` | String | URL of the original file on DaSCH         | `https://ingest.dasch.swiss/...` |
| `type`            | String | Media type (Image, Text, Video, etc.)     | `Image`                          |
| `format`          | String | MIME type                                 | `image/jpeg`                     |
| `rights`          | String | Rights statement                          | `Public Domain`                  |
| `license`         | String | License URL                               | `https://creativecom…`           |
| `creator`         | String | Creator/author                            | `Staatsarchiv Basel`             |
| `publisher`       | String | Publisher                                 | `Stadt.Geschichte…`              |
| `language`        | String | ISO 639-2 language code                   | `ger`                            |
| `isPartOf`        | String | Parent collection/series (DOI/identifier) | `10.5281/zenodo…`                |

### EDTF Date Support

The platform supports [Extended Date/Time Format (EDTF)](https://www.loc.gov/standards/datetime/):

- Years: `1950`
- Year-Month: `1950-05`
- Full dates: `1950-05-15`
- Uncertain: `1950?`
- Approximate: `1950~`
- Ranges: `1950/1960`

## Extending the API

To add new API endpoints or data feeds:

1. **Generate data** in Jekyll build process (using `_plugins/` or data files)
2. **Create JSON output** in `assets/data/`
3. **Document the endpoint** in this file
4. **Add access headers** if needed in `_config.yml`

Example plugin for custom JSON feed:

```ruby
# _plugins/custom_feed.rb
Jekyll::Hooks.register :site, :post_write do |site|
  custom_data = site.collections['items'].docs.map do |doc|
    {
      'id' => doc.data['objectid'],
      'custom_field' => doc.data['custom_field']
    }
  end

  File.write('_site/assets/data/custom-feed.json', custom_data.to_json)
end
```

## Additional Resources

- [DaSCH](https://www.dasch.swiss/)
- [DSP-API Documentation](https://docs.dasch.swiss/latest/DSP-API/)
- [CollectionBuilder Documentation](https://collectionbuilder.github.io/cb-docs/)
- [Schema.org Vocabulary](https://schema.org/)
- [OAI-PMH Protocol](http://www.openarchives.org/OAI/openarchivesprotocol.html)
- [EDTF Specification](https://www.loc.gov/standards/datetime/)

## Support

For API-related questions:

- **Issues**: [GitHub Issues](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/issues)
- **Documentation**: Check [docs/](docs/) folder for technical details

---

Have suggestions for improving this documentation? [Contribute!](CONTRIBUTING.md)
