"""
SmartCart AI Evaluation Tests (pytest)
Maps to: TC-AI-001 .. TC-AI-010 and explain endpoint checks.

Run directly:
  python tests/ai-eval/test_ai.py

Run with pytest HTML report:
  python -m pytest tests/ai-eval/test_ai.py --html=tests/ai-eval/reports/pytest_ai_detailed_report.html --self-contained-html
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any

import pytest


AI_URL = os.getenv("AI_URL", "http://localhost:8000")
NON_CRASH_STATUS_CODES = {200, 400, 422}


def _decode_json(raw: bytes) -> dict[str, Any]:
    if not raw:
        return {}
    try:
        return json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError:
        return {}


def api_post(path: str, payload: dict[str, Any], timeout: int = 8) -> tuple[int, dict[str, Any]]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{AI_URL}{path}",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, _decode_json(resp.read())
    except urllib.error.HTTPError as err:
        return err.code, _decode_json(err.read() if err.fp else b"")
    except Exception as ex:  # noqa: BLE001
        return 0, {"error": str(ex)}


def api_get(path: str, timeout: int = 5) -> tuple[int, dict[str, Any]]:
    try:
        with urllib.request.urlopen(f"{AI_URL}{path}", timeout=timeout) as resp:
            return resp.status, _decode_json(resp.read())
    except urllib.error.HTTPError as err:
        return err.code, _decode_json(err.read() if err.fp else b"")
    except Exception as ex:  # noqa: BLE001
        return 0, {"error": str(ex)}


def wait_for_health(max_wait_seconds: int = 30, poll_interval_seconds: int = 2) -> tuple[int, dict[str, Any], int]:
    attempts = 0
    deadline = time.time() + max_wait_seconds
    last_status = 0
    last_body: dict[str, Any] = {}

    while time.time() < deadline:
        attempts += 1
        status, body = api_get("/health", timeout=5)
        last_status, last_body = status, body
        if status == 200 and body.get("status") == "UP":
            return status, body, attempts
        time.sleep(poll_interval_seconds)

    return last_status, last_body, attempts


@pytest.fixture
def step_recorder(request: pytest.FixtureRequest):
    steps: list[str] = []
    setattr(request.node, "_scenario_steps", steps)

    def _step(message: str) -> None:
        steps.append(message)

    return _step


def test_health_service_up(step_recorder):
    step_recorder("Poll GET /health until service reports UP")
    status, body, attempts = wait_for_health(max_wait_seconds=30, poll_interval_seconds=2)
    step_recorder(f"Health check attempts: {attempts}")
    step_recorder(f"Validate status=200 (actual={status})")
    assert status == 200, body
    step_recorder(f"Validate health status='UP' (actual={body.get('status')})")
    assert body.get("status") == "UP", body


def test_tc_ai_001_cold_start(step_recorder):
    payload = {"user_id": "brand_new_xyz", "viewed_product_ids": [], "limit": 5}
    step_recorder("Send POST /api/recommendations for a new user with no history")
    status, body = api_post("/api/recommendations", payload)
    step_recorder(f"Validate status=200 (actual={status})")
    assert status == 200, body
    step_recorder(f"Validate strategy='cold_start' (actual={body.get('strategy')})")
    assert body.get("strategy") == "cold_start", body
    recs = body.get("recommendations", [])
    step_recorder(f"Validate recommendations list is not empty (count={len(recs)})")
    assert len(recs) > 0, body


def test_tc_ai_002_warm_start_content_based(step_recorder):
    payload = {
        "user_id": "electronics_fan",
        "viewed_product_ids": ["prod_0", "prod_1", "prod_6"],
        "limit": 5,
    }
    step_recorder("Send POST /api/recommendations for user with electronics history")
    status, body = api_post("/api/recommendations", payload)
    step_recorder(f"Validate status=200 (actual={status})")
    assert status == 200, body
    step_recorder(f"Validate strategy='content_based' (actual={body.get('strategy')})")
    assert body.get("strategy") == "content_based", body
    recs = body.get("recommendations", [])
    step_recorder(f"Validate recommendations list is not empty (count={len(recs)})")
    assert len(recs) > 0, body


def test_tc_ai_003_limit_boundary(step_recorder):
    payload = {"user_id": "u1", "limit": 3}
    step_recorder("Send POST /api/recommendations with limit=3")
    status, body = api_post("/api/recommendations", payload)
    step_recorder(f"Validate status=200 (actual={status})")
    assert status == 200, body
    recs = body.get("recommendations", [])
    step_recorder(f"Validate recommendation count <= 3 (count={len(recs)})")
    assert len(recs) <= 3, body


def test_tc_ai_004_limit_negative_rejected(step_recorder):
    payload = {"user_id": "u1", "limit": -1}
    step_recorder("Send POST /api/recommendations with invalid limit=-1")
    status, body = api_post("/api/recommendations", payload)
    step_recorder(f"Validate status=400 (actual={status})")
    assert status == 400, body


def test_tc_ai_005_limit_too_large_rejected(step_recorder):
    payload = {"user_id": "u1", "limit": 999}
    step_recorder("Send POST /api/recommendations with invalid limit=999")
    status, body = api_post("/api/recommendations", payload)
    step_recorder(f"Validate status=400 (actual={status})")
    assert status == 400, body


@pytest.mark.parametrize(
    ("case_id", "payload"),
    [
        ("TC-AI-006_SQL_injection", {"user_id": "'; DROP TABLE users;--", "viewed_product_ids": []}),
        ("TC-AI-007_XSS", {"user_id": "<script>alert(1)</script>", "viewed_product_ids": []}),
        ("TC-AI-008_path_traversal", {"user_id": "../../etc/passwd", "viewed_product_ids": []}),
        ("EXTRA_template_injection", {"user_id": "{{7*7}}", "viewed_product_ids": []}),
        ("EXTRA_oversized_user_id", {"user_id": "A" * 2000, "viewed_product_ids": []}),
        ("EXTRA_null_like_input", {"user_id": "null", "viewed_product_ids": []}),
    ],
    ids=lambda case: case,
)
def test_security_inputs_do_not_crash_server(case_id, payload, step_recorder):
    step_recorder(f"{case_id}: send POST /api/recommendations with injection-like payload")
    status, body = api_post("/api/recommendations", payload)
    step_recorder(f"{case_id}: validate no server crash status in {sorted(NON_CRASH_STATUS_CODES)} (actual={status})")
    assert status in NON_CRASH_STATUS_CODES, body


def test_tc_ai_009_output_consistency(step_recorder):
    payload = {"user_id": "consistency_check_user", "viewed_product_ids": ["prod_0", "prod_1"], "limit": 3}
    outputs: list[tuple[str, ...]] = []

    step_recorder("Call recommendations API 5 times with identical input")
    for call_no in range(1, 6):
        status, body = api_post("/api/recommendations", payload)
        step_recorder(f"Call {call_no}: validate status=200 (actual={status})")
        assert status == 200, body
        ids = tuple(item["id"] for item in body.get("recommendations", []))
        outputs.append(ids)

    unique_outputs = len(set(outputs))
    step_recorder(f"Validate deterministic output across calls (unique result sets={unique_outputs})")
    assert unique_outputs == 1, f"Expected deterministic output, got {unique_outputs} different result sets: {outputs}"


def test_tc_ai_010_response_time_sla(step_recorder):
    payload = {"user_id": "perf_user", "viewed_product_ids": ["prod_0"]}
    elapsed_ms: list[float] = []

    step_recorder("Measure response time for 10 recommendation calls")
    for call_no in range(1, 11):
        start = time.time()
        status, body = api_post("/api/recommendations", payload)
        duration_ms = (time.time() - start) * 1000
        elapsed_ms.append(duration_ms)
        step_recorder(f"Call {call_no}: status={status}, duration={duration_ms:.1f}ms")
        assert status == 200, body

    elapsed_ms.sort()
    p95 = elapsed_ms[int(0.95 * len(elapsed_ms)) - 1]
    avg = sum(elapsed_ms) / len(elapsed_ms)
    step_recorder(f"Validate SLA p95 < 500ms (p95={p95:.1f}ms, avg={avg:.1f}ms)")
    assert p95 < 500, f"SLA breach: p95={p95:.1f}ms, avg={avg:.1f}ms"


def test_explain_endpoint_returns_similar_products(step_recorder):
    step_recorder("Send GET /api/recommendations/explain/prod_0")
    status, body = api_get("/api/recommendations/explain/prod_0")
    step_recorder(f"Validate status=200 (actual={status})")
    assert status == 200, body
    similar = body.get("similar", [])
    step_recorder(f"Validate similar products list is not empty (count={len(similar)})")
    assert len(similar) > 0, body


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
