# forschung.stadtgeschichtebasel.ch

Open-source code of the **digital research data platform** for [Stadt.Geschichte.Basel](https://stadtgeschichtebasel.ch) — a major historical research initiative hosted at the University of Basel.

[![GitHub issues](https://img.shields.io/github/issues/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch.svg)](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/issues)
[![GitHub forks](https://img.shields.io/github/forks/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch.svg)](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/network)
[![GitHub stars](https://img.shields.io/github/stars/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch.svg)](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/stargazers)
[![GitHub license](https://img.shields.io/github/license/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch.svg)](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/blob/main/LICENSE)

[![DOI](https://zenodo.org/badge/636744069.svg)](https://doi.org/10.5281/zenodo.24995571)
[![Software Heritage](https://archive.softwareheritage.org/badge/origin/https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/)](https://archive.softwareheritage.org/browse/origin/?origin_url=https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch)
[![Latest release](https://img.shields.io/github/v/release/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch?include_prereleases)](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/releases)

## 🗄️ Archive and reuse

This repository is the archive of the **source code** of the research data platform. The research data itself lives at DaSCH. This section tells a future user what to find, cite and reuse.

### What the archive contains

- **This repository**: the Jekyll site, the export script `.github/workflows/process_data.py`, the tests and the documentation. It holds no research data, no media and no credentials.
- **The research data**: [DaSCH project 0856](https://app.dasch.swiss/project/OVf9fHCnT5qRzQc0ZRW_TQ/data) is the authoritative source. The export script reads it anonymously and builds the CSV and JSON files.
- **The built site**: [forschung.stadtgeschichtebasel.ch](https://forschung.stadtgeschichtebasel.ch) shows the data. Its images and files load from DaSCH servers.
- **Code archives**: [Zenodo](https://doi.org/10.5281/zenodo.24995571) (the GitHub–Zenodo integration archives the source only) and [Software Heritage](https://archive.softwareheritage.org/browse/origin/?origin_url=https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch) keep copies of the code.

### Versions

| Version | Data source | Content                                                                                            |
| ------- | ----------- | -------------------------------------------------------------------------------------------------- |
| v0.9.0  | Omeka S     | The last Omeka-based version. Source code only. It cannot rebuild the site.                        |
| v1.0.0  | DaSCH       | The final version. It reads data from DaSCH project 0856 (see [Status](#-status-of-this-version)). |

Check the [GitHub releases](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/releases) for the release state. The [CHANGELOG](CHANGELOG.md) lists the changes.

### Public data API

The site is static. It offers these files without a server:

| Resource       | Location                                         | Content                                                            |
| -------------- | ------------------------------------------------ | ------------------------------------------------------------------ |
| CSV download   | `/assets/data/metadata.csv`                      | One row for each parent and each child                             |
| JSON download  | `/assets/data/metadata.json`                     | The same records as `{"objects": [...]}`                           |
| IIIF manifests | `/objects/manifests/<objectid>.json`             | One IIIF Presentation 3.0 file for each parent with a public image |
| ARKs           | Columns `ark` and `ark_version` of the downloads | Persistent links that resolve at DaSCH                             |

[API.md](API.md) lists all columns and the field mapping.

### Identifiers and metadata model

- `objectid` identifies a record, for example `abb01313` (parent) or `m01313` (child).
- `parentid` links a child to its parent. Parents have an empty `parentid`.
- `ark` is the persistent DaSCH identifier of the record. `ark_version` is the ARK of one fixed version.
- `iiif_manifest` is the manifest URL of a parent. Children are canvases in the manifest of their parent.
- An ARK resolves to DaSCH, not to this site. Item pages cite the page URL under "Bevorzugte Zitierung".

The [Data Model](#-data-model) section and [docs/metadata.md](docs/metadata.md) describe the metadata fields.

### Licenses

- **Software**: [MIT License](LICENSE).
- **Collection items**: each child record has its own license in the `license` column. The value is a license URI, for example Creative Commons or RightsStatements.org. Parent records have an empty `license`.
- **Rights text**: the `rights` column holds the free text of the rights statement.
- **Metadata exports**: the metadata downloads of the data page are under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). This does not cover media files or the rights of single items.
- **Media**: media files are not part of this repository and not under the MIT License.

### Dependencies

The build and the site depend on these external services:

- DaSCH DSP-API (`api.dasch.swiss`) for the metadata
- DaSCH IIIF image server (`iiif.dasch.swiss`) and ingest server (`ingest.dasch.swiss`) for images and files
- DaSCH ARK resolver (`ark.dasch.swiss`) for the persistent links
- GitHub Pages for hosting

[ARCHIVE.md](ARCHIVE.md) explains how to rebuild the site without DaSCH, how to serve a preserved copy, and the full list of dependencies.

### Known limitations

- The project ends on 31 December 2026. No one maintains the site, the data or this repository after that date.
- Media that DaSCH does not release to anonymous users show a placeholder image and have no file link.
- The site needs the external services above. If a service stops, images, files, ARK links or a rebuild fail.
- A new import at DaSCH can create new ARKs. Old ARKs may then fail. Only DaSCH can prevent this.

### How to cite

Cite the software and the research data separately.

- **Software**: cite the Zenodo concept DOI [10.5281/zenodo.24995571](https://doi.org/10.5281/zenodo.24995571). It always points to the latest version. To cite one release, use its version DOI. The version DOI of v0.9.0 is [10.5281/zenodo.24995870](https://doi.org/10.5281/zenodo.24995870). The Software Heritage ID (SWHID) of v0.9.0 is [`swh:1:rel:0cac03ac18cb3a573bdaa717306b4f1addf9a9a5`](https://archive.softwareheritage.org/swh:1:rel:0cac03ac18cb3a573bdaa717306b4f1addf9a9a5). [CITATION.cff](CITATION.cff) holds the metadata.
- **Research data**: cite DaSCH project 0856 by its ARK [https://ark.dasch.swiss/ark:/72163/1/0856](https://ark.dasch.swiss/ark:/72163/1/0856). Cite one item by the value of its `ark` column. Cite a fixed version of an item by the value of its `ark_version` column.

### More documents

- [Accessibility statement](pages/accessibility.md) (German; live at [`/barrierefreiheitserklaerung.html`](https://forschung.stadtgeschichtebasel.ch/barrierefreiheitserklaerung.html)). It covers this platform only. It records the final check of 16 December 2026 and the known barriers with alternatives.
- [SETUP.md](SETUP.md) and [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [SECURITY.md](SECURITY.md)
- [ARCHIVE.md](ARCHIVE.md)

## 🔎 Overview

Welcome to [Stadt.Geschichte.Basel](https://stadtgeschichtebasel.ch/), a historical research project at the University of Basel in Switzerland, funded with over 9 million Swiss Francs from public and private sources, running from 2017 to 2026. It is a comprehensive digital and print project that aims to present the multifaceted history of Basel from its earliest beginnings to the present day. Visit [Stadt.Geschichte.Basel](https://stadtgeschichtebasel.ch) to see how our digital portal brings Basel's history to life.

Stadt.Geschichte.Basel seeks to bridge research gaps and present historical findings in accessible formats. Our project encompasses an [extensive nine-volume book series](https://www.merianverlag.ch/buecher/stadt.geschichte.basel.html), an overview volume, a digital portal, and a digital platform for research data. Hosted at the University of Basel, this project aims to make historical research and insights accessible to scholars and the public like never before.

This repository contains the **source code for the research data platform**, built with [CollectionBuilder-CSV](https://collectionbuilder.github.io/), a static site generator based on [Jekyll](https://jekyllrb.com/) and deployed via [GitHub Pages](https://pages.github.com/).  
The collection data is maintained in the project [Stadt.Geschichte.Basel at DaSCH](https://app.dasch.swiss/project/OVf9fHCnT5qRzQc0ZRW_TQ/data), the Swiss National Data and Service Center for the Humanities.

## 📌 Status of this version

Version 1.0.0 is the final release of this software. The platform reads its data from [DaSCH](https://www.dasch.swiss/) (issue #240). Version 0.9.0 was the last Omeka-based version. This project gives no promise of future maintenance or support.

The source archive (Git tag and Zenodo) contains source code only. It holds no research data, collection media or credentials. The final website archive `sgb-research-archive.tar.gz` (exports, manifests, thumbnails, public PDFs and the rendered site) will be a separate file attached to the GitHub release, with its `.sha256` file; see [ARCHIVE.md](ARCHIVE.md). At project closure, the project team deposits it by hand in one collective Zenodo record together with the website archives of the portal and the documentation. The website archive gets no DOI of its own. The source archive includes only site assets, such as logos and screenshots. The test fixtures in `tests/fixtures/` hold trimmed DaSCH responses, with a few collection titles and descriptions. The build needs access to the public DaSCH DSP-API. Visitors load images and files directly from DaSCH servers. The export renders PDF thumbnails into `objects/thumbs/`.

## ⚙️ Features

- **Static Site Generator**: Fast, scalable, minimal-maintenance architecture using Jekyll.
- **Interactive Metadata Exploration**: Timelines, filters, annotations, and visualizations.
- **Inclusive Metadata Practices**: Based on our [Manual for Creating Non-Discriminatory Metadata](https://maehr.github.io/diskriminierungsfreie-metadaten/).
- **Accessibility**: [WCAG 2.2](https://www.w3.org/WAI/standards-guidelines/wcag/) level AA is the target. The project makes no conformance claim. The design follows the [Neurodiversity Design System](https://neurodiversity.design/) guidelines. The [accessibility statement](pages/accessibility.md) lists the tests and the known barriers.
- **Open Standards**: Schema.org, Open Graph, EDTF support, and reusable modular components.

### 🔧 Project-Specific Extensions to CollectionBuilder

The technical basis for Stadt.Geschichte.Basel's research data platform is provided by [CollectionBuilder](https://collectionbuilder.github.io/), an open source framework for creating metadata-driven digital collections. CollectionBuilder is a project maintained by the University of Idaho Library's [Digital Initiatives](https://www.lib.uidaho.edu/digital/) and the [Center for Digital Inquiry and Learning](https://cdil.lib.uidaho.edu) (CDIL) following the [Lib-Static](https://lib-static.github.io/) methodology.

The basic theme is created using [Bootstrap](https://getbootstrap.com/).
Metadata visualizations are built using open source libraries such as [DataTables](https://datatables.net/), [Spotlight gallery](https://github.com/nextapps-de/spotlight), [lazysizes](https://github.com/aFarkas/lazysizes), [Lunr.js](https://lunrjs.com/) and [Leaflet](https://leafletjs.com/).
Object metadata is exposed using [Schema.org](http://schema.org) and [Open Graph protocol](http://ogp.me/) standards.

For more information on CollectionBuilder, visit the [Docs](https://collectionbuilder.github.io/cb-docs/).

Stadt.Geschichte.Basel has extended CollectionBuilder with some features that are not (yet) included in the CollectionBuilder project. These are the following extensions:

- **List Visualization**: In addition to wordclouds, fields can be visualized in a list including their frequencies.
- **EDTF Timeline Page**: Based on the existing solution, an enhanced timeline was created that supports year numbers in Extended Date/Time Format ([EDTF](https://www.loc.gov/standards/datetime/)).
- **Item Layout "Geodata"**: Definition of a new display_template ("geodata"). An interactive map was created as a new item view to display `geojson` files.
- **Item Layout "Table"**: Tabular data is read from `csv` files and displayed as an interactive table with search and filter features directly on the item page.
- **Multi-Language Support for Theming**: So far, German and Spanish are supported. English is the default language.
- **Trigger Warning**: To draw attention to possibly sensitive contents of the collection, a trigger warning has been added, which appears once when the page is visited.
- **Report Button**: A button has been added to the item view that allows the user to report incorrect data.
- **Website Layout**: The different collection display options were reorganized and are now accessible on a central collection page, with buttons to switch views. Webdesign adjustments and were incorporated with the [Neurodiversity Design System](https://neurodiversity.design/) in mind to provide a coherent visual appearance.
- **GitHub Actions**: GitHub actions have been added to check code for correct formatting and to automatically build the site, including processing the data from [DaSCH](https://app.dasch.swiss/project/OVf9fHCnT5qRzQc0ZRW_TQ/data).
- **Use of prettier**: All files were formatted using [prettier](https://prettier.io/).

## 🧱 Data Model

Metadata for items featured on the research data platform is provided according to a data model developed by the Stadt.Geschichte.Basel Research Data Management Team to meet the requirements of the wide range of sources used in the project. The data model (and the subsequent annotation process) follow the [Manual for Creating Non-Discriminatory Metadata for Historical Sources and Research Data](https://maehr.github.io/diskriminierungsfreie-metadaten/) developed by Stadt.Geschichte.Basel.

In addition to the data from the nine books, the research data platform also provides access to content from other publications produced as part of the project, including static versions of the interactive data stories along with the media objects used in them. Metadata for these objects -- which are not part of the nine volumes of Stadt.Geschichte.Basel -- was generated with the help of AI.

### Identifiers

All objects on the platform have a unique identifier. The annotation of research data that is part of book publications is designed such that each metadata object is assigned a five-digit number that serves as an identifier with the prefix `abb`, e.g., `abb01313`. This metadata object contains one or more subordinate media objects with their own identifiers, each with the prefix `m`. Both object types use the same five-digit number following the prefix—for example, `m01313` for `abb01313`. If a metadata object has more than one subordinate media object, the identifiers of the subordinate objects are supplemented with sequential numbering: `m01313_1`, `m01313_2`, and so on.

For data sets not originating from the nine volumes, different identifiers were assigned; this primarily applies to the Data Stories and related content. The Data Stories themselves are assigned IDs according to the scheme `ds-[Title]` for the Data Story’s metadata object and `m-[Title]` for the respective subordinate media object. The media from the Data Stories are accordingly assigned identifiers following the pattern `ds-[Title]-[n]` and `m-[Title]_[n]`.

The data model has no subject field. Stadt.Geschichte.Basel decided not to assign subject terms to its collection objects. The [decision record](https://github.com/Stadt-Geschichte-Basel/stadt-geschichte-basel.github.io/issues/104) explains this decision.

```mermaid
    classDiagram
    direction LR
        class metadata {
            id
            title
            description
            temporal
            language &lpar;ISO 639 code&rpar;
            [isPartOf;isPartOf] &lpar;Data DOIs&rpar;
            ark
            ark_version
            iiif_manifest
        }
        class media {
            id
            title
            description
            [abstract] &lpar;alt-attribute for alternative text&rpar;
            [creator] &lpar;incl. link to institution&rpar;
            [publisher] &lpar;incl. link to institution&rpar;
            date
            temporal
            type
            format
            extent
            [source] &lpar;source and catalogue link&rpar;
            language &lpar;ISO 639 code&rpar;
            [relation] &lpar;internal links, link to GitHub&rpar;
            rights
            license
            ark
            ark_version
        }
    metadata "n" --> "m" media
    style metadata stroke:#3a1e3e,fill:#fff,color:#3a1e3e
    style media stroke:#3a1e3e,fill:#fff,color:#3a1e3e
```

> [!WARNING]
> In the source data, `temporal` refers to the period (e.g. “19th century”), while CollectionBuilder uses `coverage` for this purpose. Allowed values:
> `Frühgeschichte`, `Antike`, `Mittelalter`, `Frühe Neuzeit`, `19. Jahrhundert`, `20. Jahrhundert`, `21. Jahrhundert`.

## 🚀 Getting Started

### 📋 Prerequisites

Ensure you have the following tools installed:

- [Node.js](https://nodejs.org/) and [npm](https://npmjs.com/) (for package management and build scripts)
- [Ruby](https://rubyonrails.org/) and [bundler](https://bundler.io/) (for Jekyll)
- [uv](https://docs.astral.sh/uv/) (for Python dependency management)

### 🔧 Installation

#### Option 1: Quick Setup (Recommended)

Use npm scripts to install all dependencies:

```bash
npm run setup
```

This will install Node.js dependencies, Ruby gems, and Python packages.

#### Option 2: Manual Installation

Install dependencies step by step:

```bash
# Install npm dependencies
npm install

# Install Ruby gems
npm run install:ruby
# or manually: bundle config set --local path 'vendor/bundle' && bundle install

# Install Python dependencies
npm run install:python
# or manually: uv sync
```

### ⚙️ Configuration

The export reads the DaSCH DSP-API anonymously. It needs no secrets and no `.env` file. To change a default, copy `.env.example` to `.env`. All variables are optional:

```bash
DSP_API_URL=https://api.dasch.swiss
DSP_PROJECT_SHORTCODE=0856
DSP_ONTOLOGY_NAME=SGB
DSP_INGEST_URL=https://ingest.dasch.swiss
```

`npm run populate` does not read `.env`. To use your overrides, run:

```bash
uv run --env-file .env .github/workflows/process_data.py
```

> [!NOTE]
> The defaults point to the public DaSCH project with shortcode `0856`. The export fails when the API returns an error.

### 📊 Data Processing

Process the collection data from DaSCH:

```bash
npm run populate
```

### 🛠 Development

Start the local development server:

```bash
npm run dev
# or alternatively: npm run serve
# or manually: bundle exec jekyll serve
```

The site will be available at `http://127.0.0.1:4000`.

### 📦 Production Build

Build the site for production:

```bash
npm run build:production
# or manually: rake deploy
```

For a standard Jekyll build without production optimizations:

```bash
npm run build
# or manually: bundle exec jekyll build
```

### 🧹 Available npm Scripts

| Script                     | Description                               |
| -------------------------- | ----------------------------------------- |
| `npm run setup`            | Complete setup: install all dependencies  |
| `npm run install:ruby`     | Install Ruby gems with bundler            |
| `npm run install:python`   | Install Python dependencies with uv       |
| `npm run install:all`      | Install both Ruby and Python dependencies |
| `npm run dev`              | Start Jekyll development server           |
| `npm run serve`            | Alias for `dev`                           |
| `npm run build`            | Build Jekyll site                         |
| `npm run build:production` | Build site with production settings       |
| `npm run populate`         | Process data from the DaSCH DSP-API       |
| `npm run clean`            | Remove generated data and objects         |
| `npm run format`           | Format code with Prettier                 |
| `npm run check`            | Check formatting, Python linting, types   |

## 💡 Usage Examples

### Common Workflows

#### 1. First-Time Setup

```bash
# Clone the repository
git clone https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch.git
cd forschung.stadtgeschichtebasel.ch

# Install all dependencies
npm run setup

# Start development server
npm run dev
```

#### 2. Daily Development

```bash
# Start the development server (with auto-reload)
npm run dev

# Make changes to files in:
# - _layouts/     (page templates)
# - _includes/    (reusable components)
# - pages/        (site pages)
# - assets/       (CSS, JavaScript, images)

# Jekyll automatically rebuilds when files change
# Refresh your browser to see updates
```

#### 3. Working with Data

```bash
# Fetch latest data from DaSCH
npm run populate

# Clean old data before fetching new
npm run clean && npm run populate

# View generated metadata
cat _data/sgb-metadata-csv.csv
```

#### 4. Code Formatting

```bash
# Check code formatting (useful before committing)
npm run check

# Auto-format all code
npm run format

# Format and commit
npm run format && git add . && git commit -m "style: format code"
```

#### 5. Building for Production

```bash
# Build with production optimizations
npm run build:production

# Or use standard build
npm run build

# Output is in _site/ directory
ls -la _site/
```

### Advanced Workflows

#### Working on a Specific Feature

```bash
# Create a feature branch
git checkout -b feature/my-new-feature

# Make changes and test locally
npm run dev

# Format code
npm run format

# Commit changes
git add .
git commit -m "feat: describe the change"

# Push to GitHub
git push origin feature/my-new-feature
```

#### Testing Different Ruby Versions

```bash
# Switch Ruby version with rbenv
rbenv install 3.1.0
rbenv local 3.1.0

# Reinstall dependencies
bundle install

# Test the site
npm run dev
```

#### Debugging Build Issues

```bash
# Run Jekyll with verbose output
bundle exec jekyll build --verbose --trace

# Check Jekyll doctor
bundle exec jekyll doctor

# Clean and rebuild
rm -rf _site .jekyll-cache
bundle exec jekyll build
```

#### Working Without Network Access

The export needs no credentials. If you have no network access to DaSCH:

```bash
# Use existing sample data (if available)
# The repository may include sample metadata files

# Or work on frontend/template changes only
npm run dev

# Your changes to layouts and styling will still work
```

### Configuration Changes

#### Changing Site Title

Edit `_config.yml`:

```yaml
title: Your Custom Title
tagline: Your custom tagline
description: Your custom description
```

Restart the dev server after config changes:

```bash
# Stop with Ctrl+C, then restart
npm run dev
```

#### Adding a New Page

```bash
# Create a new page in pages/
cat > pages/my-new-page.md << 'EOF'
---
title: My New Page
layout: page
permalink: /my-new-page/
---

# My New Page Content

Your content here...
EOF

# The page is now available at /my-new-page/
```

#### Customizing Theme Colors

Edit `_data/theme.yml`:

```yaml
# Primary colors
primary-color: "#3a1e3e"
secondary-color: "#e8b4b8"
link-color: "#3a1e3e"
# Or edit CSS directly in assets/css/
```

## 📖 Documentation

This project has comprehensive documentation to help you get started and contribute:

### For Users

- **[README.md](README.md)** (this file) - Project overview and quick start
- **[Website](https://forschung.stadtgeschichtebasel.ch)** - Live platform

### For Contributors

- **[SETUP.md](SETUP.md)** - Detailed setup guide for new contributors
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - How to contribute to the project
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Common issues and solutions
- **[API.md](API.md)** - API documentation and data integration guide
- **[ARCHIVE.md](ARCHIVE.md)** - Preservation, rebuild without DaSCH, serving a preserved copy
- **[SECURITY.md](SECURITY.md)** - Security status and how to report an issue

### Technical Documentation

- **[docs/](docs/)** - Technical documentation directory
  - [docs/index.md](docs/index.md) - Documentation index and navigation
  - [docs/metadata.md](docs/metadata.md) - Metadata structure and fields
  - [docs/plugins.md](docs/plugins.md) - Jekyll plugins documentation
  - [docs/maps.md](docs/maps.md) - Geographic visualization
  - [docs/localization.md](docs/localization.md) - Multi-language support
  - And [many more technical guides](docs/index.md)

### External Resources

- **[CollectionBuilder Documentation](https://collectionbuilder.github.io/cb-docs/)** - Framework documentation
- **[Jekyll Documentation](https://jekyllrb.com/docs/)** - Static site generator
- **[Bootstrap Documentation](https://getbootstrap.com/docs/)** - Frontend framework

## 🐕‍🦺 Support

This project is maintained by [@Stadt-Geschichte-Basel](https://github.com/Stadt-Geschichte-Basel). The project ends on 31 December 2026. The repository receives no further support or updates after that date.

| Type                                  | Platforms                                                                                                  |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| 🚨 **Bug Reports**                    | [GitHub Issue Tracker](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/issues) |
| 🎁 **Feature Requests**               | [GitHub Issue Tracker](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/issues) |
| 🛡 **Report a security vulnerability** | See [SECURITY.md](SECURITY.md)                                                                             |
| 💬 **General Questions**              | [GitHub Issue Tracker](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/issues) |
| 📚 **Documentation Issues**           | [GitHub Issue Tracker](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/issues) |

## 🤝 Contributing

We welcome contributions! Please read our [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on submitting issues and pull requests.

## 📌 Versioning

We use [Semantic Versioning](https://semver.org/).
Available versions: [GitHub Tags](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/tags)

## 👥 Authors

- **Moritz Mähr** — [@maehr](https://github.com/maehr)
- **Nico Görlich** — [@koilebeit](https://github.com/koilebeit)
- **Moritz Twente** — [@mtwente](https://github.com/mtwente)

See the full list of [contributors](https://github.com/Stadt-Geschichte-Basel/forschung.stadtgeschichtebasel.ch/graphs/contributors).

## 📜 License

This codebase is released under the [MIT License](LICENSE).
**Note:** Content and media objects on [forschung.stadtgeschichtebasel.ch](https://forschung.stadtgeschichtebasel.ch) are _not_ included under this license. See the `license` and `rights` fields of each item.

External libraries under `assets/lib/` are licensed separately.
