# Library expansion — 2026-12-06

Status: **native import and metadata cleanup complete; engineering limitations recorded below**.
This report distinguishes completed import checks from engineering qualification.

## Source

- Personal library baseline: `a93ae7ef334fd3fe6ae5072aa01e49355cc559f9`.
- December 2026 collection: 264 symbols and 167 footprints contributed by the
  maintainer. Public provenance records collection membership without identifying
  the originating project or its private repository history.
- Third-party reference documents and released board outputs were not imported.
- Exact entry names are in [provenance.json](../catalog/provenance.json).

## Completed

| Check | Result |
| --- | --- |
| Native editor | Altium Designer 26.12.2.9 |
| Original symbols retained | 81 / 81 |
| Collection symbols imported | 264 / 264 |
| Final symbol count | 345 |
| Original footprints retained | 106 / 106 |
| Collection footprints imported | 167 / 167 |
| Final footprint count | 273 |
| Cross-library name collisions | None |
| Footprint primitive counts by type | All 273 match their source inventory |
| Unique embedded 3D payloads | 74 legacy + 140 collection = 214 |
| Embedded model payload SHA-256 preservation | No missing payloads |
| Symbols retaining all binary pin records | 345 / 345 |
| Symbols with byte-identical pin payloads | 345 / 345 after final native save |

The binary files were modified and saved through Altium's native object APIs.
The catalog generator opens the saved compound files read-only. It does not
reconstruct or rewrite library binaries. All source names and multipart units
were retained. Duplicate-looking footprint variants were kept deliberately.

`BJT_FCX690BTA` needed its nine child primitives copied individually through
Altium after the initial component clone omitted them. Native API comparisons
confirmed pin geometry, number, name, electrical type, orientation, visibility
and locks. An intermediate save differed in one pin flag; after the final native
save, all three raw pin payloads are byte-identical to the originals, as are the
pin payloads of every other symbol. This does not claim a visual inspection of
the rebuilt symbol.

The [integrity evidence](validation/import-integrity.json) records pin comparisons,
model payload preservation and the exact validated file hashes.

## Known inherited issues

Seven symbols reference five distinct footprint names absent from both source
libraries. The [inventory](INVENTORY.md#unresolved-footprint-references) lists
every affected symbol. No similar-looking footprint was substituted automatically.

All 25 obsolete library-file restrictions now point to `AltiumLibraryDDT.PcbLib`.
Native `MapAsString` comparison found zero pin-map changes; the generated catalog
contains zero external library restrictions.

The native component rule checker completed with 70 missing-description findings,
two symbols without a footprint model (`LED_LTST-C191TBKT`, `TQ2-5V`), and one
duplicate-pin finding (`1-2295018-2`, five occurrences of `P1`). These are inherited
findings, not a clean rule-check result. The repeated pin designation was retained
rather than renumbering a potentially intentional shield connection. See the
[sanitized native report](validation/component-rule-check.txt).

Source metadata aliases were retained alongside added canonical parameters.
Missing manufacturer, MPN, datasheet and description fields remain explicit.
JLC and LCSC part numbers are not treated as interchangeable.

Board-specific thermal slots, thermal-via connections and cutouts are not
automatically transferred from a PcbDoc into a reusable footprint. This import
uses reusable library files, not flattened board extracts.

## Completed native cleanup and integration checks

- Added 634 hidden metadata parameters, including public library repository and
  collection batch on every one of the 264 imported symbols.
- Redirected 25 obsolete footprint-library restrictions while preserving names
  and pin-to-pad maps.
- Corrected `NFET_IRLML6344TRPBF` default designator from `U?` to `Q?`.
- Added the verified descriptions and datasheet references listed below.
- Saved the edited libraries through Altium; regenerated the catalog and manifest
  from those saved binaries.
- Ran the native component rule checker and exported all 2,333 pins across 345
  symbols for inspection.
- Loaded `BJT_FCX690BTA`, `IC_TPS389050LQDSERQ1`, and `IC_CY8CMBR3110-SX2I`
  from the saved library into a temporary schematic and saved that sheet.
  Native inspection confirmed the three placements and updated metadata.

The automated screenshot capture timed out after the sheet had been saved;
no screenshot or visual acceptance is claimed from that attempt.

Full manufacturer pinout/land-pattern review, a complete schematic-to-PCB ECO,
ERC/DRC on a temporary design and visual review of every entry have **not** been
completed. Catalog freshness and import integrity are not fabrication approval.

## Verified metadata references

- [TPS3890-Q1 datasheet, SBVS303B](https://www.ti.com/lit/ds/symlink/tps3890-q1.pdf):
  `TPS389050LQDSERQ1`, six-pin DSE WSON supervisor.
- [DAC8571 datasheet, SLAS373A](https://www.ti.com/lit/ds/symlink/dac8571.pdf):
  16-bit I2C voltage-output DAC; replaces the missing description.
- [OPAx187 datasheet, SBOS807E](https://www.ti.com/lit/ds/symlink/opa4187.pdf):
  OPA4187 quad zero-drift amplifier; replaces the missing description.

## Attribution

Original supplier and copyright parameters remain in the native symbols.
In particular, `SMAJ58A-TR` and `VRD-MOV-10D471K` retain their Ultra Librarian
copyright notices, also exposed in the catalog. Import provenance does not
replace third-party notices or grant additional redistribution rights.
