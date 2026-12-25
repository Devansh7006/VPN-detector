"""Run from the repository root using python -m unittest backend.check_privacy."""

import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.api import app


class DashboardPrivacy(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(
            app, base_url="http://localhost", client=("127.0.0.1", 1234)
        )
        self.addCleanup(self.client.close)

    def test_only_status(self):
        for label in ("Connected", "Not connected"):
            with patch("backend.api.check_vpn_status", return_value=label):
                res = self.client.get("/api/status")
                self.assertEqual(res.json(), {"status": label})
                self.assertEqual(res.headers["cache-control"], "no-store")
                self.assertNotIn("access-control-allow-origin", res.headers)
                self.assertEqual(res.headers["referrer-policy"], "no-referrer")

    def test_nonpublic_routes(self):
        for route in (
            "api/analyze",
            "api/export",
            "api/adapters",
            "api/signatures",
            "api/webrtc-check",
            "analyze",
            "predict",
            "docs",
            "redoc",
            "openapi.json",
            "manifest.json",
            "config.py",
            "backend/api.py",
            "assets/private.txt",
        ):
            with self.subTest(route=route):
                self.assertEqual(self.client.get("/" + route).status_code, 404)
                self.assertEqual(self.client.post("/" + route).status_code, 405)

    def test_minimal_errors(self):
        for kwargs in (
            {"side_effect": RuntimeError("PRIVATE_TEST_VALUE")},
            {"return_value": "PRIVATE_TEST_VALUE"},
            {"return_value": None},
        ):
            with patch("backend.api.check_vpn_status", **kwargs):
                r = self.client.get("/api/status")
                self.assertEqual(r.status_code, 503)
                self.assertEqual(r.json(), {"detail": "VPN status unavailable"})

    def test_local_requests(self):
        for headers in (
            {"Origin": "https://example.org"},
            {"Host": "example.org"},
            {"Sec-Fetch-Site": "cross-site"},
            {"Origin": "null"},
        ):
            self.assertEqual(
                self.client.get("/api/status", headers=headers).status_code, 403
            )
        self.assertEqual(
            self.client.get("/api/status?sample=PRIVATE_TEST_VALUE").status_code, 400
        )
        with TestClient(
            app, base_url="http://localhost", client=("192.0.2.2", 1234)
        ) as remote:
            self.assertEqual(remote.get("/api/status").status_code, 403)

    def test_ui(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("frame-ancestors 'none'", res.headers["content-security-policy"])
        self.assertIn("connect-src 'self'", res.headers["content-security-policy"])
        self.assertNotIn("https://", res.text)

    def test_no_parallel_probes(self):
        from backend.api import _busy

        with _busy:
            self.assertEqual(self.client.get("/api/status").status_code, 503)
