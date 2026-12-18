# Changelog

All notable changes to this project are documented here.

## Unreleased (planned v1.0.0)

<!-- Replace this heading with "## v1.0.0 (<release date>)" at release. -->

This is the first release that reads its data from DaSCH. The platform no longer uses the Omeka S instance.
The source archive contains source code only. It holds no research data. The data archive is a separate file attached to the release (see ARCHIVE.md). The build needs access to the public DaSCH DSP-API.

### ⚠ BREAKING CHANGES

- The data export reads the DaSCH DSP-API instead of Omeka S (#293)

### Features

- Read collection from DaSCH DSP-API (#293)
- Add DaSCH ARKs, version ARKs and IIIF manifests to the data export, the item pages and the public downloads (#297, #298)
- Open PDF thumbnails in child modals in the browser (#298)
- Attach the website archive to the final GitHub release (#299)

### Bug Fixes

- Improve keyboard focus, labels, target size, view switchers, modals and copy buttons (#299)
- Escape CSV quotes and keep generated exports out of the source tree (#299)

### Documentation

- Address open review comments from #293
- Remove the test-phase notice from the home page
- Describe archive and reuse, software and data citation, and the security status (#299)
- Add the archive and rebuild guide `ARCHIVE.md` and record the data state of the final export

## v0.9.0 (2026-12-09)

This is the last Omeka-based version. It is not the final archive. Version 1.0.0 will use DaSCH as data source.
This release contains source code only. It holds no research data. The tag cannot rebuild the site after the Omeka S instance closes.
The project is a fork of [CollectionBuilder-CSV](https://github.com/CollectionBuilder/collectionbuilder-csv). This log lists notable changes after the fork. Commits without a Conventional Commit prefix appear under "Other".

### Bug Fixes

- Lowercase on subjects (#34)
- Better font support fix #27 (#35)
- Fix #29 url config (#37)
- Adapt link styles for dark bg
- Amend imprint URL
- Parsing creator field (#114)
- #125 daily update (#127)
- Fix #147 (#148)
- Remove subject field from platform docs and export (#270)
- Fix skip link and load focus, announce result count, exclude thumbnail path (#272)
- Skip TIFF originals as card preview (#274)
- Give no file link for private media and placeholders (#276)
- Restore interactive GeoJSON maps (#281)
- Remove Umami analytics and update privacy page (#286)

### Documentation

- Prepare pages for project closure (#288)
- Update manual title (#289)
- Disclose Omeka and GitHub requests, update project end (#290)

### Feat

- Language docs (#19)

### Other

- Data export, data model docs, button groups (#237)
- DataTables for multiple datasets (#232)

### Features

- Font added fix #22 (#25)
- Add analytics #38 (#39)
- Simple report (#47)
- Privacy statement added (#46)
- EDTF Timeline (#52)
- Trigger warning added (#48)
- Add barrierefreiheitserklärung (#79)
- Add links to footer
- Add Impressum link
- More accurate class name
- Add robots.txt to fix #81 (#113)
- Add page for CB workshops (#122)
- Fix #95 (#128)
