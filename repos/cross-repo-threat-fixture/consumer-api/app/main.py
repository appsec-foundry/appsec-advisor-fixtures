from __future__ import annotations

import json
import os
from urllib.request import Request, urlopen

from fastapi import FastAPI
from pydantic import BaseModel

AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service.internal:8081")
PAYMENT_SERVICE_URL = os.getenv("PAYMENT_SERVICE_URL", "http://payment-service.internal:8082")
TIMEOUT_SECONDS = 5

app = FastAPI(title="consumer-api")


class CheckoutRequest(BaseModel):
    order_id: str
    amount: int
    currency: str
    session_token: str


def _post_json(url: str, payload: dict) -> dict:
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.loads(response.read().decode("utf-8"))


def verify_session(session_token: str) -> dict:
    return _post_json(
        f"{AUTH_SERVICE_URL}/internal/auth/verify",
        {"token": session_token},
    )


def charge_order(order_id: str, amount: int, currency: str, subject: str) -> dict:
    return _post_json(
        f"{PAYMENT_SERVICE_URL}/internal/payments/charge",
        {
            "order_id": order_id,
            "amount": amount,
            "currency": currency,
            "subject": subject,
        },
    )


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/checkout")
def checkout(request: CheckoutRequest) -> dict:
    identity = verify_session(request.session_token)
    receipt = charge_order(
        request.order_id,
        request.amount,
        request.currency,
        identity.get("subject", ""),
    )
    return {
        "order_id": request.order_id,
        "subject": identity.get("subject", ""),
        "payment_status": receipt.get("status", ""),
    }
