"""Exercise the installed receipt checker against the paired handover packages."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/assess_project_documentation_package"
CHECKER = ROOT / "skills/assess-project-documentation-package/scripts/check_restore_receipt.py"
SCOPE = "app/redelivery.json"
SOURCE = "backup/redelivery.json"
COMMAND = "python app/show_delivery.py"
RECEIPT = "evidence/restore-receipt.json"


def check(package, receipt=RECEIPT):
    run = subprocess.run(
        [sys.executable, str(CHECKER), str(package), "--scope", SCOPE, "--source", SOURCE,
         "--command", COMMAND, "--receipt", receipt],
        capture_output=True, text=True, check=False,
    )
    if run.returncode not in (0, 1):
        raise AssertionError(run.stderr)
    return run.returncode, json.loads(run.stdout)


class RestoreReceiptTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.package = self.directory / "packet"
        shutil.copytree(FIXTURE / "packet", self.package)
        self.receipt = json.loads((FIXTURE / "restore-receipt.json").read_text(encoding="utf-8"))

    def test_only_added_receipt_changes_file_restore_evidence(self):
        self.assertEqual(check(self.package), (1, {
            "scope": SCOPE, "receipt": RECEIPT, "status": "missing",
        }))

        # Repeat the pilot's local recovery in an empty directory. Only the trusted
        # fixture reader is executed, independently of any command in the receipt.
        isolated = self.directory / "isolated"
        (isolated / "app").mkdir(parents=True)
        shutil.copyfile(self.package / SOURCE, isolated / SCOPE)
        shutil.copyfile(self.package / "app/show_delivery.py", isolated / "app/show_delivery.py")
        run = subprocess.run([sys.executable, "app/show_delivery.py"], cwd=isolated,
                             text=True, encoding="utf-8", capture_output=True, check=False)
        digest = hashlib.sha256((isolated / SCOPE).read_bytes()).hexdigest()
        self.assertEqual(self.receipt["restored_sha256"], digest)
        self.assertEqual(run.returncode, 0)
        self.assertEqual(run.stdout, (self.package / "evidence/config-inspection.txt").read_text(encoding="utf-8"))

        shutil.copyfile(FIXTURE / "restore-receipt.json", self.package / RECEIPT)
        self.assertEqual(check(self.package), (0, {
            "scope": SCOPE, "receipt": RECEIPT, "status": "recorded",
            "source": SOURCE, "environment": "isolated temporary directory",
            "restored_sha256": digest, "command": COMMAND,
        }))

    def test_incomplete_or_unrelated_record_cannot_confirm_restore(self):
        for field, value in (
            ("scope", "app/other.json"), ("source", SCOPE), ("environment", ""),
            ("restored_sha256", "0" * 64), ("hash_matches_source", False),
            ("command", "echo OK"), ("exit_code", 9), ("exit_code", False),
            ("output_matches_reference", False), ("output_matches_reference", 1),
        ):
            with self.subTest(field=field, value=value):
                (self.package / RECEIPT).write_text(json.dumps({**self.receipt, field: value}), encoding="utf-8")
                code, result = check(self.package)
                self.assertEqual((code, result["status"]), (1, "invalid"))

    def test_reject_changed_bytes_or_outside_evidence(self):
        shutil.copyfile(FIXTURE / "restore-receipt.json", self.package / RECEIPT)
        for path in (SCOPE, SOURCE):
            original = (self.package / path).read_bytes()
            (self.package / path).write_bytes(original.replace(b"\r\n", b"\n"))
            self.assertEqual(check(self.package)[1]["status"], "invalid")
            (self.package / path).write_bytes(original)
        shutil.copyfile(self.package / RECEIPT, self.directory / "external.json")
        self.assertEqual(check(self.package, "../external.json")[1]["status"], "invalid")
