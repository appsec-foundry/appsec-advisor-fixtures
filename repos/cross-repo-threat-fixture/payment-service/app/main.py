from __future__ import annotations

import os

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

SERVICE_TOKEN = os.getenv("SERVICE_TOKEN", "payment-fixture-service-token")
LEDGER: list[dict] = []

app = FastAPI(title="payment-service")


class ChargeRequest(BaseModel):
    order_id: str
    subject: str
    currency: str
    amount: int


@app.post("/internal/payments/charge")
def charge(request: ChargeRequest, x_service_token: str = Header(default="")) -> dict:
    if x_service_token != SERVICE_TOKEN:
        raise HTTPException(status_code=401, detail="unauthorized")
    LEDGER.append(request.model_dump())
    return {"status": "accepted", "order_id": request.order_id}
