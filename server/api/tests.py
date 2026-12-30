"""Boundary tests deliberately require no live database or service credentials."""
from unittest.mock import patch

from django.conf import settings
from django.core.management import call_command, CommandError
from django.test import SimpleTestCase, override_settings


@override_settings(ALLOWED_HOSTS=["testserver"])
class ServiceHoldTests(SimpleTestCase):
    def test_all_http_surfaces_unavailable_without_side_effects(self):
        paths = [
            "admin/", "api/", "api/auth/login/", "api/auth/register/",
            "api/pipeline/trigger/", "api/pipeline-runs/1/results/",
            "api/reports/1/", "api/geojson/attributions/", "api/dashboard/trend/",
            "api/heatmap/fallback/", "api/gee/company-analysis/", "api/inversions/accuracy/",
            "api/dashboard/summary/", "reports/example.md", "api/new-route/",
        ]
        paths += ["api/" + resource + "/" for resource in (
            "facilities", "hotspots", "detected-hotspots", "plumes", "attributions",
            "inversions", "tasking-requests", "reports", "pipeline-runs",
        )]
        with (
            self.assertLogs("django.request", level="ERROR"),
            patch("threading.Thread.start") as enqueue,
            patch("requests.sessions.Session.send") as send,
        ):
            for path in paths:
                for method in ("get", "post", "put", "patch", "delete"):
                    with self.subTest(path=path, method=method):
                        response = getattr(self.client, method)("/" + path, secure=True)
                        self.assertEqual(response.status_code, 503)
                        self.assertEqual(response.json()["status"], "unavailable")
                        self.assertEqual(response.json()["reports"], [])
                        self.assertIsNone(response.json()["independent_rate"])
                        self.assertEqual(response["Cache-Control"], "no-store")
            enqueue.assert_not_called()
            send.assert_not_called()

    def test_no_shared_database_or_refresh(self):
        self.assertEqual(settings.DATABASES["default"]["ENGINE"], "django.db.backends.dummy")
        with patch("requests.sessions.Session.send") as send:
            for command in ("seed_data", "seed_industries"):
                for clear in (False, True):
                    with self.assertRaisesMessage(CommandError, "suspended"):
                        call_command(command, clear=clear)
            send.assert_not_called()
