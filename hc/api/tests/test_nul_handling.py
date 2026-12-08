from __future__ import annotations

from django.urls import reverse

from hc.api.models import Check
from hc.test import BaseTestCase, TestHttpResponse


class NulHandlingTestCase(BaseTestCase):
    URL = "/api/v1/checks/"

    def post(self, data, expect_status=400):
        # Ensure API key
        if "api_key" not in data:
            data["api_key"] = "X" * 32
        r = self.csrf_client.post(self.URL, data, content_type="application/json")
        self.assertEqual(r.status_code, expect_status)
        return r

    def test_create_check_rejects_nul(self) -> None:
        # NUL in name field
        data = {"name": "bad\x00name"}
        r = self.post(data)
        self.assertIn("NUL character", r.json()["error"])
        # No check should be created
        self.assertFalse(Check.objects.exists())

    def test_update_check_rejects_nul(self) -> None:
        # Create a valid check first
        check = Check.objects.create(project=self.project, name="good")
        url = f"/api/v1/checks/{check.code}/"
        payload = {"name": "new\x00name"}
        r = self.csrf_client.post(url, payload, content_type="application/json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("NUL character", r.json()["error"])
        # Verify the check unchanged
        check.refresh_from_db()
        self.assertEqual(check.name, "good")

    def test_list_checks_rejects_nul_in_tag(self) -> None:
        # Create a check to have something in DB
        Check.objects.create(project=self.project, name="c1")
        r = self.client.get(self.URL + "?tag=bad\x00tag")
        self.assertEqual(r.status_code, 400)
        self.assertIn("NUL character", r.json()["error"])

    def test_list_checks_rejects_nul_in_slug(self) -> None:
        Check.objects.create(project=self.project, name="c1", slug="c1")
        r = self.client.get(self.URL + "?slug=bad\x00slug")
        self.assertEqual(r.status_code, 400)
        self.assertIn("NUL character", r.json()["error"])
