"""Exercise the real ORM on a short-lived database with only synthetic rows."""
from django.db import connection
from django.test import TestCase

from api.models import PipelineRun


class DatabaseTests(TestCase):
    def test_referenced_history_is_protected(self):
        from django.db.models.deletion import ProtectedError
        from api.models import TaskingRequest
        run = PipelineRun.objects.create(mode="demo")
        task = TaskingRequest.objects.create(request_id="fixture", pipeline_run=run,
                                            latitude=0, longitude=0)
        with self.assertRaises(ProtectedError):
            run.delete()
        task.refresh_from_db()
        self.assertEqual(task.pipeline_run_id, run.pk)

    def test_no_schema_drift(self):
        from django.core.management import call_command
        call_command("makemigrations", "api", dry_run=True, check_changes=True, verbosity=0)

    def test_empty_history_round_trip(self):
        self.assertIn(connection.vendor, {"sqlite", "mysql"})
        self.assertFalse(PipelineRun.objects.exists())
        run = PipelineRun.objects.create(mode="demo")
        self.assertEqual(PipelineRun.objects.get(pk=run.pk).status, "pending")


class RevisionTests(TestCase):
    def test_interrupt_stale_update_and_restore(self):
        from api.inventory import current_rows, fingerprint, promote, stage
        from api.models import InventoryRevision
        from django.db import transaction

        first = dict(facility_id="a", name="A", operator="Fixture", type="well",
                     latitude="0", longitude="1")
        second = dict(first, facility_id="b")
        original = stage([first])
        promote(original, expected=None)

        def interrupted():
            yield second
            raise OSError("fixture")

        with self.assertRaises(OSError):
            stage(interrupted())
        with self.assertRaises(ValueError):
            stage([second, second])
        self.assertEqual(InventoryRevision.objects.count(), 1)
        replacement = stage([first, second])
        self.assertEqual(replacement, stage([second, first]))
        with self.assertRaises(OSError), transaction.atomic():
            promote(replacement, expected=original)
            raise OSError("fixture")
        self.assertEqual(fingerprint(current_rows()), original)
        promote(replacement, expected=original)
        with self.assertRaises(ValueError):
            promote(original, expected=original)
        self.assertEqual(len(current_rows()), 2)
        promote(original, expected=replacement)
        self.assertEqual(fingerprint(current_rows()), original)
        with self.assertRaises(ValueError):
            InventoryRevision.objects.all().update(rows=[])
        with self.assertRaises(ValueError):
            InventoryRevision.objects.get(pk=original).delete()
