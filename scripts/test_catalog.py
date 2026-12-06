"""Regression checks for the read-only extractor and the saved library catalog."""
import json
import struct
import unittest

from build_catalog import ROOT, SCHEMATIC, build, fields, inventory, records, read_symbols, portable_reference


class RecordTests(unittest.TestCase):
    def test_external_model_restriction_is_detected(self):
        restricted = fields(b'|RECORD=45|ModelType=PCBLIB|modeldatafile0=C:\\External\\Other.PcbLib\0')
        self.assertFalse(portable_reference(restricted))
        self.assertFalse(portable_reference({'ModelDatafile0': 'Other.PcbLib'}))
        self.assertFalse(portable_reference({'ModelDatafile0': 'C:/work/AltiumLibraryDDT.PcbLib'}))
        self.assertTrue(portable_reference({'ModelDatafile0': 'AltiumLibraryDDT.PcbLib'}))
        self.assertTrue(portable_reference({}))

    def test_mixed_text_and_binary_records(self):
        text = b'|RECORD=1|LibReference=Example\0'
        pin = b'\x02\x00\x01'
        data = struct.pack('<I', len(text)) + text + struct.pack('<I', (1 << 24) | len(pin)) + pin
        self.assertEqual(list(records(data)), [(0, text), (1, pin)])

    def test_rejects_truncated_payload(self):
        with self.assertRaises(ValueError):
            list(records(struct.pack('<I', 20) + b'ab'))

    def test_rejects_truncated_header(self):
        with self.assertRaises(ValueError):
            list(records(b'abc'))

    def test_utf8_override_and_equals_in_url(self):
        data = b'|Text=10uF|%UTF8%Text=10\xc2\xb5F|URL=https://example.test/?a=b\0'
        self.assertEqual(fields(data), {'Text': '10µF', 'URL': 'https://example.test/?a=b'})


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = build()

    def test_saved_catalog_matches_actual_libraries(self):
        saved = json.loads((ROOT / 'catalog/components.json').read_text(encoding='utf-8'))
        self.assertEqual(saved, self.catalog)

    def test_provenance_names_survive_import(self):
        sources = json.loads((ROOT / 'catalog/provenance.json').read_text(encoding='utf-8'))['sources']
        for section, source_key in [('components', 'symbols'), ('footprints', 'footprints')]:
            actual = {entry['name'] for entry in self.catalog[section]}
            for source in sources:
                self.assertTrue(set(source[source_key]).issubset(actual), source['id'])

    def test_no_empty_symbols_and_multipart_parts_preserved(self):
        parts = {c['name']: c for c in self.catalog['components']}
        self.assertTrue(all(c['pin_count'] > 0 for c in parts.values()))
        self.assertEqual(parts['BJT_FCX690BTA']['pin_count'], 3)
        self.assertEqual(parts['CON_CM5']['part_count'], 3)
        self.assertEqual(parts['IC_OPA4187IPW']['part_count'], 4)

    def test_missing_footprints_are_explicit(self):
        missing = {(c['name'], f['name']) for c in self.catalog['components']
                   for f in c['footprints'] if not f['resolved_name']}
        expected = {
            ('Barrier Block 2 Conn', '2 Barrier Block - duplicate'),
            ('Barrier Block 2 Conn_1', '2 Barrier Block - duplicate'),
            ('Barrier Block 2 Conn_2', '2 Barrier Block - duplicate'),
            ('HM-10-BOARD', '26.9X13X2.2_BOARD'),
            ('Header 3', 'HDR1X3'),
            ('LED_LO L29K-H2L1-24-0-2-R18-Z', 'LED_ORANGE_0603_LO L29K-H2L1-24-0-2-R18-Z'),
            ('RJ45-8', 'RJ45-8'),
        }
        self.assertEqual(missing, expected)

    def test_inventory_matches_catalog(self):
        self.assertEqual((ROOT / 'docs/INVENTORY.md').read_text(encoding='utf-8'), inventory(self.catalog))

    def test_native_cleanup_survives_serialization(self):
        parts = {c['name']: c for c in self.catalog['components']}
        self.assertTrue(all(f['portable_library_reference']
                            for c in parts.values() for f in c['footprints']))
        self.assertEqual(parts['NFET_IRLML6344TRPBF']['designator'], 'Q?')
        self.assertEqual(parts['IC_TPS389050LQDSERQ1']['datasheet'],
                         'https://www.ti.com/lit/ds/symlink/tps3890-q1.pdf')
        self.assertIn('16-bit', parts['IC_DAC8571IDGK']['description'])
        self.assertIn('Quad zero-drift', parts['IC_OPA4187IPW']['description'])

    def test_collection_metadata_uses_public_library_identity(self):
        sources = json.loads((ROOT / 'catalog/provenance.json').read_text(encoding='utf-8'))['sources']
        imported = set(next(s for s in sources if s['id'] == 'collection-2026-12')['symbols'])
        for symbol in read_symbols(ROOT / SCHEMATIC):
            if symbol['name'] in imported:
                params = symbol['parameters']
                self.assertEqual(params['Library Repository'], self.catalog['repository'])
                self.assertEqual(params['Library Batch'], '2026-12')
                self.assertNotIn('Source Repository', params)
                self.assertNotIn('Source Commit', params)


if __name__ == '__main__':
    unittest.main()
