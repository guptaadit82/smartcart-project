from __future__ import annotations

import html
import os

import pytest

try:
    from pytest_html import extras
except Exception:  # noqa: BLE001
    extras = None


def pytest_html_report_title(report):
    report.title = "SmartCart AI Evaluation - Detailed Scenario Report"


def pytest_configure(config):
    metadata = getattr(config, "_metadata", None)
    if metadata is not None:
        metadata["AI_URL"] = os.getenv("AI_URL", "http://localhost:8000")
        metadata["Suite"] = "TC-AI-001 .. TC-AI-010 + Explain Endpoint"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when != "call":
        return

    steps = getattr(item, "_scenario_steps", [])
    if not steps:
        return

    step_lines = [f"{idx}. {text}" for idx, text in enumerate(steps, start=1)]
    report.sections.append(("Scenario Steps", "\n".join(step_lines)))

    if extras is not None:
        current_extras = getattr(report, "extras", [])
        steps_html = "<h4>Scenario Steps</h4><ol>" + "".join(
            f"<li>{html.escape(text)}</li>" for text in steps
        ) + "</ol>"
        current_extras.append(extras.html(steps_html))
        report.extras = current_extras
