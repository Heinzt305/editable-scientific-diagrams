#!/usr/bin/env python3
"""Render an ID->LaTeX JSON map with existing MiKTeX and Times New Roman files.

Standard library only. Each invocation owns a new output directory; failures and
logs are retained. This is a validated basic-math route, not a TeX sandbox.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET


class RenderError(Exception):
    pass


FONT_FILES = ("times.ttf", "timesi.ttf", "timesbd.ttf", "timesbi.ttf")
SVG_NS = "http://www.w3.org/2000/svg"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_within(path: Path, workspace: Path) -> Path:
    resolved = path.resolve()
    try:
        resolved.relative_to(workspace)
    except ValueError as exc:
        raise RenderError(f"Path is outside workspace: {path}") from exc
    return resolved


def font_families(path: Path) -> set[str]:
    """Read family names from a TrueType/OpenType sfnt name table."""
    data = path.read_bytes()
    try:
        count = struct.unpack_from(">H", data, 4)[0]
        for index in range(count):
            tag, _, offset, length = struct.unpack_from(">4sIII", data, 12 + index * 16)
            if tag != b"name":
                continue
            if offset + length > len(data):
                raise RenderError(f"Truncated font name table: {path.name}")
            _, records, strings = struct.unpack_from(">HHH", data, offset)
            names = set()
            for record in range(records):
                platform, _, _, name_id, size, pos = struct.unpack_from(">6H", data, offset + 6 + record * 12)
                if name_id not in (1, 16):
                    continue
                start = offset + strings + pos
                raw = data[start:start + size]
                if len(raw) != size:
                    raise RenderError(f"Truncated font name: {path.name}")
                names.add(raw.decode("utf-16-be" if platform in (0, 3) else "mac_roman"))
            return names
    except (struct.error, UnicodeError) as exc:
        raise RenderError(f"Cannot read font family: {path.name}") from exc
    raise RenderError(f"No font name table: {path.name}")


def load_formulas(path: Path) -> dict[str, str]:
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise RenderError(f"Duplicate formula ID: {key}")
            result[key] = value
        return result

    try:
        formulas = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    except (ValueError, UnicodeError) as exc:
        raise RenderError(f"Invalid formula JSON: {exc}") from exc
    if not isinstance(formulas, dict) or not formulas:
        raise RenderError("Input must be a nonempty JSON object mapping IDs to LaTeX math strings")
    for key, value in formulas.items():
        if not isinstance(key, str) or not key.strip() or not isinstance(value, str) or not value.strip():
            raise RenderError("Each formula needs a nonempty ID and LaTeX string")
        if "$" in value:
            raise RenderError(f"Formula {key!r}: omit dollar delimiters")
    return formulas


def executable(value: str | None, name: str) -> str:
    found = value or shutil.which(name)
    if found and not Path(found).is_file():
        found = shutil.which(found)
    if not found or not Path(found).is_file():
        raise RenderError(f"Existing {name} executable not found; provide its path")
    return str(Path(found).resolve())


def write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def stage(command: list[str], work: Path, env: dict, label: str, timeout: float, records: list) -> None:
    record = {"stage": label, "command": command}
    records.append(record)
    def text(value):
        return value.decode("utf-8", "replace") if isinstance(value, bytes) else (value or "")
    try:
        result = subprocess.run(command, cwd=work, env=env, capture_output=True,
                                text=True, encoding="utf-8", errors="replace", timeout=timeout,
                                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        record["returncode"] = result.returncode
        stdout, stderr = result.stdout, result.stderr
    except subprocess.TimeoutExpired as exc:
        record.update(returncode=None, timed_out=True)
        stdout, stderr = text(exc.stdout), text(exc.stderr)
    (work / f"{label}.stdout.log").write_text(text(stdout), encoding="utf-8")
    (work / f"{label}.stderr.log").write_text(text(stderr), encoding="utf-8")
    if record.get("returncode") != 0:
        raise RenderError(f"{label} failed; see .runtime/work/{label}.*.log (no automatic retry)")


def audit_xdv(path: Path) -> dict:
    raw = path.read_bytes()
    used = sorted({x.decode("ascii").lower() for x in re.findall(rb"([A-Za-z0-9_.-]+\.(?:ttf|otf))", raw, re.I)})
    fallback = re.search(rb"(?:cm(?:r|mi|sy|ex|ss|tt)\d+|lmroman|lmmath|LatinModern|ComputerModern)", raw, re.I)
    if not used or set(used) - set(FONT_FILES) or fallback:
        name = fallback.group().decode("ascii", "replace") if fallback else "none"
        raise RenderError(f"XDV font provenance is not the supplied TNR route: files={used}, fallback={name}; retain logs, do not substitute fonts")
    return {"font_filenames": used, "known_cm_lm_fallback_detected": False}


def svg_pages(directory: Path, count: int) -> dict[int, Path]:
    pages = {}
    for path in directory.glob("page-*.svg"):
        match = re.fullmatch(r"page-(\d+)\.svg", path.name)
        if not match or int(match[1]) in pages:
            raise RenderError("Ambiguous SVG page names")
        pages[int(match[1])] = path
    if set(pages) != set(range(1, count + 1)):
        raise RenderError(f"SVG page set differs from requested {count} formulas")
    return pages


def svg_dimensions(root: ET.Element) -> tuple[float, float]:
    if root.tag != f"{{{SVG_NS}}}svg":
        raise RenderError("Unexpected SVG root")
    if any(node.tag.rsplit("}", 1)[-1] in ("text", "image", "foreignObject") for node in root.iter()):
        raise RenderError("Formula SVG must contain vector outlines, not text or images")
    try:
        view = [float(x) for x in root.attrib["viewBox"].split()]
    except (KeyError, ValueError) as exc:
        raise RenderError("Missing or invalid SVG viewBox") from exc
    if len(view) != 4 or not all(math.isfinite(x) for x in view) or min(view[2:]) <= 0:
        raise RenderError("Formula SVG has an empty or invalid extent")
    return view[2], view[3]


PREAMBLE = r"""\documentclass{article}
\usepackage[no-math]{fontspec}
\XeTeXtracingfonts=1
\tracinglostchars=3
\newfontfamily\tnr[Path={FONTDIR},Extension=.ttf,UprightFont=times,ItalicFont=timesi,BoldFont=timesbd,BoldItalicFont=timesbi]{times}
\tnr
\makeatletter
\edef\TNRfamily{\f@family}
\DeclareSymbolFont{TNRregular}{TU}{\TNRfamily}{m}{n}
\DeclareSymbolFont{TNRitalic}{TU}{\TNRfamily}{m}{it}
\SetSymbolFont{operators}{normal}{TU}{\TNRfamily}{m}{n}
\SetSymbolFont{letters}{normal}{TU}{\TNRfamily}{m}{it}
\SetMathAlphabet{\mathrm}{normal}{TU}{\TNRfamily}{m}{n}
\SetMathAlphabet{\mathit}{normal}{TU}{\TNRfamily}{m}{it}
\SetMathAlphabet{\mathbf}{normal}{TU}{\TNRfamily}{b}{n}
\makeatother
\Umathchardef\times=2 \symTNRregular "00D7
\Umathcode`(=4 \symTNRregular "0028
\Umathcode`)=5 \symTNRregular "0029
\Umathcode`,=6 \symTNRregular "002C
\Umathcode`==3 \symTNRregular "003D
\Umathcode`+=2 \symTNRregular "002B
\Umathcode`-=2 \symTNRregular "2212
\Umathcode`/=0 \symTNRregular "002F
\pagestyle{empty}
\begin{document}
"""


def render(args) -> dict:
    workspace = Path(args.workspace).resolve(strict=True)
    if not workspace.is_dir():
        raise RenderError("Workspace must be an existing directory")
    source = require_within(Path(args.input), workspace)
    output = require_within(Path(args.output_dir), workspace)
    if output.exists():
        raise RenderError("Output directory already exists; use a new attempt name")
    formulas = load_formulas(source)
    if not math.isfinite(args.timeout) or args.timeout <= 0 or not math.isfinite(args.base_size_bp) or args.base_size_bp <= 0:
        raise RenderError("Timeout and base size must be finite positive numbers")
    engines = [executable(args.xelatex, "xelatex"), executable(args.dvisvgm, "dvisvgm")]
    font_dir = Path(args.font_dir).resolve(strict=True)
    font_info = {}
    for name in FONT_FILES:
        path = font_dir / name
        names = font_families(path)
        if "timesnewroman" not in {re.sub(r"\s+", "", n).lower() for n in names}:
            raise RenderError(f"Font is not Times New Roman: {name}")
        font_info[name] = {"families": sorted(names), "sha256": sha256(path)}
    if any(c in str(output) for c in "%#{}\r\n"):
        raise RenderError("Output path contains characters unsupported by this TeX route")
    output.mkdir(parents=True, exist_ok=False)
    work = output / ".runtime" / "work"
    raw_svg = output / ".runtime" / "svg"
    assets = output / "assets"
    fonts = output / "font-assets"
    for directory in (work, raw_svg, assets, fonts):
        directory.mkdir(parents=True)
    shutil.copyfile(source, output / "input.json")
    for name in FONT_FILES:
        shutil.copyfile(font_dir / name, fonts / name)
    env = os.environ.copy()
    for key, part in {"MIKTEX_USERCONFIG": "config", "MIKTEX_USERDATA": "data",
                      "MIKTEX_USERINSTALL": "install", "MIKTEX_LOG_DIR": "log",
                      "TEMP": "temp", "TMP": "temp", "XDG_CACHE_HOME": "cache"}.items():
        directory = output / ".runtime" / part
        directory.mkdir(exist_ok=True)
        env[key] = str(directory)
    records = []
    result = {"status": "in_progress", "formula_count": len(formulas), "stages": records, "source_fonts": font_info}
    try:
        text = PREAMBLE.replace("FONTDIR", fonts.as_posix() + "/")
        for latex in formulas.values():
            text += (r"\setbox0=\hbox{\fontsize{" + f"{args.base_size_bp:g}bp" + "}{" +
                     f"{args.base_size_bp * 1.125:g}bp" + r"}\selectfont$\displaystyle " + latex +
                     r"$}\shipout\box0" + "\n")
        tex = output / "math-labels.tex"
        tex.write_text(text + "\\end{document}\n", encoding="utf-8")
        stage([engines[0], "--disable-installer", "--miktex-disable-maintenance",
               "--miktex-disable-diagnose", "--disable-write18", "-no-pdf",
               "-interaction=nonstopmode", "-halt-on-error", str(tex)], work, env, "xelatex", args.timeout, records)
        xdv = work / "math-labels.xdv"
        result["font_audit"] = audit_xdv(xdv)
        stage([engines[1], "--miktex-disable-maintenance", "--miktex-disable-diagnose",
               "--no-fonts", "--exact", "--bbox=min", f"--page=1-{len(formulas)}",
               "--output=" + str(raw_svg / "page-%p.svg"), str(xdv)], work, env, "dvisvgm", args.timeout, records)
        pages = svg_pages(raw_svg, len(formulas))
        manifest = {}
        for index, (name, latex) in enumerate(formulas.items(), 1):
            tree = ET.parse(pages[index])
            width, height = svg_dimensions(tree.getroot())
            meta = ET.SubElement(tree.getroot(), f"{{{SVG_NS}}}metadata")
            meta.text = json.dumps({"latex": latex, "font": "Times New Roman", "base_size_bp": args.base_size_bp}, ensure_ascii=False)
            asset = assets / f"formula-{index:03d}.svg"
            tree.write(asset, encoding="utf-8", xml_declaration=True)
            manifest[name] = {"file": asset.relative_to(output).as_posix(), "latex": latex,
                              "width": width, "height": height, "font": "Times New Roman",
                              "base_size_bp": args.base_size_bp, "sha256": sha256(asset)}
        write_json(output / "manifest.json", manifest)
        result["status"] = "success"
    except Exception as exc:
        result.update(status="failed", error=str(exc))
        write_json(output / "result.json", result)
        if isinstance(exc, RenderError):
            raise
        raise RenderError(str(exc)) from exc
    write_json(output / "result.json", result)
    return {"status": "success", "formula_count": len(formulas),
            "manifest": (output / "manifest.json").relative_to(workspace).as_posix()}


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True)
    p.add_argument("--output-dir", required=True)
    p.add_argument("--workspace", required=True)
    p.add_argument("--font-dir", required=True)
    p.add_argument("--xelatex")
    p.add_argument("--dvisvgm")
    p.add_argument("--timeout", type=float, default=60)
    p.add_argument("--base-size-bp", type=float, default=32)
    return p


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    try:
        print(json.dumps(render(args), ensure_ascii=False))
        return 0
    except (RenderError, OSError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    sys.exit(main())
