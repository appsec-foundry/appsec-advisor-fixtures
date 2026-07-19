from __future__ import annotations

import base64
import json
import os

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY", "auth-fixture-internal-key")

app = FastAPI(title="auth-service")


class VerifyRequest(BaseModel):
    token: str


@app.post("/internal/auth/verify")
def verify(request: VerifyRequest, x_internal_key: str = Header(default="")) -> dict:
    if x_internal_key != INTERNAL_API_KEY:
        raise HTTPException(status_code=401, detail="unauthorized")
    payload_segment = request.token.split(".")[1] + "=="
    claims = json.loads(base64.urlsafe_b64decode(payload_segment))
    return {"subject": claims.get("sub", ""), "valid": True}
