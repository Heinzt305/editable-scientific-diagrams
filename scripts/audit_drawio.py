"""Optional read-only presentation-contract checks for draw.io (Python 3.8+).

Not a renderer, topology/semantic judge, collision detector or accessibility validator.
Optional t11 fields preserve the version-1 contract; all remain opt-in.
Exit 0: no detected errors (warnings/skips possible); 1: violations; 2: input error.
"""
import argparse
from dataclasses import asdict
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional

from check_drawio import InputError, MAX_BYTES, check_model, load_models

LIMITATION = ("Checks source-level, explicitly declared constraints only. No rendering, "
              "text/font measurement, route/collision checks, semantic validation, "
              "inherited/HTML style resolution, accessibility guarantee or approval. "
              "Warnings and skipped assertions require review.")
VIEW_KINDS = {'architecture', 'architecture_dataflow', 'dataflow', 'mapping',
              'timeline', 'mechanism'}
META_PATTERNS = (
    (r'^\s*(?:solid|dashed|dotted)(?:\s+(?:line|lines|arrow|arrows))?\s*[:：]',
     'Written linestyle key: review whether a direct label or actual swatch key is needed.'),
    (r'\b(?:dimensions?\s+(?:unspecified|not\s+specified)|not\s+to\s+scale|schematic\s+only)\b',
     'Schematic/scope commentary: usually belongs in the caption, unless locally indispensable.'),
    (r'\b(?:two|multiple)\s+(?:use\s+)?stages?\b',
     'Stage-view note: check resource identity in the structure before relying on a note.'),
    (r'^\s*(?:实线|虚线|点线)\s*[:：]|尺寸未指定|未指定尺寸|不按比例',
     'Possible encoding/scope commentary: review scientific necessity and placement.'),
)
COLOR_KEYS = ('fillColor', 'strokeColor', 'fontColor')
MAX_CONTRACT = 1024 * 1024


class PlainText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts = []  # type: List[str]

    def handle_data(self, data: str) -> None:
        self.parts.append(data)

    def handle_starttag(self, tag: str, attrs: Any) -> None:
        if tag in ('br', 'p', 'div', 'li', 'td', 'tr'):
            self.parts.append(' ')

    def handle_endtag(self, tag: str) -> None:
        if tag in ('p', 'div', 'li', 'td', 'tr'):
            self.parts.append(' ')


def plain_label(value: str, html: bool) -> str:
    if not html:
        return value
    parser = PlainText()
    parser.feed(value)
    parser.close()
    return ' '.join(''.join(parser.parts).split())


def style_map(text: str) -> Dict[str, str]:
    result = {}
    for field in text.split(';'):
        if '=' in field:
            key, value = field.split('=', 1)
            result[key] = value
    return result


def color(value: str) -> str:
    value = value.strip().lower()
    if re.fullmatch(r'#[0-9a-f]{3}', value):
        return '#' + ''.join(c * 2 for c in value[1:])
    return value


def _fields(obj: Any, allowed: set, where: str) -> None:
    if not isinstance(obj, dict) or set(obj) - allowed:
        raise InputError('{}: expected object with keys {}'.format(where, sorted(allowed)))


def _number(value: Any, where: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise InputError(where + ': expected finite, nonnegative number')


def validate_contract(contract: Dict[str, Any]) -> Dict[str, Any]:
    _fields(contract, {'version', 'page', 'label_policy', 'allowed_long_labels',
                       'palette', 'style_bindings', 'alignments', 'same_sizes', 'distributions',
                       'view_kind', 'required_ids', 'containments', 'annotation_exceptions',
                       'color_policy'}, 'contract')
    if type(contract.get('version')) is not int or contract['version'] != 1:
        raise InputError('contract.version must be 1')
    page = contract.get('page', 1)
    if type(page) is not int or page < 1:
        raise InputError('contract.page must be a 1-based integer')
    policy = contract.get('label_policy', {})
    _fields(policy, {'max_words', 'max_cjk_chars'}, 'label_policy')
    for key, value in policy.items():
        if type(value) is not int or value < 1:
            raise InputError('label_policy.' + key + ' must be a positive integer')
    exceptions = contract.get('allowed_long_labels', {})
    if not isinstance(exceptions, dict) or any(not isinstance(k, str) or not k or
            not isinstance(v, str) or not v.strip() for k, v in exceptions.items()):
        raise InputError('allowed_long_labels must map cell IDs to nonempty justifications')
    palette = contract.get('palette', {})
    if not isinstance(palette, dict):
        raise InputError('palette must be an object')
    for name, token in palette.items():
        if not isinstance(name, str) or not name:
            raise InputError('palette token names must be nonempty strings')
        _fields(token, set(COLOR_KEYS) | {'meaning'}, 'palette.' + name)
        if not isinstance(token.get('meaning'), str) or not token['meaning'].strip():
            raise InputError('palette.' + name + ' needs a nonempty meaning')
        if not set(COLOR_KEYS) & set(token):
            raise InputError('palette.' + name + ' needs at least one color key')
        for key in COLOR_KEYS:
            if key in token and (not isinstance(token[key], str) or not
                    re.fullmatch(r'(#[0-9a-fA-F]{3}|#[0-9a-fA-F]{6}|none)', token[key])):
                raise InputError('palette.' + name + '.' + key + ': use a hex color or none')
    bindings = contract.get('style_bindings', [])
    if not isinstance(bindings, list):
        raise InputError('style_bindings must be a list')
    seen = set()
    for entry in bindings:
        _fields(entry, {'id', 'token', 'keys'}, 'style binding')
        if not isinstance(entry.get('id'), str) or not entry['id']:
            raise InputError('style binding needs a cell ID')
        if not isinstance(entry.get('token'), str) or entry['token'] not in palette:
            raise InputError('style binding references unknown token')
        keys = entry.get('keys')
        if not isinstance(keys, list) or not keys or any(not isinstance(k, str) or k not in COLOR_KEYS for k in keys):
            raise InputError('style binding keys must list explicit color keys')
        for key in keys:
            if key not in palette[entry['token']]:
                raise InputError('style binding key absent from token: ' + key)
            pair = (entry['id'], key)
            if pair in seen:
                raise InputError('duplicate/ambiguous style binding: ' + str(pair))
            seen.add(pair)
    for family in ('alignments', 'same_sizes', 'distributions'):
        entries = contract.get(family, [])
        if not isinstance(entries, list):
            raise InputError(family + ' must be a list')
        dimension = 'dimension' if family == 'same_sizes' else 'axis'
        choices = ({'width', 'height'} if family == 'same_sizes' else
                   {'x', 'y'} if family == 'distributions' else
                   {'left', 'right', 'top', 'bottom', 'center_x', 'center_y'})
        for entry in entries:
            _fields(entry, {dimension, 'ids', 'tolerance'}, family)
            if not isinstance(entry.get(dimension), str) or entry[dimension] not in choices:
                raise InputError(family + ': unsupported ' + dimension)
            ids = entry.get('ids')
            minimum = 3 if family == 'distributions' else 2
            if not isinstance(ids, list) or len(ids) < minimum or any(not isinstance(i, str) or not i for i in ids) or len(ids) != len(set(ids)):
                raise InputError(family + ': need at least {} unique cell IDs'.format(minimum))
            _number(entry.get('tolerance', 0.5), family + '.tolerance')
    if 'view_kind' in contract and (not isinstance(contract['view_kind'], str) or
                                    contract['view_kind'] not in VIEW_KINDS):
        raise InputError('view_kind must name a supported main view')
    if 'required_ids' in contract:
        _ids(contract['required_ids'], 'required_ids')
    annotations = contract.get('annotation_exceptions', {})
    if not isinstance(annotations, dict) or any(not isinstance(k, str) or not k or
            not isinstance(v, str) or not v.strip() for k, v in annotations.items()):
        raise InputError('annotation_exceptions must map IDs to nonempty justifications')
    entries = contract.get('containments', [])
    if not isinstance(entries, list):
        raise InputError('containments must be a list')
    for entry in entries:
        _fields(entry, {'container', 'ids', 'tolerance'}, 'containment')
        if not isinstance(entry.get('container'), str) or not entry['container']:
            raise InputError('containment needs a container ID')
        _ids(entry.get('ids'), 'containment.ids')
        if entry['container'] in entry['ids']:
            raise InputError('containment cannot contain itself')
        _number(entry.get('tolerance', 0.5), 'containment.tolerance')
    if 'color_policy' in contract:
        cp = contract['color_policy']
        _fields(cp, {'mode', 'overview_ids', 'reason'}, 'color_policy')
        if not isinstance(cp.get('mode'), str) or cp['mode'] not in ('semantic_color', 'monochrome'):
            raise InputError('color_policy.mode must be semantic_color or monochrome')
        _ids(cp.get('overview_ids'), 'color_policy.overview_ids')
        if 'reason' in cp and (not isinstance(cp['reason'], str) or not cp['reason'].strip()):
            raise InputError('color_policy.reason must be nonempty text')
    return contract


def _ids(value: Any, where: str) -> None:
    if not isinstance(value, list) or not value or any(not isinstance(i, str) or not i
            for i in value) or len(value) != len(set(value)):
        raise InputError(where + ': expected nonempty list of unique cell IDs')


def _cells(model: Any) -> Dict[str, Any]:
    result = {}
    for item in model.find('root'):
        wrapped = item.tag != 'mxCell'
        candidates = item.findall('mxCell') if wrapped else [item]
        if len(candidates) != 1:
            continue
        cell = candidates[0]
        cid = (item.get('id') or cell.get('id')) if wrapped else cell.get('id')
        if cid:
            value = item.get('label', cell.get('value', '')) if wrapped else cell.get('value', '')
            result[cid] = (cell, style_map(cell.get('style', '')), value)
    return result


def _geometry_reason(cid: str, cells: Dict[str, Any]) -> Optional[str]:
    cell, _, _ = cells[cid]
    g = cell.find('mxGeometry')
    if cell.get('vertex') != '1' or g is None:
        return 'not an ordinary vertex'
    if g.get('relative', '0') != '0' or g.find("mxPoint[@as='offset']") is not None:
        return 'relative or offset geometry'
    if 'width' not in g.attrib or 'height' not in g.attrib:
        return 'implicit vertex size'
    cur = cid
    while cur in cells:
        current, styles, _ = cells[cur]
        if current.get('visible') == '0' or current.get('collapsed') == '1':
            return 'hidden or collapsed view'
        if styles.get('rotation', '0') not in ('0', '0.0') or any(styles.get(k, '0') != '0' for k in ('flipH', 'flipV')):
            return 'transformed cell or ancestor'
        if 'swimlane' in current.get('style', '').split(';') or styles.get('shape') == 'swimlane':
            return 'swimlane coordinate system'
        ancestor_g = current.find('mxGeometry')
        if cur != cid and ancestor_g is not None and ancestor_g.get('relative', '0') != '0':
            return 'relative ancestor'
        cur = current.get('parent')
    return None


def _absolute_rect(cid: str, cells: Dict[str, Any]) -> Any:
    """Ordinary translations only; no inferred styles, swimlanes or relative offsets."""
    reason = _geometry_reason(cid, cells)
    if reason:
        return None, reason
    g = cells[cid][0].find('mxGeometry')
    rect = {k: float(g.get(k, '0')) for k in ('x', 'y', 'width', 'height')}
    cur = cells[cid][0].get('parent')
    while cur in cells:
        cell = cells[cur][0]
        ag = cell.find('mxGeometry')
        if cell.get('vertex') == '1' and ag is None:
            return None, 'ancestor without explicit geometry'
        if ag is not None:
            if ag.find("mxPoint[@as='offset']") is not None:
                return None, 'offset ancestor'
            if ag.get('relative', '0') != '0':
                return None, 'relative ancestor'
            rect['x'] += float(ag.get('x', '0'))
            rect['y'] += float(ag.get('y', '0'))
        cur = cell.get('parent')
    if not all(math.isfinite(v) for v in rect.values()):
        return None, 'nonfinite combined geometry'
    return rect, None


def _hidden_reason(cid: str, cells: Dict[str, Any]) -> Optional[str]:
    cur = cid
    while cur in cells:
        cell, styles, _ = cells[cur]
        if cell.get('visible') == '0' or (cur != cid and cell.get('collapsed') == '1'):
            return 'hidden cell or collapsed ancestor'
        if styles.get('opacity') in ('0', '0.0'):
            return 'zero-opacity cell/ancestor'
        cur = cell.get('parent')
    return None


def _extended_checks(contract: Dict[str, Any], cells: Dict[str, Any],
                     coverage: Dict[str, Any], add: Any) -> None:
    # ID assertions certify source presence only, never occlusion or scientific truth.
    for cid in contract.get('required_ids', []):
        coverage['checked_assertions'] += 1
        if cid not in cells:
            add('error', 'missing-required-id', cid, 'Required source element is absent.')
        elif cells[cid][0].get('vertex') != '1' and cells[cid][0].get('edge') != '1':
            add('error', 'nongraphic-required-id', cid, 'Required element is a root/layer, not a graphic cell.')
        elif _hidden_reason(cid, cells):
            add('error', 'hidden-required-id', cid, 'Required element is hidden/zero-opacity or under a hidden/collapsed ancestor in source.')
    for cid in contract.get('annotation_exceptions', {}):
        if cid not in cells:
            add('error', 'missing-id', cid, 'Annotation exception references unknown cell.')
    for entry in contract.get('containments', []):
        host = entry['container']
        for cid in entry['ids']:
            missing = [i for i in (host, cid) if i not in cells]
            if missing:
                add('error', 'missing-id', cid, 'Containment references unknown cells: ' + ', '.join(missing))
                coverage['skipped_assertions'] += 1
                continue
            shape = cells[host][1].get('shape', 'rectangle')
            named_styles = [part for part in cells[host][0].get('style', '').split(';') if part and '=' not in part]
            if shape not in ('rectangle', 'rect', 'group') or any(
                    name not in ('rectangle', 'rect', 'group') for name in named_styles):
                add('warning', 'containment-unverified', host, 'Only rectangular host bounds are supported.')
                coverage['skipped_assertions'] += 1
                continue
            outer, reason_a = _absolute_rect(host, cells)
            inner, reason_b = _absolute_rect(cid, cells)
            if reason_a or reason_b:
                add('warning', 'containment-unverified', cid,
                    '; '.join(r for r in (reason_a, reason_b) if r))
                coverage['skipped_assertions'] += 1
                continue
            coverage['checked_assertions'] += 1
            t = entry.get('tolerance', 0.5)
            if (inner['x'] < outer['x'] - t or inner['y'] < outer['y'] - t or
                    inner['x'] + inner['width'] > outer['x'] + outer['width'] + t or
                    inner['y'] + inner['height'] > outer['y'] + outer['height'] + t):
                add('error', 'outside-declared-container', cid,
                    'Native rectangular extents extend outside ' + host + '; not a physical-ownership verdict.')
    cp = contract.get('color_policy')
    if cp is None:
        return
    counts = {'declared': len(cp['overview_ids']), 'chromatic_explicit_fills': 0,
              'neutral_or_none_explicit_fills': 0, 'unverified': 0}
    coverage['overview_color'] = counts
    for cid in cp['overview_ids']:
        if cid not in cells:
            add('error', 'missing-id', cid, 'Overview color carrier is absent.')
            counts['unverified'] += 1
            continue
        cell, styles, value = cells[cid]
        if (cell.get('vertex') != '1' or _hidden_reason(cid, cells) or
                styles.get('fillOpacity') in ('0', '0.0') or
                re.search(r'(?:color|background)\s*[:=]', value, re.I)):
            add('warning', 'overview-color-unverified', cid,
                'Carrier is not a visible ordinary vertex, or HTML/fill opacity can override its fill.')
            counts['unverified'] += 1
            continue
        fill = color(styles.get('fillColor', ''))
        if fill == 'none':
            counts['neutral_or_none_explicit_fills'] += 1
        elif re.fullmatch(r'#[0-9a-f]{6}', fill):
            rgb = [int(fill[i:i+2], 16) for i in (1, 3, 5)]
            key = 'chromatic_explicit_fills' if max(rgb)-min(rgb) > 12 else 'neutral_or_none_explicit_fills'
            counts[key] += 1
        else:
            add('warning', 'overview-color-unverified', cid, 'No supported explicit hex/none fill; inherited/default fill not inferred.')
            counts['unverified'] += 1
    if cp['mode'] == 'semantic_color' and not counts['chromatic_explicit_fills']:
        add('warning', 'overview-color-review', None,
            'No chromatic explicit fill found on declared overview carriers. Review major semantic groups, not just arrow/field colors; this is not a salience measurement.')
    if cp['mode'] == 'monochrome' and counts['chromatic_explicit_fills']:
        add('warning', 'monochrome-policy-review', None, 'Declared monochrome overview includes chromatic source fills.')


def inspect_text(text: str, contract: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    models = load_models(text)
    issues = [asdict(issue) for page, model in models for issue in check_model(page, model)]
    contract = validate_contract(contract) if contract is not None else None
    selected = contract.get('page', 1) if contract is not None else 1
    if selected > len(models):
        raise InputError('contract.page is outside the document')
    page, model = models[selected - 1]
    coverage = {'constraint_page': page, 'contract_supplied': contract is not None,
                'checked_assertions': 0, 'skipped_assertions': 0,
                'label_pages_scanned': 0, 'explicit_color_cells_on_constraint_page': 0,
                'bound_color_cells': 0,
                'declared_view_kind': contract.get('view_kind') if contract else None}

    def add(severity: str, code: str, cid: Optional[str], message: str, p: str = page) -> None:
        issues.append({'severity': severity, 'code': code, 'page': p, 'cell_id': cid, 'message': message})

    # Avoid misleading evaluations against structurally invalid source geometry/IDs.
    if not any(i['severity'] == 'error' for i in issues):
        inventory = {}  # type: Dict[str, List[str]]
        policy = contract.get('label_policy', {}) if contract is not None else {}
        for label_page, label_model in models:
            label_cells = _cells(label_model)
            coverage['label_pages_scanned'] += 1
            exceptions = contract.get('allowed_long_labels', {}) if contract is not None and label_page == page else {}
            for cid, (cell, styles, value) in label_cells.items():
                if not (cell.get('vertex') == '1' or cell.get('edge') == '1'):
                    continue
                label = plain_label(value, styles.get('html') == '1')
                if '%' in label and re.search(r'%[^%]+%', label):
                    add('warning', 'dynamic-label-unverified', cid, 'Placeholder label: native text not resolved.', label_page)
                    continue
                note_exceptions = contract.get('annotation_exceptions', {}) if contract is not None and label_page == page else {}
                if cid not in note_exceptions:
                    for pattern, message in META_PATTERNS:
                        if re.search(pattern, label, re.I):
                            add('warning', 'annotation-review', cid, message, label_page)
                            break
                words = len(re.findall(r"[A-Za-z0-9]+(?:[-_'][A-Za-z0-9]+)*", label))
                cjk = len(re.findall(r'[\u3400-\u9fff\uf900-\ufaff]', label))
                if cid not in exceptions and (words > policy.get('max_words', 6) or cjk > policy.get('max_cjk_chars', 12)):
                    add('warning', 'label-review', cid,
                        '{} Latin/numeric tokens, {} CJK characters; review prose dependence, not a hard word ban.'.format(words, cjk), label_page)
        cells = _cells(model)
        for cid, (_, styles, _) in cells.items():
            explicit = {k: color(styles[k]) for k in COLOR_KEYS if k in styles}
            if explicit:
                inventory[cid] = ['{}={}'.format(k, v) for k, v in explicit.items()]
        coverage['explicit_color_cells_on_constraint_page'] = len(inventory)
        if contract is None:
            add('warning', 'no-contract', None, 'No geometry or semantic-token assertions supplied; inventory/label hints only.')
        else:
            for cid in contract.get('allowed_long_labels', {}):
                if cid not in cells:
                    add('error', 'missing-id', cid, 'Long-label exception references unknown cell.')
            bound = set()
            for binding in contract.get('style_bindings', []):
                cid = binding['id']
                if cid not in cells:
                    add('error', 'missing-id', cid, 'Style binding references unknown cell.')
                    coverage['skipped_assertions'] += len(binding['keys'])
                    continue
                bound.add(cid)
                _, styles, value = cells[cid]
                if re.search(r'(?:color|background)\s*[:=]', value, re.I):
                    add('warning', 'inline-style-unverified', cid, 'HTML colors may override these source-level style assertions.')
                for key in binding['keys']:
                    coverage['checked_assertions'] += 1
                    expected = color(contract['palette'][binding['token']][key])
                    if key not in styles:
                        add('error', 'missing-explicit-style', cid, key + ' is not explicit; inherited/default style is not evaluated.')
                    elif color(styles[key]) != expected:
                        add('error', 'style-mismatch', cid, '{}: expected {}, found {}'.format(key, expected, styles[key]))
            coverage['bound_color_cells'] = len(bound)
            unbound = set(inventory) - bound
            if unbound:
                add('warning', 'unbound-color-cells', None,
                    'Explicit colors without token assertions on cells: ' + ', '.join(sorted(unbound)))
            for family in ('alignments', 'same_sizes', 'distributions'):
                for entry in contract.get(family, []):
                    ids = entry['ids']
                    missing = [cid for cid in ids if cid not in cells]
                    if missing:
                        add('error', 'missing-id', None, family + ': unknown cells ' + ', '.join(missing))
                        coverage['skipped_assertions'] += 1
                        continue
                    reasons = [_geometry_reason(cid, cells) for cid in ids]
                    if len({cells[cid][0].get('parent') for cid in ids}) != 1:
                        reasons.append('different coordinate parents')
                    if any(reasons):
                        add('warning', 'geometry-unverified', None, family + ': ' + '; '.join(sorted({r for r in reasons if r})))
                        coverage['skipped_assertions'] += 1
                        continue
                    rects = []
                    for cid in ids:
                        g = cells[cid][0].find('mxGeometry')
                        rects.append({k: float(g.get(k, '0')) for k in ('x', 'y', 'width', 'height')})
                    tolerance = entry.get('tolerance', 0.5)
                    if family == 'alignments':
                        axis = entry['axis']
                        values = [dict(left=r['x'], right=r['x'] + r['width'], top=r['y'],
                                       bottom=r['y'] + r['height'], center_x=r['x'] + r['width']/2,
                                       center_y=r['y'] + r['height']/2)[axis] for r in rects]
                    elif family == 'same_sizes':
                        values = [r[entry['dimension']] for r in rects]
                    else:
                        axis = entry['axis']
                        extent = 'width' if axis == 'x' else 'height'
                        ordered = sorted(rects, key=lambda r: r[axis])
                        values = [b[axis] - (a[axis] + a[extent]) for a, b in zip(ordered, ordered[1:])]
                    coverage['checked_assertions'] += 1
                    if family == 'distributions' and min(values) < 0:
                        add('error', 'negative-gap', None, 'Distribution family has overlapping coordinate extents: ' + ', '.join(ids))
                    if max(values) - min(values) > tolerance:
                        add('error', 'geometry-mismatch', None,
                            '{} {}: spread {:.6g} > tolerance {}'.format(family, ', '.join(ids), max(values)-min(values), tolerance))
            _extended_checks(contract, cells, coverage, add)
            if not coverage['checked_assertions']:
                add('warning', 'no-evaluated-assertions', None, 'No geometry/token/required-ID assertions were evaluated; do not interpret this as quality approval.')
    else:
        inventory = {}
        add('warning', 'structural-errors', None, 'Presentation checks skipped until structural errors are resolved.')
    errors = sum(i['severity'] == 'error' for i in issues)
    warnings = sum(i['severity'] == 'warning' for i in issues)
    return {'status': 'errors' if errors else ('review-needed' if warnings else 'no-detected-violations'),
            'errors': errors, 'warnings': warnings, 'coverage': coverage,
            'explicit_color_inventory': inventory, 'issues': issues, 'limitation': LIMITATION}


def read_small(path: Path, limit: int) -> str:
    if not path.is_file() or path.stat().st_size > limit:
        raise InputError('Not a regular file or exceeds size limit: ' + str(path))
    return path.read_text(encoding='utf-8-sig')


def _unique_object(pairs: Any) -> Dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError('Duplicate JSON key: ' + key)
        result[key] = value
    return result


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--contract', type=Path)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    try:
        contract = json.loads(read_small(args.contract, MAX_CONTRACT), object_pairs_hook=_unique_object) if args.contract else None
        if args.contract and not isinstance(contract, dict):
            raise InputError('Contract file must contain a JSON object')
        report = inspect_text(read_small(args.source, MAX_BYTES), contract)
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        if args.json:
            print(json.dumps({'status': 'input-error', 'message': str(exc), 'limitation': LIMITATION}, ensure_ascii=False))
        else:
            print('Input error: ' + str(exc), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print('{}: {} errors, {} warnings; {} assertions checked, {} skipped'.format(
            report['status'], report['errors'], report['warnings'],
            report['coverage']['checked_assertions'], report['coverage']['skipped_assertions']))
        for issue in report['issues']:
            print('{severity} [{page}/{cell_id}] {code}: {message}'.format(**issue))
        print(LIMITATION)
    return 1 if report['errors'] else 0


if __name__ == '__main__':
    sys.exit(main())
