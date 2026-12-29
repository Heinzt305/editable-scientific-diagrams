"""Behavior checks for blank layout references, using a caller-selected scratch folder."""
import copy
import json
from pathlib import Path
import subprocess
import tempfile
import sys
import unittest
import xml.etree.ElementTree as ET

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / 'scripts'
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from make_layout_reference import layout_svg, rasterize

SCRATCH = None


class LayoutReferenceChecks(unittest.TestCase):
    def setUp(self):
        self.data = {'width': 320, 'height': 200,
                     'regions': [{'id': 'a', 'x': 20, 'y': 30, 'width': 130, 'height': 140},
                                 {'id': 'b', 'x': 180, 'y': 50, 'width': 120, 'height': 90}]}

    def test_svg_png_share_blank_geometry(self):
        svg = layout_svg(self.data)
        root = ET.fromstring(svg)
        self.assertTrue(all(e.tag.endswith('rect') for e in root))
        self.assertFalse(any(e.text for e in root.iter()))
        image = rasterize(svg)
        self.assertEqual(image.size, (320, 200))
        self.assertEqual(image.getpixel((40, 60)), (241, 243, 245))
        self.assertEqual(image.getpixel((165, 70)), (255, 255, 255))
        self.assertEqual(image.getpixel((220, 70)), (241, 243, 245))

    def test_rejects_content_and_invalid_extents(self):
        variants = []
        for key, value in [('text', 'science'), ('connections', [])]:
            data = copy.deepcopy(self.data); data[key] = value; variants.append(data)
        for key, value in [('width', -1), ('x', float('nan')), ('height', True), ('x', 300)]:
            data = copy.deepcopy(self.data); data['regions'][0][key] = value; variants.append(data)
        duplicate = copy.deepcopy(self.data); duplicate['regions'][1]['id'] = 'a'; variants.append(duplicate)
        for data in variants:
            with self.subTest(data=data), self.assertRaises(ValueError):
                layout_svg(data)

    def test_nested_reserves_render_in_parent_order(self):
        data = {
            'width': 320, 'height': 200,
            'regions': [
                {'id': 'detail', 'parent_id': 'group', 'x': 65, 'y': 65, 'width': 50, 'height': 50},
                {'id': 'group', 'parent_id': 'main', 'x': 40, 'y': 40, 'width': 120, 'height': 120},
                {'id': 'main', 'x': 20, 'y': 20, 'width': 260, 'height': 160},
                {'id': 'peer', 'parent_id': 'main', 'x': 190, 'y': 60, 'width': 60, 'height': 80},
            ],
        }
        svg = layout_svg(data)
        root = ET.fromstring(svg)
        self.assertEqual([element.get('id') for element in root],
                         [None, 'main', 'group', 'detail', 'peer'])
        self.assertTrue(all(element.tag.endswith('rect') for element in root))
        image = rasterize(svg)
        self.assertEqual(image.getpixel((10, 10)), (255, 255, 255))
        self.assertEqual(image.getpixel((30, 30)), (250, 251, 252))
        self.assertEqual(image.getpixel((80, 80)), (241, 243, 245))
        self.assertEqual(image.getpixel((215, 85)), (241, 243, 245))
        self.assertNotEqual(image.getpixel((40, 90)), image.getpixel((50, 90)))

    def test_rejects_invalid_parent_relationships(self):
        variants = [
            {'id': 'child', 'parent_id': 'unknown', 'x': 30, 'y': 40, 'width': 60, 'height': 60},
            {'id': 'child', 'parent_id': 'a', 'x': 10, 'y': 40, 'width': 60, 'height': 60},
            {'id': 'child', 'parent_id': 'a', 'x': 20, 'y': 30, 'width': 130, 'height': 140},
            {'id': 'child', 'parent_id': 'child', 'x': 30, 'y': 40, 'width': 60, 'height': 60},
            {'id': 'child', 'parent_id': None, 'x': 30, 'y': 40, 'width': 60, 'height': 60},
        ]
        for region in variants:
            data = {**self.data, 'regions': [*self.data['regions'], region]}
            with self.subTest(region=region), self.assertRaises(ValueError):
                layout_svg(data)

    def test_cli_preserves_existing_results(self):
        if SCRATCH is None:
            tmp = tempfile.TemporaryDirectory(prefix='layout-ref-test-')
            self.addCleanup(tmp.cleanup)
            scratch = Path(tmp.name) / 'cli'
        else:
            scratch = SCRATCH / 'cli'
        scratch.mkdir(parents=True, exist_ok=True)
        plan, svg, png = [scratch / name for name in ('layout.json', 'layout.svg', 'layout.png')]
        plan.write_text(json.dumps(self.data), encoding='utf-8')
        command = [sys.executable, '-B', str(SCRIPTS_DIR / 'make_layout_reference.py'),
                   '--layout', str(plan), '--svg', str(svg), '--png', str(png)]
        first = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(first.returncode, 0, first.stderr)
        original = (svg.read_bytes(), png.read_bytes())
        second = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(second.returncode, 0)
        self.assertEqual((svg.read_bytes(), png.read_bytes()), original)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: test_layout_reference.py <new-scratch-directory>')
    SCRATCH = Path(sys.argv.pop()).resolve()
    SCRATCH.mkdir(parents=True, exist_ok=False)
    unittest.main()
