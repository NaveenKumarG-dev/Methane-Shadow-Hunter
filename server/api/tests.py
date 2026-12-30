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

    def test_stale_worker_and_retries_are_inert(self):
        from api import sms_alerts, views

        with (
            patch("twilio.rest.Client") as client,
            patch("time.sleep") as retry,
            patch("api.views.PipelineRun.objects.get") as history,
        ):
            for mode in ("live", "demo", "demo", "invalid"):
                result = views._run_pipeline_background(1, mode, True)
                self.assertEqual(result["status"], "unavailable")
                self.assertFalse(result["policy"]["notifications"])
                self.assertFalse(result["policy"]["persistence"])
                self.assertFalse(sms_alerts._send_sms("fixture"))
                self.assertFalse(sms_alerts.send_detection_alert(object()))
                self.assertFalse(sms_alerts.send_pipeline_summary(None, {}))
                self.assertEqual(sms_alerts.send_detections_batch([object()] * 20)["suppressed"], 20)
            client.assert_not_called()
            retry.assert_not_called()
            history.assert_not_called()

    def test_replay_cannot_publish_trends_or_fallback_concentrations(self):
        from api import views
        from rest_framework.test import APIRequestFactory

        for _ in range(3):
            for view in (views.DashboardSummaryView(), views.DashboardTrendView()):
                self.assertEqual(view.get(None).status_code, 503)
            result = views.heatmap_fallback(APIRequestFactory().get("/"))
            self.assertEqual(result.status_code, 503)
            self.assertNotIn("points", result.data)
            self.assertNotIn("stats", result.data)
