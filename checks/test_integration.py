"""Exercise the real ORM on a short-lived database with only synthetic rows."""
from django.db import connection
from django.test import TestCase

from api.models import PipelineRun


class DatabaseTests(TestCase):
    def test_empty_history_round_trip(self):
        self.assertIn(connection.vendor, {"sqlite", "mysql"})
        self.assertFalse(PipelineRun.objects.exists())
        run = PipelineRun.objects.create(mode="demo")
        self.assertEqual(PipelineRun.objects.get(pk=run.pk).status, "pending")
