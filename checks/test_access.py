from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
import logging
from django.urls import reverse
from rest_framework.test import APIClient

from api.models import PipelineRun, RunAssignment
from api.urls import router, urlpatterns


@override_settings(ROOT_URLCONF="api.urls")
class ScopeTests(TestCase):
    def test_route_matrix(self):
        logger = logging.getLogger("django.request")
        self.addCleanup(setattr, logger, "disabled", logger.disabled)
        logger.disabled = True
        run = PipelineRun.objects.create(error_message="CANARY")
        other = PipelineRun.objects.create()
        routes = {route.name: reverse(route.name, kwargs={"pk": run.pk}
                                     if "pk" in route.pattern.regex.groupindex else {})
                  for route in router.urls}
        routes.update({route.name: reverse(route.name) for route in urlpatterns
                       if getattr(route, "name", None) and not route.name.startswith("auth-")})
        self.assertIn("pipeline-run-results", routes)
        self.assertIn("gee-company-analysis", routes)
        with patch("threading.Thread.start") as enqueue, patch("requests.sessions.Session.send") as send:
            for role in ("anonymous", "viewer", "operator", "reviewer", "admin", "worker", "dispatcher"):
                client = APIClient()
                assigned = role in {"operator", "reviewer"}
                if role != "anonymous":
                    user = get_user_model().objects.create_user(
                        username=role, is_superuser=role == "admin", is_staff=role == "admin")
                    if assigned:
                        RunAssignment.objects.create(run=run, principal=user, role=role)
                    client.force_authenticate(user=user)
                for name, url in routes.items():
                    with self.subTest(role=role, name=name):
                        response = client.get(url, secure=True)
                        if assigned and name in {"pipeline-run-list", "pipeline-run-detail"}:
                            self.assertEqual(response.status_code, 200)
                            data = response.json()
                            if name.endswith("list"):
                                self.assertEqual(data["count"], 1)
                                data = data["results"][0]
                            self.assertEqual(set(data), {"id", "mode", "started_at"})
                            self.assertEqual(data["id"], run.pk)
                        else:
                            self.assertIn(response.status_code, (403, 405, 503))
                        self.assertNotIn(b"CANARY", response.content)
                self.assertIn(client.get(f"/pipeline-runs/{other.pk}/", secure=True).status_code, (403, 404))
                for method in ("post", "patch", "delete", "put"):
                    for url in ("/pipeline/trigger/", "/reports/", f"/pipeline-runs/{run.pk}/"):
                        result = getattr(client, method)(url, {}, format="json", secure=True)
                        self.assertIn(result.status_code, (403, 405))
            enqueue.assert_not_called()
            send.assert_not_called()
        self.assertEqual(PipelineRun.objects.count(), 2)
