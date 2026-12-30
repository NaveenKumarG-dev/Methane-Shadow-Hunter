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
