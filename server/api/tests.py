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
                result = view.get(None)
                self.assertEqual(result.status_code, 503)
                self.assertNotIn("total_emissions", result.data)
                self.assertNotIn("events", result.data)
            result = views.heatmap_fallback(APIRequestFactory().get("/"))
            self.assertEqual(result.status_code, 403)
            self.assertNotIn("points", result.data)
            self.assertNotIn("stats", result.data)


class PipelineHoldTests(SimpleTestCase):
    def test_cli_and_worker_preview_share_stage_outcomes(self):
        from api.views import preview_fixture
        from src.pipeline import MethaneHunterPipeline
        from types import SimpleNamespace

        with patch("src.plume.inversion.PlumeInverter.invert",
                   return_value=SimpleNamespace(converged=True)) as fit:
            cli = MethaneHunterPipeline().run()
            self.assertEqual(cli, preview_fixture())
            self.assertEqual(cli["simulation"]["fixture_rows"], 171)
            for key in ("receptor_x", "receptor_y", "observed_concentrations"):
                self.assertEqual(fit.call_args_list[0].kwargs[key].tolist(),
                                 fit.call_args_list[1].kwargs[key].tolist())
            fit.side_effect = ValueError("private")
            self.assertEqual(MethaneHunterPipeline().run(), preview_fixture())
            self.assertEqual(preview_fixture()["reason"], "simulation_failed")

    def test_policy_parity_and_zero_enrichment_calls(self):
        from api.views import _run_pipeline_background
        from src.pipeline import MethaneHunterPipeline
        import os

        with (
            patch.dict(os.environ, {
                "LLM_PROVIDER": "forbidden",
                "GEMINI_SEARCH_THRESHOLD_KG_HR": "0",
                "USE_DEMO_DATA": "False",
            }),
            patch("src.agent.reporting_agent.ComplianceAuditAgent") as agent,
            patch("src.agent.gemini_service.GeminiSearchService") as search,
            patch("src.agent.gemini_service._duckduckgo_search") as web,
            patch("requests.sessions.Session.send") as http,
            patch("src.pipeline._simulation", return_value={"source": "simulation_only"}) as local,
        ):
            for mode in ("demo", "live"):
                for requested in (False, True, None):
                    cli = MethaneHunterPipeline(mode == "demo", requested).run()
                    worker = _run_pipeline_background(1, mode, requested)
                    self.assertEqual(cli["policy"], worker["policy"])
                    for capability, value in cli["policy"].items():
                        if capability != "mode":
                            self.assertIs(value, False)
                    self.assertIsNone(cli["independent_rate"])
                    self.assertEqual(cli["attribution"], "unknown")
                    self.assertEqual(cli["reports"], [])
            self.assertEqual(local.call_count, 3)
            for spy in (agent, search, web, http):
                self.assertEqual(spy.mock_calls, [])

    def test_no_direct_report_export_or_provider_construction(self):
        from src.agent.reporting_agent import ComplianceAuditAgent
        from src.agent.gemini_service import GeminiSearchService
        from src.containment import ContainmentError
        from types import SimpleNamespace

        nearest = SimpleNamespace(distance_km=0, emission_rate_kg_hr=10000, facility_name="Fixture")
        with patch("src.agent.reporting_agent.GeminiSearchService") as search:
            for provider in ("ollama", "gemini", "forbidden", None):
                with self.assertRaises(ContainmentError):
                    ComplianceAuditAgent(llm_provider=provider)
                with self.assertRaises(ContainmentError):
                    GeminiSearchService(provider=provider)
            with self.assertRaises(ContainmentError):
                ComplianceAuditAgent.generate_report(None, nearest)
            search.assert_not_called()

    def test_no_estimate_on_a_catalog_only_or_live_request(self):
        from src.pipeline import MethaneHunterPipeline
        with patch("src.pipeline._simulation") as simulation:
            result = MethaneHunterPipeline(use_demo=False).run()
            self.assertEqual(result["status"], "unavailable")
            for field in ("independent_rate", "interval", "error_pct"):
                self.assertIsNone(result[field])
            simulation.assert_not_called()

    def test_fixed_and_failed_fits_are_never_published(self):
        from src.pipeline import MethaneHunterPipeline
        from types import SimpleNamespace
        from contextlib import redirect_stdout
        import io

        fixed = SimpleNamespace(estimated_Q_kg_hr=228.0794, error_pct=0.90, converged=True)
        runner = MethaneHunterPipeline()
        output = io.StringIO()
        with (
            patch("src.plume.inversion.PlumeInverter.invert", side_effect=[fixed, ValueError("fixture")]),
            patch("src.plume.inversion.PlumeInverter.create_synthetic_observation",
                  return_value=dict.fromkeys(("observed_concentrations", "receptor_x", "receptor_y", "receptor_z"))),
            redirect_stdout(output),
        ):
            first = runner.run()
            failed = runner.run()
        for result in (first, failed):
            self.assertEqual(result["status"], "unavailable")
            self.assertNotIn("228.0794", str(result) + output.getvalue())
            self.assertIsNone(result["error_pct"])
        self.assertEqual(failed["reason"], "simulation_failed")
        self.assertNotIn("simulation", failed)

    def test_post_compute_storage_failure_is_never_success(self):
        from api.views import _run_pipeline_background
        from src.pipeline import MethaneHunterPipeline
        from django.db import DatabaseError
        from unittest.mock import Mock

        computed = Mock(return_value={"converged": True})
        storage = Mock(side_effect=DatabaseError("private failure"))
        with patch("src.pipeline._simulation", side_effect=lambda: storage(computed())):
            cli = MethaneHunterPipeline().run()
        storage.assert_called_once_with(computed.return_value)
        self.assertEqual(cli["reason"], "simulation_failed")
        self.assertNotIn("private failure", str(cli))
        self.assertEqual(_run_pipeline_background(1, "demo")["status"], "unavailable")
        with self.assertLogs("django.request", level="ERROR"):
            for path in ("/api/pipeline-runs/1/", "/api/inversions/accuracy/"):
                self.assertEqual(self.client.get(path, secure=True).json()["status"], "unavailable")

    def test_replayed_rate_nearest_match_and_draft_cannot_leave_hold(self):
        from api.views import _run_pipeline_background
        from src.containment import resolve_policy, unavailable
        from src.pipeline import MethaneHunterPipeline

        fixture = {
            "mode": "live", "use_llm": True, "emission_rate_kg_hr": 10000,
            "facility_name": "Private fixture", "distance_km": 0,
            "report": "unsupported exceedance", "approved": True,
        }
        with (
            self.assertLogs("django.request", level="ERROR"),
            patch("src.data.carbonmapper.CarbonMapperClient.search_plumes",
                  return_value=[fixture]) as provider,
            patch("src.plume.inversion.PlumeInverter.invert") as fit,
            patch("api.models.AuditReport.objects.create") as save,
            patch("threading.Thread.start") as enqueue,
            patch("requests.sessions.Session.send") as send,
        ):
            for _ in range(3):
                for url in ("/api/pipeline/trigger/", "/api/reports/", "/api/attributions/",
                            "/api/dashboard/trend/", "/api/geojson/attributions/"):
                    response = self.client.post(url, fixture, content_type="application/json", secure=True)
                    self.assertEqual(response.status_code, 503)
                    self.assertEqual(response.json(), unavailable(resolve_policy("blocked")))
                self.assertEqual(MethaneHunterPipeline(False, True).run(),
                                 unavailable(resolve_policy("blocked")))
                self.assertEqual(_run_pipeline_background(1, "live", True),
                                 unavailable(resolve_policy("blocked"), "shared_history_paused"))
            for spy in (provider, fit, save, enqueue, send):
                spy.assert_not_called()

    def test_real_demo_and_stale_clients_cannot_enrich_or_persist(self):
        from api.views import _run_pipeline_background
        from src.agent.gemini_service import GeminiSearchService, _duckduckgo_search
        from src.agent.reporting_agent import ComplianceAuditAgent
        from src.containment import ContainmentError
        from src.pipeline import MethaneHunterPipeline
        from unittest.mock import Mock
        from types import SimpleNamespace
        import os
        import sys

        # Substitute the SDKs at their lazy import boundary. Count both attempted
        # construction and calls on the returned clients, including fallbacks.
        libraries = {name: Mock() for name in (
            "langchain_ollama", "langchain_google_genai", "ddgs", "duckduckgo_search",
        )}
        high = SimpleNamespace(converged=True, estimated_Q_kg_hr=10000, error_pct=0)
        with (
            patch.dict(sys.modules, libraries),
            patch.dict(os.environ, {"GEMINI_SEARCH_THRESHOLD_KG_HR": "0"}),
            patch("src.plume.inversion.PlumeInverter.invert", return_value=high) as fit,
            patch("requests.sessions.Session.send") as http,
            patch("twilio.rest.Client") as sms,
            patch("api.models.InversionResult.objects.create") as save,
            patch("src.data.sentinel5p.Sentinel5PClient.initialize_gee") as gee,
        ):
            for provider in ("ollama", "gemini", "forbidden", ""):
                os.environ["LLM_PROVIDER"] = provider
                for mode in ("demo", "live"):
                    run = MethaneHunterPipeline(mode == "demo", True).run()
                    worker = _run_pipeline_background(1, mode, True)
                    self.assertEqual(run["policy"], worker["policy"])
                    self.assertEqual(run["status"], "unavailable")
                    self.assertNotIn("10000", str(run))
                    if mode == "demo":
                        self.assertEqual(run["simulation"]["source"], "simulation_only")
                for call in (
                    lambda: GeminiSearchService("", provider=provider),
                    lambda: ComplianceAuditAgent(llm_provider=provider),
                    lambda: GeminiSearchService.search_facility_owner(None, "fixture"),
                    lambda: GeminiSearchService.search_industry_compliance(None, "fixture"),
                    lambda: _duckduckgo_search("fixture"),
                    lambda: ComplianceAuditAgent.generate_batch_reports(None, [high]),
                ):
                    with self.assertRaises(ContainmentError):
                        call()
            self.assertEqual(fit.call_count, 4)
            for call in fit.call_args_list:
                self.assertFalse(any("true" in key or "target" in key for key in call.kwargs))
            for spy in (*libraries.values(), http, sms, save, gee):
                self.assertEqual(spy.mock_calls, [])


class AcquisitionHoldTests(SimpleTestCase):
    def check_unavailable(self, operation, source, reason):
        from src.containment import AcquisitionUnavailable
        with self.assertRaises(AcquisitionUnavailable) as caught:
            operation()
        self.assertEqual((caught.exception.source, caught.exception.reason), (source, reason))

    def test_empty_failed_malformed_catalog_and_wind(self):
        import requests
        from src.data.carbonmapper import CarbonMapperClient
        from src.plume.wind import WindField
        catalog = CarbonMapperClient(token="")
        wind = WindField(use_live=True)
        with patch.object(catalog, "generate_synthetic_plumes") as simulation:
            for name, op, empty, malformed in (
                ("catalog", lambda: catalog.search_plumes((68, 6, 97, 37)),
                 {"features": []}, {"features": [{"id": "fixture", "properties": {}}]}),
                ("wind", lambda: wind.get_wind(20, 75),
                 {"current": {}}, {"current": {"wind_speed_10m": "NaN"}}),
            ):
                with patch("requests.get") as get:
                    for reason, response in (("empty", empty), ("malformed", malformed)):
                        get.return_value.json.return_value = response
                        self.check_unavailable(op, name, reason)
                    get.side_effect = requests.Timeout()
                    self.check_unavailable(op, name, "failed")
            simulation.assert_not_called()

    def test_empty_failed_malformed_gee_no_csv(self):
        from src.data.sentinel5p import Sentinel5PClient
        from contextlib import redirect_stdout
        import io
        client = Sentinel5PClient(".")
        band = "CH4_column_volume_mixing_ratio_dry_air"
        stats = {band + "_mean": 1800, band + "_stdDev": 10}
        with (
            patch("src.data.sentinel5p.ee"),
            patch.object(client, "initialize_gee"),
            patch.object(client, "_gee_getinfo_with_retry") as info,
            patch.object(client, "load_hotspots_csv") as csv,
            redirect_stdout(io.StringIO()),
        ):
            for reason, result in (("failed", TimeoutError()), ("empty", {"features": []}),
                                   ("malformed", {"features": [{}]})):
                info.side_effect = [1, stats, result]
                self.check_unavailable(lambda: client.fetch_hotspots_gee((68, 6, 97, 37)), "gee", reason)
            info.side_effect = [1, TimeoutError()]
            self.check_unavailable(lambda: client.fetch_hotspots_gee((68, 6, 97, 37)), "gee", "failed")
            sample = {"geometry": {"coordinates": [75, 20]}, "properties": {band: 1900}}
            for reason, values in (("failed", [TimeoutError()]), ("empty", [0]),
                                   ("malformed", ["unknown"]),
                                   ("unsupported_product", [1, stats, {"features": [sample]}])):
                info.side_effect = values
                self.check_unavailable(lambda: client.fetch_hotspots_gee((68, 6, 97, 37)), "gee", reason)
            csv.assert_not_called()

    def test_unavailable_inventory_never_seeds_sites(self):
        from src.data.infrastructure import InfrastructureDB
        from pathlib import Path
        with patch.object(InfrastructureDB, "_generate_synthetic") as generate:
            with patch.object(InfrastructureDB, "_load_from_database", return_value=[]):
                self.check_unavailable(InfrastructureDB().load_facilities, "inventory", "empty")
            with patch("api.models.Facility.objects.all", side_effect=RuntimeError()):
                self.check_unavailable(InfrastructureDB().load_facilities, "inventory", "failed")
            fixture = InfrastructureDB(Path(__file__), use_database=False)
            self.check_unavailable(fixture.load_facilities, "inventory", "malformed")
            generate.assert_not_called()


class EvaluationRenderTests(SimpleTestCase):
    def test_historical_proximity_cannot_identify_a_site(self):
        from api.models import AttributedEmission
        from api.serializers import AttributedEmissionSerializer, AttributedEmissionDetailSerializer
        link = AttributedEmission(distance_km=0, facility_id=123, confidence="high")
        self.assertIn("identity unknown", str(link))
        for serializer in (AttributedEmissionSerializer, AttributedEmissionDetailSerializer):
            self.assertEqual(serializer(link).data,
                             {"scope": "historical", "attribution": "unknown", "distance_km": 0})

    def test_shared_private_rendering(self):
        import json
        from pathlib import Path
        from django.contrib import admin
        from api.models import SimulatedFit, InversionResult
        from api.serializers import InversionResultSerializer
        from src.pipeline import render_evaluation
        rows = json.loads((Path(__file__).resolve().parents[2] / "checks/phase5-render.json").read_bytes())
        self.assertEqual([r["ape"] for r in rows], [None, None, 100, None, None, None, None, 10])
        self.assertEqual([r["absolute_error_kg_hr"] for r in rows], [None, 1, 10, 0, None, None, None, 10])
        for row in rows:
            args = row["outcome"], row["estimate_kg_hr"], row["truth_kg_hr"]
            fit = SimulatedFit(outcome=args[0], estimate_kg_hr=args[1], truth_kg_hr=args[2])
            self.assertEqual(InversionResultSerializer(fit).data, row)
            self.assertEqual(render_evaluation(*args), row["display"])
            self.assertIn("__str__", admin.site._registry[SimulatedFit].list_display)
            self.assertEqual(str(fit), row["display"])
        legacy = InversionResult(converged=True, estimated_q_kg_hr=1, true_q_kg_hr=0, error_pct=99)
        self.assertEqual(str(legacy), rows[1]["display"])
        self.assertEqual(InversionResultSerializer(legacy).data, rows[1])
        legacy.estimated_q_kg_hr = float("nan")
        self.assertNotIn("nan", str(legacy).lower())
