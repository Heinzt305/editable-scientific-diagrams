"""Synthetic-source regression tests; no rendering or visual-quality validation."""
import base64
import contextlib
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from urllib.parse import quote
import xml.etree.ElementTree as ET
import zlib

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / 'scripts'
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import audit_drawio as audit


def model(overrides=None, extra=''):
    overrides = overrides or {}
    root = ET.Element('mxGraphModel')
    cells = ET.SubElement(root, 'root')
    ET.SubElement(cells, 'mxCell', id='0')
    ET.SubElement(cells, 'mxCell', id='1', parent='0')
    for index, cid in enumerate(('a', 'b', 'c')):
        override = overrides.get(cid, {})
        attrs = dict(id=cid, vertex='1', parent='1', value='RF',
                     style='fillColor=#f3f4f6;strokeColor=#68737d;html=1;')
        attrs.update(override.get('attrs', {}))
        cell = ET.SubElement(cells, 'mxCell', attrs)
        geom = dict(x=str(index * 40), y='10', width='30', height='20')
        geom.update(override.get('geometry', {}))
        geom['as'] = 'geometry'
        ET.SubElement(cell, 'mxGeometry', geom)
    for item in ET.fromstring('<extra>' + extra + '</extra>'):
        cells.append(item)
    return ET.tostring(root, encoding='unicode')


def contract():
    return {'version': 1, 'palette': {'context.resource': {
        'meaning': 'Context resource, not payload format',
        'fillColor': '#F3F4F6', 'strokeColor': '#68737D'}},
        'style_bindings': [{'id': cid, 'token': 'context.resource',
                            'keys': ['fillColor', 'strokeColor']} for cid in ('a', 'b', 'c')],
        'alignments': [{'axis': 'top', 'ids': ['a', 'b', 'c'], 'tolerance': 0.5}],
        'same_sizes': [{'dimension': 'height', 'ids': ['a', 'b', 'c']}],
        'distributions': [{'axis': 'x', 'ids': ['a', 'b', 'c']}]}


def codes(report):
    return {issue['code'] for issue in report['issues']}


class AuditTests(unittest.TestCase):
    def test_satisfied_contract(self):
        report = audit.inspect_text(model(), contract())
        self.assertEqual(report['errors'], 0)
        self.assertEqual(report['warnings'], 0)
        self.assertEqual(report['coverage']['checked_assertions'], 9)

    def test_no_contract_is_not_quality_pass(self):
        report = audit.inspect_text(model())
        self.assertIn('no-contract', codes(report))
        self.assertEqual(report['coverage']['checked_assertions'], 0)

    def test_empty_contract_is_explicitly_incomplete(self):
        self.assertIn('no-evaluated-assertions', codes(audit.inspect_text(model(), {'version': 1})))

    def test_alignment_violation(self):
        result = audit.inspect_text(model({'b': {'geometry': {'y': '12'}}}), contract())
        self.assertIn('geometry-mismatch', codes(result))

    def test_alignment_tolerance(self):
        self.assertEqual(audit.inspect_text(model({'b': {'geometry': {'y': '10.4'}}}), contract())['errors'], 0)

    def test_size_violation(self):
        self.assertIn('geometry-mismatch', codes(audit.inspect_text(model({'b': {'geometry': {'height': '25'}}}), contract())))

    def test_distribution_violation(self):
        self.assertIn('geometry-mismatch', codes(audit.inspect_text(model({'b': {'geometry': {'x': '44'}}}), contract())))

    def test_distribution_sorts_ids_by_axis(self):
        c = contract()
        c['distributions'][0]['ids'] = ['c', 'a', 'b']
        self.assertEqual(audit.inspect_text(model(), c)['errors'], 0)

    def test_equal_negative_gaps_are_errors(self):
        source = model({'b': {'geometry': {'x': '20'}}, 'c': {'geometry': {'x': '40'}}})
        self.assertIn('negative-gap', codes(audit.inspect_text(source, contract())))

    def test_style_mismatch(self):
        source = model({'a': {'attrs': {'style': 'fillColor=#ffffff;strokeColor=#68737d;'}}})
        self.assertIn('style-mismatch', codes(audit.inspect_text(source, contract())))

    def test_case_insensitive_and_short_hex(self):
        c = contract()
        c['palette']['context.resource']['fillColor'] = '#FFF'
        self.assertEqual(audit.inspect_text(model().replace('#f3f4f6', '#ffffff'), c)['errors'], 0)

    def test_last_explicit_style_wins(self):
        self.assertEqual(audit.style_map('fillColor=#fff;fillColor=#000;')['fillColor'], '#000')

    def test_no_default_style_resolution(self):
        self.assertIn('missing-explicit-style', codes(audit.inspect_text(model().replace('fillColor=#f3f4f6;', ''), contract())))

    def test_unbound_color_reported(self):
        c = contract()
        c['style_bindings'] = c['style_bindings'][:1]
        self.assertIn('unbound-color-cells', codes(audit.inspect_text(model(), c)))

    def test_missing_binding_id(self):
        c = contract()
        c['style_bindings'][0]['id'] = 'absent'
        self.assertIn('missing-id', codes(audit.inspect_text(model(), c)))

    def test_missing_geometry_id(self):
        c = contract()
        c['alignments'][0]['ids'] = ['a', 'absent']
        self.assertIn('missing-id', codes(audit.inspect_text(model(), c)))

    def test_cross_parent_not_guessed(self):
        source = model({'b': {'attrs': {'parent': 'a'}}})
        report = audit.inspect_text(source, contract())
        self.assertIn('geometry-unverified', codes(report))
        self.assertEqual(report['coverage']['skipped_assertions'], 3)

    def test_relative_vertex_not_guessed(self):
        report = audit.inspect_text(model({'b': {'geometry': {'relative': '1'}}}), contract())
        self.assertIn('geometry-unverified', codes(report))

    def test_rotation_not_guessed(self):
        source = model({'a': {'attrs': {'style': 'fillColor=#f3f4f6;strokeColor=#68737d;rotation=30;'}}})
        self.assertIn('geometry-unverified', codes(audit.inspect_text(source, contract())))

    def test_swimlane_not_guessed(self):
        source = model({'a': {'attrs': {'style': 'swimlane;fillColor=#f3f4f6;strokeColor=#68737d;'}}})
        self.assertIn('geometry-unverified', codes(audit.inspect_text(source, contract())))

    def test_hidden_not_guessed(self):
        source = model({'a': {'attrs': {'visible': '0'}}})
        self.assertIn('geometry-unverified', codes(audit.inspect_text(source, contract())))

    def test_long_label_hint_and_justified_exception(self):
        source = model({'a': {'attrs': {'value': 'These values are scattered into the already zeroed tile'}}})
        self.assertIn('label-review', codes(audit.inspect_text(source, contract())))
        c = contract()
        c['allowed_long_labels'] = {'a': 'Indispensable scientific condition in this synthetic test'}
        self.assertNotIn('label-review', codes(audit.inspect_text(source, c)))

    def test_cjk_label_hint(self):
        source = model({'a': {'attrs': {'value': '这里是一句用于说明运行机制的完整解释'}}})
        self.assertIn('label-review', codes(audit.inspect_text(source, contract())))

    def test_html_text_extraction(self):
        self.assertEqual(audit.plain_label('<b>Dense</b><br>tile', True), 'Dense tile')
        self.assertEqual(audit.plain_label('x < y', False), 'x < y')

    def test_dynamic_label_unknown(self):
        source = model({'a': {'attrs': {'value': '%display_name%'}}})
        self.assertIn('dynamic-label-unverified', codes(audit.inspect_text(source, contract())))

    def test_inline_html_color_caveat(self):
        source = model({'a': {'attrs': {'value': '<font color="#00ff00">RF</font>'}}})
        self.assertIn('inline-style-unverified', codes(audit.inspect_text(source, contract())))

    def test_object_wrapper(self):
        root = ET.fromstring(model())
        graph = root.find('root')
        cell = graph.find("mxCell[@id='a']")
        graph.remove(cell)
        cell.attrib.pop('id')
        wrapper = ET.SubElement(graph, 'object', id='a', label='RF')
        wrapper.append(cell)
        self.assertEqual(audit.inspect_text(ET.tostring(root, encoding='unicode'), contract())['errors'], 0)

    def test_compressed_page(self):
        compressor = zlib.compressobj(wbits=-15)
        packed = compressor.compress(quote(model(), safe='').encode()) + compressor.flush()
        document = '<mxfile><diagram>' + base64.b64encode(packed).decode() + '</diagram></mxfile>'
        self.assertEqual(audit.inspect_text(document, contract())['errors'], 0)

    def test_selected_page_is_explicit(self):
        source = '<mxfile><diagram name="bad">' + model().replace('#f3f4f6', '#ffffff') + '</diagram><diagram name="good">' + model() + '</diagram></mxfile>'
        c = contract()
        c['page'] = 2
        report = audit.inspect_text(source, c)
        self.assertEqual(report['errors'], 0)
        self.assertEqual(report['coverage']['constraint_page'], '2:good')

    def test_bad_page(self):
        c = contract()
        c['page'] = 2
        with self.assertRaises(audit.InputError):
            audit.inspect_text(model(), c)

    def test_source_structure_errors_block_audit(self):
        report = audit.inspect_text(model().replace('as="geometry"', 'as_="geometry"'), contract())
        self.assertIn('structural-errors', codes(report))
        self.assertEqual(report['coverage']['checked_assertions'], 0)

    def test_contract_schema_rejections(self):
        cases = [[], {'version': True}, {'version': 1, 'pages': 1},
                 {'version': 1, 'page': 0}, {'version': 1, 'label_policy': {'max_words': False}},
                 {'version': 1, 'allowed_long_labels': {'a': ''}},
                 {'version': 1, 'alignments': [{'axis': [], 'ids': ['a', 'b']}]},
                 {'version': 1, 'alignments': [{'axis': 'top', 'ids': ['a', 'a']}]},
                 {'version': 1, 'same_sizes': [{'dimension': 'height', 'ids': ['a', 'b'], 'tolerance': float('nan')}]},
                 {'version': 1, 'distributions': [{'axis': 'x', 'ids': ['a', 'b']}]},
                 {'version': 1, 'palette': {'blue': {'meaning': 'a', 'fillColor': 'not-a-color'}}}]
        for c in cases:
            with self.subTest(contract=c), self.assertRaises(audit.InputError):
                audit.validate_contract(c)

    def test_duplicate_binding_rejected(self):
        c = contract()
        c['style_bindings'].append(copy.deepcopy(c['style_bindings'][0]))
        with self.assertRaises(audit.InputError):
            audit.validate_contract(c)

    def test_cli_read_only_and_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'a.drawio'
            config = Path(tmp) / 'contract.json'
            source.write_text(model())
            config.write_text(json.dumps(contract()))
            before = {p.name: p.read_bytes() for p in Path(tmp).iterdir()}
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                code = audit.main([str(source), '--contract', str(config), '--json'])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(stdout.getvalue())['errors'], 0)
            self.assertEqual(before, {p.name: p.read_bytes() for p in Path(tmp).iterdir()})

    def test_cli_bad_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'a.drawio'
            config = Path(tmp) / 'contract.json'
            source.write_text(model())
            for invalid in ('null', '{', '{"version":1,"version":1}', '[]'):
                config.write_text(invalid)
                with contextlib.redirect_stdout(io.StringIO()) as stdout:
                    code = audit.main([str(source), '--contract', str(config), '--json'])
                self.assertEqual(code, 2)
                self.assertEqual(json.loads(stdout.getvalue())['status'], 'input-error')

    def test_cli_violation_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'a.drawio'
            config = Path(tmp) / 'contract.json'
            source.write_text(model().replace('#f3f4f6', '#ffffff'))
            config.write_text(json.dumps(contract()))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(audit.main([str(source), '--contract', str(config)]), 1)


if __name__ == '__main__':
    unittest.main()
