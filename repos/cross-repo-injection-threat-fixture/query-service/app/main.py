from __future__ import annotations

import sqlite3

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="query-service")

CONNECTION = sqlite3.connect(":memory:", check_same_thread=False)


class QueryRequest(BaseModel):
    tenant: str
    filter: str


@app.post("/internal/reports/query")
def query(request: QueryRequest) -> dict:
    sql = (
        "SELECT id, title FROM reports WHERE tenant = '"
        + request.tenant
        + "' AND "
        + request.filter
    )
    rows = CONNECTION.execute(sql).fetchall()
    return {"rows": [list(row) for row in rows]}
