"""Isolated tests for manage_preferences.py precedence, target safety, conflict reporting, and CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import manage_preferences as mp


class PreferencesTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="prefs-test-")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()
        self.user_prefs = self.root / "user-config" / "preferences.json"
        self.project_prefs = self.root / "workspace" / ".scientific-figure" / "preferences.json"

    def test_show_is_read_only_and_returns_public_defaults(self):
        res = mp.resolve_preferences(self.user_prefs, self.project_prefs)
        self.assertEqual(res["status"], "ok")
        self.assertFalse(self.user_prefs.exists())
        self.assertFalse(self.project_prefs.exists())
        eff = res["effective"]
        self.assertEqual(eff["purpose"], "research_paper")
        self.assertEqual(eff["figure_language"], "en")
        self.assertEqual(eff["font_family"], "Arial")
        self.assertEqual(eff["dpi"], 300)
        self.assertEqual(eff["background"], "#FFFFFF")
        self.assertEqual(eff["palette_id"], "p02-role-separated-1")
        self.assertEqual(eff["native_editor"], "drawio")
        self.assertEqual(eff["gallery_mode"], "builtin")
        self.assertEqual(eff["agent_mode"], "multi-agent")
        self.assertEqual(eff["max_rounds_per_step"], 2)
        self.assertTrue(eff["stop_early_on_quality"])
        self.assertTrue(eff["require_draft_approval"])
        self.assertEqual(eff["web_access_default"], "disabled")
        self.assertIn("figure.drawio", eff["deliverables"])

    def test_precedence_layers_and_explicit_save_unset_reset(self):
        mp.save_preferences_file(self.user_prefs, {"dpi": 600, "column_layout": "double", "figure_language": "zh"})
        mp.save_preferences_file(self.project_prefs, {"column_layout": "single", "width_mm": 85})

        res = mp.resolve_preferences(
            user_prefs_path=self.user_prefs,
            project_prefs_path=self.project_prefs,
            task_constraints={"width_mm": 120},
            current_request={"dpi": 450},
        )
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["effective"]["figure_language"], "zh")
        self.assertEqual(res["sources"]["figure_language"], "user_preferences")
        self.assertEqual(res["effective"]["column_layout"], "single")
        self.assertEqual(res["sources"]["column_layout"], "project_preferences")
        self.assertEqual(res["effective"]["width_mm"], 120)
        self.assertEqual(res["sources"]["width_mm"], "task_file")
        self.assertEqual(res["effective"]["dpi"], 450)
        self.assertEqual(res["sources"]["dpi"], "current_request")

        # Partial unset and full reset on a verified preferences.json
        mp.save_preferences_file(self.user_prefs, {}, unset=["figure_language"])
        loaded = mp.load_preferences_file(self.user_prefs)
        self.assertNotIn("figure_language", loaded)
        self.assertEqual(loaded["dpi"], 600)

        mp.save_preferences_file(self.user_prefs, {}, reset_all=True)
        self.assertEqual(mp.load_preferences_file(self.user_prefs), {})

    def test_refuses_to_overwrite_existing_source_install_dir_or_non_prefs_json(self):
        # 1. Existing native draw.io source must never be overwritten by --reset or --set
        source_file = self.root / "figure.drawio"
        original_bytes = b'<mxGraphModel><root><mxCell id="0"/></root></mxGraphModel>\n'
        source_file.write_bytes(original_bytes)

        with self.assertRaises(mp.PreferenceError):
            mp.save_preferences_file(source_file, {}, reset_all=True)
        with self.assertRaises(mp.PreferenceError):
            mp.save_preferences_file(source_file, {"dpi": 600})
        self.assertEqual(source_file.read_bytes(), original_bytes)

        # CLI check against existing figure.drawio
        p_bad = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "manage_preferences.py"),
             "save", "--file", str(source_file), "--reset"],
            cwd=str(self.root), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p_bad.returncode, 2)
        self.assertEqual(source_file.read_bytes(), original_bytes)

        # 2. Target inside read-only Skill installation directory must be rejected
        before_skill = sorted(p.relative_to(SKILL_ROOT).as_posix() for p in SKILL_ROOT.rglob("*"))
        for bad_install_target in (SKILL_ROOT / "preferences.json", SKILL_ROOT / "assets" / "preferences.json"):
            with self.assertRaises(mp.PreferenceError):
                mp.save_preferences_file(bad_install_target, {"dpi": 600})
            with self.assertRaises(mp.PreferenceError):
                mp.save_preferences_file(bad_install_target, {}, reset_all=True)
        after_skill = sorted(p.relative_to(SKILL_ROOT).as_posix() for p in SKILL_ROOT.rglob("*"))
        self.assertEqual(before_skill, after_skill)

        # 3. Existing file named preferences.json with non-preferences content must be rejected on --reset
        unrelated_prefs = self.root / "unrelated" / "preferences.json"
        unrelated_prefs.parent.mkdir()
        unrelated_bytes = b'{"not_a_prefs_file": true}\n'
        unrelated_prefs.write_bytes(unrelated_bytes)
        with self.assertRaises(mp.PreferenceError):
            mp.save_preferences_file(unrelated_prefs, {}, reset_all=True)
        self.assertEqual(unrelated_prefs.read_bytes(), unrelated_bytes)

    def test_mandatory_task_constraints_report_conflicts_from_any_non_excluded_layer(self):
        mp.save_preferences_file(self.user_prefs, {"max_rounds_per_step": 4})
        mp.save_preferences_file(self.project_prefs, {"agent_mode": "single-agent"})

        # Non-excluded user & project preferences contradicting mandatory constraints must return conflict
        res = mp.resolve_preferences(
            user_prefs_path=self.user_prefs,
            project_prefs_path=self.project_prefs,
            mandatory_task_constraints={"agent_mode": "multi-agent", "max_rounds_per_step": 2},
        )
        self.assertEqual(res["status"], "conflict")
        self.assertEqual(res["effective"]["agent_mode"], "multi-agent")
        self.assertEqual(res["effective"]["max_rounds_per_step"], 2)
        self.assertEqual(res["sources"]["agent_mode"], "mandatory_task_constraint")
        pairs = {(c["key"], c["source"], c["action"]) for c in res["conflicts"]}
        self.assertIn(("agent_mode", "project_preferences", "stop_and_escalate_to_authorizing_party"), pairs)
        self.assertIn(("max_rounds_per_step", "user_preferences", "stop_and_escalate_to_authorizing_party"), pairs)

        # Excluding user & project preferences removes those conflicts cleanly
        excluded_ok = mp.resolve_preferences(
            user_prefs_path=self.user_prefs,
            project_prefs_path=self.project_prefs,
            mandatory_task_constraints={"agent_mode": "multi-agent", "max_rounds_per_step": 2},
            ignore_user_prefs=True,
            ignore_project_prefs=True,
        )
        self.assertEqual(excluded_ok["status"], "ok")
        self.assertEqual(excluded_ok["conflicts"], [])

        # Live request contradicting mandatory constraint also reports conflict with source=current_request
        live_conflict = mp.resolve_preferences(
            mandatory_task_constraints={"agent_mode": "multi-agent"},
            current_request={"agent_mode": "single-agent"},
        )
        self.assertEqual(live_conflict["status"], "conflict")
        self.assertEqual(live_conflict["conflicts"][0]["source"], "current_request")
        self.assertEqual(live_conflict["conflicts"][0]["key"], "agent_mode")

    def test_external_task_can_exclude_user_and_project_preferences(self):
        mp.save_preferences_file(self.user_prefs, {"dpi": 600, "agent_mode": "single-agent"})
        mp.save_preferences_file(self.project_prefs, {"figure_language": "zh", "width_mm": 170})

        excluded = mp.resolve_preferences(
            user_prefs_path=self.user_prefs,
            project_prefs_path=self.project_prefs,
            ignore_user_prefs=True,
            ignore_project_prefs=True,
        )
        self.assertEqual(excluded["effective"]["dpi"], 300)
        self.assertEqual(excluded["effective"]["agent_mode"], "multi-agent")
        self.assertEqual(excluded["effective"]["figure_language"], "en")
        self.assertIsNone(excluded["effective"]["width_mm"])
        self.assertTrue(excluded["excluded"]["user_preferences"])
        self.assertTrue(excluded["excluded"]["project_preferences"])

    def test_rejects_non_inheritable_keys_and_privilege_escalation(self):
        forbidden = [
            {"single_figure_feedback": "move box left"},
            {"scientific_facts": "SM has 4 partitions"},
            {"web_authorized": True},
            {"bypass_sandbox": True},
            {"release_authorized": True},
            {"api_key": "secret"},
            {"web_access_default": "always_allow"},
            {"require_draft_approval": False},
        ]
        for payload in forbidden:
            with self.subTest(payload=payload), self.assertRaises(mp.PreferenceError):
                mp.save_preferences_file(self.user_prefs, payload)
        self.assertFalse(self.user_prefs.exists())

    def test_documented_cli_examples_and_deliverables_field(self):
        # 1. save --file ... --set ...
        p_save = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "manage_preferences.py"),
             "save", "--file", str(self.project_prefs),
             "--set", "dpi=600", "--set", "column_layout=single"],
            cwd=str(self.root), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p_save.returncode, 0, p_save.stderr)

        # 2. show with deliverables override & conflict detection
        p_show_ok = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "manage_preferences.py"),
             "show", "--project-prefs", str(self.project_prefs),
             "--request", 'deliverables=["figure.drawio","figure.png"]'],
            cwd=str(self.root), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p_show_ok.returncode, 0, p_show_ok.stderr)
        shown = json.loads(p_show_ok.stdout)
        self.assertEqual(shown["effective"]["deliverables"], ["figure.drawio", "figure.png"])
        self.assertEqual(shown["effective"]["dpi"], 600)

        # 3. save --unset
        p_unset = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "manage_preferences.py"),
             "save", "--file", str(self.project_prefs), "--unset", "dpi"],
            cwd=str(self.root), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p_unset.returncode, 0, p_unset.stderr)
        self.assertNotIn("dpi", json.loads(p_unset.stdout)["settings"])

        # 4. save --reset on valid preferences.json
        p_reset = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "manage_preferences.py"),
             "save", "--file", str(self.project_prefs), "--reset"],
            cwd=str(self.root), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p_reset.returncode, 0, p_reset.stderr)
        self.assertEqual(json.loads(p_reset.stdout)["settings"], {})

        # 5. CLI conflict exit code 1 when project prefs contradict mandatory constraint
        mp.save_preferences_file(self.project_prefs, {"agent_mode": "single-agent"})
        p_conflict = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "manage_preferences.py"),
             "show", "--project-prefs", str(self.project_prefs),
             "--mandatory-json", '{"agent_mode":"multi-agent"}'],
            cwd=str(self.root), capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(p_conflict.returncode, 1)
        data = json.loads(p_conflict.stdout)
        self.assertEqual(data["status"], "conflict")
        self.assertEqual(data["conflicts"][0]["source"], "project_preferences")


if __name__ == "__main__":
    unittest.main()
