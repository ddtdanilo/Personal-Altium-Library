# Changelog

All notable changes to this repository are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project uses [Semantic Versioning](https://semver.org/) for releases.

## [Unreleased]

### Added

- Added 264 symbols and 167 footprints in the December 2026 collection;
  retained every original entry.
- Searchable component catalog with sourcing data, model references, provenance
  and explicit missing-data findings; Markdown inventory and local JSON search.
- `llms.txt` discovery index and reproducible catalog freshness checks in CI.
- Library conventions and a measured import validation report.
- PCB-inspired README banner, quick download/search links, and optional
  Buy Me a Coffee support through the README and GitHub Sponsor button.

### Changed

- Both native Altium libraries now contain 345 symbols and 273 footprints.
- Preserved 214 unique embedded 3D payloads from the original and imported libraries.
- Library manifest counts are read from the saved binaries instead of hard-coded.
- Added 634 canonical metadata and provenance parameters through Altium.
- Redirected 25 obsolete footprint library restrictions to the merged PcbLib
  without changing pin maps; corrected the IRLML6344 default designator to Q?.
- Added verified TI datasheets and DAC8571/OPA4187 descriptions.

### Removed

- Dependabot update configuration, as requested. Repository validation remains enabled.

## [1.0.0] - 2026-07-25

### Added

- Public baseline of 81 schematic symbols and 106 PCB footprints.
- Comprehensive installation, contribution, validation, security, and support
  documentation.
- Machine-readable library manifest with SHA-256 integrity metadata.
- Dependency-free repository validation and continuous integration.
- Issue forms, pull request template, code ownership, and automated dependency
  update configuration.
- Instructions for automated coding agents.

### Changed

- Rewrote the project overview and component catalog in clear English.
- Declared the CERN-OHL-P-2.0 license for the library and documentation.

[Unreleased]: https://github.com/ddtdanilo/Personal-Altium-Library/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/ddtdanilo/Personal-Altium-Library/releases/tag/v1.0.0
