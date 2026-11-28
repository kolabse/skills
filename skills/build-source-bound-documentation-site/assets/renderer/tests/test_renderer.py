import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from site_config import resolve_link, select_documents
from validate_output import validate_output
from verify_package import check_destination, unpack


class AudienceTests(unittest.TestCase):
    def setUp(self):
        self.config = {"docs_root": "team/справка", "audience": "public", "public_paths": ["README.md"]}
        self.revision = "a" * 40
        self.tracked = {
            "team/справка/README.md": ("100644", "abc"),
            "team/справка/internal.md": ("100644", "def"),
            "team/справка/link.md": ("120000", "cab"),
            "app/data file.json": ("100644", "dba"),
        }

    def test_public_input_contains_only_approved_blobs(self):
        selected = select_documents(self.config, self.tracked)
        self.assertEqual({"README.md": "abc"}, selected)
        for blocked in ("internal.md", "link.md", "../../app/data%20file.json", "../../../outside"):
            with self.subTest(blocked=blocked), self.assertRaises(ValueError):
                resolve_link(self.config, self.revision, self.tracked, selected, "README.md", blocked)

    def test_missing_public_paths_fail_closed(self):
        self.config["public_paths"] = []
        with self.assertRaises(ValueError):
            select_documents(self.config, self.tracked)
        self.config["public_paths"] = ["README.md", "link.md"]
        with self.assertRaises(ValueError):
            select_documents(self.config, self.tracked)

    def test_approved_source_link_is_encoded_and_commit_bound(self):
        self.config.update(source_url="https://github.com/example/source", source_paths=["app/data file.json"])
        link = resolve_link(self.config, self.revision, self.tracked, {"README.md"},
                            "README.md", "../../app/data%20file.json#L1")
        self.assertEqual(f"https://github.com/example/source/blob/{self.revision}/app/data%20file.json#L1", link)

    def test_output_checks_nested_links_and_fragments(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "index.html").write_text('<a href="#intro">Start</a>', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Broken output anchor"):
                validate_output(root)
            (root / "index.html").write_text('<h1 id="intro">Start</h1>', encoding="utf-8")
            self.assertEqual([root / "index.html"], validate_output(root))


    def test_output_rejects_sensitive_text_and_unlisted_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = root / "index.html"
            page.write_text("-----BEGIN " + "PRIVATE KEY-----", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Potential secret"):
                validate_output(root)
            page.write_text("<h1>Public</h1>", encoding="utf-8")
            (root / "config.json").write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Forbidden output type"):
                validate_output(root)


class PublicationTests(unittest.TestCase):
    def test_archive_tamper_and_wrong_run_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = {"source_sha": "a" * 40, "pipeline_id": "22", "audience": "public",
                        "files": {"index.html": hashlib.sha256(b"original").hexdigest()}}
            package = root / "site.tar.gz"
            with tarfile.open(package, "w:gz") as archive:
                for name, data in (("index.html", b"changed"), ("build-manifest.json", json.dumps(manifest).encode())):
                    info = tarfile.TarInfo(name)
                    info.size = len(data)
                    archive.addfile(info, io.BytesIO(data))
            with patch.dict(os.environ, GITHUB_SHA="a" * 40, GITHUB_RUN_ID="22"):
                with self.assertRaisesRegex(ValueError, "checksum"):
                    unpack(package, root / "bad-content")
                self.assertFalse((root / "bad-content").exists())
            with patch.dict(os.environ, GITHUB_SHA="a" * 40, GITHUB_RUN_ID="23"):
                with self.assertRaisesRegex(ValueError, "another revision or pipeline"):
                    unpack(package, root / "bad-run")

    def test_destination_must_be_disposable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def git(*args):
                subprocess.run(["git", "-C", str(root), "-c", "user.name=Test",
                                "-c", "user.email=test@example.invalid", *args],
                               check=True, stdout=subprocess.DEVNULL)
            git("init", "-q")
            (root / ".nojekyll").touch()
            git("add", ".")
            git("commit", "-qm", "Initialize Pages")
            check_destination(root)
            (root / "README.md").write_text("Consumer-owned", encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "Add unrelated content")
            with self.assertRaisesRegex(ValueError, "outside"):
                check_destination(root)


if __name__ == "__main__":
    unittest.main()
