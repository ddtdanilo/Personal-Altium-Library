#!/usr/bin/env python3
"""Search the catalog without Altium or third-party dependencies."""
import argparse
import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def normalize(value):
    return unicodedata.normalize('NFKC', value).casefold()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query', nargs='+', help='All terms must match')
    parser.add_argument('--json', action='store_true', help='Print matching records as JSON')
    parser.add_argument('--footprints', action='store_true', help='Search footprints instead of symbols')
    args = parser.parse_args()
    data = json.loads((ROOT / 'catalog/components.json').read_text(encoding='utf-8'))
    terms = [normalize(term) for term in args.query]
    matches = [row for row in data['footprints' if args.footprints else 'components']
               if all(term in normalize(json.dumps(row, ensure_ascii=False)) for term in terms)]
    if args.json:
        print(json.dumps(matches, ensure_ascii=False, indent=2))
    else:
        for row in matches:
            print(row['name'])
            print('  ' + row.get('description', ''))
            if 'footprints' in row:
                print('  Footprints: ' + ', '.join(f['name'] for f in row['footprints']))
                if row['issues']: print('  Review: ' + ', '.join(row['issues']))
        print(f'{len(matches)} match(es)')


if __name__ == '__main__':
    main()
