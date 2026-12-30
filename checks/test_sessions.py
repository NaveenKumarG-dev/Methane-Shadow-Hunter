from datetime import timedelta

from django.contrib.sessions.models import Session
from django.test import Client, TestCase, override_settings
from django.utils import timezone


@override_settings(ROOT_URLCONF="api.urls")
class BrowserSessionTests(TestCase):
    def setUp(self):
        self.browser = Client(enforce_csrf_checks=True)
        self.credentials = {"username": "fixture", "password": " test-example-B$371 "}
        self.registration = dict(self.credentials, email="fixture@example.invalid",
                                 confirm_password=self.credentials["password"])

    def current(self):
        return self.browser.get("/auth/session/", secure=True).json()["user"]

    def post(self, action, data):
        return self.browser.post(f"/auth/{action}/", data, secure=True,
                                 content_type="application/json",
                                 HTTP_ORIGIN="https://testserver",
                                 HTTP_X_CSRFTOKEN=self.browser.cookies["csrftoken"].value)

    def test_session_identity_and_revocation(self):
        self.assertIsNone(self.current())
        for action in ("register", "login", "logout"):
            self.assertEqual(self.browser.post(f"/auth/{action}/", secure=True).status_code, 403)
        response = self.post("register", self.registration)
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("token", response.json())
        principal = response.json()["user"]
        self.assertEqual(self.current(), principal)
        cookie = self.browser.cookies["sessionid"]
        self.assertTrue(cookie["secure"] and cookie["httponly"])
        other_tab = Client()
        other_tab.cookies["sessionid"] = cookie.value
        self.assertEqual(other_tab.get("/auth/session/", secure=True).json()["user"], principal)
        self.assertEqual(self.post("logout", {}).status_code, 200)
        self.assertIsNone(other_tab.get("/auth/session/", secure=True).json()["user"])
        self.assertEqual(self.post("login", dict(self.credentials, password="invalid")).status_code, 401)
        self.assertEqual(self.post("login", self.credentials).json()["user"], principal)
        Session.objects.update(expire_date=timezone.now() - timedelta(seconds=1))
        self.assertIsNone(self.current())

    def test_cross_origin_rejected_even_with_token(self):
        self.current()
        result = self.browser.post("/auth/register/", self.registration, secure=True,
                                   content_type="application/json", HTTP_ORIGIN="https://invalid.test",
                                   HTTP_X_CSRFTOKEN=self.browser.cookies["csrftoken"].value)
        self.assertEqual(result.status_code, 403)
        self.assertIsNone(self.current())
