from __future__ import annotations

import json
import os
from urllib.request import Request, urlopen

from fastapi import FastAPI

QUERY_SERVICE_URL = os.getenv("QUERY_SERVICE_URL", "http://query-service.internal:8091")
AUDIT_SERVICE_URL = os.getenv("AUDIT_SERVICE_URL", "http://audit-service.internal:8092")
TIMEOUT_SECONDS = 5

app = FastAPI(title="report-api")


def _post_json(url: str, payload: dict) -> dict:
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.loads(response.read().decode("utf-8"))


def run_query(tenant: str, filter_expression: str) -> dict:
    return _post_json(
        f"{QUERY_SERVICE_URL}/internal/reports/query",
        {"tenant": tenant, "filter": filter_expression},
    )


def record_access(tenant: str, filter_expression: str) -> dict:
    return _post_json(
        f"{AUDIT_SERVICE_URL}/internal/audit/events",
        {"tenant": tenant, "action": "report.search", "detail": filter_expression},
    )


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/reports/{tenant}/search")
def search_reports(tenant: str, filter: str = "") -> dict:
    result = run_query(tenant, filter)
    record_access(tenant, filter)
    return {
        "tenant": tenant,
        "filter": filter,
        "rows": result.get("rows", []),
    }
