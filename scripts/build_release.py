"""Build the install ZIP from a complete public source directory using Python only."""

import argparse
import json
import os
from pathlib import Path
import sys
import zipfile

from update_skill import (
    MANIFEST, PLATFORM, PRODUCT, SCHEMA, UpdateError, check_real, check_runtime, json_bytes,
    manifest_data, read_metadata, safe_parts, sha256, version_key,
)


ROOT_FILES = {
    "SKILL.md", "README.md", "README.zh-CN.md", "LICENSE", "NOTICE.md",
    "CHANGELOG.md", "CHANGELOG.zh-CN.md", "RELEASE-NOTES.md", "RELEASE-NOTES.zh-CN.md",
    "assets/palettes.json", "assets/palettes.svg", "assets/palettes.png",
}
CONTENT = {
    "docs": {".md"}, "references": {".md"}, "roles": {".md"}, "workflows": {".md"},
    "templates": {".md", ".txt", ".json"}, "licenses": {".txt"}, "scripts": {".py"},
}
SOURCE_ONLY = {
    "scripts/build_release.py", "scripts/validate_public.py", "docs/contribute-cases.md", "docs/contribute-cases.zh-CN.md",
}


def install_files(source):
    files = set(ROOT_FILES)
    for directory, extensions in CONTENT.items():
        for path in sorted((source / directory).rglob("*")):
            check_real(path)
            parts = path.relative_to(source).parts
            if path.is_file() and path.suffix in extensions and not any(x.startswith(".") for x in parts):
                files.add(path.relative_to(source).as_posix())
    gallery = read_metadata(source / "tests/starter-gallery-expectation.json")["required_files"]
    for name in gallery:
        safe_parts(name)
        files.add(f"assets/examples/{name}")
    files -= SOURCE_ONLY
    # Only showcase images referenced by a shipped README or guide belong in the install ZIP.
    showcase = {path for path in (source / "assets/showcase").rglob("*") if path.is_file()}
    if showcase:
        for name in sorted(files):
            if not name.endswith(".md"):
                continue
            path = source / name
            check_real(path)
            text = path.read_text(encoding="utf-8")
            for target in showcase:
                relative = Path(os.path.relpath(target, path.parent)).as_posix()
                if f"]({relative})" in text:
                    files.add(target.relative_to(source).as_posix())
    for name in sorted(files):
        path = source.joinpath(*safe_parts(name))
        check_real(path)
        if not path.is_file():
            raise UpdateError(f"Missing required installation input: {name}")
    return sorted(files)


def zip_entry(name):
    # Rebuilds from identical inputs use a fixed ZIP timestamp and permissions.
    entry = zipfile.ZipInfo(f"{PRODUCT}/{name}")
    entry.compress_type = zipfile.ZIP_DEFLATED
    entry.create_system = 3
    entry.external_attr = 0o100644 << 16
    return entry


def build_install_zip(source, output, version, kind="preview"):
    version_key(version)
    if output.suffix != ".zip":
        raise UpdateError("Use a .zip output filename.")
    check_real(source)
    check_real(output)
    names = install_files(source)
    check_runtime(source, set(names))
    data = manifest_data({
        "schema": SCHEMA, "product": PRODUCT, "platform": PLATFORM, "version": version, "kind": kind,
        "files": {name: sha256(source / name) for name in names},
    })
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name in names:
            archive.writestr(zip_entry(name), (source / name).read_bytes(), compresslevel=6)
        archive.writestr(zip_entry(MANIFEST), json_bytes(data), compresslevel=6)
    return {"filename": output.name, "version": version, "kind": kind, "files": len(names) + 1, "sha256": sha256(output)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--version", required=True, help="Stable version X.Y.Z associated with this build.")
    parser.add_argument("--kind", choices=("preview", "release"), default="preview")
    args = parser.parse_args(argv)
    try:
        result = build_install_zip(args.source.absolute(), args.output.absolute(), args.version, args.kind)
        print(json.dumps(result, indent=2))
        return 0
    except (UpdateError, OSError, KeyError, ValueError) as exc:
        print(f"Build stopped: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
