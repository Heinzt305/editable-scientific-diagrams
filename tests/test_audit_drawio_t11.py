"""Synthetic tests for t11 source declarations; not rendered-figure validation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.sax.saxutils import escape

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / 'scripts'
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_drawio import InputError, inspect_text, validate_contract


def box(cid, parent='1', x=0, y=0, width=40, height=20, label='',
        style='fillColor=#CDE3F2;strokeColor=#286A96;', attrs='', extra=''):
    return ('<mxCell id="{}" parent="{}" vertex="1" value="{}" style="{}" {}>'
            '<mxGeometry x="{}" y="{}" width="{}" height="{}" as="geometry">{}</mxGeometry>'
            '</mxCell>').format(cid, parent, escape(label, {'"': '&quot;'}), style, attrs,
                               x, y, width, height, extra)


def model(*cells):
    return '<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>' + ''.join(cells) + '</root></mxGraphModel>'


def codes(report):
    return {i['code'] for i in report['issues']}


class T11AuditTests(unittest.TestCase):
    def test_short_written_linestyle_key_is_reviewed(self):
        r = inspect_text(model(box('a', label='Dashed: position selection')))
        self.assertIn('annotation-review', codes(r))
        self.assertNotIn('label-review', codes(r))

    def test_scope_footer_is_reviewed(self):
        self.assertIn('annotation-review', codes(inspect_text(model(box('a', label='Schematic; dimensions unspecified')))))

    def test_stage_disclaimer_is_reviewed(self):
        self.assertIn('annotation-review', codes(inspect_text(model(box('a', label='RF: two use stages')))))

    def test_direct_scientific_labels_are_not_meta_notes(self):
        for label in ('position', 'Initially zero-filled', 'Sparse to dense', 'Tensor Core', 'Stage 1'):
            with self.subTest(label=label):
                self.assertNotIn('annotation-review', codes(inspect_text(model(box('a', label=label)))))

    def test_chinese_notes(self):
        self.assertIn('annotation-review', codes(inspect_text(model(box('a', label='虚线：索引路径')))))

    def test_long_label_exception_does_not_hide_annotation(self):
        c = {'version': 1, 'allowed_long_labels': {'a': 'Necessary long identifier.'}}
        self.assertIn('annotation-review', codes(inspect_text(model(box('a', label='Solid: data')), c)))

    def test_annotation_exception_with_reason(self):
        c = {'version': 1, 'annotation_exceptions': {'a': 'Necessary shared key for a repeated non-obvious encoding.'}}
        self.assertNotIn('annotation-review', codes(inspect_text(model(box('a', label='Solid: data')), c)))

    def test_annotation_exception_missing_id(self):
        c = {'version': 1, 'annotation_exceptions': {'absent': 'Needed.'}}
        self.assertIn('missing-id', codes(inspect_text(model(box('a')), c)))

    def test_annotation_exception_selected_page_only(self):
        x = '<mxfile><diagram name="one">{}</diagram><diagram name="two">{}</diagram></mxfile>'.format(
            model(box('a', label='Dashed: index')), model(box('a', label='Dashed: index')))
        c = {'version': 1, 'page': 2, 'annotation_exceptions': {'a': 'Necessary on page 2.'}}
        r = inspect_text(x, c)
        notes = [i for i in r['issues'] if i['code'] == 'annotation-review']
        self.assertEqual(1, len(notes))
        self.assertIn('one', notes[0]['page'])

    def test_required_ids_present(self):
        r = inspect_text(model(box('a')), {'version': 1, 'required_ids': ['a']})
        self.assertEqual(0, r['errors'])
        self.assertEqual(1, r['coverage']['checked_assertions'])

    def test_required_ids_missing(self):
        r = inspect_text(model(box('a')), {'version': 1, 'required_ids': ['b']})
        self.assertIn('missing-required-id', codes(r))

    def test_layer_not_a_required_graphic(self):
        r = inspect_text(model(box('a')), {'version': 1, 'required_ids': ['1']})
        self.assertIn('nongraphic-required-id', codes(r))

    def test_hidden_required_id(self):
        r = inspect_text(model(box('a', attrs='visible="0"')), {'version': 1, 'required_ids': ['a']})
        self.assertIn('hidden-required-id', codes(r))
        x = model(box('g', width=100, height=100, attrs='collapsed="1"'), box('a', parent='g'))
        self.assertIn('hidden-required-id', codes(inspect_text(x, {'version': 1, 'required_ids': ['a']})))
        self.assertNotIn('hidden-required-id', codes(inspect_text(x, {'version': 1, 'required_ids': ['g']})))

    def test_zero_opacity_parent_required(self):
        x = model(box('g', style='opacity=0;', width=100, height=100), box('a', parent='g'))
        r = inspect_text(x, {'version': 1, 'required_ids': ['a']})
        self.assertIn('hidden-required-id', codes(r))

    def test_containment_same_parent(self):
        x = model(box('g', x=100, y=100, width=100, height=100), box('a', x=110, y=110))
        c = {'version': 1, 'containments': [{'container': 'g', 'ids': ['a']}]}
        r = inspect_text(x, c)
        self.assertEqual(0, r['errors'])
        self.assertEqual(1, r['coverage']['checked_assertions'])

    def test_nested_translation(self):
        x = model(box('root-group', x=200, y=300, width=300, height=200),
                  box('g', parent='root-group', x=30, y=30, width=120, height=100),
                  box('a', parent='g', x=15, y=15))
        c = {'version': 1, 'containments': [{'container': 'g', 'ids': ['a']}]}
        r = inspect_text(x, c)
        self.assertEqual(0, r['errors'])
        self.assertEqual(1, r['coverage']['checked_assertions'])

    def test_nested_escape_detected(self):
        x = model(box('g', x=100, y=100, width=100, height=100), box('a', parent='g', x=80, y=10))
        c = {'version': 1, 'containments': [{'container': 'g', 'ids': ['a']}]}
        self.assertIn('outside-declared-container', codes(inspect_text(x, c)))

    def test_containment_tolerance(self):
        x = model(box('g', width=100, height=100), box('a', x=-0.3, y=10))
        c = {'version': 1, 'containments': [{'container': 'g', 'ids': ['a'], 'tolerance': 0.5}]}
        self.assertNotIn('outside-declared-container', codes(inspect_text(x, c)))
        c['containments'][0]['tolerance'] = 0.1
        self.assertIn('outside-declared-container', codes(inspect_text(x, c)))

    def test_containment_missing_id_skipped(self):
        c = {'version': 1, 'containments': [{'container': 'g', 'ids': ['a']}]}
        r = inspect_text(model(box('a')), c)
        self.assertIn('missing-id', codes(r))
        self.assertEqual(1, r['coverage']['skipped_assertions'])

    def test_rotated_containment_skipped(self):
        x = model(box('g', width=100, height=100, style='rotation=30;'), box('a', parent='g'))
        c = {'version': 1, 'containments': [{'container': 'g', 'ids': ['a']}]}
        r = inspect_text(x, c)
        self.assertIn('containment-unverified', codes(r))
        self.assertEqual(1, r['coverage']['skipped_assertions'])

    def test_ellipse_host_skipped(self):
        for style in ('shape=ellipse;', 'ellipse;', 'customShapeStyle;'):
            with self.subTest(style=style):
                x = model(box('g', width=100, height=100, style=style), box('a', parent='g'))
                c = {'version': 1, 'containments': [{'container': 'g', 'ids': ['a']}]}
                self.assertIn('containment-unverified', codes(inspect_text(x, c)))

    def test_offset_ancestor_skipped(self):
        x = model(box('g', width=100, height=100, extra='<mxPoint x="3" y="4" as="offset"/>'),
                  box('a', parent='g'), box('b', parent='a', width=10, height=10))
        c = {'version': 1, 'containments': [{'container': 'a', 'ids': ['b']}]}
        self.assertIn('containment-unverified', codes(inspect_text(x, c)))

    def test_major_color_carriers_gray_warns(self):
        x = model(box('a', style='fillColor=#F3F4F6;strokeColor=#286A96;'))
        c = {'version': 1, 'color_policy': {'mode': 'semantic_color', 'overview_ids': ['a']}}
        r = inspect_text(x, c)
        self.assertIn('overview-color-review', codes(r))
        self.assertEqual(1, r['coverage']['overview_color']['neutral_or_none_explicit_fills'])

    def test_small_colored_field_does_not_satisfy_overview(self):
        x = model(box('a', width=100, height=100, style='fillColor=#EFEFEF;'), box('field', parent='a', width=10, height=10))
        c = {'version': 1, 'color_policy': {'mode': 'semantic_color', 'overview_ids': ['a']}}
        self.assertIn('overview-color-review', codes(inspect_text(x, c)))

    def test_declared_colored_header_supported(self):
        x = model(box('body', width=100, height=100, style='fillColor=#EFEFEF;'), box('header', parent='body'))
        c = {'version': 1, 'color_policy': {'mode': 'semantic_color', 'overview_ids': ['header']}}
        r = inspect_text(x, c)
        self.assertNotIn('overview-color-review', codes(r))
        self.assertEqual(1, r['coverage']['overview_color']['chromatic_explicit_fills'])

    def test_monochrome_with_reason_supported(self):
        x = model(box('a', style='fillColor=#EEEEEE;'))
        c = {'version': 1, 'color_policy': {'mode': 'monochrome', 'overview_ids': ['a'], 'reason': 'User requested grayscale.'}}
        self.assertNotIn('overview-color-review', codes(inspect_text(x, c)))

    def test_color_modes_without_reason_are_supported(self):
        for mode, fill in [('monochrome', '#EEEEEE'), ('semantic_color', '#CDE3F2')]:
            with self.subTest(mode=mode):
                c = {'version': 1, 'color_policy': {'mode': mode, 'overview_ids': ['a']}}
                validate_contract(c)
                report = inspect_text(model(box('a', style='fillColor=' + fill + ';')), c)
                self.assertNotIn('overview-color-review', codes(report))
                self.assertNotIn('monochrome-policy-review', codes(report))

    def test_monochrome_contradiction_warns(self):
        c = {'version': 1, 'color_policy': {'mode': 'monochrome', 'overview_ids': ['a'], 'reason': 'User requested grayscale.'}}
        self.assertIn('monochrome-policy-review', codes(inspect_text(model(box('a')), c)))

    def test_html_override_unverified(self):
        x = model(box('a', label='<font color="#000000">A</font>', style='html=1;fillColor=#CDE3F2;'))
        c = {'version': 1, 'color_policy': {'mode': 'semantic_color', 'overview_ids': ['a']}}
        r = inspect_text(x, c)
        self.assertIn('overview-color-unverified', codes(r))
        self.assertEqual(1, r['coverage']['overview_color']['unverified'])

    def test_implicit_fill_unverified(self):
        c = {'version': 1, 'color_policy': {'mode': 'semantic_color', 'overview_ids': ['a']}}
        self.assertIn('overview-color-unverified', codes(inspect_text(model(box('a', style='')), c)))

    def test_color_missing_id(self):
        c = {'version': 1, 'color_policy': {'mode': 'semantic_color', 'overview_ids': ['b']}}
        self.assertIn('missing-id', codes(inspect_text(model(box('a')), c)))

    def test_declared_view_is_metadata_not_quality_judgment(self):
        r = inspect_text(model(box('a')), {'version': 1, 'view_kind': 'architecture'})
        self.assertEqual('architecture', r['coverage']['declared_view_kind'])
        self.assertIn('no-evaluated-assertions', codes(r))
        self.assertIn('semantic', r['limitation'])

    def test_invalid_new_contract_fields_rejected(self):
        bad = [
            {'view_kind': 'GPU'}, {'view_kind': []}, {'required_ids': []},
            {'required_ids': ['a', 'a']}, {'required_ids': 'a'},
            {'annotation_exceptions': {'a': ''}}, {'annotation_exceptions': {'a': True}},
            {'containments': {}}, {'containments': [{'container': 'a', 'ids': ['a']}]},
            {'containments': [{'container': 'g', 'ids': ['a'], 'tolerance': -1}]},
            {'containments': [{'container': 'g', 'ids': ['a'], 'padding': 1}]},
            {'color_policy': {'mode': 'monochrome', 'overview_ids': ['a'], 'reason': ''}},
            {'color_policy': {'mode': 'semantic_color', 'overview_ids': []}},
            {'color_policy': {'mode': 'semantic_color', 'overview_ids': ['a'], 'reason': False}},
            {'color_policy': {'mode': [], 'overview_ids': ['a']}},
        ]
        for fields in bad:
            with self.subTest(fields=fields):
                with self.assertRaises(InputError):
                    validate_contract(dict(version=1, **fields))

    def test_cli_reports_missing_topology_declaration_without_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'source.drawio'
            contract_path = Path(tmp)/'contract.json'
            data = model(box('a')).encode()
            path.write_bytes(data)
            contract_path.write_text(json.dumps({'version': 1, 'required_ids': ['missing']}))
            proc = subprocess.run([sys.executable, '-B', str(SCRIPTS_DIR / 'audit_drawio.py'),
                                   str(path), '--contract', str(contract_path), '--json'],
                                  capture_output=True, text=True, timeout=10)
            self.assertEqual(1, proc.returncode)
            self.assertIn('missing-required-id', codes(json.loads(proc.stdout)))
            self.assertEqual(data, path.read_bytes())


if __name__ == '__main__':
    unittest.main()
