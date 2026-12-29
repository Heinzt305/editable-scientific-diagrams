"""Read-only, limited structural checks for native draw.io files (Python 3.8+).

No rendering, auto-repair, network, scientific checks or collision detection.
Exit: 0 no detected errors (warnings possible); 1 structural errors; 2 input error.
"""
import argparse
import base64
import binascii
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import sys
from typing import Dict, List, Optional, Tuple
from urllib.parse import unquote
import xml.etree.ElementTree as ET
import zlib

MAX_BYTES = 16 * 1024 * 1024
LIMITATION = ('Structural checks only; no rendering, line/text collision detection, '
              'font measurement, scientific validation or approval.')


class InputError(ValueError):
    """Unreadable, unsupported or over-limit source."""


@dataclass
class Issue:
    severity: str
    code: str
    page: str
    cell_id: Optional[str]
    message: str


def parse_xml(text: str) -> ET.Element:
    if len(text.encode('utf-8')) > MAX_BYTES:
        raise InputError('Decoded XML exceeds the 16 MiB limit.')
    upper = text.upper()
    if '<!DOCTYPE' in upper or '<!ENTITY' in upper:
        raise InputError('DTD/entity declarations are not supported.')
    try:
        return ET.fromstring(text)
    except ET.ParseError as exc:
        raise InputError('Malformed XML: {}'.format(exc)) from exc


def decode_page(text: str) -> ET.Element:
    text = text.strip()
    if text.startswith('<'):
        return parse_xml(text)
    if text.startswith('%3C') or text.startswith('%3c'):
        return parse_xml(unquote(text, errors='strict'))
    try:
        compressed = base64.b64decode(''.join(text.split()), validate=True)
        decoder = zlib.decompressobj(-15)
        raw = decoder.decompress(compressed, MAX_BYTES + 1)
        if len(raw) > MAX_BYTES or decoder.unconsumed_tail:
            raise InputError('Compressed page exceeds the 16 MiB decoded limit.')
        if not decoder.eof or decoder.unused_data:
            raise InputError('Incomplete compressed page or trailing compressed data.')
        return parse_xml(unquote(raw.decode('utf-8'), errors='strict'))
    except (binascii.Error, zlib.error, UnicodeError) as exc:
        raise InputError('Cannot decode compressed draw.io page: {}'.format(exc)) from exc


def load_models(text: str) -> List[Tuple[str, ET.Element]]:
    document = parse_xml(text)
    if document.tag == 'mxGraphModel':
        return [('1', document)]
    if document.tag == 'diagram':
        pages = [document]
    elif document.tag == 'mxfile':
        pages = document.findall('diagram')
    else:
        raise InputError('Expected mxfile, diagram or mxGraphModel; not an SVG/image.')
    if not pages:
        raise InputError('No diagram pages found.')
    models = []
    decoded_total = 0
    for index, page in enumerate(pages, 1):
        label = '{}:{}'.format(index, page.get('name') or page.get('id') or 'page')
        children = page.findall('mxGraphModel')
        if len(children) > 1:
            raise InputError('More than one graph model in page ' + label)
        model = children[0] if children else decode_page(page.text or '')
        if model.tag != 'mxGraphModel':
            raise InputError('Page is not an mxGraphModel: ' + label)
        decoded_total += len(ET.tostring(model, encoding='utf-8'))
        if decoded_total > MAX_BYTES:
            raise InputError('Combined decoded pages exceed the 16 MiB limit.')
        models.append((label, model))
    return models


def check_model(page: str, model: ET.Element) -> List[Issue]:
    issues = []  # type: List[Issue]

    def add(severity: str, code: str, cid: Optional[str], message: str) -> None:
        issues.append(Issue(severity, code, page, cid, message))

    roots = model.findall('root')
    if len(roots) != 1:
        add('error', 'root-count', None, 'Expected exactly one graph root.')
        return issues
    cells = {}  # type: Dict[str, ET.Element]
    for item in roots[0]:
        wrapped = item.tag != 'mxCell'
        candidates = item.findall('mxCell') if wrapped else [item]
        if len(candidates) != 1:
            add('warning', 'unknown-root-entry', item.get('id'),
                'Unrecognized root entry; not checked as a cell.')
            continue
        cell = candidates[0]
        cid = (item.get('id') or cell.get('id')) if wrapped else cell.get('id')
        if not cid:
            add('error', 'missing-id', None, 'Cell or its user-object wrapper needs an ID.')
            continue
        if wrapped and item.get('id') and cell.get('id') and item.get('id') != cell.get('id'):
            add('warning', 'wrapper-id', cid,
                'Wrapper and inner cell have different IDs; wrapper ID is used here.')
        if cid in cells:
            add('error', 'duplicate-id', cid, 'Duplicate cell ID within this page.')
        else:
            cells[cid] = cell
    if not cells:
        add('error', 'empty-model', None, 'No identifiable cells found.')
        return issues

    for cid, cell in cells.items():
        vertex, edge = cell.get('vertex') == '1', cell.get('edge') == '1'
        if vertex and edge:
            add('error', 'cell-kind', cid, 'A cell cannot be both a vertex and an edge.')
        for field in ('parent', 'source', 'target'):
            reference = cell.get(field)
            if reference is not None and reference not in cells:
                add('error', 'missing-' + field, cid,
                    '{} references unknown ID {!r}.'.format(field, reference))
        if (vertex or edge) and cell.get('parent') is None:
            add('warning', 'parentless-visible-cell', cid,
                'Visible cell has no parent; confirm that it is actually rendered.')
        if not (vertex or edge):
            continue
        geometries = cell.findall('mxGeometry')
        if len(geometries) != 1:
            add('error', 'geometry-count', cid, 'Expected one direct mxGeometry child.')
            continue
        geometry = geometries[0]
        if geometry.get('as') != 'geometry':
            add('error', 'geometry-as', cid,
                'mxGeometry needs as="geometry"; as_ is not the XML field name.')
        for element in geometry.iter():
            if element.tag not in ('mxGeometry', 'mxPoint', 'mxRectangle'):
                continue
            for field in ('x', 'y', 'width', 'height'):
                value = element.get(field)
                if value is None:
                    continue
                try:
                    number = float(value)
                    if not math.isfinite(number):
                        raise ValueError('non-finite')
                    if field in ('width', 'height') and number < 0:
                        raise ValueError('negative extent')
                except ValueError:
                    add('error', 'geometry-number', cid,
                        '{}.{} is invalid: {!r}.'.format(element.tag, field, value))
        relative = geometry.get('relative', '0')
        if relative not in ('0', '1'):
            add('warning', 'relative-value', cid,
                'Unusual relative value; native rendering must confirm its meaning.')
        if vertex and relative == '1':
            add('warning', 'relative-vertex', cid,
                'Relative vertex: valid for ports/edge labels; confirm it is intentional.')
        if edge:
            for field in ('source', 'target'):
                explicit = geometry.find("mxPoint[@as='{}Point']".format(field))
                if cell.get(field) is None and explicit is None:
                    add('warning', 'unbound-' + field, cid,
                        'No connected {} or explicit {}Point; inspect the loose end.'.format(field, field))

    # Iterative parent walk avoids recursion failure on deeply nested groups.
    checked = set()
    for start in cells:
        current = start
        chain = []
        positions = {}
        while current in cells and current not in checked:
            if current in positions:
                cycle = chain[positions[current]:]
                add('error', 'parent-cycle', current, 'Cyclic parentage: ' + ' -> '.join(cycle + [current]))
                break
            positions[current] = len(chain)
            chain.append(current)
            current = cells[current].get('parent')
        checked.update(chain)
    return issues


def inspect_text(text: str) -> dict:
    models = load_models(text)
    issues = []
    for page, model in models:
        issues.extend(check_model(page, model))
    errors = sum(issue.severity == 'error' for issue in issues)
    warnings = sum(issue.severity == 'warning' for issue in issues)
    return {'status': 'errors' if errors else ('warnings' if warnings else 'no-detected-errors'),
            'pages': len(models), 'errors': errors, 'warnings': warnings,
            'issues': [asdict(issue) for issue in issues], 'limitation': LIMITATION}


def inspect_file(path: Path) -> dict:
    if not path.is_file():
        raise InputError('Source is not a regular file.')
    if path.stat().st_size > MAX_BYTES:
        raise InputError('Source exceeds the 16 MiB limit.')
    return inspect_text(path.read_text(encoding='utf-8-sig'))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', help='Native .drawio XML file; never modified.')
    parser.add_argument('--json', action='store_true', help='Machine-readable report on stdout.')
    args = parser.parse_args(argv)
    try:
        report = inspect_file(Path(args.source).expanduser())
        code = 1 if report['errors'] else 0
    except (InputError, OSError, UnicodeError) as exc:
        report = {'status': 'input-error', 'message': str(exc), 'limitation': LIMITATION}
        code = 2
    if args.json:
        print(json.dumps(report, ensure_ascii=True, indent=2))
    else:
        print('draw.io structural check: ' + report['status'])
        if 'message' in report:
            print(report['message'])
        else:
            print('{} page(s); {} error(s); {} warning(s).'.format(
                report['pages'], report['errors'], report['warnings']))
            for issue in report['issues']:
                print('[{severity}] page {page}, cell {cell_id}: {code}: {message}'.format(**issue))
        print(LIMITATION)
    return code


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(errors='backslashreplace')
    sys.exit(main())
