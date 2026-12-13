"""Web Command Center static page tests (Phase C stage 1).

The page is served at / and /index.html with no session (it contains
no data); every state byte still comes from the authenticated API.
"""
from __future__ import annotations

import unittest
import urllib.error
import urllib.request

from tests.test_mission_coordinator import MissionCoordinatorFixture
from tests.test_server_http import HttpFixture


class WebUiTests(MissionCoordinatorFixture, HttpFixture):
    def setUp(self) -> None:
        super().setUp()
        self.build_api()
        self.start_server()

    def raw(self, method: str, path: str):
        request = urllib.request.Request(
            self.base_url + path, method=method
        )
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return (
                    response.status,
                    dict(response.headers.items()),
                    response.read().decode("utf-8"),
                )
        except urllib.error.HTTPError as exc:
            return (
                exc.code,
                dict(exc.headers.items()),
                exc.read().decode("utf-8"),
            )

    def test_root_serves_login_page(self) -> None:
        status, headers, body = self.raw("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers.get("Content-Type", ""))
        self.assertIn("Orion", body)
        self.assertIn("/api/auth/login", body)

    def test_index_html_alias_serves_page(self) -> None:
        status, _headers, body = self.raw("GET", "/index.html")
        self.assertEqual(status, 200)
        self.assertIn("Command Center", body)

    def test_page_carries_security_headers(self) -> None:
        _status, headers, _body = self.raw("GET", "/")
        self.assertIn("Content-Security-Policy", headers)
        self.assertEqual(headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(headers.get("Cache-Control"), "no-store")

    def test_api_still_answers_json(self) -> None:
        status, payload = self.http("GET", "/api/healthz")
        self.assertEqual(status, 200)
        self.assertEqual(payload["data"]["status"], "ok")

    def test_unknown_path_is_not_static(self) -> None:
        status, _payload = self.http("GET", "/nope")
        self.assertEqual(status, 404)

    def test_post_root_is_not_static(self) -> None:
        status, _payload = self.http("POST", "/", body={})
        # No API route matches POST /, so the dispatch table 404s it;
        # the static page is GET-only.
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
