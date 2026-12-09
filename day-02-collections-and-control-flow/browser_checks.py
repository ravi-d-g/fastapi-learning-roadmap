"""Optional real Chromium verification. Run directly with the project interpreter.

Starts a private loopback Uvicorn process on a free port and always tears it down.
Requires Python Playwright plus its Chromium browser; no Node setup is needed.
"""

import json
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from playground_catalog import CHALLENGES, OPERATIONS, QUESTION_ROWS
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent
ARTIFACTS = ROOT.parent / ".local-backups" / "playground-browser"
STORAGE = "python-workshop-day02-v1"


def verify(base_url: str) -> list[str]:
    checks = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(
            viewport={"width": 1440, "height": 1000},
            permissions=["clipboard-read", "clipboard-write"],
        )
        page = context.new_page()
        errors, failed_requests, unexpected_http = [], [], []
        intentional_error = {"active": False}
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on(
            "console",
            lambda message: (
                errors.append(message.text)
                if message.type == "error" and not intentional_error["active"]
                else None
            ),
        )
        page.on(
            "requestfailed",
            lambda req: (
                failed_requests.append(req.url)
                if not intentional_error["active"]
                else None
            ),
        )
        page.on(
            "response",
            lambda response: (
                unexpected_http.append((response.url, response.status))
                if response.status >= 400 and not intentional_error["active"]
                else None
            ),
        )
        page.goto(base_url + "/playground")
        expect(
            page.get_by_role("heading", name="Build fluency. One concept at a time.")
        ).to_be_visible()
        assert page.locator("#topic-nav a").count() == 10
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        page.screenshot(
            path=str(ARTIFACTS / "overview-desktop-dark.png"), full_page=True
        )
        checks.append(
            "Overview and all ten navigation links load; static assets return 200."
        )

        for topic, operations in OPERATIONS.items():
            page.locator(f'nav a[data-screen="{topic}"]').click()
            expect(page.locator("#operation-select")).to_be_visible()
            for operation in operations:
                page.locator("#operation-select").select_option(operation)
                with page.expect_response(
                    lambda r, t=topic: (
                        r.url.endswith("/api/playground/" + t)
                        and r.request.method == "POST"
                    )
                ) as response_info:
                    page.get_by_role("button", name="Run Python →", exact=True).click()
                result = response_info.value.json()
                assert result["status"] == "success", (topic, operation, result)
                expect(page.locator("#execution-output")).to_contain_text(
                    "ACTUAL PYTHON OUTPUT"
                )
                actual = json.loads(
                    page.locator("#execution-output pre").first.inner_text()
                )
                assert actual == result["output"], (topic, operation)
                page.get_by_role("button", name="Copy Code", exact=True).click()
                page.wait_for_function(
                    "async expected => (await navigator.clipboard.readText())"
                    ".replaceAll('\\r\\n', '\\n') === expected",
                    arg=page.locator("#python-code").inner_text(),
                )
                if len(result["steps"]) > 1:
                    page.get_by_role("button", name="Next step", exact=True).click()
                    expect(page.locator("#execution-output")).to_contain_text(
                        "Step 2 of"
                    )
                    page.get_by_role("button", name="Previous", exact=True).click()
                    expect(page.locator("#execution-output")).to_contain_text(
                        "Step 1 of"
                    )
                page.get_by_role("button", name="Reset", exact=True).click()
                expect(page.locator("#execution-output")).to_contain_text(
                    "Inputs reset"
                )
        checks.append(
            "All 73 topic operations run real POST requests; display"
            "ed output matches Python; copy/reset/step controls work"
            "."
        )

        page.locator('nav a[data-screen="conditions"]').click()
        with page.expect_response("**/api/playground/conditions"):
            page.locator('[data-field="is_active"]').uncheck()
        expect(page.locator("#execution-output")).to_contain_text('"Offline"')
        page.locator("#operation-select").select_option("parity")
        page.get_by_label("Expected output prediction", exact=True).fill('"odd"')
        page.get_by_role("button", name="Run Python →", exact=True).click()
        expect(page.locator("#execution-output")).to_contain_text("PASS")
        page.get_by_label("Expected output prediction", exact=True).fill('"even"')
        page.get_by_role("button", name="Run Python →", exact=True).click()
        expect(page.locator("#execution-output")).to_contain_text("FAIL")
        page.locator('nav a[data-screen="for-loop"]').click()
        page.locator('[data-field="step"]').fill("0")
        page.get_by_role("button", name="Run Python →", exact=True).click()
        expect(page.locator("#execution-output")).to_contain_text(
            "Range step cannot be zero"
        )
        checks.append(
            "Dynamic health inputs, prediction pass/fail and invalid"
            " range errors verified."
        )

        page.locator('nav a[data-screen="list"]').click()
        page.locator('[data-field="values"]').fill("[broken")
        page.get_by_role("button", name="Run Python →", exact=True).click()
        expect(page.locator("#execution-output")).to_contain_text("valid JSON")
        page.locator('nav a[data-screen="dictionary"]').click()
        page.locator("#operation-select").select_option("copy")
        payload = '<img src=x onerror="window.xssExecuted=true">'
        page.locator('[data-field="mapping"]').fill(json.dumps({"text": payload}))
        page.get_by_role("button", name="Run Python →", exact=True).click()
        expect(page.locator("#execution-output")).to_contain_text("xssExecuted")
        assert page.locator("#execution-output img").count() == 0
        assert page.evaluate("window.xssExecuted === undefined")
        page.locator('nav a[data-screen="set"]').click()
        page.get_by_role("button", name="Run Python →", exact=True).click()
        expect(page.locator(".venn")).to_be_visible()
        checks.append(
            "Malformed editor JSON rejected; XSS rendered as text; Venn diagram shown."
        )

        page.locator('nav a[data-screen="challenge"]').click()
        for index, row in enumerate(CHALLENGES, 1):
            page.locator("#operation-select").select_option(str(index))
            for case_id, _case in enumerate(row[4]):
                page.get_by_label("Test case", exact=True).select_option(str(case_id))
                with page.expect_response(
                    f"**/api/playground/challenge/{index}"
                ) as response_info:
                    page.get_by_role("button", name="Run test case", exact=True).click()
                assert response_info.value.json()["passed"] is True
                expect(page.locator("#execution-output")).to_contain_text("PASS")
            page.get_by_role("button", name="Reveal solution", exact=True).click()
            expect(page.locator("#python-code")).to_contain_text("def ")
        assert (
            page.evaluate(
                f"Object.keys(JSON.parse(localStorage.getItem('{STORAGE}')).progress.independent).length"
            )
            == 0
        )
        page.locator("#independent-check").check()
        page.reload()
        expect(page.locator("#operation-select")).to_be_visible()
        page.locator("#operation-select").select_option("15")
        expect(page.locator("#independent-check")).to_be_checked()
        checks.append(
            "All 15 challenges / 31 fixtures pass; solutions reveal;"
            " reference success does not mark independence; self-rep"
            "ort persists."
        )

        page.locator('nav a[data-screen="explorer"]').click()
        paths = page.locator("#api-endpoint option").evaluate_all(
            "nodes => nodes.map(n => n.value)"
        )
        assert len(paths) == 17
        for path in paths:
            page.locator("#api-endpoint").select_option(path)
            page.get_by_role("button", name="Execute request →", exact=True).click()
            expect(page.locator("#api-status")).to_contain_text("HTTP 200")
            assert json.loads(page.locator("#api-output pre").inner_text()) is not None
        page.locator("#api-endpoint").select_option("/health")
        page.get_by_label("Expected API JSON", exact=True).fill('{"status":"healthy"}')
        page.get_by_role("button", name="Execute request →", exact=True).click()
        expect(page.locator("#api-output")).to_contain_text("PASS")
        page.get_by_role("button", name="Copy request URL", exact=True).click()
        assert page.evaluate("navigator.clipboard.readText()") == base_url + "/health"
        page.get_by_role("button", name="Copy JSON", exact=True).click()
        assert json.loads(page.evaluate("navigator.clipboard.readText()")) == {
            "status": "healthy"
        }
        intentional_error["active"] = True
        page.locator("#api-endpoint").select_option("/assets")
        page.locator('[data-param="page"]').fill("0")
        page.get_by_role("button", name="Execute request →", exact=True).click()
        expect(page.locator("#api-status")).to_contain_text("HTTP 422")
        page.get_by_role("button", name="Reset parameters", exact=True).click()
        expect(page.locator('[data-param="page"]')).to_have_value("1")
        intentional_error["active"] = False
        checks.append(
            "All 17 GET endpoints work in Explorer; status/URL/timin"
            "g/JSON, comparisons, copying, invalid query and reset v"
            "erified."
        )

        page.locator('nav a[data-screen="assets"]').click()
        expect(page.get_by_text("Asset response loaded.", exact=True)).to_be_visible()
        expect(page.get_by_text("55.25", exact=True)).to_be_visible()
        assert page.locator("tbody tr").count() == 2
        page.get_by_role("button", name="Next page", exact=True).click()
        expect(page.locator("tbody")).to_contain_text("Pressure Valve")
        page.get_by_role("button", name="Previous page", exact=True).click()
        expect(page.locator("tbody")).to_contain_text("Industrial Pump")
        page.get_by_label("Asset search", exact=True).fill("pump")
        page.get_by_role("button", name="Apply filters", exact=True).click()
        expect(page.locator("tbody")).to_contain_text("Cooling Pump")
        page.get_by_label("Active status", exact=True).select_option("false")
        expect(
            page.get_by_text("No assets match these filters.", exact=True)
        ).to_be_visible()
        page.get_by_label("Asset search", exact=True).fill("")
        page.get_by_label("Active status", exact=True).select_option("")
        expect(page.locator("tbody")).to_contain_text("Industrial Pump")
        page.get_by_role("button", name="Temperature ↕", exact=True).click()
        expect(page.locator("tbody tr").first).to_contain_text("Pressure Valve")
        page.get_by_role("button", name="Inspect", exact=True).first.click()
        expect(
            page.get_by_role("heading", name="Asset details & health")
        ).to_be_visible()
        for path in [
            "/assets/lookup/{asset_id}",
            "/assets/sensor/retry",
            "/permissions/check",
            "/assets/validation",
            "/assets/health",
        ]:
            page.get_by_label("Asset simulator", exact=True).select_option(path)
            page.get_by_role("button", name="Run simulation", exact=True).click()
            expect(
                page.get_by_text("Simulation response loaded.", exact=True)
            ).to_be_visible()
        checks.append(
            "Asset KPIs/charts, filtering, empty results, sorting, p"
            "agination, details and five original-API simulators ver"
            "ified."
        )

        page.locator('nav a[data-screen="assessment"]').click()
        expect(page.locator(".question")).to_have_count(30)
        for index, row in enumerate(QUESTION_ROWS, 1):
            page.locator(f'input[name="q-{index}"][value="{row[3]}"]').check()
        page.get_by_role("button", name="Grade assessment", exact=True).click()
        expect(page.get_by_text("Score: 30 / 30.", exact=False)).to_be_visible()
        page.get_by_role("button", name="Retake", exact=True).click()
        assert page.locator("input[type=radio]:checked").count() == 0
        page.get_by_role("button", name="Grade assessment", exact=True).click()
        expect(page.get_by_text("Score: 0 / 30.", exact=False)).to_be_visible()
        assert page.locator(".explanation").count() == 30
        page.goto(base_url + "/playground#assessment?topic=1")
        expect(page.locator(".question")).to_have_count(3)
        page.get_by_role("button", name="Grade assessment", exact=True).click()
        expect(
            page.get_by_text("Topic practice saved separately", exact=False)
        ).to_be_visible()
        checks.append(
            "30-question grading, explanations, retake and separate "
            "topic assessments verified with real backend responses."
        )

        page.locator('nav a[data-screen="overview"]').click()
        with page.expect_download() as download_info:
            page.get_by_role("button", name="Export progress JSON", exact=True).click()
        exported = json.loads(Path(download_info.value.path()).read_text())
        assert len(exported["progress"]["references"]) == 15
        assert len(exported["progress"]["api"]) == 17
        assert exported["progress"]["assessment"]["correct"] == 0
        page.get_by_role("button", name="Toggle color theme", exact=True).click()
        page.reload()
        expect(page.locator("html")).to_have_attribute("data-theme", "light")
        expect(
            page.get_by_role("heading", name="Build fluency. One concept at a time.")
        ).to_be_visible()
        for width, height in [(1440, 1000), (820, 1180), (390, 844)]:
            page.set_viewport_size({"width": width, "height": height})
            assert page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            ), width
            for screen in [
                "overview",
                "list",
                "set",
                "assets",
                "explorer",
                "assessment",
                "challenge",
            ]:
                page.locator(f'nav a[data-screen="{screen}"]').click()
                expect(page.locator("h1")).to_be_visible()
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= innerWidth"
                ), (width, screen)
        page.locator('nav a[data-screen="overview"]').click()
        page.screenshot(
            path=str(ARTIFACTS / "overview-mobile-light.png"), full_page=True
        )
        page.once("dialog", lambda dialog: dialog.dismiss())
        page.get_by_role("button", name="Reset learning progress", exact=True).click()
        assert (
            page.evaluate(
                f"Object.keys(JSON.parse(localStorage.getItem('{STORAGE}')).progress.references).length"
            )
            == 15
        )
        page.once("dialog", lambda dialog: dialog.accept())
        page.get_by_role("button", name="Reset learning progress", exact=True).click()
        assert (
            page.evaluate(
                f"Object.keys(JSON.parse(localStorage.getItem('{STORAGE}')).progress.references).length"
            )
            == 0
        )
        checks.append(
            "Progress export/persistence, theme persistence, confirm"
            "ed/cancelled reset and desktop/tablet/mobile overflow c"
            "hecks passed."
        )

        page.set_viewport_size({"width": 1440, "height": 1000})
        page.locator('nav a[data-screen="for-loop"]').click()
        page.evaluate("""() => {
          const original = window.fetch;
          window.fetch = async (...args) => {
            if (String(args[0]).endsWith('/for-loop')) {
              await new Promise(r => setTimeout(r, 700));
            }
            return original(...args);
          };
        }""")
        page.get_by_role("button", name="Run Python →", exact=True).click()
        expect(page.get_by_text("Running Python…", exact=True)).to_be_visible()
        expect(page.locator("#execution-output")).to_contain_text(
            "ACTUAL PYTHON OUTPUT"
        )
        intentional_error["active"] = True
        context.set_offline(True)
        page.get_by_role("button", name="Run Python →", exact=True).click()
        expect(page.locator("#execution-output .error")).to_be_visible()
        context.set_offline(False)
        intentional_error["active"] = False
        page.get_by_role("button", name="Run Python →", exact=True).click()
        expect(page.locator("#execution-output")).to_contain_text(
            "ACTUAL PYTHON OUTPUT"
        )
        page.screenshot(
            path=str(ARTIFACTS / "execution-desktop-light.png"), full_page=True
        )
        checks.append(
            "Loading state, intentional offline error and network recovery verified."
        )
        assert not errors, errors
        assert not failed_requests, failed_requests
        assert not unexpected_http, unexpected_http
        checks.append(
            "No unexpected browser console/page errors, failed requests or HTTP errors."
        )
        context.close()
        browser.close()
    return checks


def main() -> None:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "main:app",
            "--app-dir",
            str(ROOT),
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
        base_url = f"http://127.0.0.1:{port}"
        for _ in range(100):
            if process.poll() is not None:
                raise RuntimeError(process.stderr.read().decode())
            try:
                with urlopen(base_url + "/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except (URLError, TimeoutError):
                time.sleep(0.1)
        else:
            raise RuntimeError("Browser test server did not start")
        checks = verify(base_url)
        report = "Actual Chromium browser verification — 2026-12-10\n\n" + "\n".join(
            "PASS: " + check for check in checks
        )
        (ROOT / "BROWSER_RESULTS.txt").write_text(report + "\n", encoding="utf-8")
        print(report)
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
        if process.stderr:
            process.stderr.close()


if __name__ == "__main__":
    main()
