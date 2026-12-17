# API Documentation

This document describes the APIs and data interfaces used in the forschung.stadtgeschichtebasel.ch project.

## Table of Contents

- [Overview](#overview)
- [DaSCH DSP-API](#dasch-dsp-api)
- [Data Processing Pipeline](#data-processing-pipeline)
- [Internal APIs](#internal-apis)
- [JSON Data Feeds](#json-data-feeds)
- [Schema.org Integration](#schemaorg-integration)
- [OAI-PMH Endpoint](#oai-pmh-endpoint)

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
    E -->|Harvesting| H[OAI-PMH Endpoint]

    style A fill:#e8b4b8,stroke:#3a1e3e
    style E fill:#e8b4b8,stroke:#3a1e3e
    style H fill:#e8b4b8,stroke:#3a1e3e
```

**Key Components**:

- **DaSCH DSP-API**: Primary source for collection metadata
- **Jekyll Data Files**: Static JSON/CSV files generated from the DSP-API
- **JavaScript APIs**: Client-side data access through Lunr.js and custom scripts
- **OAI-PMH**: Metadata harvesting endpoint for external systems

## DaSCH DSP-API

The platform reads the collection from the project "Stadt.Geschichte.Basel" (shortname `sgb`, shortcode `0856`) at [DaSCH](https://www.dasch.swiss/), the Swiss National Data and Service Center for the Humanities.

- Project page: [app.dasch.swiss](https://app.dasch.swiss/project/OVf9fHCnT5qRzQc0ZRW_TQ/data)
- Project IRI: `http://rdfh.ch/projects/OVf9fHCnT5qRzQc0ZRW_TQ`
- Ontology: `SGB` with the classes `Parent`, `Image`, `Document`, `Text` and `ResourceWithoutMedia`
- Each resource has an ARK, for example `https://ark.dasch.swiss/ark:/72163/1/0856/...`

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

- `ark`: the persistent ARK of the record at DaSCH.
- `ark_version`: the ARK of the current version of the record.
- `iiif_manifest`: the URL of the IIIF Presentation manifest. Only parent records have this column filled.

The export stops when a resource has no ARK or an ARK with a wrong prefix, so `ark` is never empty. `ark_version` is empty when DaSCH gives no version ARK. `iiif_manifest` is empty for children and for parents without a viewable image. Item pages hide an empty row.
Each manifest is a IIIF Presentation 3.0 JSON file. It lists the viewable images of the parent and its children.
Open the manifest URL in a IIIF viewer, or drag the IIIF logo from the item page into a viewer.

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

#### CSV Metadata File

Location: `_data/sgb-metadata-csv.csv`

Contains all item metadata in CSV format for Jekyll processing.

**Key Columns**:

- `objectid`: Unique identifier (e.g., `abb01313`)
- `title`: Item title
- `description`: Item description
- `creator`: Creator/author
- `date`: Date of creation
- `temporal`: Historical period
- `type`: Media type
- `format`: File format
- `filename`: Media filename

#### JSON Metadata File

Location: `_data/sgb-metadata-json.json`

Contains metadata in JSON format for JavaScript processing.

**Structure**:

```json
[
  {
    "objectid": "abb01313",
    "title": "Example Item",
    "description": "Item description",
    "date": "1950-01-15",
    "temporal": "20. Jahrhundert",
    "filename": "abb01313.jpg",
    "type": "Image",
    "format": "image/jpeg"
  }
]
```

## Internal APIs

The platform provides several JavaScript-based APIs for client-side functionality.

### Lunr.js Search Index

Location: `assets/data/lunr-index.json` (generated during build)

**Purpose**: Full-text search functionality

**Usage**:

```javascript
// Initialize Lunr index
const idx = lunr.Index.load(indexData);

// Search
const results = idx.search("query");
```

### Data JSON

Location: `assets/data/metadata.json`

**Purpose**: Client-side access to all metadata

**Usage**:

```javascript
fetch("/assets/data/metadata.json")
  .then((response) => response.json())
  .then((data) => {
    // Process metadata
    data.forEach((item) => {
      console.log(item.title);
    });
  });
```

### Timeline Data

Location: `assets/data/timeline-data.json` (generated for timeline page)

**Purpose**: Date-sorted items for timeline visualization

**Structure**:

```json
[
  {
    "objectid": "abb01313",
    "title": "Example",
    "date": "1950-01-15",
    "year": 1950,
    "temporal": "20. Jahrhundert"
  }
]
```

## JSON Data Feeds

The platform exposes several JSON endpoints for integration with external systems.

### Collection Metadata Feed

```
https://forschung.stadtgeschichtebasel.ch/assets/data/metadata.json
```

**Format**: Array of objects with full metadata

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

## OAI-PMH Endpoint

The platform can optionally expose an OAI-PMH endpoint for metadata harvesting.

### Endpoint URL

```
https://forschung.stadtgeschichtebasel.ch/oai-pmh/
```

### Supported Verbs

#### Identify

```http
GET /oai-pmh/?verb=Identify
```

Returns information about the repository.

#### ListMetadataFormats

```http
GET /oai-pmh/?verb=ListMetadataFormats
```

Returns available metadata formats (Dublin Core, JSON-LD).

#### ListRecords

```http
GET /oai-pmh/?verb=ListRecords&metadataPrefix=oai_dc
```

Returns all records in the specified format.

#### GetRecord

```http
GET /oai-pmh/?verb=GetRecord&identifier=abb01313&metadataPrefix=oai_dc
```

Returns a single record.

### Metadata Formats

- **oai_dc**: Dublin Core (default)
- **json-ld**: JSON-LD with Schema.org

### Example Request

```bash
curl "https://forschung.stadtgeschichtebasel.ch/oai-pmh/?verb=ListRecords&metadataPrefix=oai_dc"
```

### Configuration

OAI-PMH settings in `_config.yml`:

```yaml
oai-pmh:
  enabled: true
  repository_name: "Stadt.Geschichte.Basel Research Data"
  admin_email: "your-email@example.com"
  base_url: "https://forschung.stadtgeschichtebasel.ch"
```

See [docs/oai-pmh.md](docs/oai-pmh.md) for more details.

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

The platform allows cross-origin access to JSON data feeds:

```yaml
# _config.yml
headers:
  "Access-Control-Allow-Origin": "*"
  "Access-Control-Allow-Methods": "GET, OPTIONS"
```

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
| `temporal`        | String | Historical period (German)                | `20. Jahrhundert`                |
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
- **Discussions**: [GitHub Discussions](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/discussions)
- **Documentation**: Check [docs/](docs/) folder for technical details

---

**Last updated**: 2025-11-11

Have suggestions for improving this documentation? [Contribute!](CONTRIBUTING.md)
