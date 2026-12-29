"""Narrow mechanical regression tests; synthetic XML, no draw.io rendering."""
import base64
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from urllib.parse import quote
import zlib

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / 'scripts'
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_drawio as check


def vertex(cid='a', parent='1', geometry=None):
    if geometry is None:
        geometry = '<mxGeometry x="10" y="20" width="80" height="30" as="geometry"/>'
    return '<mxCell id="{}" vertex="1" parent="{}">{}</mxCell>'.format(cid, parent, geometry)


def model(content=''):
    return '<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>{}</root></mxGraphModel>'.format(content)


def compress(text):
    compressor = zlib.compressobj(wbits=-15)
    payload = compressor.compress(quote(text, safe="~()*!.'").encode('utf-8')) + compressor.flush()
    return base64.b64encode(payload).decode('ascii')


class StructureTests(unittest.TestCase):
    def codes(self, source):
        return {item['code'] for item in check.inspect_text(source)['issues']}

    def test_valid_native_graph(self):
        result = check.inspect_text(model(vertex()))
        self.assertEqual(result['errors'], 0)
        self.assertEqual(result['warnings'], 0)

    def test_nested_groups_and_edge(self):
        content = vertex('g') + vertex('a', 'g') + vertex('b')
        content += '<mxCell id="e" edge="1" source="a" target="b" parent="1"><mxGeometry relative="1" as="geometry"/></mxCell>'
        self.assertEqual(check.inspect_text(model(content))['errors'], 0)

    def test_missing_geometry_role(self):
        source = model(vertex()).replace('as="geometry"', '')
        self.assertIn('geometry-as', self.codes(source))

    def test_python_keyword_attribute_is_not_accepted(self):
        source = model(vertex()).replace('as="geometry"', 'as_="geometry"')
        self.assertIn('geometry-as', self.codes(source))

    def test_missing_geometry(self):
        self.assertIn('geometry-count', self.codes(model(vertex(geometry=''))))

    def test_duplicate_geometry(self):
        g = '<mxGeometry as="geometry"/>' * 2
        self.assertIn('geometry-count', self.codes(model(vertex(geometry=g))))

    def test_duplicate_cell_id(self):
        self.assertIn('duplicate-id', self.codes(model(vertex() + vertex())))

    def test_missing_id(self):
        self.assertIn('missing-id', self.codes(model(vertex().replace('id="a"', ''))))

    def test_missing_parent(self):
        self.assertIn('missing-parent', self.codes(model(vertex(parent='missing'))))

    def test_missing_endpoint_reference(self):
        e = '<mxCell id="e" edge="1" parent="1" source="missing"><mxGeometry as="geometry"/></mxCell>'
        self.assertIn('missing-source', self.codes(model(e)))

    def test_parent_cycle(self):
        self.assertIn('parent-cycle', self.codes(model(vertex('a', 'b') + vertex('b', 'a'))))

    def test_deep_chain_does_not_recurse(self):
        content = ''.join(vertex('n' + str(i), '1' if i == 0 else 'n' + str(i - 1)) for i in range(1400))
        self.assertEqual(check.inspect_text(model(content))['errors'], 0)

    def test_bad_numbers(self):
        for value in ('nan', 'inf', '-inf', 'bad'):
            self.assertIn('geometry-number', self.codes(model(vertex()).replace('x="10"', 'x="{}"'.format(value))))

    def test_negative_size(self):
        self.assertIn('geometry-number', self.codes(model(vertex()).replace('width="80"', 'width="-1"')))

    def test_negative_position_is_valid(self):
        self.assertEqual(check.inspect_text(model(vertex()).replace('x="10"', 'x="-10"'))['errors'], 0)

    def test_zero_size_relative_port(self):
        g = '<mxGeometry x="1" y="0.5" width="0" height="0" relative="1" as="geometry"><mxPoint x="-2" y="0" as="offset"/></mxGeometry>'
        result = check.inspect_text(model(vertex('g') + vertex('p', 'g', g)))
        self.assertEqual(result['errors'], 0)
        self.assertIn('relative-vertex', {x['code'] for x in result['issues']})

    def test_explicit_unconnected_terminals(self):
        edge = '<mxCell id="e" edge="1" parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="1" y="2" as="sourcePoint"/><mxPoint x="4" y="5" as="targetPoint"/></mxGeometry></mxCell>'
        result = check.inspect_text(model(edge))
        self.assertEqual(result['errors'], 0)
        self.assertEqual(result['warnings'], 0)

    def test_unspecified_terminal_warns(self):
        edge = '<mxCell id="e" edge="1" parent="1"><mxGeometry as="geometry"/></mxCell>'
        result = check.inspect_text(model(edge))
        self.assertEqual(result['errors'], 0)
        self.assertEqual(result['warnings'], 2)

    def test_user_object_wrapper_owns_id(self):
        wrapped = '<object id="a" label="Example">' + vertex().replace(' id="a"', '') + '</object>'
        self.assertEqual(check.inspect_text(model(wrapped))['errors'], 0)

    def test_multiple_pages_can_reuse_ids(self):
        page = '<diagram>' + model(vertex()) + '</diagram>'
        result = check.inspect_text('<mxfile>' + page * 2 + '</mxfile>')
        self.assertEqual(result['pages'], 2)
        self.assertEqual(result['errors'], 0)

    def test_compressed_native_page(self):
        source = '<mxfile><diagram id="p">' + compress(model(vertex())) + '</diagram></mxfile>'
        self.assertEqual(check.inspect_text(source)['errors'], 0)

    def test_percent_encoded_page(self):
        source = '<diagram>' + quote(model(vertex())) + '</diagram>'
        self.assertEqual(check.inspect_text(source)['errors'], 0)

    def test_xml_escaped_page(self):
        source = '<diagram>' + model(vertex()).replace('<', '&lt;').replace('>', '&gt;') + '</diagram>'
        self.assertEqual(check.inspect_text(source)['errors'], 0)

    def test_bad_compressed_input(self):
        with self.assertRaises(check.InputError):
            check.inspect_text('<diagram>not-base64</diagram>')

    def test_dtd_rejected(self):
        with self.assertRaises(check.InputError):
            check.inspect_text('<!DOCTYPE mxGraphModel []>' + model())

    def test_wrong_root(self):
        with self.assertRaises(check.InputError):
            check.inspect_text('<svg/>')

    def test_empty_mxfile(self):
        with self.assertRaises(check.InputError):
            check.inspect_text('<mxfile/>')

    def test_missing_graph_root(self):
        self.assertIn('root-count', self.codes('<mxGraphModel/>'))

    def test_cli_read_only_and_json(self):
        with tempfile.TemporaryDirectory(prefix='figure-check-') as directory:
            path = Path(directory) / 'source with space 图.drawio'
            path.write_text(model(vertex()), encoding='utf-8')
            original = path.read_bytes()
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = check.main([str(path), '--json'])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output.getvalue())['errors'], 0)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(len(list(Path(directory).iterdir())), 1)

    def test_cli_detected_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.drawio'
            path.write_text(model(vertex(geometry='')), encoding='utf-8')
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(check.main([str(path)]), 1)

    def test_cli_input_error(self):
        with tempfile.TemporaryDirectory() as directory:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(check.main([str(Path(directory) / 'missing')]), 2)


if __name__ == '__main__':
    unittest.main()
