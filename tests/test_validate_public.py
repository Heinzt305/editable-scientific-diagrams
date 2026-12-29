"""Regressions for public source, gallery rights, and install ZIP validation."""

from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_public as public


def overlay(name, change):
    target = ROOT / name
    read_text = Path.read_text

    def read(path, *args, **kwargs):
        text = read_text(path, *args, **kwargs)
        return change(text) if path == target else text

    return patch.object(Path, "read_text", read)


class PublicSourceChecks(unittest.TestCase):
    def test_rejects_python_data_drive_and_unc_in_source_and_package(self):
        backslash = chr(92)
        samples = (
            "Q:" + "/render-cache/job",
            backslash * 2 + backslash.join(("render-host", "work-share", "job")),
            backslash * 2 + backslash.join(("?", "UNC", "render-host", "work-share", "job")),
        )
        name = "scripts/check_environment.py"
        with TemporaryDirectory() as temp:
            source = Path(temp) / public.PRODUCT
            shutil.copytree(ROOT, source)
            path = source / name
            original = path.read_text(encoding="utf-8")
            self.assertIn(name, public.install_files(source))
            for value in samples:
                with self.subTest(path=value):
                    path.write_text(f"{original}\nJOB_DATA = {value!r}\n", encoding="utf-8")
                    for check in (public.validate_skill, public.validate_package):
                        with self.subTest(check=check.__name__), self.assertRaisesRegex(
                            public.UpdateError, f"Machine path or credential pattern in {name}"
                        ):
                            check(source)

    def test_python_path_exceptions_are_specific_to_file_and_value(self):
        relative = "scripts/check_environment.py"
        system_path, = public.PYTHON_PATH_EXCEPTIONS[relative]
        self.assertFalse(public.has_machine_path(relative, f"ROOT = {system_path!r}"))
        self.assertTrue(public.has_machine_path("scripts/export_drawio.py", f"ROOT = {system_path!r}"))
        unrelated = system_path + chr(92) + "figure-lab"
        self.assertTrue(public.has_machine_path(relative, f"ROOT = {unrelated!r}"))
        report = public.validate_skill(ROOT)
        self.assertGreater(report["source_files"], 0)

    def test_titled_links_are_checked_in_source_and_package(self):
        valid = '[Install](install.md#verify-the-installation "Install here")'
        pairs = (
            (valid, None),
            ("[Install](absent.md#verify-the-installation 'Install here')", "Invalid installation resource link"),
            ("[Install](<install.md#missing-heading> (Install here))", "Broken anchor"),
        )
        checks = (public.validate_skill, public.validate_package)
        baseline = {check: check(ROOT)["local_links"] for check in checks}
        with TemporaryDirectory() as temp:
            source = Path(temp) / public.PRODUCT
            shutil.copytree(ROOT, source)
            doc = source / "docs/upgrade.md"
            original = doc.read_text(encoding="utf-8")
            for link, error in pairs:
                doc.write_text(f"{original}\n\n{link}\n", encoding="utf-8")
                for check in checks:
                    with self.subTest(link=link, check=check.__name__):
                        if error:
                            with self.assertRaisesRegex(public.UpdateError, error):
                                check(source)
                        else:
                            self.assertEqual(check(source)["local_links"], baseline[check] + 1)


class GalleryRightsChecks(unittest.TestCase):
    def test_reviewed_explicit_and_inherited_cases_pass(self):
        report = public.validate_gallery(ROOT)
        self.assertEqual(report["cases"], 8)
        case = ROOT / "assets/examples/shared-calibration/case.md"
        self.assertNotIn("../../../LICENSE", case.read_text(encoding="utf-8"))

    def test_case_declaration_missing_conflicting_or_replaced_with_unrelated_original(self):
        name = "assets/examples/a100-resource-hierarchy/case.md"
        grant = public.CASE_PROVENANCE["a100-resource-hierarchy"]
        for replacement in (
            "",
            "Rights and permission pending.",
            "Original layout guide.",
            grant + " All rights reserved.",
        ):
            with self.subTest(replacement=replacement), overlay(name, lambda text: text.replace(grant, replacement)):
                with self.assertRaisesRegex(public.UpdateError, "rights declaration .*a100-resource-hierarchy"):
                    public.validate_gallery(ROOT)

    def test_index_grant_cannot_be_replaced_by_a_license_link_without_permission(self):
        name = "assets/examples/index.md"
        original = ("These eight original diagrams illustrate reusable visual expression choices "
                    "and share the [repository license](../../LICENSE).")
        new = "These diagrams require separate permission. See the [repository license](../../LICENSE)."
        self.assertIn(original, (ROOT / name).read_text(encoding="utf-8"))
        with overlay(name, lambda text: text.replace(original, new, 1)):
            with self.assertRaisesRegex(public.UpdateError, "rights declaration .*index.md"):
                public.validate_gallery(ROOT)

    def test_inherited_case_cannot_add_different_usage_terms(self):
        name = "assets/examples/shared-calibration/case.md"
        for restriction in ("Reuse requires prior written permission.", "Non-commercial use only."):
            with self.subTest(restriction=restriction), overlay(name, lambda text: text + f"\n\n{restriction}\n"):
                with self.assertRaisesRegex(public.UpdateError, "rights declaration .*shared-calibration"):
                    public.validate_gallery(ROOT)

    def test_additional_gallery_terms_are_rejected_in_source_gallery_and_install_zip(self):
        name = "assets/examples/shared-calibration/case.md"
        paragraph = public.CASE_PROVENANCE["shared-calibration"]
        first, rest = paragraph.split(". ", 1)
        modified_paragraph = f"{first}. Non-commercial use only. {rest}"
        with TemporaryDirectory() as temp:
            source = Path(temp) / public.PRODUCT
            shutil.copytree(ROOT, source)
            case = source / name
            original = case.read_text(encoding="utf-8")
            self.assertIn(paragraph, original)
            case.write_text(original.replace(paragraph, modified_paragraph, 1), encoding="utf-8")
            for check in (public.validate_skill, public.validate_gallery, public.validate_package):
                with self.subTest(file=name, check=check.__name__), self.assertRaisesRegex(
                    public.UpdateError, "rights declaration .*shared-calibration"
                ):
                    check(source)
            case.write_text(original, encoding="utf-8")

            notice = source / "NOTICE.md"
            text = notice.read_text(encoding="utf-8")
            notice.write_text(
                text + "\n\nThe starter examples require separate permission for redistribution.\n",
                encoding="utf-8",
            )
            for check in (public.validate_skill, public.validate_gallery, public.validate_package):
                with self.subTest(file="NOTICE.md", check=check.__name__), self.assertRaisesRegex(
                    public.UpdateError, r"starter gallery attribution in NOTICE\.md"
                ):
                    check(source)

    def test_unrelated_third_party_attribution_keeps_its_own_terms(self):
        addition = "\n\nThe separately consulted Design Addendum is attributed to Example Studio under the MIT license.\n"
        with overlay("NOTICE.md", lambda text: text + addition):
            self.assertEqual(public.validate_gallery(ROOT)["cases"], 8)
            self.assertGreater(public.validate_skill(ROOT)["source_files"], 0)
