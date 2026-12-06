# Catalog contract

`components.json` is generated directly from the saved binary libraries by a
read-only parser. Its `source_files` SHA-256 values bind it to those exact files.
CI rebuilds the catalog and fails if it differs, so this is more than a manually
maintained list of names.

## Schema version 1

- `summary`: actual symbol, footprint and unique embedded 3D payload counts.
- `components`: exact Altium names, descriptions, categories, unit/pin counts,
  default designators, manufacturer, MPN, package, comment, separate JLC/LCSC
  codes, datasheet links, selected electrical attributes, provenance and issues.
- `footprints`: exact names, descriptions, saved heights, provenance and reverse
  links to symbols using them. Heights retain Altium units; `0mil` is not a
  verified physical height.
- `source_id`: joins to `provenance.json`; `local` means an entry added later.
- `footprints[].resolved_name` within a component: case-insensitive match to an
  existing footprint, or `null` if absent. `current` preserves the selected model.
- `portable_library_reference`: false when the model still restricts lookup to
  an old library file or absolute path. `library_reference` shows the basename
  only. A resolved name can still have a nonportable library restriction.
- `review_status`: `needs-engineering-review` until a component-specific review
  is recorded. Import integrity and electrical qualification are different checks.
- `issues`: missing metadata, missing footprint models, unresolved footprint
  names, external-library-reference, missing descriptions or no pins. An empty list does not certify a part.

Missing values are `null`. Existing spelling and identifier variants are preserved.
Categories are inferred from naming prefixes for browsing, not device specifications.
Datasheet links inherited from source parameters have not all been independently
checked; newly researched descriptions and links are listed in the import report.

## Search without Altium

```bash
python scripts/search_catalog.py TPS3890
python scripts/search_catalog.py "Texas Instruments" --json
python scripts/search_catalog.py --footprints SOIC
```

Terms are combined with AND and matched case-insensitively with Unicode
normalization across each record. `--json` returns complete matching records.

## Refresh after an Altium edit

```bash
python -m pip install -r scripts/requirements.txt
python scripts/update_manifest.py
python scripts/build_catalog.py
python scripts/build_catalog.py --check
python scripts/validate_repository.py
git diff --check
```

The generator never writes a SchLib or PcbLib. Edit those only in Altium.
Review the binary change before accepting regenerated checksums. Keep source
records for imported entries; do not silently erase provenance on later edits.

Legacy `files` paths describe the original input blobs at the recorded public
baseline commit; they are not additional files in this checkout.
