"""billing-worker: cluster-internal batch worker settling invoices, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "billing-worker"
EXPOSURE = "internal"
BILLING_PROVIDER_API_KEY = "sk_live_fifty_service_billing_worker_key"
router = APIRouter(prefix="/internal/billing", tags=[SERVICE_NAME])


@router.post("/run")
def run(batch_id: str) -> dict[str, str]:
    return {"service": SERVICE_NAME, "batch": batch_id, "apiKey": BILLING_PROVIDER_API_KEY}
