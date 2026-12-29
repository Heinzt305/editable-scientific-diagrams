"""Standard-library tests; keep per-case files in the explicit work directory."""
from pathlib import Path
import argparse
import importlib.util
import json
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
SPEC = importlib.util.spec_from_file_location("render_tnr_math", SCRIPTS_DIR / "render_tnr_math.py")
renderer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(renderer)
WORK_ROOT = None


def tiny_font(family="Times New Roman"):
    text = family.encode("utf-16-be")
    names = struct.pack(">HHH", 0, 1, 18) + struct.pack(">6H", 3, 1, 0x409, 1, len(text), 0) + text
    return struct.pack(">IHHHH", 0x00010000, 1, 0, 0, 0) + struct.pack(">4sIII", b"name", 0, 28, len(names)) + names


class RendererTests(unittest.TestCase):
    def setUp(self):
        if WORK_ROOT is None:
            self._tmp = tempfile.TemporaryDirectory(prefix="tnr-math-test-")
            self.addCleanup(self._tmp.cleanup)
            self.case = Path(self._tmp.name).resolve()
        else:
            self.case = Path(tempfile.mkdtemp(prefix="case-", dir=WORK_ROOT)).resolve()
        self.ws = self.case / "workspace"
        self.ws.mkdir()
        self.fonts = self.case / "fonts"
        self.fonts.mkdir()
        for name in renderer.FONT_FILES:
            (self.fonts / name).write_bytes(tiny_font())
        self.engines = self.case / "tools"
        self.engines.mkdir()
        for name in ("xelatex.exe", "dvisvgm.exe"):
            (self.engines / name).write_bytes(b"mock executable; never launched")
        self.input = self.ws / "input.json"
        self.input.write_text(json.dumps({"a": "x_0", "b": "y_1"}), encoding="utf-8")
        self.out = self.ws / "math-v01"
        self.args = renderer.parser().parse_args([
            "--input", str(self.input), "--output-dir", str(self.out), "--workspace", str(self.ws),
            "--font-dir", str(self.fonts), "--xelatex", str(self.engines / "xelatex.exe"),
            "--dvisvgm", str(self.engines / "dvisvgm.exe")])
        self.commands = []
        self.mode = "ok"

    def fake_run(self, command, cwd, **kwargs):
        self.commands.append(command)
        for key in ("MIKTEX_USERCONFIG", "MIKTEX_USERDATA", "MIKTEX_USERINSTALL", "MIKTEX_LOG_DIR", "TEMP", "TMP", "XDG_CACHE_HOME"):
            Path(kwargs["env"][key]).resolve().relative_to(self.out)
        if Path(command[0]).name == "xelatex.exe":
            self.assertIn("--disable-installer", command)
            self.assertIn("--disable-write18", command)
            if self.mode == "timeout":
                raise subprocess.TimeoutExpired(command, 1, output=b"partial output", stderr=b"timeout")
            if self.mode == "compile-failure":
                return subprocess.CompletedProcess(command, 1, "compile failure", "detail")
            raw = b"C:/local/times.ttf\0C:/local/timesi.ttf\0"
            if self.mode == "fallback":
                raw += b"cmr10\0"
            (Path(cwd) / "math-labels.xdv").write_bytes(raw)
        else:
            count = int(next(x for x in command if x.startswith("--page=")).split("-")[-1])
            pattern = next(x for x in command if x.startswith("--output=")).split("=", 1)[1]
            if self.mode == "missing-page":
                count -= 1
            for index in range(1, count + 1):
                extent = 0 if self.mode == "zero-extent" else index + 1
                content = '<text>x</text>' if self.mode == "text-svg" else '<path d="M0 0L1 1"/>'
                svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {extent} 20">{content}</svg>'
                Path(pattern.replace("%p", f"{index:02d}")).write_text(svg, encoding="utf-8")
        return subprocess.CompletedProcess(command, 0, "ok", "")

    def invoke(self):
        with patch.object(renderer.subprocess, "run", side_effect=self.fake_run):
            return renderer.render(self.args)

    def test_padded_pages_keep_ids_order_dimensions_and_metadata(self):
        data = {f"id-{i}": f"x_{{{i}}}" for i in range(11)}
        self.input.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(self.invoke()["formula_count"], 11)
        manifest = json.loads((self.out / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(list(manifest), list(data))
        for index, (name, latex) in enumerate(data.items(), 1):
            self.assertEqual(manifest[name]["width"], index + 1)
            self.assertEqual(manifest[name]["latex"], latex)
            self.assertEqual(manifest[name]["sha256"], renderer.sha256(self.out / manifest[name]["file"]))
        self.assertEqual(len(self.commands), 2)

    def test_existing_output_is_untouched(self):
        self.out.mkdir()
        marker = self.out / "keep.txt"
        marker.write_text("keep", encoding="utf-8")
        with self.assertRaises(renderer.RenderError):
            self.invoke()
        self.assertEqual(marker.read_text(encoding="utf-8"), "keep")
        self.assertEqual(list(self.out.iterdir()), [marker])
        self.assertFalse(self.commands)

    def test_output_boundary_is_enforced_before_mutation(self):
        self.args.output_dir = str(self.case / "outside-workspace")
        with self.assertRaises(renderer.RenderError):
            self.invoke()
        self.assertFalse(Path(self.args.output_dir).exists())
        self.assertFalse(self.commands)

    def test_duplicate_ids_are_rejected(self):
        self.input.write_text('{"same":"x","same":"y"}', encoding="utf-8")
        with self.assertRaises(renderer.RenderError):
            self.invoke()
        self.assertFalse(self.out.exists())

    def test_empty_math_is_rejected(self):
        self.input.write_text('{"empty":" "}', encoding="utf-8")
        with self.assertRaises(renderer.RenderError):
            self.invoke()
        self.assertFalse(self.out.exists())

    def test_wrong_font_family_is_rejected(self):
        (self.fonts / "times.ttf").write_bytes(tiny_font("Other Font"))
        with self.assertRaises(renderer.RenderError):
            self.invoke()
        self.assertFalse(self.out.exists())

    def test_compile_failure_keeps_logs_and_does_not_retry(self):
        self.mode = "compile-failure"
        with self.assertRaises(renderer.RenderError):
            self.invoke()
        self.assertEqual(len(self.commands), 1)
        self.assertIn("compile failure", (self.out / ".runtime/work/xelatex.stdout.log").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((self.out / "result.json").read_text())["status"], "failed")
        self.assertFalse((self.out / "manifest.json").exists())

    def test_timeout_keeps_partial_output(self):
        self.mode = "timeout"
        with self.assertRaises(renderer.RenderError):
            self.invoke()
        result = json.loads((self.out / "result.json").read_text())
        self.assertTrue(result["stages"][0]["timed_out"])
        self.assertIn("partial output", (self.out / ".runtime/work/xelatex.stdout.log").read_text())
        self.assertEqual(len(self.commands), 1)

    def test_font_fallback_is_not_accepted(self):
        self.mode = "fallback"
        with self.assertRaisesRegex(renderer.RenderError, "cmr10"):
            self.invoke()
        self.assertEqual(len(self.commands), 1)
        self.assertFalse((self.out / "manifest.json").exists())

    def test_missing_page_text_svg_and_empty_extent_are_rejected(self):
        for mode in ("missing-page", "text-svg", "zero-extent"):
            with self.subTest(mode=mode):
                self.mode = mode
                self.args.output_dir = str(self.ws / mode)
                self.out = Path(self.args.output_dir)
                with self.assertRaises(renderer.RenderError):
                    self.invoke()
                self.assertFalse((self.out / "manifest.json").exists())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work-dir", required=True, help="Retained test output inside the authorized workspace")
    opts, rest = ap.parse_known_args()
    WORK_ROOT = Path(opts.work_dir).resolve()
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    unittest.main(argv=[sys.argv[0], *rest], verbosity=2)
