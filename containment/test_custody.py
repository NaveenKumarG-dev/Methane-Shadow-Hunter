"""Synthetic custody checks. Never open an original record or connect to MySQL."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from snapshot import digest
import verify_evidence as evidence


class CustodyTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.original = self.root / "manifest.json"
        self.export = self.root / "export.json"
        self.data = b'{"private": "synthetic"}'
        self.original.write_bytes(self.data)
        config = patch.multiple(evidence, PRIVATE=self.root, PIN=digest(self.data),
                                MANIFEST_BYTES=len(self.data))
        config.start()
        self.addCleanup(config.stop)

    def test_separate_readback_is_only_a_byte_check(self):
        self.export.write_bytes(self.data)
        with redirect_stdout(StringIO()) as out:
            evidence.check_readback(self.export)
        self.assertIn("require owner review", out.getvalue())
        self.assertNotIn("synthetic", out.getvalue())

    def test_capture_itself_cannot_count_as_a_readback(self):
        with self.assertRaisesRegex(RuntimeError, "separate export"):
            evidence.check_readback(self.original)

    def test_truncation_append_and_same_size_change_rejected(self):
        for data in (self.data[:-1], self.data + b" ", self.data.replace(b"private", b"PRIVATE")):
            with self.subTest(length=len(data)), self.assertRaisesRegex(RuntimeError, "mismatch"):
                self.export.write_bytes(data)
                evidence.check_readback(self.export)

    def test_unknown_queue_status_is_redacted_and_fails(self):
        with self.assertRaises(RuntimeError) as error, redirect_stdout(StringIO()) as out:
            evidence.work_counts({"pipeline_runs": [{"status": "private canary"}]})
        self.assertNotIn("canary", str(error.exception) + out.getvalue())

    def test_modes_cannot_be_mistaken_for_database_verification(self):
        import subprocess
        import sys
        result = subprocess.run([sys.executable, "-B", str(Path(evidence.__file__)),
                                 "--compare-local", "--fixtures-only"], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(b"match the pre-change", result.stdout)


class IndependentLedgerTests(TestCase):
    def setUp(self):
        from reconcile import SCHEMA
        from ledger import reconstruct
        self.tables = {name: [] for name in SCHEMA}
        self.tables["pipeline_runs"] = [dict(id=i, status="failed") for i in (1, 2)]
        self.tables["detected_hotspots"] = [
            dict(id=1, hotspot_id="fixture", source_hotspot_id=None, pipeline_run_id=1)]
        self.tables["tasking_requests"] = [
            dict(id=1, request_id="request", hotspot_id=1, pipeline_run_id=2)]
        self.ledger = reconstruct(self.tables)

    def review(self):
        from reconcile import reconcile
        from contextlib import closing
        import sqlite3
        with closing(sqlite3.connect(":memory:")) as db:
            return reconcile(db, self.tables, self.ledger)

    def test_independent_sql_finds_nulls_and_foreign_links(self):
        result = self.review()
        self.assertEqual(result["exceptions"]["tasking_requests"], {"foreign_run": 1})
        self.assertEqual(result["exceptions"]["detected_hotspots"], {"unlinked": 1})
        self.assertEqual(result["eligible"], 0)
        self.ledger["issues"].pop()
        with self.assertRaisesRegex(RuntimeError, "Parent exceptions"):
            self.review()

    def test_reject_wrong_membership_counts_and_duplicates(self):
        import sqlite3
        self.ledger["runs"][0]["linked"]["tasking_requests"] = 1
        with self.assertRaisesRegex(RuntimeError, "Membership count"):
            self.review()
        self.tables["tasking_requests"].append(dict(self.tables["tasking_requests"][0], id=3))
        with self.assertRaises(sqlite3.IntegrityError):
            self.review()
