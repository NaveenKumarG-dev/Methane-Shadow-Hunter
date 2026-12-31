import logging
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from django.test import SimpleTestCase

from server.diagnostics import SafeFormatter
from src.runtime import Runtime


class DiagnosticTests(SimpleTestCase):
    def test_offline_boundary_does_not_trust_forwarded_https(self):
        response = self.client.get("/api/", HTTP_X_FORWARDED_PROTO="https")
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "https://testserver/api/")
        with self.assertLogs("django.request", level="ERROR"):
            secure = self.client.get("/api/", secure=True, HTTP_ORIGIN="https://testserver")
        self.assertEqual(secure.status_code, 503)
        self.assertEqual(secure["Cache-Control"], "no-store")

    def test_cold_profile_and_invalid_settings(self):
        self.assertTrue(Runtime.from_env({}).secret_key)
        self.assertNotIn("CANARY", repr(Runtime.from_env({"DJANGO_SECRET_KEY": "CANARY"})))
        for invalid in ({"METHANE_PROFILE": "live"}, {"DRF_PAGE_SIZE": "0"},
                        {"DRF_PAGE_SIZE": "500"}, {"DRF_PAGE_SIZE": "nan"}):
            with self.assertRaises(ValueError):
                Runtime.from_env(invalid)

    def test_no_user_controlled_log_fields_or_traceback(self):
        request_id = uuid4()
        for name in ("auth", "catalog", "sms", "model"):
            record = logging.LogRecord(name, logging.ERROR, "", 1, "CANARY %s",
                                       ("CANARY",), (ValueError, ValueError("CANARY"), None))
            record.request = SimpleNamespace(request_id=request_id)
            self.assertEqual(SafeFormatter().format(record),
                             f"event=service severity=40 request={request_id.hex}")

    def test_no_run_exception_or_untrusted_request_id(self):
        from api.models import PipelineRun
        from api.serializers import PipelineRunSerializer

        record = PipelineRun(error_message="CANARY")
        self.assertNotIn("error_message", PipelineRunSerializer(record).data)
        with self.assertLogs("django.request", level="ERROR"):
            response = self.client.get("/api/?data=CANARY", secure=True,
                                       HTTP_X_REQUEST_ID="CANARY", HTTP_ORIGIN="https://invalid.test")
        self.assertRegex(response["X-Request-ID"], "^[0-9a-f]{32}$")
        self.assertNotIn("Access-Control-Allow-Origin", response)
        self.assertNotIn(b"CANARY", response.content)

    def test_no_interactive_earth_engine(self):
        from api import gee_service
        from src.data.sentinel5p import Sentinel5PClient
        from src.containment import AcquisitionUnavailable

        with patch("ee.Authenticate") as prompt, patch("ee.Initialize") as init:
            for action in (gee_service.get_heatmap_points, Sentinel5PClient(".").initialize_gee):
                with self.assertRaises(AcquisitionUnavailable):
                    action()
            prompt.assert_not_called()
            init.assert_not_called()
