"""Run real HTTP smoke checks with the existing environment; no test dependencies."""

import importlib.util
import json
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
API_DIR = ROOT / "day-01-python-fundamentals" / "fastapi_examples"


class ApiTests(unittest.TestCase):
    def request(self, path, expected=200):
        try:
            response = urlopen(self.base_url + path, timeout=3)
        except HTTPError as error:
            response = error
        with response:
            self.assertEqual(response.status, expected, path)
            body = response.read().decode()
            if "application/json" in response.headers.get("Content-Type", ""):
                return json.loads(body)
            return body

    def test_all_apps(self):
        for module in (
            "hello_api",
            "asset_list_api",
            "path_parameters_api",
            "asset_management_api",
        ):
            with self.subTest(module=module):
                with socket.socket() as listener:
                    listener.bind(("127.0.0.1", 0))
                    port = listener.getsockname()[1]
                self.base_url = f"http://127.0.0.1:{port}"
                process = subprocess.Popen(
                    [
                        sys.executable,
                        "-m",
                        "uvicorn",
                        f"{module}:app",
                        "--app-dir",
                        str(API_DIR),
                        "--host",
                        "127.0.0.1",
                        "--port",
                        str(port),
                        "--log-level",
                        "error",
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                )
                try:
                    for _ in range(100):
                        if process.poll() is not None:
                            self.fail(process.stderr.read().decode())
                        try:
                            schema = self.request("/openapi.json")
                            break
                        except (URLError, TimeoutError):
                            time.sleep(0.1)
                    else:
                        self.fail("Server did not become ready")
                    self.assertIn("openapi", schema)
                    self.assertIn("swagger-ui", self.request("/docs"))
                    self.assertIn("redoc", self.request("/redoc"))
                    self.request("/missing-route", 404)
                    if module == "hello_api":
                        self.assertEqual(
                            self.request("/"),
                            {"message": "Welcome to FastAPI", "status": "success"},
                        )
                    elif module == "asset_list_api":
                        self.assertEqual(self.request("/assets")["total"], 2)
                    elif module == "path_parameters_api":
                        self.assertEqual(
                            self.request("/assets/101"),
                            {"asset_id": 101, "type": "int"},
                        )
                        self.assertEqual(self.request("/assets/999")["asset_id"], 999)
                        self.request("/assets/abc", 422)
                        self.request("/assets/1.5", 422)
                    else:
                        self.assertEqual(
                            set(schema["paths"]),
                            {
                                "/",
                                "/health",
                                "/assets",
                                "/assets/search",
                                "/assets/{asset_id}",
                                "/dashboard",
                            },
                        )
                        self.assertEqual(self.request("/")["status"], "Running")
                        self.assertEqual(self.request("/health")["status"], "healthy")
                        self.assertEqual(self.request("/assets")["total"], 4)
                        for asset_id, health in [
                            (101, "Healthy"),
                            (102, "Critical"),
                            (103, "Healthy"),
                            (104, "Healthy"),
                        ]:
                            self.assertEqual(
                                self.request(f"/assets/{asset_id}")["health"], health
                            )
                        for query, count in [
                            ("", 4),
                            ("?search=", 4),
                            ("?search=%20PuMP%20", 2),
                            ("?search=unknown", 0),
                        ]:
                            self.assertEqual(
                                self.request("/assets/search" + query)["total"], count
                            )
                        self.assertEqual(
                            self.request("/assets/999", 404)["detail"],
                            "Asset 999 not found",
                        )
                        self.request("/assets/-1", 404)
                        self.request("/assets/abc", 422)
                        self.request("/assets/1.5", 422)
                        self.assertEqual(
                            self.request("/dashboard"),
                            {
                                "total_assets": 4,
                                "active_assets": 3,
                                "inactive_assets": 1,
                                "critical_assets": 1,
                                "average_temperature": 55.25,
                            },
                        )
                finally:
                    process.terminate()
                    try:
                        process.communicate(timeout=5)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.communicate()

    def test_health_boundaries_and_empty_dashboard(self):
        spec = importlib.util.spec_from_file_location(
            "asset_api", API_DIR / "asset_management_api.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for temperature, pressure, expected in [
            (20, 50, True),
            (80, 150, True),
            (19.9, 100, False),
            (80.1, 100, False),
            (45, 49.9, False),
            (45, 150.1, False),
        ]:
            self.assertEqual(module.is_asset_healthy(temperature, pressure), expected)
        module.ASSETS = []
        self.assertEqual(
            module.get_dashboard(),
            {
                "total_assets": 0,
                "active_assets": 0,
                "inactive_assets": 0,
                "critical_assets": 0,
                "average_temperature": 0,
            },
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
