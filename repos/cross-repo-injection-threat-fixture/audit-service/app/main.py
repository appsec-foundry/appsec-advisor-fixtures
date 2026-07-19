from __future__ import annotations

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="audit-service")

EVENTS: list[dict] = []


class AuditEvent(BaseModel):
    tenant: str = Field(min_length=1, max_length=64, pattern=r"^[a-z0-9-]+$")
    action: str = Field(min_length=1, max_length=64, pattern=r"^[a-z.]+$")
    detail: str = Field(default="", max_length=512)


@app.post("/internal/audit/events")
def record(event: AuditEvent, x_client_cert_subject: str = Header(default="")) -> dict:
    if not x_client_cert_subject:
        raise HTTPException(status_code=401, detail="client certificate required")
    EVENTS.append(event.model_dump())
    return {"status": "recorded"}
