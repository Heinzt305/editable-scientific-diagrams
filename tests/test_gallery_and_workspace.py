"""Isolated tests for gallery resolution and the reviewed, versioned starter inventory
and documented workspace isolation / non-overwrite / verifiable recovery artifacts (S2-05)."""
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import resolve_gallery as rg

STARTER = json.loads(Path(__file__).with_name("starter-gallery-expectation.json").read_text(encoding="utf-8"))


def tiny_png_bytes():
    def chunk(kind, payload):
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(b"\0\0\0\0"))
        + chunk(b"IEND", b"")
    )


def verify_documented_recovery(task_dir):
    """Verify recovery from documented durable records (semantic-plan.md + work/control/iteration-state.md)
    and actual on-disk artifacts, returning ('ok', info) or ('stop', reason_code)."""
    task_root = Path(task_dir).resolve()
    plan_path = task_root / "semantic-plan.md"
    state_path = task_root / "work" / "control" / "iteration-state.md"
    meaning_path = task_root / "work" / "meaning.md"
    source_path = task_root / "figure.drawio"

    for required in (plan_path, state_path, meaning_path, source_path):
        if not required.is_file():
            return "stop", f"missing_required_file:{required.name}"

    plan_text = plan_path.read_text(encoding="utf-8")
    state_text = state_path.read_text(encoding="utf-8")

    m_plan = re.search(r"Approved draft:\s*`([^`]+)`", plan_text)
    m_state = re.search(r"Approved draft:\s*`([^`]+)`", state_text)
    if not m_plan or not m_state:
        return "stop", "missing_approved_draft_reference"
    if m_plan.group(1) != m_state.group(1):
        return "stop", "approved_version_mismatch"

    m_scope = re.search(r"(?m)^Approval scope:[ \t]*([^\r\n]+)$", plan_text)
    if not m_scope or not m_scope.group(1).strip():
        return "stop", "missing_approval_scope"

    draft_rel = m_plan.group(1)
    draft_path = (task_root / draft_rel).resolve()
    if not draft_path.is_file():
        return "stop", "missing_approved_draft"
    if draft_path.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        return "stop", "invalid_approved_draft_png"

    m_rounds = re.search(r"Rounds used:\s*draft=(\d+),\s*reconstruct=(\d+),\s*polish=(\d+)", state_text)
    if not m_rounds:
        return "stop", "missing_round_counts"
    rounds = {
        "draft": int(m_rounds.group(1)),
        "reconstruct": int(m_rounds.group(2)),
        "polish": int(m_rounds.group(3)),
    }

    chk = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS_DIR / "check_drawio.py"), str(source_path), "--json"],
        cwd=str(task_root), capture_output=True, text=True, timeout=15,
    )
    if chk.returncode != 0 or json.loads(chk.stdout)["errors"] != 0:
        return "stop", "invalid_native_source"

    return "ok", {
        "approved_draft": draft_rel,
        "approval_scope": m_scope.group(1).strip(),
        "rounds_used": rounds,
    }


class GalleryAndWorkspaceTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="gallery-ws-test-")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()

    def _make_external_gallery(self, name="ext-gallery", include_image=True, revision="ext-rev-1"):
        gdir = self.root / name
        cdir = gdir / "custom-pipeline"
        cdir.mkdir(parents=True)
        if include_image:
            (cdir / "neutral.png").write_bytes(tiny_png_bytes())
        (cdir / "neutral.md").write_text(
            "# Custom pipeline\n\n![Neutral pipeline view](neutral.png)\n", encoding="utf-8"
        )
        rev_line = f"Revision `{revision}`.\n\n" if revision is not None else "\n"
        idx = gdir / "index.md"
        idx.write_text(
            f"# External gallery\n\n{rev_line}"
            "| Case ID | Reader question | Expression focus |\n"
            "| --- | --- | --- |\n"
            "| [custom-pipeline](custom-pipeline/neutral.md) | How do stages overlap? | Synthetic external overlap example |\n",
            encoding="utf-8",
        )
        return idx

    def _assert_starter_inventory(self, index):
        res = rg.resolve_galleries(mode="builtin", builtin_index=index, builtin_expected_revision=STARTER["revision"])
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["total_pool_cases"], STARTER["count"])
        self.assertEqual(res["viewable_count"], STARTER["count"])
        actual = {
            entry["case_id"]: [entry["record_relative"], *sorted(img["relative"] for img in entry["images"])]
            for entry in res["matches"]
        }
        self.assertEqual(actual, STARTER["cases"])
        for relative in STARTER["required_files"]:
            with self.subTest(resource=relative):
                self.assertTrue((index.parent / relative).is_file(), relative)

    def test_builtin_gallery_matches_reviewed_revision_inventory(self):
        self._assert_starter_inventory(rg.BUILTIN_INDEX)

    def test_no_match_and_duplicate_ids_never_fall_back(self):
        ext = self._make_external_gallery()
        miss = rg.resolve_galleries(mode="builtin", case_id="custom-pipeline")
        self.assertEqual(miss["status"], "stop_missing_match")
        self.assertFalse(miss["fallback_allowed"])

        duplicate_id = next(iter(STARTER["cases"]))
        ext.write_text(ext.read_text(encoding="utf-8").replace("[custom-pipeline]", f"[{duplicate_id}]"), encoding="utf-8")
        result = rg.resolve_galleries(mode="combined", external_indexes=[ext], case_id=duplicate_id)
        self.assertEqual(result["status"], "stop_duplicate_case_id")
        self.assertEqual(result["duplicate_case_ids"], [duplicate_id])
        self.assertEqual(result["matches"], [])
        self.assertFalse(result["fallback_allowed"])

    def test_starter_inventory_detects_coordinated_index_and_resource_removal(self):
        gallery = self.root / "incomplete-starter"
        shutil.copytree(rg.BUILTIN_INDEX.parent, gallery)
        index = gallery / rg.BUILTIN_INDEX.name
        case_id, resources = next(iter(STARTER["cases"].items()))
        lines = index.read_text(encoding="utf-8").splitlines(keepends=True)
        index.write_text("".join(line for line in lines if not line.startswith(f"| [{case_id}]")), encoding="utf-8")
        shutil.rmtree((gallery / resources[0]).parent)

        # The resolver still finds valid examples, but the independent release inventory must fail.
        self.assertEqual(rg.resolve_galleries(mode="builtin", builtin_index=index)["status"], "ok")
        with self.assertRaises(AssertionError):
            self._assert_starter_inventory(index)

    def test_external_combined_and_exclusive_gallery_modes_and_version_verification(self):
        ext_idx = self._make_external_gallery("ext-v1", revision="ext-rev-1")
        no_rev_idx = self._make_external_gallery("ext-norev", revision=None)

        # 1. Matching expected version in combined and exclusive modes succeeds
        comb = rg.resolve_galleries(mode="combined", external_indexes=[f"{ext_idx}::ext-rev-1"])
        self.assertEqual(comb["status"], "ok")
        self.assertEqual(comb["total_pool_cases"], STARTER["count"] + 1)
        self.assertIn("custom-pipeline", {e["case_id"] for e in comb["matches"]})
        self.assertTrue(STARTER["cases"].keys() <= {e["case_id"] for e in comb["matches"]})

        excl_hit = rg.resolve_galleries(mode="exclusive", external_indexes=[(ext_idx, "ext-rev-1")], query="overlap")
        self.assertEqual(excl_hit["status"], "ok")
        self.assertEqual(excl_hit["total_pool_cases"], 1)
        self.assertEqual(excl_hit["matches"][0]["case_id"], "custom-pipeline")
        self.assertEqual(excl_hit["matches"][0]["record_kind"], "neutral.md")

        # 2. Version mismatch MUST stop with zero fallback in BOTH exclusive and combined modes
        for mode in ("exclusive", "combined"):
            with self.subTest(mode=mode, case="version_mismatch"):
                bad = rg.resolve_galleries(mode=mode, external_indexes=[f"{ext_idx}::ext-rev-2"])
                self.assertEqual(bad["status"], "stop_version_mismatch")
                self.assertFalse(bad["fallback_allowed"])
                self.assertEqual(bad["matches"], [])
                self.assertEqual(bad["version_errors"][0]["index_revision"], "ext-rev-1")
                self.assertEqual(bad["version_errors"][0]["expected_revision"], "ext-rev-2")

        # 3. Missing version metadata in index MUST stop in BOTH exclusive and combined modes
        for mode in ("exclusive", "combined"):
            with self.subTest(mode=mode, case="missing_version"):
                missing_v = rg.resolve_galleries(mode=mode, external_indexes=[no_rev_idx])
                self.assertEqual(missing_v["status"], "stop_missing_version")
                self.assertFalse(missing_v["fallback_allowed"])
                self.assertEqual(missing_v["matches"], [])

        # 4. Exclusive mode query matching only built-in case stops without fallback
        excl_miss = rg.resolve_galleries(mode="exclusive", external_indexes=[f"{ext_idx}::ext-rev-1"], query="membrane")
        self.assertEqual(excl_miss["status"], "stop_missing_match")
        self.assertFalse(excl_miss["fallback_allowed"])
        self.assertEqual(excl_miss["matched_count"], 0)

        # 5. CLI --external "<path>::<rev>" mismatch returns exit code 1
        p_cli_bad = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "resolve_gallery.py"),
             "--mode", "combined", "--external", f"{ext_idx}::ext-rev-2", "--json"],
            cwd=str(self.root), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p_cli_bad.returncode, 1)
        self.assertEqual(json.loads(p_cli_bad.stdout)["status"], "stop_version_mismatch")

        p_cli_ok = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "resolve_gallery.py"),
             "--mode", "exclusive", "--external", f"{ext_idx}::ext-rev-1", "--json"],
            cwd=str(self.root), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p_cli_ok.returncode, 0, p_cli_ok.stderr)
        self.assertEqual(json.loads(p_cli_ok.stdout)["viewable_count"], 1)

    def test_dotted_version_declaration_and_body_only_history_mention_in_both_modes(self):
        # 1. Synthetic external gallery declaring dotted Version: 1.2.3 in header preamble
        semver_idx = self._make_external_gallery("ext-semver", revision="placeholder")
        semver_idx.write_text(
            "# External semver gallery\n\n"
            "Version: 1.2.3\n\n"
            "| Case ID | Reader question | Expression focus |\n"
            "| --- | --- | --- |\n"
            "| [custom-pipeline](custom-pipeline/neutral.md) | How do stages overlap? | Semver external example |\n",
            encoding="utf-8",
        )
        for mode in ("combined", "exclusive"):
            with self.subTest(mode=mode, case="full_dotted_match"):
                ok = rg.resolve_galleries(mode=mode, external_indexes=[f"{semver_idx}::1.2.3"])
                self.assertEqual(ok["status"], "ok")
                ext_meta = [g for g in ok["galleries_checked"] if Path(g["index_path"]) == semver_idx.resolve()][0]
                self.assertEqual(ext_meta["index_revision"], "1.2.3")
                self.assertIn("custom-pipeline", {e["case_id"] for e in ok["matches"]})

            with self.subTest(mode=mode, case="prefix_only_mismatch"):
                bad = rg.resolve_galleries(mode=mode, external_indexes=[f"{semver_idx}::1"])
                self.assertEqual(bad["status"], "stop_version_mismatch")
                self.assertFalse(bad["fallback_allowed"])
                self.assertEqual(bad["matches"], [])
                self.assertEqual(bad["version_errors"][0]["index_revision"], "1.2.3")
                self.assertEqual(bad["version_errors"][0]["expected_revision"], "1")

        # 2. Index with NO header version and only body/prose "Previous Revision `1`" must stop with missing version
        body_hist_idx = self._make_external_gallery("ext-body-history", revision=None)
        body_hist_idx.write_text(
            "# External body history gallery\n\n"
            "| Case ID | Reader question | Expression focus |\n"
            "| --- | --- | --- |\n"
            "| [custom-pipeline](custom-pipeline/neutral.md) | How do stages overlap? | History mention only |\n\n"
            "## History\n\n"
            "Previous Revision `1`.\n",
            encoding="utf-8",
        )
        preamble_hist_idx = self._make_external_gallery("ext-preamble-history", revision=None)
        preamble_hist_idx.write_text(
            "# External preamble history gallery\n\n"
            "Previous Revision `1`.\n\n"
            "| Case ID | Reader question | Expression focus |\n"
            "| --- | --- | --- |\n"
            "| [custom-pipeline](custom-pipeline/neutral.md) | How do stages overlap? | History mention in preamble |\n",
            encoding="utf-8",
        )

        for label, idx_path in (("body_history", body_hist_idx), ("preamble_history", preamble_hist_idx)):
            for mode in ("combined", "exclusive"):
                for spec in (f"{idx_path}::1", idx_path):
                    with self.subTest(label=label, mode=mode, spec=str(spec)):
                        stopped = rg.resolve_galleries(mode=mode, external_indexes=[spec])
                        self.assertEqual(stopped["status"], "stop_missing_version")
                        self.assertFalse(stopped["fallback_allowed"])
                        self.assertEqual(stopped["matches"], [])
                        self.assertIsNone(stopped["version_errors"][0]["index_revision"])

        # 3. CLI check for full dotted match vs prefix mismatch vs body-only history
        p_ok = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "resolve_gallery.py"),
             "--mode", "exclusive", "--external", f"{semver_idx}::1.2.3", "--json"],
            cwd=str(self.root), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p_ok.returncode, 0, p_ok.stderr)
        p_prefix = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "resolve_gallery.py"),
             "--mode", "combined", "--external", f"{semver_idx}::1", "--json"],
            cwd=str(self.root), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p_prefix.returncode, 1)
        self.assertEqual(json.loads(p_prefix.stdout)["status"], "stop_version_mismatch")
        p_hist = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "resolve_gallery.py"),
             "--mode", "exclusive", "--external", f"{body_hist_idx}::1", "--json"],
            cwd=str(self.root), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p_hist.returncode, 1)
        self.assertEqual(json.loads(p_hist.stdout)["status"], "stop_missing_version")

    def test_unreadable_image_and_path_escape_stop_safely(self):
        broken_idx = self._make_external_gallery("broken-gallery", include_image=False, revision="broken-rev-1")
        res = rg.resolve_galleries(mode="exclusive", external_indexes=[f"{broken_idx}::broken-rev-1"], case_id="custom-pipeline")
        self.assertEqual(res["status"], "stop_unreadable_image")
        self.assertFalse(res["fallback_allowed"])
        self.assertEqual(res["viewable_count"], 0)

        esc_dir = self.root / "escape-gallery"
        esc_dir.mkdir()
        esc_idx = esc_dir / "index.md"
        esc_idx.write_text(
            "# Bad\n\nRevision `esc-1`.\n\n| Case ID | Q |\n| --- | --- |\n| [bad](../outside.md) | escape |\n",
            encoding="utf-8",
        )
        with self.assertRaises(rg.GalleryError):
            rg.parse_gallery_index(esc_idx)

    def test_read_only_install_dir_non_overwrite_and_documented_artifact_recovery(self):
        task_dir = self.root / "user-task"
        work_dir = task_dir / "work"
        control_dir = work_dir / "control"
        control_dir.mkdir(parents=True)

        before_skill = {p.relative_to(SKILL_ROOT).as_posix(): p.stat().st_mtime_ns for p in SKILL_ROOT.rglob("*") if p.is_file()}

        # 1. Built-in gallery check from external CWD
        p_gal = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "resolve_gallery.py"),
             "--mode", "builtin", "--builtin-version", STARTER["revision"], "--json"],
            cwd=str(task_dir), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p_gal.returncode, 0, p_gal.stderr)
        self.assertEqual(json.loads(p_gal.stdout)["viewable_count"], STARTER["count"])

        # 2. Layout guide refuses to overwrite existing files in work/
        plan_json = work_dir / "layout-plan.json"
        plan_json.write_text(json.dumps({
            "width": 320, "height": 180,
            "regions": [{"id": "main", "x": 20, "y": 20, "width": 280, "height": 140}],
        }), encoding="utf-8")
        svg_out = work_dir / "layout-reference.svg"
        png_out = work_dir / "layout-reference.png"
        p1 = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "make_layout_reference.py"),
             "--layout", str(plan_json), "--svg", str(svg_out), "--png", str(png_out)],
            cwd=str(task_dir), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p1.returncode, 0, p1.stderr)
        orig_bytes = (svg_out.read_bytes(), png_out.read_bytes())
        p2 = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "make_layout_reference.py"),
             "--layout", str(plan_json), "--svg", str(svg_out), "--png", str(png_out)],
            cwd=str(task_dir), capture_output=True, text=True, timeout=15,
        )
        self.assertNotEqual(p2.returncode, 0)
        self.assertEqual((svg_out.read_bytes(), png_out.read_bytes()), orig_bytes)

        # 3. Create actual documented recovery files & real approved draft PNG + valid native draw.io
        (work_dir / "meaning.md").write_text("# Scientific meaning\n\nReader question: How do A and B connect?\n", encoding="utf-8")
        draft_png = work_dir / "draft-v01.png"
        draft_png.write_bytes(tiny_png_bytes())
        (task_dir / "figure.drawio").write_text(
            '<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
            '<mxCell id="n1" value="Node" vertex="1" parent="1"><mxGeometry x="10" y="10" width="80" height="30" as="geometry"/></mxCell>'
            '</root></mxGraphModel>', encoding="utf-8"
        )
        (task_dir / "semantic-plan.md").write_text(
            "# Semantic plan\n\n"
            "Approved draft: `work/draft-v01.png`\n"
            "Approval scope: Keep two-block direction; tighten arrow terminals in native build.\n"
            "Current native source: `figure.drawio`\n",
            encoding="utf-8",
        )
        (control_dir / "iteration-state.md").write_text(
            "# Controller iteration state\n\n"
            "Approved draft: `work/draft-v01.png`\n"
            "Rounds used: draft=1, reconstruct=1, polish=0\n"
            "Previous host (trace only): codex / session-old-001\n",
            encoding="utf-8",
        )

        # Positive recovery check passes only when artifacts, approval scope, & versions actually exist and match
        status, info = verify_documented_recovery(task_dir)
        self.assertEqual(status, "ok")
        self.assertEqual(info["approved_draft"], "work/draft-v01.png")
        self.assertEqual(info["approval_scope"], "Keep two-block direction; tighten arrow terminals in native build.")
        self.assertEqual(info["rounds_used"], {"draft": 1, "reconstruct": 1, "polish": 0})

        # Negative counterexample 1a: missing Approval scope line stops recovery
        (task_dir / "semantic-plan.md").write_text(
            "# Semantic plan\n\nApproved draft: `work/draft-v01.png`\n", encoding="utf-8"
        )
        status_noscope, code_noscope = verify_documented_recovery(task_dir)
        self.assertEqual(status_noscope, "stop")
        self.assertEqual(code_noscope, "missing_approval_scope")

        # Negative counterexample 1b: empty Approval scope followed by another field on next line must NOT match next line
        (task_dir / "semantic-plan.md").write_text(
            "# Semantic plan\n\n"
            "Approved draft: `work/draft-v01.png`\n"
            "Approval scope:   \n"
            "Current native source: `figure.drawio`\n",
            encoding="utf-8",
        )
        status_emptyscope, code_emptyscope = verify_documented_recovery(task_dir)
        self.assertEqual(status_emptyscope, "stop")
        self.assertEqual(code_emptyscope, "missing_approval_scope")

        # Negative counterexample 2: version mismatch between semantic-plan.md and iteration-state.md stops recovery
        (task_dir / "semantic-plan.md").write_text(
            "# Semantic plan\n\n"
            "Approved draft: `work/draft-v02.png`\n"
            "Approval scope: Keep two-block direction; tighten arrow terminals in native build.\n",
            encoding="utf-8",
        )
        status_mismatch, code_mismatch = verify_documented_recovery(task_dir)
        self.assertEqual(status_mismatch, "stop")
        self.assertEqual(code_mismatch, "approved_version_mismatch")

        # Restore matching plan reference + approval scope, then delete approved draft -> stops recovery
        (task_dir / "semantic-plan.md").write_text(
            "# Semantic plan\n\n"
            "Approved draft: `work/draft-v01.png`\n"
            "Approval scope: Keep two-block direction; tighten arrow terminals in native build.\n",
            encoding="utf-8",
        )
        draft_png.unlink()
        status_missing, code_missing = verify_documented_recovery(task_dir)
        self.assertEqual(status_missing, "stop")
        self.assertEqual(code_missing, "missing_approved_draft")

        # Skill installation directory remained completely read-only throughout
        after_skill = {p.relative_to(SKILL_ROOT).as_posix(): p.stat().st_mtime_ns for p in SKILL_ROOT.rglob("*") if p.is_file()}
        self.assertEqual(before_skill, after_skill)


if __name__ == "__main__":
    unittest.main()
