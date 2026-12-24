"""Hosted transport tests with synthetic data and no remote services."""
import asyncio
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import httpx

from backend.hosted import deny_connections, service, settings

HOST = "trace-example.onrender.com"
URL = "https://" + HOST
ENV = {"TRACE_HOSTED_DEMO": "1", "RENDER_EXTERNAL_HOSTNAME": HOST, "PORT": "10000"}


class Configuration(unittest.TestCase):
    def test_explicit_settings(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.assertEqual(settings(ENV, root), (HOST, 10000))
        for change in ({"PORT": "0"}, {"PORT": "65536"}, {"TRACE_HOSTED_DEMO": "0"},
                       {"RENDER_EXTERNAL_HOSTNAME": "x.onrender.com.invalid"},
                       {"RENDER_EXTERNAL_HOSTNAME": "*.onrender.com"},
                       *({key: "x"} for key in ("SOC_PROVIDER", "SPLUNK_URL", "OLLAMA_HOST",
                                                "GEMINI_API_KEY", "SOC_ALLOW_EXTERNAL", "DATABASE_URL"))):
            with self.assertRaises(ValueError):
                settings(ENV | change, root)
        (root / "lab.local.toml").touch()
        with self.assertRaises(ValueError):
            settings(ENV, root)

    def test_no_outbound(self):
        for event in ("socket.connect", "socket.getaddrinfo", "subprocess.Popen", "socket.sendto"):
            with self.assertRaises(PermissionError):
                deny_connections(event, ())

    def test_temporary_lifetime(self):
        from backend.demo import Store
        paths = []
        def track(path):
            paths.append(path)
            return Store(path)
        with patch.dict(os.environ, ENV, clear=True), patch("backend.demo.Store", track):
            for _ in range(2):
                with service():
                    self.assertTrue(paths[-1].is_file())
                self.assertFalse(paths[-1].exists())
        self.assertNotEqual(*paths)


class Hosted(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        with patch.dict(os.environ, ENV, clear=True), patch(
                "backend.copilot.configured", side_effect=AssertionError):
            self.app, _ = self.enterContext(service())
        self.enterContext(patch("backend.api.collect", side_effect=AssertionError))
        self.enterContext(patch("socket.socket.connect", side_effect=AssertionError))
        await self.enterAsyncContext(self.app.router.lifespan_context(self.app))
        self.client = await self.visitor()

    async def visitor(self):
        return await self.enterAsyncContext(httpx.AsyncClient(
            transport=httpx.ASGITransport(app=self.app, client=("192.0.2.5", 1234)),
            base_url=URL))

    async def test_proxy_boundary(self):
        c = self.client
        self.assertEqual((await c.get("/healthz")).json(), {"status": "ok"})
        for headers in ({"Host": "localhost", "X-Forwarded-Host": HOST},
                        {"Host": "other.onrender.com"}, {"Origin": "http://" + HOST},
                        {"Origin": "null"}, {"Sec-Fetch-Site": "cross-site"},
                        [("Host", HOST), ("Host", HOST)], [("Origin", URL), ("Origin", URL)]):
            self.assertIn((await c.get("/health", headers=headers)).status_code, (400, 403))
        self.assertEqual((await c.post("/copilot", json={"question": "today"})).status_code, 403)
        r = await c.get("/health", headers={"Origin": URL, "X-Forwarded-Host": "invalid"})
        self.assertTrue(r.json()["hosted"])
        navigation = {"Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document",
                      "Sec-Fetch-Site": "cross-site"}
        self.assertNotEqual((await c.get("/", headers=navigation)).status_code, 403)
        self.assertEqual((await c.get("/health", headers=navigation)).status_code, 403)
        self.assertNotIn("access-control-allow-origin", r.headers)

    async def test_read_only_visitors(self):
        a, b = self.client, await self.visitor()
        path = "/incidents/1/detail"
        original = (await a.get(path)).json()
        requests = [a.post("/incidents/1/review", headers={"Origin": URL, "X-SOC-Review": "1"},
                           json={"status": "Resolved", "note": "private", "revision": 0}),
                    b.get(path)]
        denied, seen = await asyncio.gather(*requests)
        self.assertEqual(denied.status_code, 404)
        self.assertEqual(seen.json(), original)
        self.assertEqual((await a.get(path)).json(), original)
        self.assertTrue((await b.get("/incidents/1/report")).text.startswith("DEMO"))
        self.assertEqual((await b.get("/incidents/999/report")).status_code, 404)
        self.assertEqual((await a.get("/assets/../backend/api.py")).status_code, 404)

    async def test_no_provider_or_collection(self):
        c = self.client
        c.headers["Origin"] = URL
        for path in ("/ai/ollama-status", "/collect", "/settings", "/incidents/1/summary"):
            self.assertEqual((await c.post(path)).status_code, 404)
        self.assertIsNone((await c.get("/ai/status")).json()["provider"])
        self.assertEqual((await c.get("/health?direct=1")).json()["mode"], "demo")
        self.assertEqual((await c.post("/copilot", json={"question": "today",
                                                          "provider": "ollama"})).status_code, 422)
        for r in (await c.post("/copilot", json={"question": "risk", "incident_id": 1}),
                  await c.post("/incidents/1/analysis")):
            self.assertEqual(r.json()["mode"], "deterministic")

    async def test_limits(self):
        c = self.client
        c.headers["Origin"] = URL
        self.assertEqual((await c.post("/copilot", content=b"x"*8193)).status_code, 413)
        for _ in range(30):
            self.assertEqual((await c.post("/copilot", json={"question": "risk"})).status_code, 200)
        self.assertEqual((await c.post("/copilot", json={"question": "risk"})).status_code, 429)

    async def test_stable_snapshot(self):
        board = (await self.client.get("/dashboard")).json()
        self.assertTrue(board["items"])
        with patch("backend.dashboard.time.time", return_value=board["end"]+172800):
            self.assertEqual((await self.client.get("/dashboard")).json(), board)
