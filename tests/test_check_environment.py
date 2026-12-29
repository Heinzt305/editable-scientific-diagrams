"""Isolated tests for check_environment.py caching, device-bound hosts, fallback, corruption, and secret filtering."""
import contextlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_environment as ce


class CountingProbes:
    def __init__(self, statuses=None):
        self.statuses = {
            "python": {"status": "verified", "version": "3.12.1", "basis": "mock python"},
            "pillow": {"status": "available", "version": "10.2.0", "basis": "mock pillow"},
            "pymupdf": {"status": "missing", "basis": "mock missing pymupdf"},
            "drawio": {"status": "missing", "basis": "mock missing drawio"},
            "fonts": {"status": "detected", "sans_serif_detected": True, "times_new_roman_complete": False, "basis": "mock fonts"},
            "xelatex": {"status": "missing", "basis": "mock missing xelatex"},
            "dvisvgm": {"status": "missing", "basis": "mock missing dvisvgm"},
        }
        if statuses:
            self.statuses.update(statuses)
        self.calls = {k: 0 for k in ce.CHECKABLE_ITEMS}

    def as_dict(self):
        def make(name):
            def _probe():
                self.calls[name] += 1
                return dict(self.statuses[name])
            return _probe
        return {k: make(k) for k in ce.CHECKABLE_ITEMS}


class EnvironmentCheckTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="env-check-test-")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()
        self.user_cfg = self.root / "user-config"
        self.ws1 = self.root / "workspace-1"
        self.ws2 = self.root / "workspace-2"
        self.ws1.mkdir()
        self.ws2.mkdir()

    def test_first_run_initializes_and_normal_startup_reuses_across_skill_updates(self):
        probes = CountingProbes()
        first = ce.run_check(
            host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
            skill_version="0.1.0", device_id_override="dev-aaa", probes=probes.as_dict(),
        )
        self.assertEqual(first["environment_action"], "initialized")
        self.assertEqual(first["host_action"], "initialized")
        self.assertEqual(first["host"]["device_id"], "dev-aaa")
        self.assertEqual(first["persistence"]["location"], "user_config")
        self.assertTrue((self.user_cfg / "environment.json").is_file())
        self.assertTrue((self.user_cfg / "hosts" / "codex.json").is_file())
        self.assertIn("drawio", first["environment"]["summary"]["missing_items"])
        self.assertEqual(first["environment"]["summary"]["full_drawing"], "incomplete")
        self.assertIn("blank_layout_reference", first["environment"]["summary"]["can_continue_with"])
        self.assertTrue(all(c == 1 for c in probes.calls.values()))
        self.assertEqual(first["host"]["capabilities"]["image_generation"]["status"], "unknown")
        self.assertTrue(first["host"]["capabilities"]["image_generation"]["requires_live_verification"])
        self.assertIn("never replaces live pre-invocation verification", first["cache_notice"])

        second = ce.run_check(
            host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
            skill_version="0.2.0", device_id_override="dev-aaa", probes=probes.as_dict(),
        )
        self.assertEqual(second["environment_action"], "reused")
        self.assertEqual(second["host_action"], "reused")
        self.assertEqual(second["rechecked_items"], [])
        self.assertTrue(all(c == 1 for c in probes.calls.values()))

    def test_host_switch_reuses_device_and_workspace_switch_checks_new_workspace(self):
        probes = CountingProbes()
        ce.run_check(host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
                     device_id_override="dev-aaa", probes=probes.as_dict())
        switched_host = ce.run_check(host="antigravity", workspace=self.ws2, user_config_dir=self.user_cfg,
                                     device_id_override="dev-aaa", probes=probes.as_dict())
        self.assertEqual(switched_host["environment_action"], "reused")
        self.assertEqual(switched_host["host_action"], "initialized")
        self.assertEqual(switched_host["host"]["device_id"], "dev-aaa")
        self.assertTrue((self.user_cfg / "hosts" / "antigravity.json").is_file())
        self.assertEqual(switched_host["workspace"]["path"], str(self.ws2))
        self.assertEqual(switched_host["workspace"]["status"], "verified")
        self.assertTrue(all(c == 1 for c in probes.calls.values()))

    def test_device_change_invalidates_both_device_and_all_host_records(self):
        probes = CountingProbes()
        # Record verified capabilities for BOTH codex and antigravity on device A
        ce.run_check(
            host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
            record_host_caps=["image_viewer=verified:codex viewer ok"],
            device_id_override="dev-aaa", probes=probes.as_dict(),
        )
        ce.run_check(
            host="antigravity", workspace=self.ws1, user_config_dir=self.user_cfg,
            record_host_caps=["image_viewer=verified:antigravity viewer ok"],
            device_id_override="dev-aaa", probes=probes.as_dict(),
        )

        # Switch to device B with codex -> BOTH environment and codex host record must reinitialize
        dev_b_codex = ce.run_check(
            host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
            device_id_override="dev-bbb", probes=probes.as_dict(),
        )
        self.assertEqual(dev_b_codex["environment_action"], "reinitialized")
        self.assertEqual(dev_b_codex["environment_reason"], "device_changed")
        self.assertEqual(dev_b_codex["host_action"], "reinitialized")
        self.assertEqual(dev_b_codex["host"]["device_id"], "dev-bbb")
        self.assertEqual(dev_b_codex["host"]["capabilities"]["image_viewer"]["status"], "unknown")

        # Switching on device B to antigravity must reuse device B's environment but reinitialize stale device-A antigravity host record
        dev_b_agy = ce.run_check(
            host="antigravity", workspace=self.ws1, user_config_dir=self.user_cfg,
            device_id_override="dev-bbb", probes=probes.as_dict(),
        )
        self.assertEqual(dev_b_agy["environment_action"], "reused")
        self.assertEqual(dev_b_agy["host_action"], "reinitialized")
        self.assertEqual(dev_b_agy["host"]["device_id"], "dev-bbb")
        self.assertEqual(dev_b_agy["host"]["capabilities"]["image_viewer"]["status"], "unknown")

    def test_missing_tool_installed_and_incremental_recheck(self):
        probes = CountingProbes()
        ce.run_check(host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
                     device_id_override="dev-aaa", probes=probes.as_dict())
        probes.statuses["drawio"] = {"status": "detected", "path": "/mock/drawio", "basis": "detected after install"}
        rechecked = ce.run_check(
            host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
            check_items=["drawio"], device_id_override="dev-aaa", probes=probes.as_dict(),
        )
        self.assertEqual(rechecked["environment_action"], "incremental_recheck")
        self.assertEqual(rechecked["rechecked_items"], ["drawio"])
        self.assertEqual(probes.calls["drawio"], 2)
        self.assertEqual(probes.calls["pillow"], 1)
        self.assertEqual(rechecked["environment"]["checks"]["drawio"]["status"], "detected")
        self.assertEqual(rechecked["environment"]["summary"]["full_drawing"], "local_prereqs_present")

    def test_invalidation_on_call_failure_triggers_targeted_recheck(self):
        probes = CountingProbes({"drawio": {"status": "detected", "path": "/mock/drawio", "basis": "ok"}})
        ce.run_check(host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
                     device_id_override="dev-aaa", probes=probes.as_dict())
        inv = ce.run_check(
            host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
            invalidate_items=["drawio"], invalidate_reason="export exited 0x80000003",
            device_id_override="dev-aaa", probes=probes.as_dict(),
        )
        self.assertEqual(inv["environment_action"], "invalidated")
        self.assertEqual(inv["environment"]["checks"]["drawio"]["status"], "blocked")
        self.assertTrue(inv["environment"]["checks"]["drawio"]["stale"])

        probes.statuses["drawio"] = {"status": "detected", "path": "/mock/drawio-v2", "basis": "re-detected"}
        recovered = ce.run_check(
            host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
            device_id_override="dev-aaa", probes=probes.as_dict(),
        )
        self.assertEqual(recovered["environment_action"], "incremental_recheck")
        self.assertEqual(recovered["rechecked_items"], ["drawio"])
        self.assertEqual(probes.calls["drawio"], 2)
        self.assertEqual(probes.calls["fonts"], 1)
        self.assertFalse(recovered["environment"]["checks"]["drawio"].get("stale", False))

    def test_spec_upgrade_missing_fields_bad_encoding_and_manual_refresh(self):
        probes = CountingProbes()
        ce.run_check(host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
                     device_id_override="dev-aaa", probes=probes.as_dict())

        # 1. Missing required field checked_at in environment.json must rebuild instead of raising KeyError
        env_path = self.user_cfg / "environment.json"
        env_data = json.loads(env_path.read_text(encoding="utf-8"))
        del env_data["checked_at"]
        env_path.write_text(json.dumps(env_data), encoding="utf-8")
        rebuilt_missing = ce.run_check(host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
                                       device_id_override="dev-aaa", probes=probes.as_dict())
        self.assertEqual(rebuilt_missing["environment_action"], "rebuilt")
        self.assertEqual(rebuilt_missing["environment_reason"], "corrupt_cache")
        self.assertEqual(rebuilt_missing["host_action"], "reused")

        # 2. Missing device_id in hosts/codex.json must rebuild host while reusing environment
        host_path = self.user_cfg / "hosts" / "codex.json"
        host_data = json.loads(host_path.read_text(encoding="utf-8"))
        del host_data["device_id"]
        host_path.write_text(json.dumps(host_data), encoding="utf-8")
        rebuilt_host = ce.run_check(host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
                                    device_id_override="dev-aaa", probes=probes.as_dict())
        self.assertEqual(rebuilt_host["environment_action"], "reused")
        self.assertEqual(rebuilt_host["host_action"], "rebuilt")

        # 3. Non-UTF-8 bytes in environment.json and hosts/codex.json must recover cleanly
        env_path.write_bytes(b"\xff\xfe\x80\x81")
        host_path.write_bytes(b"\xff\xfe\x80\x81")
        rebuilt_utf8 = ce.run_check(host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
                                    device_id_override="dev-aaa", probes=probes.as_dict())
        self.assertEqual(rebuilt_utf8["environment_action"], "rebuilt")
        self.assertEqual(rebuilt_utf8["host_action"], "rebuilt")

        # Normal reuse works immediately after recovery
        reused = ce.run_check(host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
                              device_id_override="dev-aaa", probes=probes.as_dict())
        self.assertEqual(reused["environment_action"], "reused")
        self.assertEqual(reused["host_action"], "reused")

        # 4. Spec version upgrade rebuilds both device and host caches
        upgraded = ce.run_check(host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
                                spec_version=ce.CHECK_SPEC_VERSION + 1,
                                device_id_override="dev-aaa", probes=probes.as_dict())
        self.assertEqual(upgraded["environment_action"], "rebuilt")
        self.assertIn("spec_version_changed", upgraded["environment_reason"])
        self.assertEqual(upgraded["host_action"], "rebuilt")

        # 5. Manual refresh rechecks all items
        refreshed = ce.run_check(host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
                                 refresh=True, spec_version=ce.CHECK_SPEC_VERSION + 1,
                                 device_id_override="dev-aaa", probes=probes.as_dict())
        self.assertEqual(refreshed["environment_action"], "refreshed")
        self.assertEqual(set(refreshed["rechecked_items"]), set(ce.CHECKABLE_ITEMS))

    def test_install_dir_excluded_and_actual_write_failure_triggers_fallback_or_unpersisted(self):
        probes = CountingProbes()
        before_skill = sorted(p.relative_to(SKILL_ROOT).as_posix() for p in SKILL_ROOT.rglob("*"))

        # 1. --config-dir inside SKILL_ROOT must be refused without touching SKILL_ROOT, falling back to external workspace
        fb_install = ce.run_check(
            host="antigravity", workspace=self.ws1, user_config_dir=SKILL_ROOT / "cache-bad",
            device_id_override="dev-aaa", probes=probes.as_dict(),
        )
        self.assertEqual(fb_install["persistence"]["status"], "persisted")
        self.assertEqual(fb_install["persistence"]["location"], "workspace_fallback")
        self.assertIn("read-only Skill directory", fb_install["persistence"]["fallback_reason"])

        # 2. Both --config-dir and --workspace inside SKILL_ROOT -> unpersisted, workspace blocked, zero probes in SKILL_ROOT
        both_in_skill = ce.run_check(
            host="antigravity", workspace=SKILL_ROOT, user_config_dir=SKILL_ROOT,
            device_id_override="dev-aaa", probes=probes.as_dict(),
        )
        self.assertEqual(both_in_skill["persistence"]["status"], "unpersisted")
        self.assertIsNone(both_in_skill["environment_file"])
        self.assertIsNone(both_in_skill["host_file"])
        self.assertEqual(both_in_skill["workspace"]["status"], "blocked")
        after_skill = sorted(p.relative_to(SKILL_ROOT).as_posix() for p in SKILL_ROOT.rglob("*"))
        self.assertEqual(before_skill, after_skill)

        # 3. Directory probe succeeds, but actual replace on user_config/environment.json or hosts/codex.json fails -> falls back to workspace
        real_atomic = ce._atomic_write_json

        def fail_user_host_write(path, payload, *args, **kwargs):
            if Path(path).resolve() == (self.user_cfg / "hosts" / "codex.json").resolve():
                raise PermissionError("simulated read-only hosts/codex.json")
            return real_atomic(path, payload, *args, **kwargs)

        with mock.patch.object(ce, "_atomic_write_json", side_effect=fail_user_host_write):
            fb_write = ce.run_check(
                host="codex", workspace=self.ws2, user_config_dir=self.user_cfg,
                device_id_override="dev-aaa", probes=probes.as_dict(),
            )
        self.assertEqual(fb_write["persistence"]["status"], "persisted")
        self.assertEqual(fb_write["persistence"]["location"], "workspace_fallback")
        self.assertIn("write failed", fb_write["persistence"]["fallback_reason"])
        self.assertTrue((self.ws2 / ".scientific-figure" / "environment.json").is_file())
        self.assertTrue((self.ws2 / ".scientific-figure" / "hosts" / "codex.json").is_file())

        # 4. Both user_config and workspace_fallback fail actual write -> unpersisted cleanly
        with mock.patch.object(ce, "_atomic_write_json", side_effect=PermissionError("disk read-only")):
            both_fail = ce.run_check(
                host="codex", workspace=self.ws2, user_config_dir=self.user_cfg,
                device_id_override="dev-aaa", probes=probes.as_dict(),
            )
        self.assertEqual(both_fail["persistence"]["status"], "unpersisted")
        self.assertIsNone(both_fail["environment_file"])
        self.assertIsNone(both_fail["host_file"])

    def test_secret_rejection_in_reason_and_host_cap_and_serialized_output(self):
        probes = CountingProbes()
        # Baseline clean record
        clean = ce.run_check(
            host="antigravity", workspace=self.ws1, user_config_dir=self.user_cfg,
            record_host_caps=["image_viewer=verified:read_file confirmed on sample PNG"],
            device_id_override="dev-aaa", probes=probes.as_dict(),
        )
        self.assertEqual(clean["host_action"], "updated")

        # Sensitive free-text assignments (bare, prefixed, quoted, JSON, or nested JSON) in --invalidate --reason must be rejected
        bad_reasons = [
            "error: api_key=SYNTHETIC_EXAMPLE",
            "export failed OPENAI_API_KEY=SYNTHETIC_A",
            'export failed "OPENAI_API_KEY":"SYNTHETIC_A3"',
            'error {"api_key":"SYNTHETIC_A"}',
            "json {'password': 'SYNTHETIC_C'}",
            'malformed {"secret":"SYNTHETIC_D"',
            '{"nested": {"credential": "SYNTHETIC_E"}}',
            "auth failed password=SYNTHETIC_PASS",
            "header token=SYNTHETIC_TOK",
            "Authorization: Bearer SYNTHETIC_BEARER_12345",
        ]
        for reason in bad_reasons:
            with self.subTest(reason=reason), self.assertRaises(ce.EnvironmentError):
                ce.run_check(
                    host="antigravity", workspace=self.ws1, user_config_dir=self.user_cfg,
                    invalidate_items=["drawio"], invalidate_reason=reason,
                    device_id_override="dev-aaa", probes=probes.as_dict(),
                )

        # Sensitive free-text assignments (bare, prefixed, or quoted JSON) in --record-host-cap must also be rejected
        bad_caps = [
            "image_viewer=verified:api_key=SYNTHETIC_EXAMPLE",
            "image_viewer=blocked:GITHUB_TOKEN=SYNTHETIC_B",
            "image_viewer=blocked:MY_APP_SECRET=SYNTHETIC_G",
            "image_viewer=blocked:X-API-Key: SYNTHETIC_H",
            'image_viewer=blocked:{"token":"SYNTHETIC_B"}',
            'image_viewer=blocked:{"api_key": "SYNTHETIC_A2"}',
            "image_viewer=blocked:'refresh_token': 'SYNTHETIC_F'",
            "image_viewer=verified:password=SYNTHETIC_PASS",
            "image_viewer=verified:token=SYNTHETIC_TOK",
            "image_viewer=verified:Bearer SYNTHETIC_BEARER_12345",
        ]
        for cap in bad_caps:
            with self.subTest(cap=cap), self.assertRaises(ce.EnvironmentError):
                ce.run_check(
                    host="antigravity", workspace=self.ws1, user_config_dir=self.user_cfg,
                    record_host_caps=[cap],
                    device_id_override="dev-aaa", probes=probes.as_dict(),
                )

        # Non-sensitive JSON/plain diagnostics still succeed on both routes
        ok_cap = ce.run_check(
            host="antigravity", workspace=self.ws1, user_config_dir=self.user_cfg,
            record_host_caps=["image_viewer=blocked:sandbox denied PNG read"],
            device_id_override="dev-aaa", probes=probes.as_dict(),
        )
        self.assertEqual(ok_cap["host_action"], "updated")
        ok_inv = ce.run_check(
            host="antigravity", workspace=self.ws1, user_config_dir=self.user_cfg,
            invalidate_items=["drawio"], invalidate_reason='export failed {"exit_code": 1, "stage": "png"}',
            device_id_override="dev-aaa", probes=probes.as_dict(),
        )
        self.assertEqual(ok_inv["environment_action"], "invalidated")

        # Verify final serialized files contain zero synthetic secret strings while keeping clean summaries
        env_raw = (self.user_cfg / "environment.json").read_text(encoding="utf-8")
        host_raw = (self.user_cfg / "hosts" / "antigravity.json").read_text(encoding="utf-8")
        self.assertIn("exit_code", env_raw)
        self.assertIn("sandbox denied PNG read", host_raw)
        for needle in (
            "SYNTHETIC_EXAMPLE", "SYNTHETIC_A", "SYNTHETIC_A2", "SYNTHETIC_A3",
            "SYNTHETIC_B", "SYNTHETIC_C", "SYNTHETIC_D", "SYNTHETIC_E",
            "SYNTHETIC_F", "SYNTHETIC_G", "SYNTHETIC_H",
            "SYNTHETIC_PASS", "SYNTHETIC_TOK", "SYNTHETIC_BEARER",
        ):
            self.assertNotIn(needle, env_raw)
            self.assertNotIn(needle, host_raw)

    def test_fallback_preserves_latest_invalidation_and_host_record_across_consecutive_runs(self):
        # Sequence A: primary records drawio=detected -> primary unwritable during --invalidate drawio (falls back to ws1)
        # -> next startup in ws1 must pick newer fallback record and incrementally recheck drawio
        probes_a = CountingProbes({"drawio": {"status": "detected", "path": "/mock/drawio", "basis": "initial"}})
        init_a = ce.run_check(
            host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
            device_id_override="dev-aaa", probes=probes_a.as_dict(),
        )
        self.assertEqual(init_a["persistence"]["location"], "user_config")
        self.assertEqual(init_a["environment"]["checks"]["drawio"]["status"], "detected")

        def deny_primary(directory):
            if Path(directory).resolve() == self.user_cfg.resolve():
                return False, "simulated primary read-only"
            return ce._is_dir_writable(directory)

        inv_fb = ce.run_check(
            host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
            invalidate_items=["drawio"], invalidate_reason="drawio exited 1",
            device_id_override="dev-aaa", probes=probes_a.as_dict(), probe_writable=deny_primary,
        )
        self.assertEqual(inv_fb["environment_action"], "invalidated")
        self.assertEqual(inv_fb["persistence"]["location"], "workspace_fallback")
        self.assertEqual(inv_fb["environment"]["checks"]["drawio"]["status"], "blocked")
        self.assertTrue(inv_fb["environment"]["checks"]["drawio"]["stale"])

        # Subsequent normal startup in the same workspace (even with primary readable/writable again) must recheck drawio
        probes_a.statuses["drawio"] = {"status": "detected", "path": "/mock/drawio-v2", "basis": "rechecked after fallback"}
        next_a = ce.run_check(
            host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
            device_id_override="dev-aaa", probes=probes_a.as_dict(),
        )
        self.assertEqual(next_a["environment_action"], "incremental_recheck")
        self.assertEqual(next_a["rechecked_items"], ["drawio"])
        self.assertEqual(probes_a.calls["drawio"], 2)
        self.assertEqual(probes_a.calls["fonts"], 1)
        self.assertFalse(next_a["environment"]["checks"]["drawio"].get("stale", False))
        self.assertEqual(next_a["environment"]["checks"]["drawio"]["path"], "/mock/drawio-v2")

        # Following normal startup reuses cleanly
        reused_a = ce.run_check(
            host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
            device_id_override="dev-aaa", probes=probes_a.as_dict(),
        )
        self.assertEqual(reused_a["environment_action"], "reused")
        self.assertEqual(reused_a["rechecked_items"], [])

        # Sequence B: primary has older device + host (image_viewer=unknown) -> hosts/codex.json write fails on primary
        # during --record-host-cap image_viewer=verified (falls back to ws2) -> next startup in ws2 recovers verified host cap
        user_cfg_b = self.root / "user-config-b"
        probes_b = CountingProbes()
        init_b = ce.run_check(
            host="codex", workspace=self.ws2, user_config_dir=user_cfg_b,
            device_id_override="dev-bbb", probes=probes_b.as_dict(),
        )
        self.assertEqual(init_b["persistence"]["location"], "user_config")
        self.assertEqual(init_b["host"]["capabilities"]["image_viewer"]["status"], "unknown")

        real_atomic = ce._atomic_write_json

        def deny_primary_host_write(path, payload, *args, **kwargs):
            if Path(path).resolve() == (user_cfg_b / "hosts" / "codex.json").resolve():
                raise PermissionError("simulated read-only primary hosts/codex.json")
            return real_atomic(path, payload, *args, **kwargs)

        with mock.patch.object(ce, "_atomic_write_json", side_effect=deny_primary_host_write):
            upd_fb = ce.run_check(
                host="codex", workspace=self.ws2, user_config_dir=user_cfg_b,
                record_host_caps=["image_viewer=verified:live check confirmed PNG"],
                device_id_override="dev-bbb", probes=probes_b.as_dict(),
            )
        self.assertEqual(upd_fb["persistence"]["location"], "workspace_fallback")
        self.assertEqual(upd_fb["host_action"], "updated")
        self.assertEqual(upd_fb["host"]["capabilities"]["image_viewer"]["status"], "verified")

        # Consecutive startup in ws2 (with primary still holding stale unknown host file) must recover verified capability
        next_b = ce.run_check(
            host="codex", workspace=self.ws2, user_config_dir=user_cfg_b,
            device_id_override="dev-bbb", probes=probes_b.as_dict(),
        )
        self.assertEqual(next_b["environment_action"], "reused")
        self.assertEqual(next_b["host_action"], "reused")
        self.assertEqual(next_b["host"]["capabilities"]["image_viewer"]["status"], "verified")
        self.assertEqual(next_b["host"]["capabilities"]["image_viewer"]["basis"], "live check confirmed PNG")

    def test_cross_workspace_reuse_a_to_b_to_a_preserves_invalidation_and_host_record(self):
        ws_a = self.ws1
        ws_b = self.ws2
        cfg_a = self.root / "user-config-aba-env"
        probes_a = CountingProbes({"drawio": {"status": "detected", "path": "/mock/drawio", "basis": "initial"}})

        # 1. Initialize primary user_config from workspace A
        init_a = ce.run_check(
            host="codex", workspace=ws_a, user_config_dir=cfg_a,
            device_id_override="dev-aaa", probes=probes_a.as_dict(),
        )
        self.assertEqual(init_a["persistence"]["location"], "user_config")
        init_env_saved_at = init_a["environment"]["saved_at"]
        init_host_saved_at = init_a["host"]["saved_at"]

        # 2. Primary unwritable -> invalidate drawio in A (falls back to A/.scientific-figure)
        def deny_cfg_a(directory):
            if Path(directory).resolve() == cfg_a.resolve():
                return False, "primary read-only"
            return ce._is_dir_writable(directory)

        inv_a = ce.run_check(
            host="codex", workspace=ws_a, user_config_dir=cfg_a,
            invalidate_items=["drawio"], invalidate_reason="drawio crashed in A",
            device_id_override="dev-aaa", probes=probes_a.as_dict(), probe_writable=deny_cfg_a,
        )
        self.assertEqual(inv_a["persistence"]["location"], "workspace_fallback")
        self.assertEqual(inv_a["environment"]["checks"]["drawio"]["status"], "blocked")
        self.assertTrue(inv_a["environment"]["checks"]["drawio"]["stale"])

        # 3. Restore primary write permission and do normal startup in workspace B (including a host switch + skill version update)
        reuse_b = ce.run_check(
            host="codex", workspace=ws_b, user_config_dir=cfg_a,
            skill_version="0.2.0", device_id_override="dev-aaa", probes=probes_a.as_dict(),
        )
        self.assertEqual(reuse_b["environment_action"], "reused")
        self.assertEqual(reuse_b["host_action"], "reused")
        self.assertEqual(reuse_b["environment"]["saved_at"], init_env_saved_at)
        self.assertEqual(reuse_b["host"]["saved_at"], init_host_saved_at)

        # Even switching to another host in B (pure reuse of device facts) must not bump device saved_at
        switch_b = ce.run_check(
            host="antigravity", workspace=ws_b, user_config_dir=cfg_a,
            device_id_override="dev-aaa", probes=probes_a.as_dict(),
        )
        self.assertEqual(switch_b["environment_action"], "reused")
        self.assertEqual(switch_b["host_action"], "initialized")
        self.assertEqual(switch_b["environment"]["saved_at"], init_env_saved_at)

        # 4. Return to workspace A -> must pick A's newer invalidation and incrementally recheck ONLY drawio
        probes_a.statuses["drawio"] = {"status": "detected", "path": "/mock/drawio-v3", "basis": "rechecked back in A"}
        back_a = ce.run_check(
            host="codex", workspace=ws_a, user_config_dir=cfg_a,
            device_id_override="dev-aaa", probes=probes_a.as_dict(),
        )
        self.assertEqual(back_a["environment_action"], "incremental_recheck")
        self.assertEqual(back_a["rechecked_items"], ["drawio"])
        self.assertEqual(probes_a.calls["drawio"], 2)
        self.assertEqual(probes_a.calls["fonts"], 1)
        self.assertFalse(back_a["environment"]["checks"]["drawio"].get("stale", False))
        self.assertEqual(back_a["environment"]["checks"]["drawio"]["path"], "/mock/drawio-v3")

        # Subsequent startup in A reuses the synced primary record cleanly
        settled_a = ce.run_check(
            host="codex", workspace=ws_a, user_config_dir=cfg_a,
            device_id_override="dev-aaa", probes=probes_a.as_dict(),
        )
        self.assertEqual(settled_a["environment_action"], "reused")
        self.assertEqual(settled_a["rechecked_items"], [])

        # 5. Same A -> B -> A check for host capability fallback (image_viewer=verified)
        cfg_h = self.root / "user-config-aba-host"
        ws_a2 = self.root / "workspace-a2"
        ws_b2 = self.root / "workspace-b2"
        ws_a2.mkdir()
        ws_b2.mkdir()
        probes_h = CountingProbes()

        init_h = ce.run_check(
            host="codex", workspace=ws_a2, user_config_dir=cfg_h,
            device_id_override="dev-ccc", probes=probes_h.as_dict(),
        )
        self.assertEqual(init_h["host"]["capabilities"]["image_viewer"]["status"], "unknown")
        init_h_host_saved = init_h["host"]["saved_at"]

        def deny_cfg_h(directory):
            if Path(directory).resolve() == cfg_h.resolve():
                return False, "primary read-only"
            return ce._is_dir_writable(directory)

        upd_h = ce.run_check(
            host="codex", workspace=ws_a2, user_config_dir=cfg_h,
            record_host_caps=["image_viewer=verified:confirmed in A2"],
            device_id_override="dev-ccc", probes=probes_h.as_dict(), probe_writable=deny_cfg_h,
        )
        self.assertEqual(upd_h["persistence"]["location"], "workspace_fallback")
        self.assertEqual(upd_h["host"]["capabilities"]["image_viewer"]["status"], "verified")

        # Normal startup in B2 while primary is writable again must not overwrite host fact recency
        reuse_b2 = ce.run_check(
            host="codex", workspace=ws_b2, user_config_dir=cfg_h,
            device_id_override="dev-ccc", probes=probes_h.as_dict(),
        )
        self.assertEqual(reuse_b2["host_action"], "reused")
        self.assertEqual(reuse_b2["host"]["saved_at"], init_h_host_saved)

        # Returning to A2 must recover image_viewer=verified (not revert to unknown)
        back_a2 = ce.run_check(
            host="codex", workspace=ws_a2, user_config_dir=cfg_h,
            device_id_override="dev-ccc", probes=probes_h.as_dict(),
        )
        self.assertEqual(back_a2["environment_action"], "reused")
        self.assertEqual(back_a2["host_action"], "reused")
        self.assertEqual(back_a2["host"]["capabilities"]["image_viewer"]["status"], "verified")
        self.assertEqual(back_a2["host"]["capabilities"]["image_viewer"]["basis"], "confirmed in A2")

    def test_cross_workspace_single_item_updates_merge_per_tool_and_capability(self):
        # Verify both rapid real-clock execution and simulated 1-minute intervals
        for mode in ("real_clock", "simulated_1min"):
            with self.subTest(clock_mode=mode):
                step_minutes = [0]

                def sim_now():
                    hh = 10 + (step_minutes[0] // 60)
                    mm = step_minutes[0] % 60
                    return f"2026-12-25T{hh:02d}:{mm:02d}:00Z"

                ctx = mock.patch.object(ce, "utc_now", side_effect=sim_now) if mode == "simulated_1min" else contextlib.nullcontext()
                with ctx:
                    # --- Path 1 & 2: A invalidates drawio + verifies image_viewer in fallback;
                    # B updates ONLY fonts and subagents in primary; back in A keeps B's fonts & subagents,
                    # keeps A's image_viewer, and rechecks ONLY drawio ---
                    cfg_1 = self.root / f"cfg-merge-{mode}"
                    ws_a = self.root / f"ws-a-{mode}"
                    ws_b = self.root / f"ws-b-{mode}"
                    ws_a.mkdir()
                    ws_b.mkdir()
                    probes_1 = CountingProbes({
                        "drawio": {"status": "detected", "path": "/mock/drawio-v1", "basis": "initial"},
                        "fonts": {"status": "detected", "sans_serif_detected": True, "times_new_roman_complete": False, "basis": "initial fonts"},
                    })

                    def deny_cfg_1(directory):
                        if Path(directory).resolve() == cfg_1.resolve():
                            return False, "primary read-only"
                        return ce._is_dir_writable(directory)

                    # t=0: A initializes primary
                    ce.run_check(
                        host="codex", workspace=ws_a, user_config_dir=cfg_1,
                        device_id_override="dev-merge", probes=probes_1.as_dict(),
                    )
                    self.assertEqual(probes_1.calls["drawio"], 1)
                    self.assertEqual(probes_1.calls["fonts"], 1)

                    # t=1m: primary unwritable -> A invalidates drawio & verifies image_viewer (persists to A/.scientific-figure)
                    step_minutes[0] = 1
                    fb_a = ce.run_check(
                        host="codex", workspace=ws_a, user_config_dir=cfg_1,
                        invalidate_items=["drawio"], invalidate_reason="drawio failed in A",
                        record_host_caps=["image_viewer=verified:confirmed in A"],
                        device_id_override="dev-merge", probes=probes_1.as_dict(), probe_writable=deny_cfg_1,
                    )
                    self.assertEqual(fb_a["persistence"]["location"], "workspace_fallback")
                    self.assertTrue(fb_a["environment"]["checks"]["drawio"]["stale"])
                    self.assertEqual(fb_a["host"]["capabilities"]["image_viewer"]["status"], "verified")

                    # t=2m: primary writable -> B updates ONLY fonts & subagents
                    step_minutes[0] = 2
                    probes_1.statuses["fonts"] = {
                        "status": "detected", "sans_serif_detected": True,
                        "times_new_roman_complete": True, "basis": "fonts updated in B",
                    }
                    upd_b = ce.run_check(
                        host="codex", workspace=ws_b, user_config_dir=cfg_1,
                        check_items=["fonts"],
                        record_host_caps=["subagents=verified:confirmed in B"],
                        device_id_override="dev-merge", probes=probes_1.as_dict(),
                    )
                    self.assertEqual(upd_b["persistence"]["location"], "user_config")
                    self.assertEqual(upd_b["rechecked_items"], ["fonts"])
                    self.assertEqual(probes_1.calls["fonts"], 2)
                    self.assertEqual(probes_1.calls["drawio"], 1)

                    # t=3m: return to A -> must keep B's fonts, recheck ONLY drawio, and preserve BOTH host capabilities
                    step_minutes[0] = 3
                    probes_1.statuses["drawio"] = {"status": "detected", "path": "/mock/drawio-v2", "basis": "rechecked in A"}
                    back_a = ce.run_check(
                        host="codex", workspace=ws_a, user_config_dir=cfg_1,
                        device_id_override="dev-merge", probes=probes_1.as_dict(),
                    )
                    self.assertEqual(back_a["environment_action"], "incremental_recheck")
                    self.assertEqual(back_a["rechecked_items"], ["drawio"])
                    self.assertEqual(probes_1.calls["drawio"], 2)
                    self.assertEqual(probes_1.calls["fonts"], 2)
                    self.assertEqual(probes_1.calls["pillow"], 1)
                    self.assertTrue(back_a["environment"]["checks"]["fonts"]["times_new_roman_complete"])
                    self.assertEqual(back_a["environment"]["checks"]["fonts"]["basis"], "fonts updated in B")
                    self.assertEqual(back_a["environment"]["checks"]["drawio"]["path"], "/mock/drawio-v2")
                    self.assertFalse(back_a["environment"]["checks"]["drawio"].get("stale", False))
                    self.assertEqual(back_a["host_action"], "reused")
                    self.assertEqual(back_a["host"]["capabilities"]["image_viewer"]["status"], "verified")
                    self.assertEqual(back_a["host"]["capabilities"]["image_viewer"]["basis"], "confirmed in A")
                    self.assertEqual(back_a["host"]["capabilities"]["subagents"]["status"], "verified")
                    self.assertEqual(back_a["host"]["capabilities"]["subagents"]["basis"], "confirmed in B")

                    # t=4m: next startup in A settles cleanly to reused with all merged facts intact
                    step_minutes[0] = 4
                    settled = ce.run_check(
                        host="codex", workspace=ws_a, user_config_dir=cfg_1,
                        device_id_override="dev-merge", probes=probes_1.as_dict(),
                    )
                    self.assertEqual(settled["environment_action"], "reused")
                    self.assertEqual(settled["rechecked_items"], [])
                    self.assertEqual(probes_1.calls["drawio"], 2)

                    # --- Control path: if B already rechecked drawio AFTER A invalidated it, returning to A must NOT recheck drawio again ---
                    cfg_ctrl = self.root / f"cfg-ctrl-{mode}"
                    ws_ca = self.root / f"ws-ca-{mode}"
                    ws_cb = self.root / f"ws-cb-{mode}"
                    ws_ca.mkdir()
                    ws_cb.mkdir()
                    probes_ctrl = CountingProbes({
                        "drawio": {"status": "detected", "path": "/mock/drawio-c1", "basis": "initial ctrl"},
                    })

                    def deny_cfg_ctrl(directory):
                        if Path(directory).resolve() == cfg_ctrl.resolve():
                            return False, "primary read-only"
                        return ce._is_dir_writable(directory)

                    step_minutes[0] = 10
                    ce.run_check(
                        host="codex", workspace=ws_ca, user_config_dir=cfg_ctrl,
                        device_id_override="dev-ctrl", probes=probes_ctrl.as_dict(),
                    )
                    step_minutes[0] = 11
                    ce.run_check(
                        host="codex", workspace=ws_ca, user_config_dir=cfg_ctrl,
                        invalidate_items=["drawio"], invalidate_reason="drawio failed in CA",
                        device_id_override="dev-ctrl", probes=probes_ctrl.as_dict(), probe_writable=deny_cfg_ctrl,
                    )
                    step_minutes[0] = 12
                    probes_ctrl.statuses["drawio"] = {"status": "detected", "path": "/mock/drawio-cb", "basis": "rechecked in CB"}
                    recheck_cb = ce.run_check(
                        host="codex", workspace=ws_cb, user_config_dir=cfg_ctrl,
                        check_items=["drawio"],
                        device_id_override="dev-ctrl", probes=probes_ctrl.as_dict(),
                    )
                    self.assertEqual(recheck_cb["rechecked_items"], ["drawio"])
                    self.assertEqual(probes_ctrl.calls["drawio"], 2)

                    step_minutes[0] = 13
                    back_ca = ce.run_check(
                        host="codex", workspace=ws_ca, user_config_dir=cfg_ctrl,
                        device_id_override="dev-ctrl", probes=probes_ctrl.as_dict(),
                    )
                    self.assertEqual(back_ca["environment_action"], "reused")
                    self.assertEqual(back_ca["rechecked_items"], [])
                    self.assertEqual(probes_ctrl.calls["drawio"], 2)
                    self.assertEqual(back_ca["environment"]["checks"]["drawio"]["path"], "/mock/drawio-cb")
                    self.assertFalse(back_ca["environment"]["checks"]["drawio"].get("stale", False))

    def test_resolved_cache_and_hosts_subdir_redirected_into_skill_root_are_refused_before_probing(self):
        probes = CountingProbes()
        before_skill = sorted(p.relative_to(SKILL_ROOT).as_posix() for p in SKILL_ROOT.rglob("*"))
        orig_resolve = Path.resolve

        # Case 1: <ws1>/.scientific-figure resolves inside SKILL_ROOT (e.g. directory junction) and user_config is unwritable
        ws1_cache = self.ws1 / ".scientific-figure"
        ws1_cache_norm = str(ws1_cache).lower()
        probed_1 = []

        def fake_resolve_ws_cache(path_self, strict=False):
            s = str(path_self)
            low = s.lower()
            if low == ws1_cache_norm:
                return SKILL_ROOT / "redirected-ws-cache"
            if low.startswith(ws1_cache_norm + "\\") or low.startswith(ws1_cache_norm + "/"):
                tail = s[len(str(ws1_cache)) + 1:]
                return SKILL_ROOT / "redirected-ws-cache" / tail
            return orig_resolve(path_self, strict=strict)

        def spy_probe_1(directory):
            probed_1.append(Path(directory))
            if Path(directory) == self.user_cfg:
                return False, "primary denied"
            return ce._is_dir_writable(directory)

        with mock.patch.object(Path, "resolve", fake_resolve_ws_cache):
            res_1 = ce.run_check(
                host="codex", workspace=self.ws1, user_config_dir=self.user_cfg,
                device_id_override="dev-aaa", probes=probes.as_dict(), probe_writable=spy_probe_1,
            )
        self.assertEqual(res_1["persistence"]["status"], "unpersisted")
        self.assertIsNone(res_1["environment_file"])
        self.assertIsNone(res_1["host_file"])
        self.assertIn("read-only Skill directory", res_1["persistence"]["reason"])
        self.assertFalse(any(".scientific-figure" in str(p) for p in probed_1))
        self.assertFalse(any(ce._inside(orig_resolve(p), SKILL_ROOT) for p in probed_1))

        # Case 2: <user_config>/hosts resolves inside SKILL_ROOT -> refused BEFORE probing user_config
        user_cfg_2 = self.root / "user-config-junction"
        user_cfg_2.mkdir()
        hosts_2 = user_cfg_2 / "hosts"
        hosts_2_norm = str(hosts_2).lower()
        probed_2 = []

        def fake_resolve_hosts_dir(path_self, strict=False):
            s = str(path_self)
            low = s.lower()
            if low == hosts_2_norm:
                return SKILL_ROOT / "redirected-hosts"
            if low.startswith(hosts_2_norm + "\\") or low.startswith(hosts_2_norm + "/"):
                tail = s[len(str(hosts_2)) + 1:]
                return SKILL_ROOT / "redirected-hosts" / tail
            return orig_resolve(path_self, strict=strict)

        def spy_probe_2(directory):
            probed_2.append(Path(directory))
            return ce._is_dir_writable(directory)

        with mock.patch.object(Path, "resolve", fake_resolve_hosts_dir):
            # 2a: With clean ws2 available -> refuses user_config without probing it and falls back to ws2
            res_2a = ce.run_check(
                host="codex", workspace=self.ws2, user_config_dir=user_cfg_2,
                device_id_override="dev-aaa", probes=probes.as_dict(), probe_writable=spy_probe_2,
            )
            # 2b: With no other writable location (workspace=None) -> returns unpersisted without probing user_config
            res_2b = ce.run_check(
                host="codex", workspace=None, user_config_dir=user_cfg_2,
                device_id_override="dev-aaa", probes=probes.as_dict(), probe_writable=spy_probe_2,
            )

        self.assertEqual(res_2a["persistence"]["status"], "persisted")
        self.assertEqual(res_2a["persistence"]["location"], "workspace_fallback")
        self.assertIn("hosts directory resolves inside read-only Skill directory", res_2a["persistence"]["fallback_reason"])
        self.assertEqual(res_2b["persistence"]["status"], "unpersisted")
        self.assertIsNone(res_2b["environment_file"])
        self.assertIsNone(res_2b["host_file"])
        self.assertIn("hosts directory resolves inside read-only Skill directory", res_2b["persistence"]["reason"])
        self.assertFalse(any(orig_resolve(p) == orig_resolve(user_cfg_2) for p in probed_2))
        self.assertFalse(any(ce._inside(orig_resolve(p), SKILL_ROOT) for p in probed_2))

        after_skill = sorted(p.relative_to(SKILL_ROOT).as_posix() for p in SKILL_ROOT.rglob("*"))
        self.assertEqual(before_skill, after_skill)

    def test_cli_runs_isolated_without_writing_skill_dir_or_real_user_config(self):
        before_skill = sorted(p.relative_to(SKILL_ROOT).as_posix() for p in SKILL_ROOT.rglob("*"))
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS_DIR / "check_environment.py"),
             "--host", "codex", "--workspace", str(self.ws1),
             "--config-dir", str(self.user_cfg), "--json"],
            cwd=str(self.ws1), capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["persistence"]["directory"], str(self.user_cfg))
        self.assertEqual(payload["environment"]["checks"]["python"]["status"], "verified")
        after_skill = sorted(p.relative_to(SKILL_ROOT).as_posix() for p in SKILL_ROOT.rglob("*"))
        self.assertEqual(before_skill, after_skill)


if __name__ == "__main__":
    unittest.main()
