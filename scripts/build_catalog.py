#!/usr/bin/env python3
"""Read Altium compound files without modifying them; generate searchable catalogs."""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path, PureWindowsPath

import olefile

ROOT = Path(__file__).resolve().parents[1]
SCHEMATIC = 'AltiumLibraryDDT.SchLib'
PCB = 'AltiumLibraryDDT.PcbLib'


def records(data: bytes):
    offset = 0
    while offset < len(data):
        if offset + 4 > len(data):
            raise ValueError('Truncated Altium record header')
        header = struct.unpack_from('<I', data, offset)[0]
        size, kind = header & 0xffffff, header >> 24
        end = offset + 4 + size
        if not size or end > len(data):
            raise ValueError('Invalid Altium record length')
        yield kind, data[offset + 4:end]
        offset = end


def fields(body: bytes) -> dict[str, str]:
    pairs = {}
    for item in body.rstrip(b'\0').split(b'|'):
        if b'=' in item:
            key, value = item.split(b'=', 1)
            pairs[key.decode('ascii', errors='replace')] = value
    result = {k: v.decode('cp1252', errors='replace') for k, v in pairs.items()}
    for key, value in pairs.items():
        if key.startswith('%UTF8%'):
            result[key[6:]] = value.decode('utf-8')
    return {k: v for k, v in result.items() if not k.startswith('%UTF8%')}


def read_symbols(path: Path) -> list[dict]:
    symbols = []
    with olefile.OleFileIO(path) as library:
        for stream in library.listdir():
            if len(stream) != 2 or stream[-1] != 'Data':
                continue
            raw = list(records(library.openstream(stream).read()))
            if not raw or raw[0][0] or fields(raw[0][1]).get('RECORD') != '1':
                continue
            text = [fields(body) for kind, body in raw if kind == 0]
            header = text[0]
            params = {r['Name']: r.get('Text', '') for r in text
                      if r.get('RECORD') == '41' and r.get('Name')}
            links = [r for r in text if r.get('RECORD') == '45'
                     and r.get('ModelType', '').upper() == 'PCBLIB']
            symbols.append({'name': header['LibReference'],
                            'description': header.get('ComponentDescription', ''),
                            'part_count': int(header.get('PartCount', '2')) - 1,
                            'pin_count': int(header.get('AllPinCount', '0')),
                            'designator': next((r.get('Text', '') for r in text
                                                if r.get('RECORD') == '34'), ''),
                            'parameters': params,
                            'models': links})
    return sorted(symbols, key=lambda x: x['name'].casefold())


def read_footprints(path: Path) -> tuple[list[dict], int]:
    footprints = []
    with olefile.OleFileIO(path) as library:
        for stream in library.listdir():
            if len(stream) != 2 or stream[-1] != 'Parameters':
                continue
            raw = list(records(library.openstream(stream).read()))
            data = fields(raw[0][1])
            if 'PATTERN' not in data:
                continue
            footprints.append({'name': data['PATTERN'],
                               'description': data.get('DESCRIPTION', ''),
                               'height': data.get('HEIGHT', '')})
        model_hashes = {hashlib.sha256(library.openstream(s).read()).hexdigest()
                        for s in library.listdir()
                        if len(s) == 3 and s[:2] == ['Library', 'Models']
                        and s[-1].isdigit()}
    return sorted(footprints, key=lambda x: x['name'].casefold()), len(model_hashes)


def first(params, *names):
    for name in names:
        value = params.get(name, '').strip()
        if value.casefold() not in ('', '*', 'none', 'n/a', 'unset', 'unavailable'):
            return value
    return None


def category(name):
    prefixes = [('CR_', 'Resistors'), ('SMD-RES', 'Resistors'),
                ('CC_', 'Capacitors'), ('CAP ', 'Capacitors'), ('CERAMIC', 'Capacitors'),
                ('TANTALUM', 'Capacitors'), ('CON', 'Connectors'), ('LED', 'LEDs'),
                ('NFET', 'Transistors'), ('PFET', 'Transistors'), ('BJT', 'Transistors'),
                ('DTVS', 'Protection'), ('FUS', 'Protection'), ('VR', 'Protection'),
                ('DS_', 'Diodes'), ('DR_', 'Diodes'), ('DZ_', 'Diodes'), ('DB_', 'Diodes'),
                ('IND', 'Inductors'), ('FB_', 'Ferrite beads'), ('PS_', 'Power modules'),
                ('IC_', 'Integrated circuits'), ('MCU_', 'Microcontrollers'),
                ('SMD-STRAP', 'Solder jumpers'), ('NT_', 'Net ties'),
                ('TP_', 'Test points'), ('MH_', 'Mechanical'), ('FID', 'Mechanical'),
                ('BTN', 'Switches and touch'), ('SW_', 'Switches and touch'),
                ('BUZ', 'Buzzers')]
    return next((label for prefix, label in prefixes if name.upper().startswith(prefix)),
                'Other / legacy')


def model_value(model, key, default=''):
    """Altium model keys are case-insensitive; preserve their values verbatim."""
    return next((value for name, value in model.items()
                 if name.casefold() == key.casefold()), default)


def portable_reference(model):
    location = model_value(model, 'ModelDatafile0')
    return not location or location.casefold() == PCB.casefold()


def build() -> dict:
    provenance = json.loads((ROOT / 'catalog/provenance.json').read_text(encoding='utf-8'))
    source_names = {name: source['id'] for source in provenance['sources']
                    for name in source['symbols']}
    footprint_sources = {name: source['id'] for source in provenance['sources']
                         for name in source['footprints']}
    footprints, models = read_footprints(ROOT / PCB)
    names = {f['name'].casefold(): f['name'] for f in footprints}
    components = []
    for item in read_symbols(ROOT / SCHEMATIC):
        params = item.pop('parameters')
        links = item.pop('models')
        item.update({'category': category(item['name']),
                     'manufacturer': first(params, 'MFG', 'Manufacturer', 'MF', 'Manufacturer_Name'),
                     'mpn': first(params, 'MFG_PN', 'MPN', 'MP', 'Manufacturer Part Number', 'Manufacturer_Part_Number'),
                     'package': first(params, 'PCB Package', 'PCB PACKAGE', 'PCB_PACKAGE', 'Package / Case', 'Package'),
                     'comment': params.get('Comment', ''),
                     'jlc_part_number': first(params, 'JLC_PN', 'JLCPCB_PN'),
                     'lcsc_part_number': first(params, 'LCSC_PN'),
                     'datasheet': first(params, 'Datasheet', 'Datasheet Link'),
                     'source_id': source_names.get(item['name'], 'local'),
                     'review_status': 'needs-engineering-review',
                     'footprints': [{'name': m.get('ModelName', ''),
                                     'resolved_name': names.get(m.get('ModelName', '').casefold()),
                                     'library_reference': PureWindowsPath(model_value(m, 'ModelDatafile0')).name,
                                     'portable_library_reference': portable_reference(m),
                                     'current': m.get('IsCurrent') == 'T'} for m in links],
                     'attributes': {k: v for k, v in params.items() if k in
                                    ['Tolerance', 'Voltage', 'Power', 'Current', 'Height',
                                     'Geometry.Height', 'Resistance', 'Capacitance', 'Inductance',
                                     'Copyright', 'Publisher']},
                     'issues': []})
        for field in ['manufacturer', 'mpn', 'datasheet']:
            if not item[field]: item['issues'].append('missing-' + field)
        if not links: item['issues'].append('no-footprint-model')
        if any(not f['resolved_name'] for f in item['footprints']):
            item['issues'].append('unresolved-footprint')
        if any(not f['portable_library_reference'] for f in item['footprints']):
            item['issues'].append('external-library-reference')
        if not item['description'] or item['description'] == 'No Description Available':
            item['issues'].append('missing-description')
        if item['pin_count'] == 0: item['issues'].append('no-pins')
        components.append(item)
    for footprint in footprints:
        footprint['source_id'] = footprint_sources.get(footprint['name'], 'local')
        footprint['used_by'] = [c['name'] for c in components
                                if any(f['resolved_name'] == footprint['name'] for f in c['footprints'])]
    return {'schema_version': 1, 'library': 'Personal Altium Library',
            'repository': 'https://github.com/ddtdanilo/Personal-Altium-Library',
            'source_files': [{'path': name, 'sha256': hashlib.sha256((ROOT / name).read_bytes()).hexdigest()}
                             for name in [SCHEMATIC, PCB]],
            'summary': {'symbols': len(components), 'footprints': len(footprints),
                        'unique_embedded_3d_models': models,
                        'symbols_with_unresolved_footprints': sum('unresolved-footprint' in c['issues'] for c in components),
                        'symbols_with_external_library_references': sum('external-library-reference' in c['issues'] for c in components)},
            'components': components, 'footprints': footprints}


def cell(value):
    return str(value or '—').replace('|', '&#124;').replace('\n', ' ').replace('\r', '')


def inventory(catalog):
    summary = catalog['summary']
    lines = ['# Component inventory', '',
             f"**{summary['symbols']} symbols · {summary['footprints']} footprints · {summary['unique_embedded_3d_models']} unique embedded 3D models.**", '',
             'Generated from the saved Altium libraries. Search this page by part number,',
             'manufacturer, symbol name or package. For tools, use [components.json](../catalog/components.json)',
             'or run `python scripts/search_catalog.py TPS3890`.', '',
             'Source and import checks: [import report](IMPORT_REPORT.md).',
             'All entries still require application-specific engineering review.',
             'A resolved footprint means the name exists; it does not certify pin mapping.', '',
             '## Symbols', '', '<!-- schematic-inventory:start -->',
             '| Symbol | Manufacturer / MPN | Package | Footprints | Description |',
             '| --- | --- | --- | --- | --- |']
    for c in catalog['components']:
        links = ', '.join(f['name'] + (' [MISSING]' if not f['resolved_name'] else '') for f in c['footprints'])
        lines.append('| ' + ' | '.join(map(cell, [c['name'], ' / '.join(filter(None, [c['manufacturer'], c['mpn']])), c['package'], links, c['description']])) + ' |')
    lines += ['<!-- schematic-inventory:end -->', '', '## Footprints', '',
              '<!-- footprint-inventory:start -->', '| Footprint | Source | Used by symbols |', '| --- | --- | ---: |']
    for f in catalog['footprints']:
        lines.append(f"| {cell(f['name'])} | {f['source_id']} | {len(f['used_by'])} |")
    lines += ['<!-- footprint-inventory:end -->', '', '## Unresolved footprint references', '',
              '| Symbol | Missing footprint |', '| --- | --- |']
    for c in catalog['components']:
        for f in c['footprints']:
            if not f['resolved_name']: lines.append(f"| {cell(c['name'])} | {cell(f['name'])} |")
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail if generated files are stale')
    args = parser.parse_args()
    catalog = build()
    outputs = {'catalog/components.json': json.dumps(catalog, ensure_ascii=False, indent=2) + '\n',
               'docs/INVENTORY.md': inventory(catalog)}
    for name, content in outputs.items():
        path = ROOT / name
        if args.check:
            if not path.exists() or path.read_text(encoding='utf-8') != content:
                raise SystemExit(f'Stale catalog: {name}; run python scripts/build_catalog.py')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8', newline='\n')
    print(json.dumps(catalog['summary']))


if __name__ == '__main__':
    main()
