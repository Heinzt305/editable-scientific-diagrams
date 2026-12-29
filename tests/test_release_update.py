"""Regression checks for managed releases in isolated, offline Windows-style installations."""

from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
import io
import copy
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from urllib.error import HTTPError
from types import SimpleNamespace

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import update_skill as updater
import build_release


class ReleaseUpdateTests(unittest.TestCase):
    def setUp(self):
        isolated = tempfile.TemporaryDirectory()
        self.addCleanup(isolated.cleanup)
        self.root = Path(isolated.name)
        self.feed = self.root / "feed"
        self.feed.mkdir()
        self.parent = self.root / "installation"
        self.parent.mkdir()
        self.target = self.parent / updater.PRODUCT
        self.state = self.parent / f".{updater.PRODUCT}-updates"
        self.catalog = self.feed / "catalog.json"
        self.publish("1.0.0")

    def publish(self, version, *, payload_version=None, kind="release", invalid_member=None, wrong_hash=False,
                wrong_file_hash=False, omit=(), extra_link=None):
        files = {name: f"{name}: {version}\n".encode() for name in updater.REQUIRED}
        for name in omit:
            del files[name]
        if extra_link:
            files["SKILL.md"] += f"\n[required runtime card]({extra_link})\n".encode()
        stored = {name: sha256(content).hexdigest() for name, content in files.items()}
        if wrong_file_hash:
            stored["SKILL.md"] = "0" * 64
        metadata = {
            "schema": 1, "product": updater.PRODUCT, "platform": "windows",
            "version": payload_version or version, "kind": kind, "files": stored,
        }
        asset = f"fixture-{version}.zip"
        path = self.feed / asset
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, content in sorted(files.items()):
                archive.writestr(f"{updater.PRODUCT}/{name}", content)
            archive.writestr(f"{updater.PRODUCT}/release.json", updater.json_bytes(metadata))
            if invalid_member:
                archive.writestr(invalid_member, b"fixture")
        releases = updater.read_metadata(self.catalog)["releases"] if self.catalog.exists() else {}
        releases[version] = {"file": asset, "sha256": "0" * 64 if wrong_hash else updater.sha256(path)}
        self.catalog.write_bytes(updater.json_bytes({
            "schema": 1, "product": updater.PRODUCT, "platform": "windows", "releases": releases,
        }))
        return path

    def command(self, action, *, apply=False, version=None, expected=0):
        argv = [action, "--install-dir", str(self.target)]
        if action in ("check", "install", "adopt", "upgrade"):
            argv += ["--source", str(self.catalog)]
        if version:
            argv += ["--version", version]
        if apply:
            argv.append("--apply")
        output = io.StringIO()
        errors = io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            code = updater.main(argv)
        self.assertEqual(code, expected, errors.getvalue())
        return errors.getvalue() if expected else json.loads(output.getvalue())

    def installed_version(self):
        return updater.inspect_install(self.target)["version"]

    def test_check_install_latest_pin_and_restore_preserve_user_files(self):
        protected = {}
        for relative in (
            "workspace/.scientific-figure/preferences.json", "workspace/.scientific-figure/environment.json",
            "workspace/.scientific-figure/hosts/codex.json", "workspace/galleries/local/index.md",
            "workspace/output/source.drawio", "user-config/preferences.json",
        ):
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            protected[path] = f"existing {relative}\n".encode()
            path.write_bytes(protected[path])
        self.assertEqual(self.command("check")["target_version"], "1.0.0")
        self.assertFalse(self.state.exists())
        self.assertFalse(self.target.exists())
        self.assertEqual(self.command("install", apply=True)["status"], "applied")
        self.assertEqual(self.command("check")["status"], "up_to_date")
        self.publish("1.1.0")
        self.publish("1.2.0")
        self.assertEqual(self.command("upgrade")["target_version"], "1.2.0")
        self.assertEqual(self.installed_version(), "1.0.0")
        self.command("upgrade", apply=True)
        self.assertEqual(self.installed_version(), "1.2.0")
        self.command("upgrade", version="1.1.0", apply=True)
        self.assertEqual(self.installed_version(), "1.1.0")
        self.command("rollback", apply=True)
        self.assertEqual(self.installed_version(), "1.2.0")
        for path, data in protected.items():
            self.assertEqual(path.read_bytes(), data)

    def test_refuse_corrupt_wrong_or_unverified_release(self):
        self.command("install", apply=True)
        damaged = self.publish("1.1.0", wrong_hash=True)
        self.assertIn("SHA-256", self.command("upgrade", apply=True, expected=1))
        damaged.write_bytes(b"corrupt ZIP with its new catalog digest")
        catalog = updater.read_metadata(self.catalog)
        catalog["releases"]["1.1.0"]["sha256"] = updater.sha256(damaged)
        self.catalog.write_bytes(updater.json_bytes(catalog))
        self.assertIn("zip", self.command("upgrade", apply=True, expected=1).lower())
        self.publish("1.2.0", payload_version="1.0.0")
        self.assertIn("version or release kind", self.command("upgrade", apply=True, expected=1))
        self.publish("1.3.0", kind="preview")
        self.assertIn("version or release kind", self.command("upgrade", apply=True, expected=1))
        self.publish("1.4.0", wrong_file_hash=True)
        self.assertIn("Local file differs", self.command("upgrade", apply=True, expected=1))
        self.assertEqual(self.installed_version(), "1.0.0")
        self.assertFalse((self.state / "pending.json").exists())

    def test_public_builder_refuses_source_missing_required_workflow(self):
        source = self.root / "source"
        shutil.copytree(SCRIPTS.parent, source, ignore=shutil.ignore_patterns("create.md", "__pycache__"))
        archive = self.root / "incomplete.zip"
        with self.assertRaisesRegex(updater.UpdateError, "Missing required Skill files: workflows/create.md"):
            build_release.build_install_zip(source, archive, "1.0.0")
        self.assertFalse(archive.exists())

    def test_upgrade_rejects_consistent_omissions_and_linked_runtime_dependencies(self):
        self.command("install", apply=True)
        marker = self.target / updater.MANIFEST
        record = self.state / updater.INSTALL_RECORD
        before = marker.read_bytes(), record.read_bytes()
        self.publish("1.1.0", omit=("workflows/create.md",))
        self.assertIn("Missing required Skill files: workflows/create.md",
                      self.command("upgrade", apply=True, expected=1))
        self.publish("1.2.0", extra_link="references/runtime-extension.md")
        self.assertIn("Invalid installation resource link in SKILL.md",
                      self.command("upgrade", apply=True, expected=1))
        self.assertEqual((marker.read_bytes(), record.read_bytes()), before)
        self.assertTrue((self.target / "workflows/create.md").is_file())
        self.assertFalse((self.state / "pending.json").exists())

    def test_changed_manifest_version_stops_check_upgrade_and_rollback(self):
        self.command("install", apply=True)
        self.publish("1.0.1")
        self.command("upgrade", apply=True)
        self.publish("1.1.0")
        record = self.state / updater.INSTALL_RECORD
        before = record.read_bytes()
        backup = self.state / updater.read_metadata(record)["previous"]["id"] / "old"
        backup_receipt = updater.identity(backup)
        marker = self.target / updater.MANIFEST
        changed = updater.read_metadata(marker)
        changed["version"] = "1.1.0"
        marker.write_bytes(updater.json_bytes(changed))
        before_transactions = sorted(self.state.iterdir())
        for action in ("check", "upgrade", "rollback"):
            with self.subTest(action=action):
                error = self.command(action, apply=action != "check", expected=1)
                self.assertIn("manifest differs from the verified installation record", error)
        self.assertEqual(updater.read_metadata(marker), changed)
        self.assertEqual(record.read_bytes(), before)
        self.assertEqual(updater.identity(backup), backup_receipt)
        self.assertEqual(sorted(self.state.iterdir()), before_transactions)

    def test_changed_backup_manifest_is_not_accepted_for_rollback(self):
        self.command("install", apply=True)
        self.publish("1.0.1")
        self.command("upgrade", apply=True)
        record = self.state / updater.INSTALL_RECORD
        before = record.read_bytes()
        backup = self.state / updater.read_metadata(record)["previous"]["id"] / "old" / updater.MANIFEST
        altered = updater.read_metadata(backup)
        altered["version"] = "1.0.2"
        backup.write_bytes(updater.json_bytes(altered))
        self.assertIn("differs from its verified backup record", self.command("rollback", apply=True, expected=1))
        self.assertEqual(self.installed_version(), "1.0.1")
        self.assertEqual(record.read_bytes(), before)
        self.assertEqual(updater.read_metadata(backup), altered)

    def test_manual_install_must_match_trusted_archive_before_adoption(self):
        updater.unpack(self.feed / "fixture-1.0.0.zip", self.target, "1.0.0", "release")
        self.assertIn("Use adopt", self.command("check", expected=1))
        marker = self.target / updater.MANIFEST
        original = marker.read_bytes()
        altered = updater.read_metadata(marker)
        altered["version"] = "1.1.0"
        marker.write_bytes(updater.json_bytes(altered))
        self.assertIn("does not match the catalog-verified archive",
                      self.command("adopt", version="1.0.0", apply=True, expected=1))
        self.assertFalse((self.state / updater.INSTALL_RECORD).exists())
        self.assertEqual(updater.read_metadata(marker), altered)
        marker.write_bytes(original)
        self.assertEqual(self.command("adopt")["status"], "ready")
        self.assertFalse((self.state / updater.INSTALL_RECORD).exists())
        self.assertEqual(self.command("adopt", apply=True)["status"], "adopted")
        self.assertEqual(marker.read_bytes(), original)
        self.assertEqual(self.command("check")["status"], "up_to_date")
        self.publish("1.1.0")
        self.command("upgrade", apply=True)
        self.command("rollback", apply=True)
        self.assertEqual(self.installed_version(), "1.0.0")

    def test_refuse_unsafe_or_conflicting_member_names_before_installation(self):
        for member in (
            f"{updater.PRODUCT}/../invalid", f"{updater.PRODUCT}/unsafe:segment",
            f"{updater.PRODUCT}/docs/CON.txt", f"{updater.PRODUCT}/docs/trailing. ",
            "other-root/LICENSE", f"{updater.PRODUCT}/skill.md", f"{updater.PRODUCT}/DOCS/other.md",
        ):
            with self.subTest(member=member):
                self.publish("1.1.0", invalid_member=member)
                self.command("install", apply=True, expected=1)
                self.assertFalse(self.target.exists())

    def test_archive_link_entry_is_rejected(self):
        archive = self.publish("1.2.0")
        link = zipfile.ZipInfo(f"{updater.PRODUCT}/link")
        link.create_system = 3
        link.external_attr = 0o120777 << 16
        with zipfile.ZipFile(archive, "a") as handle:
            handle.writestr(link, "LICENSE")
        with self.assertRaisesRegex(updater.UpdateError, "regular files"):
            updater.unpack(archive, self.target, "1.2.0", "release")
        self.assertFalse(self.target.exists())

    def test_local_changes_extra_files_and_git_install_stop(self):
        self.command("install", apply=True)
        path = self.target / "SKILL.md"
        baseline = path.read_bytes()
        path.write_bytes(b"kept local change")
        self.assertIn("Local file differs", self.command("upgrade", apply=True, expected=1))
        self.assertEqual(path.read_bytes(), b"kept local change")
        path.write_bytes(baseline)
        extra = self.target / "extra"
        extra.mkdir()
        self.assertIn("Local directory", self.command("upgrade", apply=True, expected=1))
        self.assertTrue(extra.is_dir())
        (extra / "preferences.json").write_text("local data", encoding="utf-8")
        self.command("upgrade", apply=True, expected=1)
        self.assertEqual((extra / "preferences.json").read_text(encoding="utf-8"), "local data")
        (self.target / ".git").write_text("gitdir: local-worktree-metadata", encoding="utf-8")
        self.assertIn("Git worktree", self.command("check", expected=1))

    def test_updater_in_installation_and_concurrent_process_are_refused(self):
        self.command("install", apply=True)
        with patch.object(updater, "__file__", str(self.target / "scripts/update_skill.py")):
            self.assertIn("outside the installation", self.command("upgrade", apply=True, expected=1))
        with updater.update_lock(self.state):
            self.assertIn("Another updater", self.command("upgrade", apply=True, expected=1))
        self.assertEqual(self.installed_version(), "1.0.0")

    def test_file_in_use_leaves_previous_installation_intact(self):
        self.command("install", apply=True)
        self.publish("1.1.0")
        rename = Path.rename

        def refuse_locked(path, destination):
            if path == self.target:
                raise PermissionError("simulated Windows file-in-use")
            return rename(path, destination)

        with patch.object(Path, "rename", refuse_locked):
            self.assertIn("file-in-use", self.command("upgrade", apply=True, expected=1))
        self.assertEqual(self.installed_version(), "1.0.0")
        self.assertFalse((self.state / "pending.json").exists())

    @unittest.skipUnless(os.name == "nt", "Windows file-sharing semantics")
    def test_windows_open_file_denies_install_directory_swap(self):
        self.command("install", apply=True)
        self.publish("1.1.0")
        with (self.target / "SKILL.md").open("rb") as use:
            error = self.command("upgrade", apply=True, expected=1)
            self.assertIn("WinError", error)
            self.assertTrue(use.read())
        self.assertEqual(self.installed_version(), "1.0.0")

    def test_post_swap_verification_failure_restores_original(self):
        self.command("install", apply=True)
        self.publish("1.1.0")
        rename = Path.rename
        record = self.state / updater.INSTALL_RECORD
        before = record.read_bytes()

        def omit_after_swap(path, destination):
            moved = rename(path, destination)
            if path.name == "staged" and destination == self.target:
                missing = "workflows/create.md"
                (destination / missing).unlink()
                marker = destination / updater.MANIFEST
                manifest = updater.read_metadata(marker)
                del manifest["files"][missing]
                marker.write_bytes(updater.json_bytes(manifest))
            return moved

        with patch.object(Path, "rename", omit_after_swap):
            self.assertIn("Missing required Skill files: workflows/create.md",
                          self.command("upgrade", apply=True, expected=1))
        self.assertEqual(self.installed_version(), "1.0.0")
        self.assertTrue((self.target / "workflows/create.md").is_file())
        self.assertEqual(record.read_bytes(), before)
        self.assertEqual(len(list(self.state.glob("*/failed"))), 1)

    def test_interrupt_before_second_rename_restores_and_interrupt_after_finishes(self):
        self.command("install", apply=True)
        fixture = self.publish("1.1.0")
        for after_swap in (False, True):
            transaction = self.state / ("1" * 32 if after_swap else "2" * 32)
            transaction.mkdir()
            staged = transaction / "staged"
            updater.unpack(fixture, staged, "1.1.0", "release")
            record = {"id": transaction.name, "before": updater.identity(self.target), "after": updater.identity(staged)}
            updater.write_atomic(self.state / "pending.json", record)
            self.target.rename(transaction / "old")
            if after_swap:
                staged.rename(self.target)
            self.assertIn("interrupted", self.command("check", expected=1))
            self.assertEqual(self.command("recover")["status"], "recovery_available")
            result = self.command("recover", apply=True)
            self.assertEqual(result["status"], "finished_interrupted_update" if after_swap else "original_installation_restored")
            self.assertEqual(self.installed_version(), "1.1.0" if after_swap else "1.0.0")
        self.command("rollback", apply=True)
        self.assertEqual(self.installed_version(), "1.0.0")


class OfficialGitHubReleaseTests(unittest.TestCase):
    def setUp(self):
        self.fixture = ReleaseUpdateTests("test_check_install_latest_pin_and_restore_preserve_user_files")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.publish("0.1.0")
        self.calls, self.redirects = [], {}
        self.configure("0.1.0")
        self.patcher = patch.object(updater, "build_opener", return_value=SimpleNamespace(open=self.open))
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def configure(self, version):
        path = self.fixture.feed / ("fixture-" + version + ".zip")
        archive = path.read_bytes()
        name = updater.PRODUCT + "-" + version + ".zip"
        catalog = updater.json_bytes({"schema": 1, "product": updater.PRODUCT, "platform": "windows", "releases": {
            version: {"file": name, "sha256": sha256(archive).hexdigest(), "size": len(archive)}}})
        sums = (sha256(archive).hexdigest() + "  " + name + "\n" + sha256(catalog).hexdigest() + "  catalog.json\n").encode()
        self.prefix = updater.OFFICIAL_WEB + "v" + version + "/"
        self.payloads = {self.prefix + name: archive, self.prefix + "catalog.json": catalog, self.prefix + "SHA256SUMS.txt": sums}
        self.release = {"tag_name": "v" + version, "draft": False, "prerelease": False, "published_at": "2026-01-01T00:00:00Z", "assets": [
            {"name": key.rsplit("/", 1)[1], "size": len(value), "state": "uploaded", "browser_download_url": key}
            for key, value in self.payloads.items()]}

    def open(self, request, **kwargs):
        url = request.full_url if hasattr(request, "full_url") else request
        self.calls.append(url)
        if url in self.redirects:
            raise HTTPError(url, 302, "synthetic redirect", {"Location": self.redirects[url]}, io.BytesIO())
        if url.startswith(updater.OFFICIAL_API):
            return io.BytesIO(updater.json_bytes(self.release))
        if url in self.payloads:
            return io.BytesIO(self.payloads[url])
        raise HTTPError(url, 404, "synthetic missing", {}, io.BytesIO())

    def command(self, action, *, apply=False, version=None, expected=0):
        args = [action, "--install-dir", str(self.fixture.target)]
        if action in {"check", "adopt", "install", "upgrade"}: args += ["--source", "github"]
        if apply: args += ["--apply"]
        if version: args += ["--version", version]
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err): code = updater.main(args)
        self.assertEqual(code, expected, err.getvalue())
        return err.getvalue() if expected else json.loads(out.getvalue())

    def test_latest_and_explicit_version_only_read_metadata(self):
        self.assertEqual(self.command("check")["target_version"], "0.1.0")
        self.assertIn(updater.OFFICIAL_API + "latest", self.calls)
        self.command("check", version="0.1.0")
        self.assertIn(updater.OFFICIAL_API + "tags/v0.1.0", self.calls)
        self.assertNotIn(self.prefix + updater.PRODUCT + "-0.1.0.zip", self.calls)
        self.assertFalse(self.fixture.target.exists())
        self.assertFalse(self.fixture.state.exists())

    def test_zip_metadata_digest_matches_catalog_before_check_or_install_preview(self):
        archive = updater.PRODUCT + "-0.1.0.zip"
        row = next(item for item in self.release["assets"] if item["name"] == archive)
        matching = "sha256:" + sha256(self.payloads[self.prefix + archive]).hexdigest()
        for version in [None, "0.1.0"]:
            for action in ["check", "install"]:
                for value in [matching, "sha256:" + "0" * 64, None]:
                    with self.subTest(version=version, action=action, digest=value is None):
                        row["digest"] = value
                        self.calls.clear()
                        if value not in [matching, None]:
                            self.assertIn("metadata digest conflicts", self.command(action, version=version, expected=1))
                        else:
                            self.assertEqual(self.command(action, version=version)["target_version"], "0.1.0")
                        self.assertNotIn(self.prefix + archive, self.calls)
                        self.assertFalse(self.fixture.target.exists())
                        self.assertFalse(self.fixture.state.exists())
        del row["digest"]
        self.assertEqual(self.command("check")["target_version"], "0.1.0")

    def test_drafts_prereleases_invalid_and_wrong_tags_rejected(self):
        original = copy.deepcopy(self.release)
        for changes in [{"draft": True}, {"prerelease": True}, {"tag_name": "v0.1.0-beta"}, {"published_at": None}, {"tag_name": 1}, {"tag_name": "v0.2.0"}]:
            self.release = dict(original, **changes)
            with self.subTest(changes=changes), self.assertRaises(updater.UpdateError): updater.GitHubReleaseSource().select("0.1.0")

    def test_assets_are_exactly_bound_to_release_repository_names_and_sizes(self):
        original = copy.deepcopy(self.release)
        for field, value in [("browser_download_url", "https://github.com/other/repo/releases/download/v0.1.0/catalog.json"),
                             ("name", "../catalog.json"), ("name", ["catalog.json"]), ("size", updater.MAX_BYTES + 1), ("state", "new")]:
            self.release = copy.deepcopy(original); self.release["assets"][0][field] = value
            with self.subTest(field=field), self.assertRaises(updater.UpdateError): updater.GitHubReleaseSource().select(None)
        self.release = copy.deepcopy(original); self.release["assets"].append(self.release["assets"][0])
        with self.assertRaises(updater.UpdateError): updater.GitHubReleaseSource().select(None)

    def test_catalog_checksum_and_body_sizes_must_match(self):
        for name in ["catalog.json", "SHA256SUMS.txt"]:
            original = self.payloads[self.prefix + name]
            self.payloads[self.prefix + name] = original + b"x"
            with self.subTest(name=name), self.assertRaises(updater.UpdateError): updater.GitHubReleaseSource().select(None)
            self.payloads[self.prefix + name] = original
        catalog = json.loads(self.payloads[self.prefix + "catalog.json"])
        catalog["releases"]["0.1.0"]["size"] += 1
        raw = updater.json_bytes(catalog); self.payloads[self.prefix + "catalog.json"] = raw
        for row in self.release["assets"]:
            if row["name"] == "catalog.json": row["size"] = len(raw)
        with self.assertRaises(updater.UpdateError): updater.GitHubReleaseSource().select(None)

    def test_unapproved_redirects_are_refused_before_opening_destination(self):
        for destination in ["http://release-assets.githubusercontent.com/github-production-release-asset/a", "https://evil.invalid/a",
                            "https://release-assets.githubusercontent.com.evil.invalid/a", "https://user@github.com/a", "https://github.com/other/repo/a",
                            "https://release-assets.githubusercontent.com:444/github-production-release-asset/a", "https://objects.githubusercontent.com/unrelated/a"]:
            self.redirects[self.prefix + "catalog.json"] = destination
            with self.subTest(destination=destination), self.assertRaises(updater.UpdateError): updater.GitHubReleaseSource().select(None)
            self.assertNotIn(destination, self.calls)

    def test_redirect_loop_and_hop_limit(self):
        start = self.prefix + "catalog.json"
        self.redirects[start] = start
        with self.assertRaisesRegex(updater.UpdateError, "loop"): updater.GitHubReleaseSource().select(None)
        chain = [start] + ["https://release-assets.githubusercontent.com/github-production-release-asset/%s?signature=synthetic" % i for i in range(7)]
        self.redirects = dict(zip(chain, chain[1:]))
        with self.assertRaisesRegex(updater.UpdateError, "limit"): updater.GitHubReleaseSource().select(None)

    def test_valid_cdn_redirect_and_corrupted_zip_rejection(self):
        for name in list(self.payloads):
            final = "https://release-assets.githubusercontent.com/github-production-release-asset/fixture/" + name.rsplit("/", 1)[1] + "?signature=synthetic"
            self.payloads[final] = self.payloads[name]; self.redirects[name] = final
        source = updater.GitHubReleaseSource(); version, asset, digest = source.select(None)
        output = self.fixture.root / "download.zip"
        source.download(asset, digest, output)
        self.assertEqual(updater.sha256(output), digest)
        output.unlink()
        key = self.redirects[self.prefix + asset]
        self.payloads[key] = b"x" * len(self.payloads[key])
        with self.assertRaises(updater.UpdateError): source.download(asset, digest, output)
        self.assertFalse(output.exists())

    def test_official_install_adopt_upgrade_rollback_preserves_external_preferences(self):
        preference = self.fixture.root / "preferences.json"; preference.write_bytes(b'{"keep":true}')
        self.command("install", apply=True, version="0.1.0")
        self.assertEqual(self.command("check")["status"], "up_to_date")
        self.command("install", apply=True, expected=1)
        self.fixture.publish("0.2.0"); self.configure("0.2.0")
        self.command("upgrade", apply=True)
        self.assertEqual(updater.identity(self.fixture.target)["version"], "0.2.0")
        self.command("rollback", apply=True)
        self.assertEqual(updater.identity(self.fixture.target)["version"], "0.1.0")
        self.assertEqual(preference.read_bytes(), b'{"keep":true}')
        other = self.fixture.parent / "manual"; other.mkdir()
        self.fixture.target = other / updater.PRODUCT
        self.fixture.state = other / ("." + updater.PRODUCT + "-updates")
        self.configure("0.1.0")
        updater.unpack(self.fixture.feed / "fixture-0.1.0.zip", self.fixture.target, "0.1.0", "release")
        self.assertEqual(self.command("adopt", apply=True)["status"], "adopted")

    def test_offline_check_leaves_installation_and_state_absent(self):
        with patch.object(updater, "build_opener", return_value=SimpleNamespace(open=lambda *a, **kw: (_ for _ in ()).throw(OSError("synthetic offline")))):
            self.assertIn("unavailable", self.command("check", expected=1))
        self.assertFalse(self.fixture.target.exists()); self.assertFalse(self.fixture.state.exists())

    def test_generic_https_sources_still_reject_redirects(self):
        with self.assertRaises(HTTPError):
            updater.NoRedirect().redirect_request(SimpleNamespace(full_url="https://example.invalid/catalog.json"), io.BytesIO(), 302, "redirect", {}, "https://example.invalid/new.json")


if __name__ == "__main__":
    unittest.main()
