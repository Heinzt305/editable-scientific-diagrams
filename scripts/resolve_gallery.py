"""Resolve built-in, external, combined, and exclusive local example galleries (Python 3.8+, stdlib only).

Always follows the exact relative record path listed in each gallery index (e.g., neutral.md or case.md)
and resolves relative image links strictly inside that gallery directory.
Verifies gallery revision metadata from the index preamble header and declared expected versions;
stops on missing or mismatched versions without falling back to unauthorized galleries or fetching URLs.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

SKILL_ROOT = Path(__file__).resolve().parent.parent
BUILTIN_INDEX = SKILL_ROOT / "assets" / "examples" / "index.md"
IMAGE_EXTS = {".png", ".jpg", ".jpeg"}

# Full version token preserving internal dots/hyphens/underscores/plus (e.g. 1.2.3, starter-5-standalone, v2.0.1-rc.1)
_VERSION_TOKEN = r"([A-Za-z0-9][A-Za-z0-9._+-]*)"

# Strict declaration patterns matched only at the start of a preamble header line or sentence
_HEADER_DECL_PATTERNS = (
    re.compile(rf"^(?:\*\*)?(?:(?:Library|Gallery)\s+)?[Rr]evision(?:\*\*)?\s+`{_VERSION_TOKEN}`(?=$|[\s.,;。，；)])"),
    re.compile(rf"^(?:\*\*)?(?:(?:Library|Gallery)\s+)?[Rr]evision(?:\*\*)?\s*[:：]\s*\*\*{_VERSION_TOKEN}\*\*(?=$|[\s.,;。，；)])"),
    re.compile(rf"^(?:\*\*)?(?:(?:Library|Gallery)\s+)?[Rr]evision(?:\*\*)?\s*[:：]\s*`?{_VERSION_TOKEN}`?(?=$|[\s.,;。，；)])"),
    re.compile(rf"^(?:\*\*)?(?:(?:Library|Gallery)\s+)?[Vv]ersion(?:\*\*)?\s*[:：]\s*(?:\*\*|`)?{_VERSION_TOKEN}(?:\*\*|`)?(?=$|[\s.,;。，；)])"),
)


class GalleryError(ValueError):
    """Invalid gallery configuration, path escape, or missing index."""


def _inside(path, root):
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def parse_external_spec(spec):
    """Parse '<index-path>' or '<index-path>::<expected-revision>' cleanly across OSes."""
    if isinstance(spec, tuple):
        if len(spec) != 2:
            raise GalleryError(f"Expected (path, expected_revision) tuple, got {spec!r}")
        path_part, expected = spec
        return Path(path_part), (str(expected).strip() if expected is not None else None)
    text = str(spec)
    if "::" in text:
        path_part, _, expected = text.rpartition("::")
        expected = expected.strip()
        if not path_part.strip() or not expected:
            raise GalleryError(f"Invalid gallery version spec '{text}'; expected '<index-path>::<revision>'.")
        return Path(path_part), expected
    return Path(text), None


def _extract_index_revision(text):
    """Extract full revision/version strictly from the index header preamble (before tables or subsections).

    Ignores historical/body mentions such as 'Previous Revision `1`' and preserves internal dots (e.g. 1.2.3).
    """
    preamble_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("|") or re.match(r"^#{2,6}\s+", stripped):
            break
        if not stripped or stripped.startswith("# "):
            continue
        preamble_lines.append(stripped)

    for line in preamble_lines:
        # Split on sentence boundary followed by space (avoids splitting dotted versions like 1.2.3)
        sentences = re.split(r"(?<=[.。!?])\s+", line)
        for sentence in sentences:
            candidate = sentence.strip().lstrip("-* ").strip()
            for pat in _HEADER_DECL_PATTERNS:
                m = pat.match(candidate)
                if m:
                    val = m.group(1).rstrip(".,;。，；")
                    if val:
                        return val
    return None


def parse_gallery_index(index_path, declared_revision=None, require_revision=True):
    """Parse a local Markdown gallery index, verify its revision, and resolve exact records & images."""
    idx = Path(index_path).expanduser().resolve()
    if not idx.is_file():
        raise GalleryError(f"Gallery index not found: {idx}")
    gallery_root = idx.parent
    text = idx.read_text(encoding="utf-8")

    actual_revision = _extract_index_revision(text)
    expected_revision = str(declared_revision).strip() if declared_revision is not None else None

    if actual_revision is None and (require_revision or expected_revision is not None):
        version_status = "missing"
        version_error = f"Gallery index '{idx}' does not declare a revision/version in its header."
    elif expected_revision is not None and actual_revision != expected_revision:
        version_status = "mismatch"
        version_error = (
            f"Gallery index '{idx}' declares revision '{actual_revision}', "
            f"which does not match expected revision '{expected_revision}'."
        )
    else:
        version_status = "ok"
        version_error = None

    entries = []
    if version_status == "ok":
        for line in text.splitlines():
            if not line.startswith("|") or re.match(r"^\|\s*-+", line):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 2:
                continue
            m_first = re.match(r"^\[([a-zA-Z0-9._-]+)\]\(([^()\s]+)\)$", cells[0])
            if m_first:
                case_id, record_rel = m_first.group(1), m_first.group(2)
                question = cells[1] if len(cells) > 1 else ""
                focus = cells[2] if len(cells) > 2 else ""
            else:
                if not re.fullmatch(r"[a-zA-Z0-9._-]+", cells[0]) or cells[0].lower() in ("case", "case id"):
                    continue
                m_last = re.search(r"\[[^\[\]]+\]\(([^()\s]+\.md)\)", cells[-1])
                if not m_last:
                    continue
                case_id, record_rel = cells[0], m_last.group(1)
                question = cells[1] if len(cells) > 1 else ""
                focus = cells[2] if len(cells) > 2 else ""

            if record_rel.startswith(("http://", "https://", "/")):
                raise GalleryError(f"Non-relative record link '{record_rel}' in {idx}")
            record_path = (gallery_root / record_rel).resolve()
            if not _inside(record_path, gallery_root):
                raise GalleryError(f"Record link '{record_rel}' escapes gallery root {gallery_root}")

            record_exists = record_path.is_file()
            images = []
            missing_images = []
            if record_exists:
                rec_text = record_path.read_text(encoding="utf-8")
                seen = set()
                for raw in re.findall(r"\[[^\[\]]*\]\(([^()\s]+)\)", rec_text):
                    if raw.startswith(("http://", "https://")):
                        continue
                    img_part = raw.partition("#")[0]
                    if Path(img_part).suffix.lower() not in IMAGE_EXTS:
                        continue
                    if img_part in seen:
                        continue
                    seen.add(img_part)
                    img_path = (record_path.parent / img_part).resolve()
                    if not _inside(img_path, gallery_root):
                        raise GalleryError(f"Image link '{img_part}' in {record_path} escapes gallery root")
                    item = {
                        "relative": img_part,
                        "resolved": str(img_path),
                        "exists": img_path.is_file(),
                    }
                    images.append(item)
                    if not item["exists"]:
                        missing_images.append(img_part)

            entries.append({
                "case_id": case_id,
                "gallery_index": str(idx),
                "gallery_revision": actual_revision,
                "record_relative": record_rel,
                "record_kind": record_path.name,
                "record_path": str(record_path),
                "record_exists": record_exists,
                "reader_question": question,
                "expression_focus": focus,
                "images": images,
                "missing_images": missing_images,
                "viewable": record_exists and bool(images) and not missing_images,
            })

    return {
        "index_path": str(idx),
        "gallery_root": str(gallery_root),
        "index_revision": actual_revision,
        "expected_revision": expected_revision,
        "version_status": version_status,
        "version_error": version_error,
        "count": len(entries),
        "entries": entries,
    }


def resolve_galleries(
    mode="builtin",
    external_indexes=None,
    builtin_index=BUILTIN_INDEX,
    builtin_expected_revision=None,
    query=None,
    case_id=None,
):
    """Resolve authorized gallery pool under builtin / combined / exclusive mode with strict version checks."""
    if mode not in ("builtin", "combined", "exclusive"):
        raise GalleryError(f"Unsupported gallery mode '{mode}'.")
    external_indexes = list(external_indexes or [])

    selected_specs = []
    if mode == "builtin":
        selected_specs.append((Path(builtin_index), builtin_expected_revision))
    elif mode == "combined":
        selected_specs.append((Path(builtin_index), builtin_expected_revision))
        for spec in external_indexes:
            selected_specs.append(parse_external_spec(spec))
    elif mode == "exclusive":
        if not external_indexes:
            raise GalleryError("Exclusive gallery mode requires at least one explicit gallery index.")
        for spec in external_indexes:
            selected_specs.append(parse_external_spec(spec))

    galleries = []
    all_entries = []
    version_errors = []
    for idx_path, expected_rev in selected_specs:
        g = parse_gallery_index(idx_path, declared_revision=expected_rev, require_revision=True)
        galleries.append({
            "index_path": g["index_path"],
            "index_revision": g["index_revision"],
            "expected_revision": g["expected_revision"],
            "version_status": g["version_status"],
            "count": g["count"],
        })
        if g["version_status"] != "ok":
            version_errors.append({
                "index_path": g["index_path"],
                "version_status": g["version_status"],
                "index_revision": g["index_revision"],
                "expected_revision": g["expected_revision"],
                "error": g["version_error"],
            })
        else:
            all_entries.extend(g["entries"])

    if version_errors:
        has_mismatch = any(e["version_status"] == "mismatch" for e in version_errors)
        status = "stop_version_mismatch" if has_mismatch else "stop_missing_version"
        reason = "; ".join(e["error"] for e in version_errors) + " Stop before drafting; no fallback allowed."
        return {
            "status": status,
            "mode": mode,
            "fallback_allowed": False,
            "reason": reason,
            "galleries_checked": galleries,
            "version_errors": version_errors,
            "total_pool_cases": 0,
            "matched_count": 0,
            "viewable_count": 0,
            "matches": [],
            "unreadable_matches": [],
        }

    duplicate_ids = sorted(case for case, count in Counter(e["case_id"] for e in all_entries).items() if count > 1)
    if duplicate_ids:
        return {
            "status": "stop_duplicate_case_id",
            "mode": mode,
            "fallback_allowed": False,
            "reason": "Duplicate case IDs in the authorized gallery pool: " + ", ".join(duplicate_ids),
            "duplicate_case_ids": duplicate_ids,
            "galleries_checked": galleries,
            "version_errors": [],
            "total_pool_cases": len(all_entries),
            "matched_count": 0,
            "viewable_count": 0,
            "matches": [],
            "unreadable_matches": [],
        }

    matched = list(all_entries)
    if case_id:
        matched = [e for e in matched if e["case_id"] == case_id]
    if query:
        tokens = [t.lower() for t in query.split() if t.strip()]
        def _hit(entry):
            hay = " ".join([entry["case_id"], entry["reader_question"], entry["expression_focus"]]).lower()
            return all(tok in hay for tok in tokens)
        matched = [e for e in matched if _hit(e)]

    viewable_matches = [e for e in matched if e["viewable"]]
    unreadable = [e for e in matched if not e["viewable"]]

    if not matched:
        status = "stop_missing_match"
        reason = "No matching case found in authorized gallery pool; stop before drafting and report gap."
    elif not viewable_matches:
        status = "stop_unreadable_image"
        reason = "Matched case record or image is missing/unreadable; stop before drafting and report obstacle."
    else:
        status = "ok"
        reason = f"Found {len(viewable_matches)} viewable matching case(s) in authorized gallery pool."

    return {
        "status": status,
        "mode": mode,
        "fallback_allowed": False,
        "reason": reason,
        "galleries_checked": galleries,
        "version_errors": [],
        "total_pool_cases": len(all_entries),
        "matched_count": len(matched),
        "viewable_count": len(viewable_matches),
        "matches": matched,
        "unreadable_matches": unreadable,
    }


def build_parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=("builtin", "combined", "exclusive"), default="builtin")
    p.add_argument(
        "--external",
        action="append",
        help="External gallery spec as '<index.md>' or '<index.md>::<expected-revision>' (repeatable).",
    )
    p.add_argument("--builtin-index", default=str(BUILTIN_INDEX), help="Override built-in index path (for testing).")
    p.add_argument("--builtin-version", help="Optional expected revision for the built-in starter gallery index.")
    p.add_argument("--query", help="Space-separated keywords to match against reader question and focus.")
    p.add_argument("--case-id", help="Exact case ID filter.")
    p.add_argument("--json", action="store_true")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        result = resolve_galleries(
            mode=args.mode,
            external_indexes=args.external,
            builtin_index=args.builtin_index,
            builtin_expected_revision=args.builtin_version,
            query=args.query,
            case_id=args.case_id,
        )
    except GalleryError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"Status: {result['status']} (mode={result['mode']}, pool={result['total_pool_cases']}, matched={result['matched_count']})")
        for m in result["matches"]:
            imgs = ", ".join(i["relative"] for i in m["images"])
            print(f"  - {m['case_id']} -> {m['record_relative']} [viewable={m['viewable']}] ({imgs})")
        if result["status"] != "ok":
            print("Action: " + result["reason"])
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
