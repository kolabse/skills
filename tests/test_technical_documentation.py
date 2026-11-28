"""Regression cases from the synthetic documentation handover."""
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/maintain-technical-documentation/scripts/check_docs.py"
SPEC = importlib.util.spec_from_file_location("check_docs", SCRIPT)
docs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(docs)


class DocumentationChecks(unittest.TestCase):
    def test_preserve_bytes_through_editorial_changes(self):
        with TemporaryDirectory() as folder:
            before, after = (Path(folder) / name for name in ("before", "after"))
            fence = b"```sh\r\npython app/show_delivery.py\r\n```\r\n"
            before.write_bytes(b"Old\n" + fence)
            after.write_bytes(b"New\n" + fence)
            self.assertEqual(docs.main(["commands", str(before), str(after)]), 0)
            for changed in (fence.replace(b"python", b"   python"), fence.replace(b"\r\n", b"\n"),
                            fence * 2, b""):
                after.write_bytes(changed)
                self.assertEqual(docs.main(["commands", str(before), str(after)]), 1)

    def test_nested_example_fences_and_mermaid(self):
        data = b"````md\n```sh\na\n```\n````\n~~~mermaid\nA-->B\n~~~\n~~~bash\nb\n~~~\n"
        self.assertEqual(docs.commands(data), [b"~~~bash\nb\n~~~\n"])
        with self.assertRaises(ValueError):
            docs.commands(b"```sh\na")

    def test_only_one_matching_contract_statement(self):
        c = {"max_attempts": 4}
        rule = ["Total attempts: {max_attempts}"]
        docs.check_facts(c, "Total attempts: 4", rule)
        for text in ("Total attempts: 14", "Retries: 4", "Total attempts: 4\nTotal attempts: 2"):
            with self.assertRaises(ValueError):
                docs.check_facts(c, text, rule)
        with self.assertRaises(ValueError):
            docs.check_facts({}, "Total attempts: 4", rule)

    def test_contract_regression_in_register_row(self):
        contract = {"connection_id": "ORDERS-02", "max_attempts": 4, "on_exhaustion": "orders.dead"}
        rules = ["Delivery | {connection_id} | {max_attempts} total attempts | {on_exhaustion}"]
        current = "Delivery | ORDERS-02 | 4 total attempts | orders.dead"
        docs.check_facts(contract, current, rules)
        for outdated in ("ORDERS-OLD", "4 retries", "alert"):
            with self.subTest(outdated=outdated), self.assertRaises(ValueError):
                old = current.replace("ORDERS-02", outdated) if outdated == "ORDERS-OLD" else (
                    current.replace("4 total attempts", outdated) if outdated == "4 retries"
                    else current.replace("orders.dead", outdated))
                docs.check_facts(contract, old, rules)
