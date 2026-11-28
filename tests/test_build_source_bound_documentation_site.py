import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/build-source-bound-documentation-site"
SCRIPT = SKILL / "scripts/configure_site.py"
WORKFLOW = Path(".github/workflows/documentation-site.yml")
SITE = Path(".docs-site")


class ConfigureSiteTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.project = self.directory / "consumer"
        self.project.mkdir()
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)
        docs = self.project / "docs"
        docs.mkdir()
        (docs / "index.md").write_text("# Documentation\n", encoding="utf-8")
        (docs / "internal.md").write_text("# Internal\n", encoding="utf-8")

    def run_setup(self, *arguments, success=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--project", str(self.project), *arguments],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def config(self):
        return json.loads((self.project / SITE / "config.json").read_text(encoding="utf-8"))

    def workflow(self):
        return (self.project / WORKFLOW).read_text(encoding="utf-8")

    def test_preview_apply_and_check_preserve_existing_consumer_ci(self):
        existing = self.project / ".github/workflows/build.yml"
        existing.parent.mkdir(parents=True)
        existing.write_bytes(b"name: Consumer CI\r\n")
        self.run_setup()
        self.run_setup("--check", success=False)
        self.assertFalse((self.project / SITE).exists())
        self.assertFalse((self.project / WORKFLOW).exists())
        self.run_setup("--apply")
        self.run_setup("--check")
        before = (self.project / WORKFLOW).stat().st_mtime_ns
        self.run_setup("--apply")
        self.assertEqual((self.project / WORKFLOW).stat().st_mtime_ns, before)
        self.assertEqual(existing.read_bytes(), b"name: Consumer CI\r\n")
        self.assertEqual(self.config()["audience"], "private")
        self.assertEqual(self.config()["public_paths"], [])
        self.assertIn("actions/upload-artifact@", self.workflow())
        self.assertNotIn("  publish:", self.workflow())
        for filename in ("build_site.py", "verify_package.py"):
            self.assertEqual((self.project / SITE / filename).read_bytes(),
                             (SKILL / "assets/renderer" / filename).read_bytes())

    def test_custom_roots_and_explicit_public_selection(self):
        destination = self.project / "manuals/Руководство команды"
        destination.parent.mkdir()
        (self.project / "docs").rename(destination)
        args = ("--docs-root", destination.relative_to(self.project).as_posix(),
                "--site-title", "Руководство", "--branch", "release/manual",
                "--public-path", "index.md", "--source-url", "https://github.com/example/source",
                "--source-path", "manuals/Руководство команды/index.md")
        self.run_setup(*args, "--apply")
        self.run_setup(*args, "--check")
        config = self.config()
        self.assertEqual(config["docs_root"], "manuals/Руководство команды")
        self.assertEqual(config["site_title"], "Руководство")
        self.assertEqual(config["audience"], "public")
        self.assertEqual(config["public_paths"], ["index.md"])
        self.assertEqual(config["source_paths"], ["manuals/Руководство команды/index.md"])
        self.assertIn("manuals/Руководство команды/**", self.workflow())
        self.assertIn("release/manual", self.workflow())
        self.assertNotIn("  publish:", self.workflow())

    def test_publication_requires_explicit_dedicated_target_and_selection(self):
        subprocess.run(["git", "-C", str(self.project), "remote", "add", "origin",
                        "git@github.com:example/source.git"], check=True)
        for args in (
            ("--pages-repo", "example/site"),
            ("--enable-pages", "--pages-repo", "example/site"),
            ("--enable-pages", "--public-path", "index.md"),
            ("--public-path", "internal.md"),
            ("--enable-pages", "--public-path", "index.md", "--pages-repo", "Example/SOURCE"),
        ):
            with self.subTest(args=args):
                self.run_setup(*args, "--apply", success=False)
                self.assertFalse((self.project / SITE).exists())
        args = ("--enable-pages", "--pages-repo", "example/site", "--public-path", "index.md")
        self.run_setup(*args, "--apply")
        self.run_setup(*args, "--check")
        self.assertEqual(self.config()["pages_url"], "https://example.github.io/site/")
        self.assertIn("  publish:", self.workflow())
        self.assertIn("example/site", self.workflow())
        self.assertNotRegex(self.workflow(), r"@[A-Z_]+@")

    def test_conflict_preflight_preserves_all_files(self):
        workflow = self.project / WORKFLOW
        workflow.parent.mkdir(parents=True)
        workflow.write_bytes(b"name: Team workflow\n")
        self.run_setup("--apply", success=False)
        self.assertFalse((self.project / SITE).exists())
        self.assertEqual(workflow.read_bytes(), b"name: Team workflow\n")

    def test_manual_renderer_edit_is_preserved(self):
        self.run_setup("--apply")
        modified = self.project / SITE / "build_site.py"
        modified.write_bytes(b"# project changes\n")
        (self.project / WORKFLOW).unlink()
        self.run_setup("--check", success=False)
        self.run_setup("--apply", success=False)
        self.assertEqual(modified.read_bytes(), b"# project changes\n")
        self.assertFalse((self.project / WORKFLOW).exists())

    def test_invalid_paths_are_rejected_before_installation(self):
        for args in (
            ("--docs-root", "../consumer/docs"), ("--docs-root", ".git"),
            ("--docs-root", "docs/./"), ("--public-path", "../index.md"),
            ("--public-path", "C:/index.md"), ("--public-path", "docs\\index.md"),
            ("--public-path", "index.md", "--public-path", "missing.md"),
            ("--source-url", "https://user:token@example.org/repo"),
        ):
            with self.subTest(args=args):
                self.run_setup(*args, "--apply", success=False)
                self.assertFalse((self.project / SITE).exists())

    def test_linked_output_directory_is_rejected_before_any_write(self):
        outside = self.directory / "outside"
        outside.mkdir()
        link = self.project / ".github"
        try:
            link.symlink_to(outside, target_is_directory=True)
        except OSError as exc:
            if sys.platform != "win32":
                self.skipTest(f"Directory symlinks unavailable: {exc}")
            # A directory junction exercises the same boundary without symlink privileges.
            import _winapi
            _winapi.CreateJunction(str(outside), str(link))
        self.run_setup("--apply", success=False)
        self.assertEqual(list(outside.iterdir()), [])
        self.assertFalse((self.project / SITE).exists())


if __name__ == "__main__":
    unittest.main()
