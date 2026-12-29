"""Local equivalents of the public Skill, gallery, and package PR checks."""

import argparse
import ast
from collections import Counter
from pathlib import Path
import posixpath
import re
import sys
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

from build_release import CONTENT, ROOT_FILES, SOURCE_ONLY, build_install_zip, install_files
from check_drawio import InputError, inspect_file
from resolve_gallery import GalleryError, resolve_galleries
from update_skill import (
    FENCED_BLOCK, PRODUCT, UpdateError, check_real, check_runtime, read_metadata, sha256, unpack,
)


ROOT = Path(__file__).resolve().parents[1]
PR_CHECKS = {"tests", "validate-skill", "validate-gallery", "validate-package"}
COMMUNITY = {
    ".gitignore", "CODE_OF_CONDUCT.md", "CODE_OF_CONDUCT.zh-CN.md", "CONTRIBUTING.md",
    "CONTRIBUTING.zh-CN.md", "SECURITY.md", "SECURITY.zh-CN.md", ".github/pull_request_template.md",
    *{f".github/workflows/{name}.yml" for name in PR_CHECKS},
    *{f".github/ISSUE_TEMPLATE/{name}.md" for name in
      ("bug", "compatibility", "documentation", "feature", "figure-quality", "gallery")},
}
TEXT = {".md", ".json", ".py", ".txt", ".yml", ".svg", ".drawio"}
PRIVATE_TEXT = re.compile(
    r"(?i)(?:[a-z]:[\\/]+(?:users|documents and settings)[\\/]|/(?:home|Users)/[a-z0-9_-]+/"
    r"|https?://[^/@\s]+:[^/@\s]+@)"
    r"|(?<![a-z0-9_-])(?:gh[pousr]_[a-z0-9]{30,}|sk-[a-z0-9_-]{24,}|-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----)"
)
LOCAL_DOCUMENT_PATH = re.compile(
    r"(?i)(?<![\w+.-])[a-z]:[\\/](?![\\/])|\bfile://(?:/|[a-z\d_.-]+/)"
    r"|(?<![\\:])\\\\(?!\\)[\w.-]+\\[\w$.-]+"
)
PYTHON_ABSOLUTE_PATH = re.compile(
    r"""(?i)(?<![\w+.-])[a-z]:[\\/]|\bfile://(?:/|[a-z\d_.-]+/)"""
    r"""|(?<![\\:])\\\\(?:\?\\UNC\\)?[\w.-]+\\[\w$.-]+|(?<![:/])//[\w.-]+/[\w$.-]+"""
)
# Exact decoded values in the reviewed files, including their context in test output.
PYTHON_PATH_EXCEPTIONS = {
    "scripts/check_environment.py": {r"C:\Windows"},
    "tests/test_export_drawio.py": {
        "FATAL:electron/install_dir_access.cc:52] Sandboxed processes cannot read C:\\Program Files\\draw.io\n",
    },
    "tests/test_render_tnr_math.py": {"C:/local/times.ttf\0C:/local/timesi.ttf\0"},
}
PUBLIC_LINK = re.compile(
    r"""\]\(\s*(?:<([^<>\n]+)>|([^\s()<>]+))"""
    r"""(?:\s+(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\((?:\\.|[^()\\])*\)))?\s*\)"""
)
GALLERY_GRANT = (
    "Revision `starter-8-standalone`. These eight original diagrams illustrate reusable visual expression "
    "choices and share the [repository license](../../LICENSE). Follow "
    "[example use](../../references/example-use.md#gallery-inputs): open each case through the exact record "
    "linked in this index (preferring the listed neutral teaching view where provided) and inspect its full image "
    "via relative links before drafting. Complete worked examples also retain their original layout guides, "
    "drafts, and review chronology."
)
GALLERY_NOTICE = (
    "The source licenses apply to their respective material. The bundled starter examples in "
    "`assets/examples/` are original and distributed under [LICENSE](LICENSE). External galleries "
    "or user-supplied scientific inputs remain subject to their own terms; check each external "
    "example's license separately."
)
SYNTHETIC_GRANT = "This original, synthetic teaching figure is covered by the [repository license](../../../LICENSE)."
# The first prose paragraphs were reviewed together with the shared gallery grant.
# The first three cases inherit that grant without repeating the license link.
CASE_PROVENANCE = {
    "shared-calibration": (
        "The original teaching example describes a hypothetical instrument with two channels "
        "that both use a single calibration. It makes no claim about hardware placement, "
        "how calibration is computed, or when it is applied."
    ),
    "overlapping-work": (
        "This original teaching example shows a hypothetical schedule in which those operations overlap. "
        "The duration and amount of overlap are illustrative."
    ),
    "baseline-correction": (
        "This original teaching example describes a single scalar correction. The corrected reading `y` is "
        "the measured value `x` minus a reference baseline `b₀`. It does not specify how the baseline was "
        "measured or computed."
    ),
    "paired-aliquot-comparison": (
        "This original hypothetical example follows one diagram from a blank layout guide through a "
        "user-approved ImageGen draft to an editable draw.io figure. The example is covered by the "
        "[repository license](../../../LICENSE)."
    ),
    "lung-barrier-chip": (
        "This worked example shows how an editable methods schematic can locate a structure in a device "
        "and explain it at a larger scale. It follows the actual layout guide, approved image draft, early "
        "draw.io check and reviewed final export. The diagram and its working assets are original and "
        "covered by the [repository license](../../../LICENSE)."
    ),
    "closed-loop-feedback": SYNTHETIC_GRANT,
    "section-correspondence": SYNTHETIC_GRANT,
    "a100-resource-hierarchy": (
        "This original illustration and its case materials are covered by the [repository license](../../../LICENSE). "
        "The linked publications document the hardware or provide examples of general visual methods "
        "and retain their own terms."
    ),
}
GALLERY_NOTICE_SCOPE = re.compile(
    r"\b(?:starter[- ](?:examples?|gallery)|starter-\d+-standalone|assets/examples"
    r"|(?:built[- ]in|bundled|packaged|included|shipped|all) (?:starter |teaching )?(?:examples?|diagrams?|figures?|gallery))\b",
    re.I,
)
# These reviewed records have no other rights declarations. Unrecognized rights
# language calls for review of the declaration, including for cases inheriting the index grant.
RIGHTS_LANGUAGE = re.compile(
    r"\b(?:licen[cs]\w*|permissions?|rights|copyright|redistribut\w*|public domain|creative commons|cc[- ]by"
    r"|non[-‐‑– ]?commercial|(?:commercial|research|educational|personal) use only)\b",
    re.I,
)


def source_inventory(root):
    expected = read_metadata(root / "tests/starter-gallery-expectation.json")
    gallery = {f"assets/examples/{item}" for item in expected["required_files"]}
    names = set()
    for path in root.rglob("*"):
        parts = path.relative_to(root).parts
        if parts[0] == ".git":
            continue
        check_real(path)
        if not path.is_file():
            continue
        name = path.relative_to(root).as_posix()
        if name not in ROOT_FILES | SOURCE_ONLY | COMMUNITY | gallery:
            if parts[0] == "tests":
                if name != "tests/starter-gallery-expectation.json" and not (
                    len(parts) == 2 and path.match("test_*.py")
                ):
                    raise UpdateError(f"Unexpected public test file: {name}")
            elif parts[0] not in CONTENT or any(part.startswith(".") for part in parts):
                raise UpdateError(f"File outside public source scope: {name}")
            elif path.suffix not in CONTENT[parts[0]]:
                raise UpdateError(f"File type outside public source scope: {name}")
        names.add(name)
    if not (ROOT_FILES | SOURCE_ONLY | COMMUNITY | gallery) <= names:
        raise UpdateError("Expected source, community, or gallery files are missing.")
    return names


def markdown(path):
    return FENCED_BLOCK.sub("", path.read_text(encoding="utf-8-sig"))


def anchors(text):
    tags = set(re.findall(r'<a\s+(?:id|name)="([^"]+)"', text))
    counts = Counter()
    for heading in re.findall(r"^#{1,6}\s+(.+?)\s*$", text, re.MULTILINE):
        visible = re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", heading).lower()
        slug = re.sub(r"[^\w\- ]", "", visible).replace(" ", "-")
        suffix = counts[slug]
        tags.add(f"{slug}-{suffix}" if suffix else slug)
        counts[slug] += 1
    return tags


def has_machine_path(name, text):
    if not name.endswith(".py"):
        return bool(LOCAL_DOCUMENT_PATH.search(text))
    accepted = PYTHON_PATH_EXCEPTIONS.get(name, ())
    if name == "scripts/validate_public.py":
        # This source-only checker also contains the exact audited values above.
        accepted = set().union(*PYTHON_PATH_EXCEPTIONS.values())
    tree = ast.parse(text, filename=name, feature_version=(3, 8))
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or not isinstance(node.value, (str, bytes)):
            continue
        value = node.value.decode("utf-8", errors="replace") if isinstance(node.value, bytes) else node.value
        if value not in accepted and PYTHON_ABSOLUTE_PATH.search(value):
            return True
    return False


def check_text(root, files):
    for name in sorted(files):
        path = root / name
        if path.suffix not in TEXT:
            continue
        text = path.read_text(encoding="utf-8-sig")
        if PRIVATE_TEXT.search(text) or has_machine_path(name, text):
            raise UpdateError(f"Machine path or credential pattern in {name}.")
    check_runtime(root, files)
    check_gallery_rights(root)
    documents = {name: markdown(root / name) for name in files if name.endswith(".md")}
    headings = {name: anchors(text) for name, text in documents.items()}
    directories = {parent.as_posix() for name in files for parent in Path(name).parents}
    checked = 0
    for name, text in sorted(documents.items()):
        for angle, bare in PUBLIC_LINK.findall(text):
            link = angle or bare
            uri = urlsplit(link)
            if uri.scheme in ("http", "https", "mailto") and (uri.netloc or uri.scheme == "mailto"):
                continue
            relative = name
            if uri.path:
                relative = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(uri.path)))
            if uri.scheme or uri.netloc or relative not in files and relative not in directories:
                raise UpdateError(f"Invalid installation resource link in {name}: {link}")
            checked += 1
            if uri.fragment and relative in headings and unquote(uri.fragment) not in headings[relative]:
                raise UpdateError(f"Broken anchor in {name}: {link}")
    return checked


def validate_skill(root):
    names = source_inventory(root)
    local_links = check_text(root, names)
    intake = (root / "SKILL.md").read_text(encoding="utf-8-sig").split("---", 2)
    if len(intake) != 3 or intake[0].strip() or not all(
        line in intake[1].splitlines() for line in (f"name: {PRODUCT}", "license: Apache-2.0")
    ):
        raise UpdateError("SKILL.md must declare the Skill name and license in its front matter.")
    pairs = 0
    for name in sorted(names):
        path = root / name
        if path.suffix == ".json":
            read_metadata(path)
        if path.suffix != ".md" or not (name.startswith("docs/") or "/" not in name):
            continue
        if name.endswith(".zh-CN.md"):
            counterpart = path.with_name(path.name[:-len(".zh-CN.md")] + ".md")
        elif name in ("NOTICE.md", "SKILL.md"):
            continue
        else:
            counterpart = path.with_suffix(".zh-CN.md")
            pairs += 1
        if not counterpart.is_file() or f"]({counterpart.name})" not in markdown(path):
            raise UpdateError(f"Missing language switch to {counterpart.name} from {name}.")
    return {"source_files": len(names), "local_links": local_links, "bilingual_pairs": pairs}


def paragraphs(text):
    return [" ".join(block.split()) for block in re.split(r"\n[ \t]*\n", text) if block.strip()]


def check_gallery_rights(root):
    gallery = root / "assets/examples"
    license_lines = (root / "LICENSE").read_text(encoding="utf-8").splitlines()
    if [line.strip() for line in license_lines if line.strip()][:2] != [
        "Apache License", "Version 2.0, January 2004",
    ]:
        raise UpdateError("Starter gallery must inherit the repository Apache-2.0 license.")
    notices = paragraphs(markdown(root / "NOTICE.md"))
    gallery_ids = re.compile(r"\b(?:" + "|".join(
        re.escape(case_id).replace(r"\-", "[- ]") for case_id in CASE_PROVENANCE
    ) + r")\b", re.I)
    gallery_notices = [block for block in notices
                       if GALLERY_NOTICE_SCOPE.search(block) or gallery_ids.search(block)]
    if gallery_notices != [GALLERY_NOTICE]:
        raise UpdateError("Missing or conflicting starter gallery attribution in NOTICE.md.")
    declarations = {gallery / "index.md": GALLERY_GRANT}
    declarations.update((gallery / case_id / "case.md", grant) for case_id, grant in CASE_PROVENANCE.items())
    for path, grant in declarations.items():
        blocks = paragraphs(markdown(path))
        first_prose = next((i for i, block in enumerate(blocks)
                            if not block.startswith(("#", "**Reader question**"))), None)
        if first_prose is not None and blocks[first_prose] == grant:
            del blocks[first_prose]
            if not any(RIGHTS_LANGUAGE.search(block) for block in blocks):
                continue
        relative = path.relative_to(root).as_posix()
        raise UpdateError(f"Missing or conflicting starter gallery rights declaration in {relative}.")


def validate_gallery(root):
    from PIL import Image
    from render_palette_sheet import validate as verify_palette

    expectation = read_metadata(root / "tests/starter-gallery-expectation.json")
    gallery = root / "assets/examples"
    result = resolve_galleries(builtin_index=gallery / "index.md", builtin_expected_revision=expectation["revision"])
    matches = {
        row["case_id"]: [row["record_relative"], *sorted(item["relative"] for item in row["images"])]
        for row in result["matches"]
    }
    if (result["status"] != "ok" or result["viewable_count"] != expectation["count"]
            or matches != expectation["cases"] or matches.keys() != CASE_PROVENANCE.keys()):
        raise UpdateError("Starter gallery differs from its reviewed version, cases, or images.")
    actual = {path.relative_to(gallery).as_posix() for path in gallery.rglob("*") if path.is_file()}
    if actual != set(expectation["required_files"]):
        raise UpdateError("Starter gallery has missing or unregistered files.")
    for case_id in matches:
        directory = gallery / case_id
        if not all((directory / name).is_file() for name in ("case.md", "figure.drawio", "figure.svg", "figure.png")):
            raise UpdateError(f"Case {case_id} lacks its record, editable source, or matched outputs.")
    check_gallery_rights(root)
    warnings = 0
    for name in sorted(actual):
        resource = gallery / name
        check_real(resource)
        if resource.suffix == ".png":
            with Image.open(resource) as image:
                image.verify()
            with Image.open(resource) as image:
                image.load()
        elif resource.suffix == ".svg":
            if ElementTree.parse(resource).getroot().tag != "{http://www.w3.org/2000/svg}svg":
                raise UpdateError(f"Invalid SVG root: {name}")
        elif resource.suffix == ".drawio":
            report = inspect_file(resource)
            if report["errors"]:
                raise UpdateError(f"Native structure check failed for {name}: {report['issues']}")
            warnings += report["warnings"]
    verify_palette(read_metadata(root / "assets/palettes.json"))
    return {"revision": expectation["revision"], "cases": len(matches), "gallery_files": len(actual),
            "native_warnings": warnings}


def validate_package(root):
    with TemporaryDirectory(prefix="skill-preview-") as temporary:
        directory = Path(temporary)
        archive = directory / "preview.zip"
        report = build_install_zip(root, archive, "1.0.0")
        extracted = directory / PRODUCT
        manifest = unpack(archive, extracted, "1.0.0", "preview")
        files = manifest["files"]
        approved = set(install_files(root))
        if files.keys() != approved or any(sha256(root / path) != digest for path, digest in files.items()):
            raise UpdateError("Packaged files differ from the corresponding public source.")
        if any(path in COMMUNITY | SOURCE_ONLY or path.startswith("tests/") for path in files):
            raise UpdateError("The installation ZIP contains source-only files.")
        return {"install_files": report["files"], "local_links": check_text(extracted, set(files))}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=("skill", "gallery", "package"))
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    checks = {"skill": validate_skill, "gallery": validate_gallery, "package": validate_package}
    try:
        result = checks[args.check](args.root.resolve())
    except (UpdateError, GalleryError, InputError, OSError, SyntaxError, ValueError) as exc:
        print(f"{args.check} check failed: {exc}", file=sys.stderr)
        return 1
    for key, value in result.items():
        print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
