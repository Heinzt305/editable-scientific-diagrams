"""Render a blank rectangular layout, optionally with nested reserves."""
import argparse
import io
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

SVG = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG)


def number(value, name, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f'{name} must be a finite number')
    if value < 0 or (positive and value == 0):
        raise ValueError(f'{name} is outside its valid range')
    return float(value)


def layout_svg(data):
    if not isinstance(data, dict) or set(data) != {'width', 'height', 'regions'}:
        raise ValueError('Expected only width, height and regions; no content or routes')
    width = number(data['width'], 'width', True)
    height = number(data['height'], 'height', True)
    if not isinstance(data['regions'], list) or not data['regions']:
        raise ValueError('regions must be a nonempty array')
    root = ET.Element(f'{{{SVG}}}svg', {'width': str(width), 'height': str(height),
                                     'viewBox': f'0 0 {width} {height}'})
    ET.SubElement(root, f'{{{SVG}}}rect', {'x': '0', 'y': '0', 'width': str(width),
                                       'height': str(height), 'fill': '#FFFFFF'})
    fields = {'id', 'x', 'y', 'width', 'height'}
    regions = {}
    for region in data['regions']:
        if not isinstance(region, dict) or set(region) - {'parent_id'} != fields:
            raise ValueError('Each region requires id, x, y, width and height, with optional parent_id')
        identity = region['id']
        if not isinstance(identity, str) or not identity.strip() or identity in regions:
            raise ValueError('Region IDs must be nonempty and unique')
        parent = region.get('parent_id')
        if 'parent_id' in region and (not isinstance(parent, str) or not parent.strip()):
            raise ValueError(f'{identity}.parent_id must be a nonempty region ID')
        x = number(region['x'], f'{identity}.x')
        y = number(region['y'], f'{identity}.y')
        w = number(region['width'], f'{identity}.width', True)
        h = number(region['height'], f'{identity}.height', True)
        if x + w > width or y + h > height:
            raise ValueError(f'{identity} extends outside the canvas')
        regions[identity] = ((x, y, w, h), parent)

    children = {None: []}
    for identity, (bounds, parent) in regions.items():
        children.setdefault(parent, []).append(identity)
        if parent is None:
            continue
        if parent not in regions:
            raise ValueError(f'{identity} has an unknown parent: {parent}')
        parent_bounds, _ = regions[parent]
        x, y, w, h = bounds
        px, py, pw, ph = parent_bounds
        right, bottom = x + w, y + h
        parent_right, parent_bottom = px + pw, py + ph
        # Proper containment also prevents self-parenting and cycles.
        if (x, y, right, bottom) == (px, py, parent_right, parent_bottom) or not (
            px <= x and py <= y and right <= parent_right and bottom <= parent_bottom
        ):
            raise ValueError(f'{identity} must occupy a smaller reserve inside {parent}')

    pending = list(reversed(children[None]))
    while pending:
        identity = pending.pop()
        (x, y, w, h), _ = regions[identity]
        nested = children.get(identity, [])
        ET.SubElement(root, f'{{{SVG}}}rect', {'id': identity, 'x': str(x), 'y': str(y),
                                           'width': str(w), 'height': str(h),
                                           'fill': '#FAFBFC' if nested else '#F1F3F5',
                                           'stroke': '#9BA3AB' if nested else '#8A929B',
                                           'stroke-width': '2'})
        pending.extend(reversed(nested))
    return ET.tostring(root, encoding='utf-8', xml_declaration=True)


def rasterize(svg_bytes):
    from PIL import Image, ImageDraw
    root = ET.fromstring(svg_bytes)
    width, height = round(float(root.attrib['width'])), round(float(root.attrib['height']))
    if width < 1 or height < 1:
        raise ValueError('Canvas must produce positive pixel dimensions')
    scale = 4
    image = Image.new('RGB', (width * scale, height * scale), '#FFFFFF')
    draw = ImageDraw.Draw(image)
    for rect in root:
        if rect.tag != f'{{{SVG}}}rect':
            raise ValueError('Only blank rectangle SVG elements are supported')
        x, y, w, h = (float(rect.attrib[k]) for k in ('x', 'y', 'width', 'height'))
        xy = (round(x * scale), round(y * scale), round((x + w) * scale) - 1,
              round((y + h) * scale) - 1)
        draw.rectangle(xy, fill=rect.attrib['fill'], outline=rect.get('stroke'),
                       width=round(float(rect.get('stroke-width', '0')) * scale))
    return image.resize((width, height), Image.Resampling.LANCZOS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--layout', required=True, type=Path)
    parser.add_argument('--svg', required=True, type=Path)
    parser.add_argument('--png', required=True, type=Path)
    args = parser.parse_args()
    paths = [args.layout.resolve(), args.svg.resolve(), args.png.resolve()]
    if len(set(paths)) != 3:
        parser.error('Input, SVG and PNG paths must differ')
    if args.svg.exists() or args.png.exists():
        parser.error('Refusing to overwrite an existing output')
    try:
        svg = layout_svg(json.loads(args.layout.read_text(encoding='utf-8-sig')))
        png = io.BytesIO()
        rasterize(svg).save(png, format='PNG')
    except (ValueError, OSError, ImportError) as error:
        parser.error(str(error))
    for path in (args.svg, args.png):
        path.parent.mkdir(parents=True, exist_ok=True)
    with args.svg.open('xb') as stream:
        stream.write(svg)
    with args.png.open('xb') as stream:
        stream.write(png.getvalue())
    print(json.dumps({'svg': str(args.svg), 'png': str(args.png),
                      'regions': len(ET.fromstring(svg)) - 1,
                      'rendering': 'restricted SVG rectangles via existing Pillow'}))


if __name__ == '__main__':
    main()
