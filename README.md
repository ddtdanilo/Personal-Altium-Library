# Personal Altium Library

![Personal Altium Library — 345 symbols, 273 footprints, 214 embedded 3D models](assets/library-banner.svg)

[![Repository checks](https://github.com/ddtdanilo/Personal-Altium-Library/actions/workflows/quality.yml/badge.svg)](https://github.com/ddtdanilo/Personal-Altium-Library/actions/workflows/quality.yml)
[![Altium Designer](https://img.shields.io/badge/Altium_Designer-native_libraries-A5915F?logo=altiumdesigner&logoColor=white)](docs/USAGE.md)
[![License: CERN-OHL-P-2.0](https://img.shields.io/badge/license-CERN--OHL--P--2.0-397D91)](LICENSE)
[![Catalog](https://img.shields.io/badge/catalog-searchable_JSON-39B99A)](catalog/components.json)
[![Buy me a coffee](https://img.shields.io/badge/Buy_me_a_coffee-ddtdanilo-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/ddtdanilo)

**Less library hunting. More board building.**

Reusable schematic symbols, PCB footprints and embedded 3D models for Altium
Designer, with a component catalog you can search without opening Altium.
Maintained by **Danilo Díaz**, built from years of hands-on electronics work.

**[Browse every component](docs/INVENTORY.md) · [Download symbols](https://raw.githubusercontent.com/ddtdanilo/Personal-Altium-Library/main/AltiumLibraryDDT.SchLib) · [Download footprints](https://raw.githubusercontent.com/ddtdanilo/Personal-Altium-Library/main/AltiumLibraryDDT.PcbLib) · [Validation report](docs/IMPORT_REPORT.md)**

## What's on the bench

| Library | Contents | Count |
| --- | --- | ---: |
| [AltiumLibraryDDT.SchLib](AltiumLibraryDDT.SchLib) | Schematic symbols and component parameters | **345** |
| [AltiumLibraryDDT.PcbLib](AltiumLibraryDDT.PcbLib) | PCB footprints | **273** |
| Embedded in the PcbLib | Unique 3D model payloads | **214** |

Passives, connectors, development boards, power modules, wireless modules,
sensors, relays and integrated circuits. The December 2026 collection adds
264 symbols and 167 footprints while retaining every original entry.

| Looking for | Try searching |
| --- | --- |
| Compute and connectivity | `CON_CM5`, `ESP8266`, `RJ45` |
| Touch and user interfaces | `CY8CMBR3110`, `TOUCH`, `LED` |
| Power and supervision | `TPS3890`, `IRLML6344`, `LM2596` |
| Analog and sensing | `OPA4187`, `DAC8571`, `HX711` |

## Get building

```bash
git clone https://github.com/ddtdanilo/Personal-Altium-Library.git
```

1. Open your project in Altium Designer.
2. Open **Panels → Components → File-based Libraries Preferences**.
3. Install **both** `AltiumLibraryDDT.SchLib` and `AltiumLibraryDDT.PcbLib`.
4. Search for your part, place it and verify its pin-to-pad mapping in your design.

See [installation and updates](docs/USAGE.md) for details. Keep the two libraries
together when updating; symbols reference the merged PcbLib.

## Find a part in seconds

Browse the [complete inventory](docs/INVENTORY.md) on GitHub and search by
symbol name, manufacturer, ordering code or package. Or use the local CLI:

```bash
cd Personal-Altium-Library
python scripts/search_catalog.py TPS3890
python scripts/search_catalog.py "Texas Instruments" --json
python scripts/search_catalog.py --footprints SOIC
```

Search uses only Python's standard library. Multiple terms are combined with AND.
JSON results include parameters, footprint references, collection membership and
explicit missing-data findings.

### For scripts and AI tools

Start with **[llms.txt](llms.txt)**, then read the [catalog contract](catalog/README.md).

- [components.json](catalog/components.json): names, MPNs, manufacturers, packages,
  datasheets, separate JLC/LCSC codes, model links and review findings.
- [provenance.json](catalog/provenance.json): public baseline and collection membership.
- [library-manifest.json](library-manifest.json): library sizes, counts and SHA-256 hashes.

Every imported symbol has a collection batch. The catalog is generated from the
saved binary libraries and checked in CI. The SchLib and PcbLib remain authoritative.

## Know what is verified

Import checks confirm preserved entries, byte-identical pin payloads for all
345 symbols, all 214 embedded 3D payloads retained, and zero obsolete external
footprint-library restrictions. Read the [evidence and native checks](docs/IMPORT_REPORT.md).

**Import integrity is not fabrication approval.** Before ordering boards, verify
pinouts, pad geometry, drills, mask/paste, polarity, courtyards and model alignment
against the manufacturer's current datasheet and your fabrication requirements.

Known inherited findings are visible rather than hidden:

- Seven symbols reference footprint names absent from the library.
- Two symbols have no footprint model; one connector has repeated pin numbers.
- Some legacy metadata is incomplete. All entries require application-specific review.

See the [affected components](docs/IMPORT_REPORT.md#known-inherited-issues) and
[engineering checklist](docs/VALIDATION.md). No lookalike footprint is silently substituted.

## Keep the library sharp

Found a bad pin, missing footprint or useful new part? Open an issue with the
exact component name, manufacturer datasheet and the correction you propose.
Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [library conventions](docs/LIBRARY_CONVENTIONS.md).

For maintainers, after an intentional edit **in Altium**:

```bash
python -m pip install -r scripts/requirements.txt
python scripts/update_manifest.py
python scripts/build_catalog.py
python scripts/build_catalog.py --check
python -m unittest discover -s scripts -p 'test_*.py'
python scripts/validate_repository.py
git diff --check
```

Stage newly added required files before validation. A binary change also requires
renewed native review and matching integrity evidence; regenerating hashes alone
does not approve it. See [the validation policy](docs/VALIDATION.md).

## Did this save you some bench time?

If the library helped you ship a board or saved an evening of drawing footprints,
you can say thanks with a coffee. Donations are optional; good bug reports and
well-documented contributions are just as welcome.

[![Buy me a coffee](https://img.shields.io/badge/Buy_me_a_coffee-support_the_library-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/ddtdanilo)

## Documentation

[Usage](docs/USAGE.md) · [Inventory](docs/INVENTORY.md) ·
[Import report](docs/IMPORT_REPORT.md) · [Validation](docs/VALIDATION.md) ·
[Changelog](CHANGELOG.md) · [Support](SUPPORT.md) · [Security](SECURITY.md)

## License

The library design files and documentation are licensed under the
[CERN Open Hardware Licence Version 2 – Permissive](LICENSE). By contributing,
you agree that your contribution is made available under the same license.

Third-party symbols and embedded models retain their original notices and terms;
this repository does not relicense those assets. See [NOTICE](NOTICE) and the
[attribution record](docs/IMPORT_REPORT.md#attribution).

Copyright © 2019–2026 Danilo Díaz and contributors.
