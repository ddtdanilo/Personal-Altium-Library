# Library conventions

## Identity and sourcing

Keep an existing symbol or footprint name stable: renaming can break placed
components and model references. Do not delete `_1` or `duplicate` variants
solely because their names look redundant; first compare geometry and pin maps.
For new orderable parts, include hidden `MFG`, `MFG_PN`, `PCB Package` and
`Datasheet` parameters. Include `JLC_PN` and `LCSC_PN` only when separately known.
Preserve supplier-specific parameters alongside normalized names.

Use `R?`, `C?`, `L?`, `D?`, `Q?`, `U?` or the appropriate connector/mechanical
prefix as the default designator. Keep multipart components together. A collection
batch records when an entry was added; it is not evidence of manufacturer approval.

## Symbols and footprint models

Use the schematic grid consistently; keep pin connection points on-grid and
show power, no-connect and hidden pins intentionally. Preserve electrical pin
types and pin-to-pad mappings. Reference a local footprint by its exact name;
avoid absolute workstation paths and obsolete external library constraints.

## PCB footprints

Preserve pad numbers, drill/slot plating, mask and paste settings, mechanical
layers and model transforms when importing. Check pin 1 and polarity, courtyard,
assembly outline, body height, origin and silkscreen clearances against the
manufacturer package drawing. Use embedded 3D models when redistribution is
permitted; retain any original attribution and provenance.

Importing an existing land pattern is not a reason to apply a generic pad size,
clearance or courtyard to every package. Board-specific thermal vias, cutouts
and mounting constraints still require review in the destination board.

## Official references

- [Altium file-based libraries](https://www.altium.com/documentation/altium-designer/components-libraries/file-based-libraries)
- [Creating a schematic symbol](https://www.altium.com/documentation/altium-designer/components-libraries/creating-schematic-symbol)
- [Creating a PCB footprint](https://www.altium.com/documentation/altium-designer/components-libraries/creating-pcb-footprint)
- [Schematic libraries and model mapping](https://www.altium.com/documentation/altium-designer/components-libraries/file-based-libraries/schematic)
