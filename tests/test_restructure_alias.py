"""Check alias generation against a built site through the public CLI."""

from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (Path(__file__).resolve().parents[1] / "skills" / "restructure-project-documentation"
          / "scripts" / "write_alias.py")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs))


class AliasTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.site = Path(directory.name) / "site"
        self.target = self.site / "operations" / "queue-handover.html"
        self.target.parent.mkdir(parents=True)
        self.target.write_text('<h2 id="review-pending-retries">Pending retries</h2>', encoding="utf-8")

    def run_cli(self, old="retries.html", new="operations/queue-handover.html",
                old_id="check-queued-retries", new_id="review-pending-retries", success=True):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(SCRIPT), "--site-dir", str(self.site),
             "--old-page", old, "--new-page", new, "--old-id", old_id, "--new-id", new_id],
            capture_output=True, text=True, encoding="utf-8", timeout=10,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
        return result

    def test_nested_alias_and_repeated_run_preserve_files(self):
        old = "history/2025/retries.html"
        target_before = self.target.read_bytes()
        self.run_cli(old=old)
        alias = self.site / old
        before = alias.stat().st_mtime_ns, alias.read_bytes()
        links = Links()
        links.feed(before[1].decode("utf-8"))
        self.assertEqual(links.links[0]["href"], "../../operations/queue-handover.html#review-pending-retries")
        self.run_cli(old=old)
        self.assertEqual(before, (alias.stat().st_mtime_ns, alias.read_bytes()))
        self.assertEqual(target_before, self.target.read_bytes())

    def test_url_encoding_and_html_escaping(self):
        target = "operations/résumé & 100%.html"
        (self.site / target).write_text('<h2 id="été&amp;fin">Title</h2>', encoding="utf-8")
        self.run_cli(new=target, old_id='ancien"&amp;', new_id="été&fin")
        links = Links()
        links.feed((self.site / "retries.html").read_text(encoding="utf-8"))
        self.assertEqual(links.links[0]["href"], "operations/r%C3%A9sum%C3%A9%20%26%20100%25.html#%C3%A9t%C3%A9%26fin")
        self.assertEqual(links.links[0]["data-old-id"], 'ancien"&amp;')

    def test_missing_nonheading_and_duplicate_ids_do_not_create_alias(self):
        heading = '<h2 id="review-pending-retries">Title</h2>'
        other = '<p id="review-pending-retries">Text</p>'
        for html in ("<h1>Title</h1>", other, heading + other, heading + heading):
            with self.subTest(html=html):
                self.target.write_text(html, encoding="utf-8")
                self.assertIn("expected one unique heading", self.run_cli(success=False).stderr)
                self.assertFalse((self.site / "retries.html").exists())

    def test_canonical_and_unrelated_files_are_preserved(self):
        alias = self.site / "retries.html"
        alias.write_bytes(b"unrelated")
        self.assertIn("different content", self.run_cli(success=False).stderr)
        self.assertEqual(b"unrelated", alias.read_bytes())
        self.assertIn("must be different", self.run_cli(old="operations/queue-handover.html", success=False).stderr)

    def test_outside_paths_rejected(self):
        for name in ("../outside.html", "/outside.html", "nested/../../outside.html", r"C:\outside.html"):
            with self.subTest(name=name):
                self.assertIn("site-relative", self.run_cli(old=name, success=False).stderr)
        self.assertFalse((self.site.parent / "outside.html").exists())


if __name__ == "__main__":
    unittest.main()
