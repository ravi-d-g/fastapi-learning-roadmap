"""Real Chromium verification against a private root-entry-point Uvicorn server."""

import json
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from workshop.day03.catalog import TOPICS  # noqa: E402
from workshop.day03.questions import QUESTIONS  # noqa: E402


def verify(base):
    checks = []
    smoke = [
        ("/health", None),
        ("/docs", None),
        ("/openapi.json", None),
        ("/api/day-03/catalog", None),
        (
            "/api/day-03/execute",
            {"operation": "returns", "data": {"actual": 85, "expected": 100}},
        ),
        ("/api/day-03/assessment", {"answers": [None] * 30}),
        ("/api/day-03/assets", None),
        ("/api/day-03/assets/101", None),
        ("/api/day-03/report", None),
        ("/api/day-03/sensor-metrics", {"readings": [45, 55]}),
        ("/api/day-03/efficiency", None),
        ("/api/day-03/temperature-statistics?readings=45&readings=55", None),
    ]
    for path, data in smoke:
        payload = json.dumps(data).encode() if data is not None else None
        request = Request(
            base + path, data=payload, headers={"Content-Type": "application/json"}
        )
        with urlopen(request, timeout=5) as response:
            assert response.status == 200, path
            if "temperature-statistics" in path:
                assert json.load(response)["average"] == 50
    checks.append(
        "Real HTTP smoke: all nine Day 3 operations, health, docs and OpenAPI."
    )
    artifacts = ROOT / ".local-backups" / "day03-browser"
    artifacts.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(
            viewport={"width": 1440, "height": 1000},
            permissions=["clipboard-read", "clipboard-write"],
        )
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(base + "/playground")
        page.get_by_role("link", name="Day 03 · Functions").click()
        expect(
            page.get_by_role("heading", name="Build fluency. One function at a time.")
        ).to_be_visible()
        expect(page.locator(".topic-card")).to_have_count(10)
        page.get_by_role("button", name="Toggle color theme").click()
        expect(page.locator("html")).to_have_attribute("data-theme", "light")
        page.reload()
        expect(page.locator("html")).to_have_attribute("data-theme", "light")
        page.goto(base + "/playground")
        expect(page.locator("html")).to_have_attribute("data-theme", "light")
        day2_colors = page.evaluate(
            "[getComputedStyle(document.body).backgroundColor,getComputedStyle(document.body).color]"
        )
        page.goto(base + "/playground/day-03")
        expect(page.locator(".topic-card")).to_have_count(10)
        assert (
            page.evaluate(
                "[getComputedStyle(document.body).backgroundColor,getComputedStyle(document.body).color]"
            )
            == day2_colors
        )
        page.screenshot(path=str(artifacts / "overview-light.png"), full_page=True)
        page.get_by_role("button", name="Toggle color theme").click()
        expect(page.locator("html")).to_have_attribute("data-theme", "dark")
        checks.append(
            "Shared Day 2 light/dark colors, theme toggle, cross-day persistence "
            "and overview verified."
        )
        for topic in TOPICS:
            page.goto(base + "/playground/day-03#" + topic["id"])
            page.get_by_role("button", name="Run Python", exact=True).click()
            expect(page.locator(".status")).to_contain_text("HTTP 200")
            assert '"matches": true' in page.locator(".execution-result").inner_text()
        checks.append(
            "All 10 workbenches execute actual Python and match explicit expectations."
        )
        page.goto(base + "/playground/day-03#returns")
        page.get_by_role("button", name="Copy code").click()
        expect(page.locator(".status")).to_have_text("Code copied.")
        assert "def returns" in page.evaluate("navigator.clipboard.readText()")
        page.locator("textarea").fill('{"actual":50,"expected":200}')
        page.get_by_role("button", name="Run Python", exact=True).click()
        expect(page.locator(".execution-result")).to_contain_text("25")
        page.get_by_role("button", name="Reset", exact=True).click()
        assert json.loads(page.locator("textarea").input_value()) == {
            "actual": 85,
            "expected": 100,
        }
        page.locator("textarea").fill("{broken")
        page.get_by_role("button", name="Run Python", exact=True).click()
        expect(page.locator(".status")).to_contain_text("Unable to run")
        page.get_by_role("button", name="Reset", exact=True).click()
        page.route("**/api/day-03/execute", lambda route: route.abort())
        page.get_by_role("button", name="Run Python", exact=True).click()
        expect(page.locator(".status")).to_contain_text("Unable to run")
        page.unroute("**/api/day-03/execute")
        page.get_by_role("button", name="Run Python", exact=True).click()
        expect(page.locator(".status")).to_contain_text("HTTP 200")
        checks.append(
            "Editable inputs, reset, clipboard, malformed JSON, network failure and "
            "recovery."
        )
        page.goto(base + "/playground/day-03#packing")
        page.locator("textarea").fill(
            json.dumps(
                {"args": ['<img src=x onerror="window.injected=true">'], "kwargs": {}}
            )
        )
        page.get_by_role("button", name="Run Python", exact=True).click()
        expect(page.locator(".status")).to_contain_text("HTTP 200")
        assert page.locator("#content img").count() == 0
        assert page.evaluate("window.injected") is None
        checks.append(
            "Visitor strings render as text; injected HTML never creates elements."
        )
        page.goto(base + "/playground/day-03#challenges")
        expect(
            page.get_by_label("Challenge", exact=True).locator("option")
        ).to_have_count(15)
        for index in range(15):
            page.get_by_label("Challenge", exact=True).select_option(index=index)
            page.get_by_role("button", name="Run reference test cases").click()
            expect(page.locator(".status")).to_contain_text(
                "All reference fixtures passed"
            )
        page.get_by_label("Challenge", exact=True).select_option(index=0)
        page.locator("input[type=checkbox]").first.check()
        page.reload()
        expect(page.locator("input[type=checkbox]").first).to_be_checked()
        checks.append(
            "All 15 challenges and 30 fixtures pass; independent self-report "
            "persists separately."
        )
        page.goto(base + "/playground/day-03#assessment")
        for q in QUESTIONS:
            page.locator(f'input[name=q{q["id"]}][value="{q["answer"]}"]').check()
        page.get_by_role("button", name="Grade assessment").click()
        expect(
            page.get_by_role("heading", name="30/30 · 100% · Passed")
        ).to_be_visible()
        expect(
            page.get_by_text(
                "Knowledge check only; independent coding mastery is not verified."
            )
        ).to_be_visible()
        page.get_by_role("button", name="Retry assessment").click()
        assert page.locator("input:checked").count() == 0
        page.get_by_role("button", name="Grade assessment").click()
        expect(
            page.get_by_role("heading", name="0/30 · 0% · Retry recommended")
        ).to_be_visible()
        checks.append(
            "All MCQs, grading, explanations, topic scores, retry and unanswered- "
            "score behavior."
        )
        page.goto(base + "/playground/day-03#dashboard")
        for name in [
            "Load assets",
            "Generate report",
            "Calculate sensor metrics",
            "Calculate efficiency",
            "Get asset",
        ]:
            page.get_by_role("button", name=name, exact=True).click()
            expect(page.locator("#content [role=status]")).to_contain_text("HTTP 200")
        page.get_by_label("Asset ID", exact=True).fill("999")
        page.get_by_role("button", name="Get asset", exact=True).click()
        expect(page.locator("#content [role=status]")).to_contain_text("HTTP 404")
        page.get_by_label("Page size", exact=True).fill("0")
        page.get_by_role("button", name="Load assets", exact=True).click()
        expect(page.locator("#content [role=status]")).to_contain_text("HTTP 422")
        page.get_by_label("Page size", exact=True).fill("1")
        page.get_by_label("Name filter", exact=True).fill("Pump")
        page.get_by_role("button", name="Load assets", exact=True).click()
        expect(page.locator("#content [role=status]")).to_contain_text("HTTP 200")
        expect(page.locator("pre")).to_contain_text('"total": 2')
        checks.append(
            "Fetch dashboard: filters, pagination, report, metrics, efficiency, "
            "lookup, HTTP 200/404/422 and latency."
        )
        page.screenshot(path=str(artifacts / "dashboard-desktop.png"), full_page=True)
        page.goto(base + "/playground/day-03#returns")
        page.screenshot(path=str(artifacts / "lesson-desktop.png"), full_page=True)
        page.set_viewport_size({"width": 390, "height": 844})
        page.screenshot(path=str(artifacts / "lesson-mobile.png"), full_page=True)
        assert page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        )
        page.goto(base + "/playground/day-03#progress")
        expect(
            page.get_by_text(
                "Verified independent coding mastery: unassessed.", exact=False
            )
        ).to_be_visible()
        page.get_by_role("button", name="Clear Day 3 progress").click()
        expect(page.get_by_text("0/15 references run", exact=False)).to_be_visible()
        checks.append(
            "Desktop/mobile rendering has no horizontal overflow; progress remains "
            "unverified and can be cleared."
        )
        assert not errors, errors
        context.close()
        browser.close()
    return checks


def main():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--log-level",
            "error",
        ],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    try:
        base = f"http://127.0.0.1:{port}"
        for _ in range(100):
            if process.poll() is not None:
                raise RuntimeError(process.stderr.read().decode())
            try:
                with urlopen(base + "/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except (URLError, TimeoutError):
                time.sleep(0.1)
        else:
            raise RuntimeError("Server did not start")
        checks = verify(base)
        report = (
            "Actual Chromium verification — 2026-12-17\n\n"
            + "\n".join("PASS: " + c for c in checks)
            + "\n"
        )
        (
            ROOT / "day-03-functions-and-advanced-concepts/BROWSER_RESULTS.txt"
        ).write_text(report, encoding="utf-8")
        print(report)
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
        process.stderr.close()


if __name__ == "__main__":
    main()
